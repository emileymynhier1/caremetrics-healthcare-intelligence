# Security and privacy

CareMetrics publishes CMS hospital aggregates and explicitly synthetic examples. Do not enter patient information, credentials or confidential material. No HIPAA certification or verified compliance is claimed.

The public demo is static and read-only. It has no writable database or administrative API. Session proposals exist only in browser memory. Public builds contain an allowlisted snapshot and reviewed reports, not local workflow tables.

The full local application intentionally demonstrates permissions through `X-Demo-Role`. Executive writes are rejected; administrators alone manage schedules and read audit logs. This is not identity verification. Optional shared role tokens (`DEMO_MODE=false`, private `ROLE_TOKENS_JSON`) are also insufficient for production authentication. Do not expose this local API to the internet.

See the [threat model, data flow, control matrix and risk register](docs/security/README.md) for implemented controls, residual risks and recommended operational safeguards. [Engineering verification](ENGINEERING_VERIFICATION.md) links actual test and scan evidence. Pattern scans and package advisory checks are bounded checks, not a comprehensive security assessment.

Report a potential vulnerability privately to the repository owner through an agreed channel; no dedicated security mailbox is configured. Do not post patient data, credentials or exploit payloads in public issues. Preserve evidence, revoke exposed credentials and correct the release. Destructive history remediation requires separate authorization and cannot erase external copies.
