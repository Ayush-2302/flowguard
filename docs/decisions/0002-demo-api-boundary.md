# Decision 0002: Isolate the demo API from legacy application code

- Status: implemented for local prototype
- Date: 2026-12-18

## Context
The repository contains legacy Docubase RAG services. Reusing its application entry point would couple FlowGuard to unrelated routes, configuration, and database dependencies.

## Decision
Add the FlowGuard API under `backend/flowguard` with its own FastAPI app entry (`flowguard.api:app`) and SQLite event store for a runnable local demo. Keep the legacy backend isolated and explicitly identify it as legacy.

## Trade-offs and limitations
This avoids destroying existing work and supports a local, dependency-light demo. SQLite is not the final multi-tenant production database, the current demo bearer token is not adequate for shared deployment, and job processing is manually triggered rather than a resilient background scheduler. A PostgreSQL migration and proper workspace identity model remain required before deployment.
