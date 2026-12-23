# Competition submission review

Date: 2026-12-23

## Validated environment and results

- Windows, Python 3.14.7, FastAPI 0.141.1, Pydantic 2.13.5, Uvicorn 0.54.0, HTTPX 0.28.1.
- Node.js 24.18.0, npm 12.0.0, Vite 7.3.1.
- From `backend/`, `venv/Scripts/python.exe -m unittest flowguard.test_api -v`: 6 tests passed in 4.642 seconds. Each test used a temporary SQLite database.
- API checks cover rejected signatures, invalid body/schema, missing idempotency key, oversized payload, ten concurrent duplicate deliveries yielding one record, ten concurrent workers processing a single success once, 100 successful executions retained after database reinitialization, transient and successful scenarios, bounded dead lettering, two concurrent replay approval requests, one audited replay, and denial of access to seeded records in a different workspace.
- From `ui/`, `npm run lint`: passed for the published FlowGuard source and configuration.
- From `ui/`, `npm run build`: passed; Vite transformed 44 modules.

## Findings corrected

The dashboard used invented metrics and inactive controls; it now reflects stored events, offers scenario selection and status filtering, displays actual attempt history, and registers workflows. Simulations process their own event ID. The API restricts the shared operator to the demo workspace, serializes duplicate ingestion, validates signed JSON bodies and bounds replay to one explicitly approved additional attempt. Raw webhook payload content is no longer retained for new external deliveries or returned in execution responses.

## Remaining limitations

The review did not include interactive browser verification, a clean-machine install, load testing, an independent security audit, or deployment. The shared demo token and operator identity are local-only. Existing databases may contain previously retained webhook payloads. Retry timing is manual; real outbound integrations, separate tenant identities, secret rotation, rate limits, PostgreSQL migration, scheduled workers, and automated browser coverage are pending. The local demo makes no claims of real external delivery or production readiness.

Official competition rules and submission requirements have not been verified in this review.
