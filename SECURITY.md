# Security and privacy

CareMetrics publishes CMS hospital aggregates and explicitly synthetic examples. Do not enter patient information, credentials or confidential material. No HIPAA certification or verified compliance is claimed.

The public demo is static and read-only. It has no writable database or administrative API. Session proposals exist only in browser memory. Public builds contain an allowlisted snapshot and reviewed reports, not local workflow tables.

The full local application intentionally demonstrates permissions through `X-Demo-Role`. Executive writes are rejected; administrators alone manage schedules and read audit logs. This is not identity verification. Optional shared role tokens (`DEMO_MODE=false`, private `ROLE_TOKENS_JSON`) are also insufficient for production authentication. Do not expose this local API to the internet.

See the [threat model, data flow, control matrix and risk register](docs/security/README.md) for implemented controls, residual risks and recommended operational safeguards. [Engineering verification](ENGINEERING_VERIFICATION.md) links actual test and scan evidence. Pattern scans and package advisory checks are bounded checks, not a comprehensive security assessment.

Report a potential vulnerability privately to the repository owner through an agreed channel; no dedicated security mailbox is configured. Do not post patient data, credentials or exploit payloads in public issues. Preserve evidence, revoke exposed credentials and correct the release. Destructive history remediation requires separate authorization and cannot erase external copies.

## Release boundary

The static reader verifies SHA-256 against a same-origin manifest. This detects mixed or damaged files. A compromised publisher could replace both assets and manifest. React renders text, and public source links require HTTPS without embedded credentials. The static CSP permits inline styles for chart positioning, restricts scripts and connections to the origin, and blocks objects and form submissions. The origin hosts no local API. Never expose the demo role header or local token mode as a public identity service.

The local API uses bound SQL values, fixed column choices, scoped role checks and local audit records for supported workflow changes. The synthetic interface route accepts named fixtures only. Its SQLite store and rejection history are separate from CMS. Generated public samples never read draft initiatives. Review inputs even in demonstrations. Use synthetic notes only.

CSV fields containing formula-like text are prefixed and quoted. A spreadsheet can reinterpret exported text after editing or resaving. Prefer explicit text imports for identifiers and free text. See [OWASP CSV injection guidance](https://owasp.org/www-community/attacks/CSV_Injection). No advisory scan proves a system secure. Recheck dependencies, archive contents, rendered evidence, build configuration and metadata before publication. Treat CI artifacts as potentially accessible. No production identity, clinical authorization, penetration test or HIPAA compliance assurance is provided.
