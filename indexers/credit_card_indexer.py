"""
Indexes bank credit card JSON docs into OpenSearch with k-NN embeddings.

Prereqs:
1) OpenSearch container running with security & k-NN: https://localhost:9200
2) ../.env contains OPENSEARCH_INITIAL_ADMIN_PASSWORD
3) Data JSONs live under ../data/documents (can include subfolders)

Notes:
- Uses BAAI/bge-large-en-v1.5 (1024-dim) with L2 space.
- Set RESET_INDEX = True to recreate mapping; False to keep existing data.
"""

import os
import glob
import json
from typing import List

from opensearchpy import OpenSearch
from opensearchpy.helpers import bulk
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from langchain.text_splitter import RecursiveCharacterTextSplitter

# === Config ===
INDEX_NAME = "credit_cards_docs"
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "documents")
RESET_INDEX = True  # Set to False in prod to preserve existing data
CHUNK_SIZE = 512
CHUNK_OVERLAP = 100

# Load environment variables from ../.env
dotenv_path = os.path.join(os.path.dirname(__file__), "../.env")
load_dotenv(dotenv_path=dotenv_path)

# OpenSearch connection details
OPENSEARCH_HOST = "localhost"
OPENSEARCH_PORT = 9200
OPENSEARCH_USER = "admin"
OPENSEARCH_PASSWORD = os.getenv("OPENSEARCH_INITIAL_ADMIN_PASSWORD")

# Initialize the sentence transformer model (1024-dim)
EMBED_MODEL = SentenceTransformer("BAAI/bge-large-en-v1.5")

# Create an OpenSearch client (dev settings: SSL without cert verification)
client = OpenSearch(
    hosts=[{"host": OPENSEARCH_HOST, "port": OPENSEARCH_PORT}],
    http_auth=(OPENSEARCH_USER, OPENSEARCH_PASSWORD),
    use_ssl=True,
    verify_certs=False,
    ssl_show_warn=False,
    timeout=120,
)


def create_index():
    """Create (or reset) the OpenSearch index with k-NN mapping."""
    exists = client.indices.exists(index=INDEX_NAME)
    if exists and RESET_INDEX:
        print(f"Deleting existing index '{INDEX_NAME}' to apply new mapping...")
        client.indices.delete(index=INDEX_NAME)
        exists = False

    if exists:
        print(f"Index '{INDEX_NAME}' already exists. Skipping creation.")
        return

    index_body = {
        "settings": {
            "index": {
                "number_of_shards": 1,
                "number_of_replicas": 0,
                "knn": True,
                "knn.algo_param.ef_search": 100,
            }
        },
        "mappings": {
            "properties": {
                "title": {"type": "text"},
                "content": {"type": "text"},
                "url": {"type": "keyword"},
                "description": {"type": "text"},
                "category": {"type": "keyword"},  # e.g., "credit_cards"
                "content_vector": {
                    "type": "knn_vector",
                    "dimension": 1024,  # bge-large-en-v1.5
                    "method": {
                        "name": "hnsw",
                        "space_type": "l2",
                        "engine": "nmslib",
                    },
                },
            }
        },
    }
    print(f"Creating index '{INDEX_NAME}' with k-NN mapping...")
    client.indices.create(INDEX_NAME, body=index_body)


def _collect_files() -> List[str]:
    """
    Recursively collect credit-card-related JSON files.
    Adjust patterns as your dataset evolves.
    """
    patterns = [
        "**/*credit*card*.json",
        "**/*card*.json",
        "**/*reward*.json",
        "**/*balance*transfer*.json",
        "**/*interest*free*.json",
        "**/*cash*advance*.json",
        "**/*contactless*.json",
        "**/*digital*wallet*.json",
        "**/*instalment*.json",
        "**/*visa*.json",
        "**/*fee*.json",
        "**/*chargeback*.json",
        "**/*statement*.json",
        "**/*repay*.json",
        "**/*hardship*.json",
    ]

    all_files = set()
    for pattern in patterns:
        full_pattern = os.path.join(DATA_DIR, pattern)
        all_files.update(glob.glob(full_pattern, recursive=True))

    return sorted(all_files)


def index_data():
    """Chunk, embed, and bulk-index the documents."""
    files = _collect_files()
    if not files:
        print("No relevant credit card files found to index.")
        return

    print(f"Found {len(files)} files to index.")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP, length_function=len
    )

    actions = []
    for file_path in files:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:
            print(f"Skipping unreadable file: {file_path} ({e})")
            continue

        content_str = data.get("content", "")
        if not isinstance(content_str, str) or not content_str.strip():
            print(f"Skipping file with empty/invalid content: {os.path.basename(file_path)}")
            continue

        chunks = splitter.split_text(content_str)
        base_id = data.get("id") or os.path.splitext(os.path.basename(file_path))[0]

        for i, chunk in enumerate(chunks):
            enriched = (
                f"Title: {data.get('title', '')}\n"
                f"Description: {data.get('description', '')}\n"
                f"Content: {chunk}"
            )
            embedding = EMBED_MODEL.encode(enriched)  # L2 space, no normalization

            doc = {
                "title": data.get("title"),
                "content": chunk,
                "url": data.get("url"),
                "description": data.get("description"),
                "category": "credit_cards",
                "content_vector": embedding,
            }

            actions.append(
                {
                    "_index": INDEX_NAME,
                    "_id": f"{base_id}_{i}",
                    "_source": doc,
                }
            )

        # Flush in batches to keep memory in check
        if len(actions) >= 2000:
            print("Bulk indexing batch...")
            bulk(client, actions, request_timeout=120)
            actions.clear()

    if actions:
        print("Bulk indexing final batch...")
        bulk(client, actions, request_timeout=120)

    print("Indexing complete.")


if __name__ == "__main__":
    create_index()
    index_data()
