# Lifecycle evidence index

Public evidence should be sanitized. Raw conversations, command outputs, secrets, and sensitive telemetry stay outside the repository. Missing metadata is recorded as unavailable, never estimated.

| Stage | Session/turn | Commit | Artifacts | Validation | Limitations |
|---|---|---|---|---|---|
| Understand | Current session ID, turn ID, exact model/effort, token usage, and approval metadata unavailable in this repository record | None | Phase 1 findings in `PLANS.md`; decision proposal in `docs/decisions/0001-foundation-direction.md` | Read-only repository/config/index inspection and competitor documentation search | No public evidence report generated; Codex DB schemas not inspected; Git metadata unavailable |

## Extraction policy
Inspect local session formats read-only before writing an extractor. Record exact source fields and aggregation rules. Avoid cumulative token double-counting. Distinguish elapsed time from active work. Never extract hidden reasoning or private system instructions.
