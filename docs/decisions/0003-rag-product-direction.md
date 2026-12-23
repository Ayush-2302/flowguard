# Decision 0003: White-label the owner's RAG product

Date: 2026-12-23

The user clarified that FlowGuard should be a white-labelled version of their existing `try_rag` application. The earlier webhook prototype remains in the repository and historical release v0.1.0-demo. The RAG product is the primary application from the corrected release onwards.

The source snapshot included commit 7ac545d and the user's existing uncommitted authentication and UI updates. Only application code and sanitized templates were adopted. Reports, documents, credentials, databases and environment files were excluded.

The local mode uses SQLite for real account persistence and document indexing with deterministic extractive retrieval; it does not require an external database or LLM. The original integration mode retains MongoDB, PostgreSQL/pgvector, BGE embeddings, Gemini and Ollama. This keeps the product runnable for reviewers while preserving the owner's full source. Live integration tests require the user's configured services and remain pending.
