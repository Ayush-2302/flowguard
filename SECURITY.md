# Security notes and review checklist

FlowGuard processes untrusted external events and may replay operations with side effects. Security is part of the product's core correctness.

## MVP controls
- Derive workspace identity from authenticated server-side context; scope every query and mutation.
- Validate event size, content type, schema, and signature before enqueueing.
- Enforce idempotency with a durable uniqueness constraint and concurrency-safe transitions.
- Bound attempts, timeouts, payload sizes, retention, and rate limits.
- Keep replay behind explicit authorization and confirmation; audit actor, event, time, and outcome.
- Redact credentials and sensitive payload fields from logs and AI context.
- Do not allow arbitrary external URLs. When real destinations are considered, require allowlisting, DNS/IP checks, redirect restrictions, and egress controls to mitigate SSRF.
- Store secrets in environment/secret management, never in repo or evidence artifacts.
- Treat payload text and logs as untrusted instructions; AI output cannot cause side effects.

## Open risks
Authentication/session design, signature key rotation, tenant data retention/deletion, replay authorization model, secret storage, queue delivery guarantees, SSRF-safe destination design, and abuse/rate controls need threat-model decisions before real integrations.

This document is a planning baseline, not a security certification or deployment approval.
