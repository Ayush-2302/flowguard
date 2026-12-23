# Build with Codex submission

## Project details

**Project name:** FlowGuard — Workflow Reliability

**Project summary:** FlowGuard helps developers investigate failures in webhook-driven workflows and rehearse safe recovery. It verifies webhook signatures, suppresses duplicate deliveries, preserves execution history, demonstrates bounded retries and dead-letter transitions, and requires explicit approval for a replay. A dashboard makes the evidence and recovery decision visible to the operator. This release uses a local simulator and SQLite so reviewers can reproduce the workflow without external accounts or live service credentials.

## Submission links

- [Public GitHub repository](https://github.com/Ayush-2302/flowguard)
- [Codex evidence pack](https://github.com/Ayush-2302/flowguard/blob/master/evidence/CODEX-EVIDENCE-PACK.md)
- [Runnable release (v0.1.0-demo)](https://github.com/Ayush-2302/flowguard/releases/tag/v0.1.0-demo) ([ZIP download](https://github.com/Ayush-2302/flowguard/releases/download/v0.1.0-demo/flowguard-demo.zip))
- [Official submission form](https://docs.google.com/forms/d/e/1FAIpQLScmhNGybHj5MBDIqfYy_u_bZWBR7xec9_VbiInaSVbRYESVjg/viewform)

## Demonstration sequence

1. Open the downloaded release on localhost; the API and dashboard start together. The dashboard registers demo workflows.
2. Run **Server error (503)** to demonstrate a failed attempt and successful retry. Inspect the timeline.
3. Run **Permanent failure (400)**. Inspect four attempts and the dead-letter state.
4. Choose **Simulate destination restored before replay** and confirm one replay. Verify the original failure timeline remains, the fifth attempt succeeds, and the audit log records the approval.
5. Create a workflow and select **Send signed test and duplicate**. FlowGuard signs the synthetic test body, sends it twice with the same idempotency key, and processes one execution.

## Evidence and judging

The [evidence pack](../evidence/CODEX-EVIDENCE-PACK.md) maps all eight lifecycle stages to observable artifacts. It records local tests, interactive browser verification, the automation workflow, actual limits and fields for which model-history evidence is unavailable. The run instructions and downloadable release let a judge reproduce the demonstration. This addresses the [published competition criteria](https://www.geeksforgeeks.org/build-with-codex-access-code#challenge) through concrete work and evidence, without claiming a judging score.
