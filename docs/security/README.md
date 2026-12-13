# Security design and risk review

CareMetrics is a public aggregate-data project with isolated synthetic demonstrations. It is not a clinical system and is not assessed as HIPAA compliant. The controls below describe implemented behavior and proposed safeguards separately. Review date: 13 December 2026.

## Data classification and trust boundaries

| Data class | Examples | Allowed location / treatment |
|---|---|---|
| Public aggregate | CMS facility scores, source links, reporting periods | Reviewed repository and static snapshot; integrity and attribution required |
| Synthetic | Explicitly artificial encounter/message fixtures | Separate files and databases; never joined to a real facility outcome |
| Local workflow | Draft initiatives, review notes, audit entries, schedules | Local database only; excluded from the public snapshot |
| Restricted configuration | Tokens, environment settings, database credentials | Environment / private secret store; never browser code or repository |
| Prohibited input | Real patient identifiers, records or confidential organizational material | Not supported; do not enter or upload |

```mermaid
flowchart LR
 CMS[CMS public distributions] -->|HTTPS acquisition| ETL[Local source contracts and ETL]
 ETL -->|transaction / lineage| DB[(Local CMS database)]
 DB -->|explicit allowlist| Build[Static snapshot build]
 Build -->|reviewed commit / CI| Pages[Public static hosting]
 Pages -->|HTTPS GET| Browser[Browser: integrity checks and session draft]
 Local[Loopback local UI] -->|role checks| API[FastAPI]
 API --> DB
 API --> Work[(Local workflow tables)]
 Fixture[Synthetic fixtures] --> Validate[Scoped validation]
 Validate --> Separate[(Separate synthetic store)]
```

The public browser never connects to the local API or databases. Snapshot hashes detect corruption relative to the delivered manifest; they do not authenticate a malicious replacement of both manifest and content. Repository/account security remains a separate trust boundary.

## Threat model

| Threat | Entry / consequence | Implemented mitigation | Residual concern |
|---|---|---|---|
| Spoofed local role | Caller chooses privileged role header | Explicitly local demo; loopback bindings; server permission branches | No individual identity; never expose demo mode publicly |
| Tampered source or snapshot | Incorrect analytical results | SHA-256 and header contracts, original-row reconciliation, browser checksum checks | Trusted publisher or compromised build could replace both data and manifest |
| SQL / spreadsheet injection | Filters or exported text interpreted as commands | SQL bind parameters; fixed identifiers; CSV formula-prefix neutralization | New export formats require their own review |
| Stored browser injection | Source text or review notes become executable markup | React text rendering; no raw HTML rendering; production static CSP | Dependency vulnerabilities and unreviewed new renderers remain possible |
| Information disclosure | Local notes or credentials copied into static build | Explicit snapshot/report allowlist; public-content and credential scans | Scans are pattern-based, not proof of absence |
| Resource exhaustion | Large JSON/report request to local API | FHIR demonstration size check; pagination; no public API | No edge rate limiter; JSON is parsed before the application size check |
| Replay / broken relationship | Duplicate or mismatched synthetic observations | Message hash identity, foreign keys, one transaction, conflict rejection | Not a complete HL7 interface-engine or FHIR conformance implementation |
| Repudiation | Workflow update cannot be attributed to a person | Local audit role/action/time/object in transaction | Shared roles and mutable database; not tamper-evident audit logging |

## Control matrix

| Control | Current implementation / evidence | Production recommendation | HHS concept alignment |
|---|---|---|---|
| Least privilege | Executive mutation denial; administrator-only audit/schedule APIs; test_integration.py | Individual IdP identities, scoped entitlements and periodic access recertification | Access management / access control |
| Audit | Mutation and report generation entries within transaction | Central protected logs, retention owner, alerting and individual attribution | Audit controls |
| Integrity | Source contracts, relational constraints, immutable payloads, hash verification | Signed build provenance and independently controlled release approvals | Integrity safeguards |
| Transmission | GitHub-hosted site uses HTTPS; local services bind loopback | TLS to API/database, authenticated service connections | Transmission security |
| Storage | No application-level database encryption asserted | Managed encryption keys, encrypted backups and endpoint protections | Risk-based protection of stored information |
| Secrets | Environment configuration, constant-time optional token comparison, known-pattern scan | Secret manager, rotation, short-lived identity and incident revocation | Authentication / risk management |
| Availability | Rebuildable sources, deterministic artifacts, CI and rollback runbook | Tested backups, defined RTO/RPO, monitoring and disaster recovery exercises | Contingency planning |
| Workforce / physical | No organizational controls evaluated | Training, workstation safeguards, device disposal and facility controls | Administrative and physical safeguards |

The mapping is conceptual. HHS describes administrative, physical and technical safeguards for regulated entities protecting electronic PHI; this project uses no real patient dataset and provides no legal applicability or compliance determination. See the [HHS Security Rule summary](https://www.hhs.gov/hipaa/for-professionals/security/laws-regulations/index.html) and [risk-analysis guidance](https://www.hhs.gov/hipaa/for-professionals/security/guidance/final-guidance-risk-analysis/index.html). Any future PHI use requires a new organizational risk assessment, contracts, data governance and operational controls.

## Risk register and prioritized remediation

Likelihood/impact are qualitative engineering judgments for the stated deployment, not measured incident probabilities.

| Risk | Likelihood / impact | Current disposition | Owner / next action |
|---|---|---|---|
| Publicly exposed demo API | Low under static-only deployment / high | Avoided by current architecture | Maintainer: prohibit backend hosting without new design review |
| Misinterpreted descriptive clinical gap | Medium / high | Reduced by visible periods, units, adjustment and limitations | Analytical maintainer: retain safeguards in every export |
| Private local input copied to Git | Low / high | Reduced by allowlist and release scan | Maintainer: review changed files and binary metadata before release |
| Compromised dependency/build account | Low–medium / high | Locks and advisory checks; account controls outside this audit | Maintainer: MFA, least-privileged repository access, protected release workflow |
| Local notes lost on disk failure | Medium / medium | Backup procedure documented; recovery objective unmeasured | Local operator: test restore before relying on persisted workflows |
| Unsupported standards or license claim | Low / medium | Scoped validation and third-party notices | Maintainer: check version and redistribution terms before adding terminology |
| Incomplete accessibility coverage | Medium / medium | Keyboard/mobile scenarios; no certification claim | Maintainer: assistive-technology evaluation and wider device coverage |

Before any hosted backend: identity, rate/body limits, protected audit, TLS, backups/restore and incident response are high-priority prerequisites. Within the current static scope, source integrity and analytical interpretation remain release-blocking concerns.

## Operational procedures

**Access review:** review repository collaborators, workflow permissions and release authority at each release and on contributor departure. These are recommended maintainer activities, not evidence they were independently audited. Local roles do not identify people.

**Incident response:** stop affected publication or local writes; preserve hashes, logs and the suspicious release; classify affected data; revoke any exposed credential; correct the current tree; assess historical exposure; redeploy a verified commit and document the event. Destructive history changes require separate owner authorization. No automated notification or forensic service is implemented.

**Retention:** public source/release history remains available; local workflow records remain until explicitly managed by the operator; synthetic test stores are disposable. No automatic retention schedule or legal-records determination is implemented. Public caches and clones may retain previous versions.

**Recovery:** use the [change and rollback procedure](../systems/change-plan.md). Preserve evidence before replacement. Restore tests and real recovery timings must be established for any operational use.

**Dependencies:** use locked Python/npm versions and the recorded advisory scans. No proprietary EHR SDK or full licensed terminology dictionary is included. See [third-party notices](../../THIRD_PARTY_NOTICES.md). This is not a penetration test or legal IP audit.
