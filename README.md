# Banking RAG Agents

My agents, search indexers and logging from a multi-agent banking chatbot. The chatbot was a team capstone project for an industry client, Search Sensei, at RMIT University from August to October 2025.

This isn't the full chatbot. My teammates built the hybrid search, the final AutoGen routing and the web interface. Their code, the client's files and the bank's documents aren't included. The bank's name has also been removed.

## What's here

| File | What it does |
|---|---|
| `agents/credit_card_agent.py` | Answers credit card questions from retrieved documents |
| `agents/loan_agent.py` | Answers loan questions from retrieved documents |
| `indexers/credit_card_indexer.py` | Splits documents into chunks, creates embeddings and stores them in OpenSearch |
| `indexers/loan_indexer.py` | Does the same for loan documents |
| `telemetry.py` | Structured logging that hides email addresses and secrets |

## How it works

1. **Index:** each document is split into 512-character chunks with a 100-character overlap. Chunks are embedded with `BAAI/bge-large-en-v1.5` and stored in OpenSearch.
2. **Retrieve:** the team's search code found the most relevant chunks for a question. That code isn't included here.
3. **Answer:** an agent writes a reply from those chunks, following its guardrails.

## Guardrails

Both agents are told to:

- use only the retrieved documents, and list their sources
- avoid personal financial advice and guarantees
- never collect personal information or pretend to carry out account actions
- say when a question is out of scope, and ask when details are missing

These are prompt instructions. They reduce the risk of a wrong answer but can't guarantee a correct one.

## What changed later

These are my versions from September and October 2025. The team later moved from Llama 3.2 to Gemini 2.5, merged the credit card agent into the accounts agent and rewrote the prompts. Much of my indexing code stayed in the final version. My logging module stayed on a separate branch.

## Credits

The agents and indexers follow a shared structure set up by my teammates, so a small number of lines are theirs.

TODO: name your teammates if they're happy to be named, and say where you used AI tools.
