# Security and privacy

CareMetrics uses public hospital aggregates and synthetic FHIR examples. Do not enter patient identifiers, clinical records, credentials or other private data into forms, notes, uploads or repository issues. There is no HIPAA certification or independently verified HIPAA compliance claim.

## Access model

`DEMO_MODE=true` intentionally accepts `X-Demo-Role` from a local client. The role selector is a permission demonstration, not authentication. The executive is read-only; analyst, quality manager and administrator may create/update investigations; administrator alone manages schedules and reads the audit register. FastAPI checks permissions on the server. A malicious local client can choose a different demo role by design.

For non-demo API access, set `DEMO_MODE=false` and provide a private JSON map in `ROLE_TOKENS_JSON`. Tokens must be at least 32 characters and are compared with `hmac.compare_digest`. Do not put tokens in frontend source or URLs. The frontend does not offer a production sign-in flow. A real deployment requires an identity provider, user-specific accountability, revocation, TLS, request limits, database access controls, secret rotation and monitoring.

## Controls implemented

Pydantic validates fields and finite numeric targets. SQL is parameterized; dynamic identifiers are internal fixed names. Data exports neutralize formula-leading strings in CSV, and CCNs retain text identity in Excel. FHIR JSON is size-bounded and its resources must use synthetic identifiers/tags. Browser text is rendered through React; no raw HTML injection is used. CORS is restricted to documented local origins. Compose ports bind to loopback; the API container uses a non-root user.

Audit entries record role, timestamp, action and object for mutations and report exports. They are not cryptographically protected and do not authenticate a person. Scheduled recipients are demonstration roles only; no email is sent. Existing report files contain public aggregate data, not PHI.

## Verification scope

See `reports/secret-scan.json`, `reports/npm-audit.json`, `reports/pip-audit.json` and `PROJECT_STATUS.md`. The repository scanner checks specific credential patterns in Git-eligible text, not every possible secret. Dependency advisories reflect the recorded scan time and are not a warranty. CI reruns these checks on future changes. Do not imply a penetration test, independent security review or cloud configuration audit occurred.

Initial host checks used Python 3.9. The dependency scan identified advisories in its compatible packages; final application verification uses an isolated Python 3.12 environment with patched packages. Use Python 3.12 and the final requirements lock. dbt was upgraded to a maintained release for final PostgreSQL checks. Container execution was unavailable for the initial local verification. Remote CI results are available in the repository Actions tab.

## Reporting a problem

Report security issues privately to the repository owner through an agreed channel. No dedicated security mailbox is configured. Do not publish exploit payloads, private records or tokens in an issue. Revoke any exposed secret immediately, remove it from history, and rerun checks. The owner authorized the reviewed public source release on December 13, 2026; see `RELEASE_REVIEW.md`.
