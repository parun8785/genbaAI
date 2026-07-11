# ADR 001: Baseline architecture for the field AI platform

- Status: Accepted
- Date: 2026-07-10

## Decision
Use a hybrid architecture with a FastAPI backend, Next.js web frontend, PostgreSQL with pgvector, and cloud storage for documents. Azure OpenAI is the primary LLM provider, while provider adapters make future swaps possible.

## Why
- Strong fit for Microsoft 365 and Entra ID usage in Japanese enterprises
- Supports secure document handling and future on-premise or multi-cloud migration
- Keeps the initial implementation focused on the MVP while staying extensible

## Alternatives considered
- Full monolithic Python stack: simpler for a small team, but weaker for a future multi-client web experience
- Purely serverless-first architecture: faster to prototype, but less predictable for document processing and long-running jobs
