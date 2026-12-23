# FlowGuard repository instructions

## Objective
White-label the owner's existing RAG platform as FlowGuard, maintaining a working document ingestion, private search and account-management product. The prior webhook reliability prototype remains preserved as a separate historical module.

## Scope and boundaries
- Main React UI is in ui; main RAG API is backend/app. The runnable local mode uses SQLite and deterministic extractive retrieval. Integration mode retains MongoDB, PostgreSQL/pgvector, BGE embeddings and configured Gemini/Ollama.
- Keep original source and private local files intact. Never publish credentials, raw uploaded documents, database files or private conversation data.
- Enforce authenticated user ownership for document operations. Keep administrative actions role-scoped, validate requests, and treat document text and model output as untrusted.
- The prior backend/flowguard prototype is isolated; existing bounded-replay and audit requirements continue to apply there.
- Local release must be reproducible; only connect to real external destinations or deploy with explicit user approval.

## Coding and evidence
- Keep changes cohesive and readable. Run deterministic tests for authentication, data isolation, indexing, search and release validation.
- Report actual commands and results; avoid claims of production readiness from local tests.
- Maintain evidence/INDEX.md with factual stage status and links. Do not infer unavailable models, reasoning effort, tokens, session identifiers or time. Preserve historical evidence and clearly distinguish pre-existing user source from work performed with Codex.
- No commits or pushes without explicit user approval for the current work. Review changes before publishing.

## Definition of done
The requested application works through its normal entry points, source and configurations are reviewed, relevant validation and remaining limitations are documented, and approved releases are verified.
