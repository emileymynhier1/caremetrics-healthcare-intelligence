# Requirements and traceability

| ID | Competency / requirement | Feature and evidence | Acceptance check |
|---|---|---|---|
| R01 | Extract, clean, validate healthcare data (posting) | Immutable CMS downloads; typed staging; quarantine | Ingestion, null and schema tests |
| R02 | Standard report preparation (posting) | Five PDF report types; CSV/XLSX | Download/API and report structure tests |
| R03 | Discrepancy escalation (posting) | Governance rules, record provenance, disposition | Inspect and resolve a flagged record |
| R04 | Spreadsheets and tracking logs (posting) | Excel workbook, QI actions, audit log | Formula checks and persisted workflow |
| R05 | Quality committee support (posting) | Executive, clinical, HCAHPS, peer views | Drill from metric to source and period |
| R06 | Process documentation (posting) | Runbook, schedule/distribution register, methods | Reproducible verification script |
| R07 | EHR familiarity (preferred in posting) | Isolated synthetic FHIR R4 demo | Valid and invalid bundle tests |
| R08 | SQL / dimensional modeling (portfolio extension) | PostgreSQL schema, dbt, star exports | Constraints, benchmark SQL, dbt tests |
| R09 | Power BI (portfolio extension) | CSV star schema, DAX, Power Query | Reproduce documented benchmark |
| R10 | Statistical judgment | Comparable-period gaps, distributions, percentile | Known-value tests; insufficient-history guard |
| R11 | Security engineering | Demo RBAC, validation, logs, secret/dependency scans | Unauthorized mutation tests |
| R12 | Professional communication | Adventist brief, report, 10 slides, walkthroughs | Claims reconciled to data |
| R13 | Enterprise UX | Responsive React/TypeScript UI, accessible controls | Vitest and Playwright workflows |
| R14 | Reproducibility | Compose, pinned dependencies, CI, verification | Run recorded checks without invented results |

## Scope and exclusions
All nine application modules in the owner directive are in scope. Live EHR access, actual regulatory submissions, email distribution, clinical deployment, causal claims and paid hosting are excluded. Report schedules and distribution lists are demonstration records; no messages are sent. Public publication requires final repository review. Local demo is an acceptable deployment under the directive.

## Acceptance policy
Only mark a feature verified after execution. Separate implemented-but-unexecuted PostgreSQL/Compose paths from locally tested paths. Keep suppressed values null. No fabricated history, outcomes, facility ownership, or tests. Document gaps in PROJECT_STATUS.md instead of representing them as complete.
