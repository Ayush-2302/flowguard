# FlowGuard security notes

## Primary RAG mode

- Every document upload, listing and search requires authenticated user scope. Local mode keys documents by owner ID, namespace and filename. The integration code scopes MongoDB and PostgreSQL lookups using immutable account IDs.
- Account passwords are hashed using bcrypt; JWTs are checked against active account identity. Local signing keys are randomly generated per process. Integration mode requires a configured secret.
- Public password reset based solely on username/email is disabled. Signed-in password change and administrator reset remain available.
- The local release uses bounded file sizes and validates input types. Use synthetic content during evaluation.
- Do not deploy the localhost demo as a shared service. Production password policy, verified recovery, rate limits, key rotation, retention, threat modeling, file scanning, independent review and integration security tests remain pending.
- Do not log or publish private document content, credentials, or raw conversations. Integration services may process supplied text; configure trusted providers explicitly.

## Historical webhook demo

See decisions 0001 and 0002 and the earlier submission review for the separately maintained prototype's local-only security controls.
