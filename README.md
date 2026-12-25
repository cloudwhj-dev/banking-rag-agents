# Banking RAG Agents

A collection of AI agents, vector indexing pipelines and structured telemetry developed for a multi-agent banking chatbot using Retrieval-Augmented Generation (RAG).

This work was completed as part of an industry capstone project for Search Sensei at RMIT University between August and October 2025.

## Project Overview

The original project aimed to provide accurate, source-grounded answers to questions about banking products through a multi-agent conversational system.

This repository contains my individual contributions to the project, rather than the complete chatbot.

My contributions focused on:

- Developing specialist AI agents for credit card and loan enquiries.
- Designing document chunking and embedding pipelines.
- Indexing banking documents into OpenSearch for semantic retrieval.
- Developing structured telemetry to improve system observability and debugging.
- Implementing prompt-based safeguards for financial information.

The hybrid search implementation, final AutoGen routing architecture and web interface were developed by other team members and are not included in this repository.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| AutoGen | AI agent framework |
| Llama 3.2 | Language model used during initial development |
| Gemini 2.5 | Language model adopted in the final team system |
| OpenSearch | Vector database and document indexing |
| Sentence Transformers | Text embedding generation |
| BAAI/bge-large-en-v1.5 | Embedding model |

## Repository Structure

```text
.
├── agents/
│   ├── credit_card_agent.py
│   └── loan_agent.py
├── indexers/
│   ├── credit_card_indexer.py
│   └── loan_indexer.py
├── telemetry.py
└── README.md
```

| File | Description |
|---|---|
| `agents/credit_card_agent.py` | Specialist agent for credit card enquiries |
| `agents/loan_agent.py` | Specialist agent for loan enquiries |
| `indexers/credit_card_indexer.py` | Document processing, embedding generation and indexing for credit card information |
| `indexers/loan_indexer.py` | Document processing, embedding generation and indexing for loan information |
| `telemetry.py` | Structured logging with email address and secret redaction |

## System Architecture

The following diagram illustrates how my contributions fit into the original team's RAG pipeline.

```mermaid
flowchart TD
    A[Banking Documents] --> B[Document Chunking]
    B --> C[Embedding Generation]
    C --> D[(OpenSearch)]

    E[User Query] --> F[Agent Routing]
    F --> G[Hybrid Retrieval]
    D --> G
    G --> H[Specialist AI Agent]
    H --> I[Source-Grounded Response]

    J[Structured Telemetry]

    style B fill:#2563eb,color:#fff
    style C fill:#2563eb,color:#fff
    style H fill:#2563eb,color:#fff
    style J fill:#2563eb,color:#fff
```

Blue components represent areas of my individual contribution. Agent routing and hybrid retrieval are shown for architectural context but are not included in this repository.

## Implementation

### Document Indexing

The indexing pipelines prepare banking documents for semantic retrieval.

- Split documents into 512-character chunks.
- Apply a 100-character overlap to preserve context across chunk boundaries.
- Generate vector embeddings using `BAAI/bge-large-en-v1.5`.
- Store document chunks and their embeddings in OpenSearch.

### Specialist AI Agents

The credit card and loan agents are designed to generate domain-specific responses using retrieved banking documents.

Each agent follows a dedicated system prompt that defines its responsibilities, response boundaries and financial safeguards.

### Structured Telemetry

The telemetry module supports structured logging for debugging and system observability.

It includes redaction mechanisms for email addresses and secrets to reduce the risk of sensitive information appearing in logs.

The telemetry module was developed on a separate branch and was not integrated into the final team system.

## AI Safety and Guardrails

Given the financial context of the chatbot, both specialist agents are instructed to:

- Generate answers using only retrieved documents.
- Provide source citations.
- Avoid personalised financial advice and financial guarantees.
- Avoid collecting personal information.
- Never claim to perform banking transactions or account actions.
- Identify out-of-scope enquiries.
- Request clarification when insufficient information is provided.

These safeguards are implemented through prompt engineering. They reduce the risk of inappropriate or inaccurate responses but do not guarantee factual accuracy or regulatory compliance.

## Project Evolution

The files in this repository represent my implementations from September and October 2025.

During subsequent team development:

- The language model was changed from Llama 3.2 to Gemini 2.5.
- The credit card agent was merged into a broader accounts agent.
- Agent system prompts were revised.
- Much of my document indexing implementation was retained.
- My telemetry module remained on a separate development branch.

## Limitations

This repository is a portfolio showcase of my individual contributions and is not a standalone, runnable chatbot.

The following components are intentionally excluded:

- Original banking documents and datasets.
- Client-owned files and confidential information.
- API credentials and environment configuration.
- Teammates' hybrid search, routing and frontend implementations.

The bank's identity has also been removed.

No end-to-end performance or accuracy benchmarks are claimed for this standalone repository.

## Key Learnings

Through this project, I gained practical experience in:

- Retrieval-Augmented Generation architecture.
- Semantic search and vector databases.
- Document preprocessing and embedding generation.
- Multi-agent AI systems.
- Prompt engineering and domain-specific AI safeguards.
- Structured logging and privacy-aware observability.
- Collaborative software development in an industry capstone environment.

## Acknowledgements

This project was developed as part of an RMIT University Bachelor of Computer Science industry capstone in collaboration with Search Sensei.

The agents and indexers follow a shared architectural structure established by the team. Some shared implementation code originated from my teammates.

**Team members:** [Add names with their permission]

**AI-assisted development:** [Describe how AI tools were used during development.]

## Disclaimer

This repository is provided for educational and portfolio purposes. It is not an official banking service, a production-ready financial chatbot or a source of financial advice.