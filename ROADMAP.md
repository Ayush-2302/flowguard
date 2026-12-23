# FlowGuard roadmap

## Competition MVP

The user clarified on 2026-12-23 that FlowGuard should white-label their existing multi-database RAG application. The primary product now includes document ingestion, authenticated search, source evidence and account administration.

- Preserve the existing working RAG application source.
- Provide a self-contained local release for reviewers with SQLite storage and extractive retrieval.
- Retain the original vector database and LLM integration paths for configured environments.
- Validate account and document isolation, admin controls, and the packaged application.
- Maintain truthful competition evidence and publish the validated release.

## Beyond the competition

- Validate the live MongoDB/PostgreSQL integrations with dedicated synthetic accounts.
- Add verified password recovery, rate limiting and stronger deployment controls.
- Benchmark retrieval quality and latency with representative labeled data.
- Validate target-user feedback and operational reliability.

The earlier webhook reliability work remains isolated under the previous release.
