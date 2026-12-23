# Lifecycle evidence index

The competition product was corrected on 2026-12-23 to white-label the owner's existing RAG application. The [current Codex evidence pack](CODEX-EVIDENCE-PACK.md) covers all eight stages with source provenance, capabilities, test results and model metadata availability.

- [Current project direction](../docs/decisions/0003-rag-product-direction.md)
- [Local product tests](../backend/app/test_local.py)
- [Release verification](../scripts/verify_release.py)
- [Automated workflow](../.github/workflows/validate.yml)
- [Current submission guide](../docs/submission.md)
- [Historical webhook prototype evidence at commit 72f4596](https://github.com/Ayush-2302/flowguard/blob/72f4596/evidence/INDEX.md) and [historical release v0.1.0-demo](https://github.com/Ayush-2302/flowguard/releases/tag/v0.1.0-demo)

No model, reasoning-effort, session ID, token or time fields are reconstructed from missing records.

## Corrected RAG release

- [Validated v0.2.0-rag release](https://github.com/Ayush-2302/flowguard/releases/tag/v0.2.0-rag) and [successful hosted workflow](https://github.com/Ayush-2302/flowguard/actions/runs/51281486851). All 11 tests, lint, build, extracted-release smoke check and release publication passed.
