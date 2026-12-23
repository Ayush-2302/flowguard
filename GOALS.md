# FlowGuard goals

## Problem and target user
Teams using webhook-driven automation need to understand failed executions and recover them without repeating side effects. Initial target-user hypothesis: developers and small integration teams. Validate through interviews or observable user feedback before claiming demand.

## Product position
A developer-focused failure investigation and controlled recovery console. Differentiation hypothesis: make failure reproduction and evidence-backed recovery approachable for teams without a general-purpose orchestrator. Established services already provide retries, monitoring, and replay; a dashboard alone is not differentiated.

## MVP outcomes
- Signed webhook ingestion and explicit payload validation.
- Durable event and attempt history with idempotency.
- Deterministic processing, bounded retry, failure classification, and dead-letter state.
- Explicitly approved replay with audit record.
- Workspace-scoped authentication and data isolation.
- Dashboard for executions, timelines, workflows, and reliability measures.

## Current prototype limits
The isolated API currently uses SQLite, a shared demo bearer token, and a manually invoked worker. Demo routes create synthetic events; they do not call third-party services. The shared operator is restricted to the demo workspace. Separate authenticated tenant identities remain future work. Do not expose this configuration as production security.

## Proposed acceptance criteria
- 100 accepted simulator events produce durable execution records.
- Ten identical workspace/idempotency-key submissions create one logical execution.
- Concurrent duplicate deliveries also create one execution.
- Invalid signatures and payloads are rejected before queueing.
- Retry schedule and maximum attempt behavior match configured policy; exhausted events dead-letter.
- Cross-workspace reads and replay are denied.
- Replay requires approval, is audited, and prevents duplicate effects.
- Classifier results include confusion matrix and scenario definitions.
- Latency/recovery measurements include sample size, environment, and method.

These are targets, not measured results. Production-readiness is not claimed.
