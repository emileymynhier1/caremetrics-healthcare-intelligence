# Platform capabilities and reproducible evidence

This matrix describes demonstrated product and engineering capabilities. It does not claim clinical deployment, organizational adoption or independent certification.

| Priority | Capability | Concrete evidence | Boundary |
|---|---|---|---|
| 1 | Source reconciliation and governance | etl/contracts.py, etl/reconcile.py, reports/reconciliation.json | Validates the loaded files; does not certify CMS submission accuracy |
| 1 | SQL and dimensional analysis | sql/library, operational-case/sql, backend/db.py, dbt/models | Aggregate facility analysis and isolated synthetic encounters |
| 1 | Requirements and workflow design | docs/systems; nine-step public guide | Simulated stakeholder roles; no hospital sign-off |
| 1 | Benchmark interpretation | METHODOLOGY.md; clinical brief; measure catalog | Descriptive gaps, no causal or significance claim |
| 1 | Executive communication | One-page brief, detailed report, ten-slide deck | Proposed investigation, no implemented clinical intervention |
| 2 | Business intelligence | Native-formula workbook; Power Query and DAX definitions | No executed Power BI Desktop report claimed |
| 2 | Python data engineering | Idempotent source acquisition/ETL, relational lineage | Fixed supported measures and sources require reviewed updates |
| 2 | Application implementation | React/TypeScript, FastAPI, PostgreSQL/dbt checks | Local full-stack runtime; static public deployment |
| 2 | Testing and change control | JUnit/browser evidence, CI, rollback runbook | Automated acceptance, not clinical user acceptance |
| 2 | Operational analytics | Synthetic ED wait/boarding/LWBS case | Deliberately generated patterns; no real operational outcomes |
| 2 | Interface mapping | Synthetic HL7 v2.5.1 → scoped FHIR R4 → SQLite → analytics | No vendor connection or full standards certification |
| 2 | Access and integrity controls | Role enforcement, audit entries, snapshot hashes | Production identity and tamper-evident logging unimplemented |
| 3 | Longitudinal readiness | Period/snapshot model, explicit comparability gating | Current history does not support reviewed trends or SPC |

Start with [README](README.md), then choose the [clinical case](case-study/analytical-report.pdf), [SQL library](sql/library/README.md) or [systems package](docs/systems/README.md). Evidence is more useful than feature counts: reproduce a result and inspect the limits of the calculation.
