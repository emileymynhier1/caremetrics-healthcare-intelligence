# Architecture

CareMetrics is a React/TypeScript/Vite frontend, FastAPI service and SQLAlchemy relational model targeting PostgreSQL. Tailwind and a shadcn-style Radix button underpin the navy/teal interface; Recharts provides distributions. SQLite enables an immediately usable local demo. PostgreSQL and SQLite share parameterized analytics SQL.

## Layer contracts

| Layer | Implementation | Contract |
|---|---|---|
| Raw | `etl/download.py`, content-addressed CSV directories | Bytes immutable; original URL, retrieval timestamp, row count and SHA-256 retained |
| Staging | `etl/pipeline.py` typed Python rows | In-memory adaptation, no separate persisted staging schema |
| Validated | Fact/dimension tables and exception records | Explicit measure semantics; nonnumeric states never coerced to zero |
| Analytics | `sql/analytics.sql`, dbt models, `backend/analytics.py` | Latest dataset snapshot for cross-sectional views; exact measure/period joins |
| Reporting | `backend/reports.py`, case-study and BI builders | Published values, units, periods, footnotes and sources travel with results |

Content checksums make loads idempotent. Ingestion is one database transaction: a failure rolls back its attempted load. Logs retain the error; successful runs are stored in `pipeline_run`. Raw acquisitions completed before a later failed download remain on disk. The aggregate manifest is replaced only after all acquisitions succeed.

## Relational model

```mermaid
erDiagram
  dim_hospital ||--o{ fact_hospital_performance : ccn
  dim_measure ||--o{ fact_hospital_performance : measure_id
  dim_reporting_period ||--o{ fact_hospital_performance : period_id
  source_snapshot ||--o{ fact_hospital_performance : snapshot_id
  dim_measure ||--o{ fact_benchmark : measure_id
  dim_reporting_period ||--o{ fact_benchmark : period_id
  source_snapshot ||--o{ fact_benchmark : snapshot_id
  source_snapshot ||--o{ fact_data_quality : snapshot_id
  dim_hospital ||--o{ quality_initiative : ccn
  dim_measure ||--o{ quality_initiative : measure_id
```

Fact grain: facility × measure × observation period × source snapshot. A unique constraint prevents duplicate accepted records at that grain. CCN and measure-period indexes support filtering. Geography and category are attributes of hospital/measure dimensions, avoiding unnecessary lookup tables. Quality opportunities are computed descriptive gaps, not independently persisted scores.

The initial hospital directory supplies names and locations. The reviewed four-facility crosswalk supplies system evidence. Other system assignments remain unverified. Directory attributes currently use first-loaded values; a new catalog release requires an explicit directory reconciliation before relying on changed names/ownership. Historical snapshots remain immutable; history selects the latest version of each facility-measure-period across snapshots. Definitions are not automatically versioned; specification stability still requires review.

## Runtime and trust boundaries

The frontend uses same-origin `/api` requests. Vite proxies local development; nginx proxies container traffic. FastAPI enforces role permissions independently of UI controls. In local demo mode, clients can choose a demonstration role. Non-demo API mode requires private bearer tokens; the browser does not implement a production sign-in flow. A hosted production deployment needs a real identity provider, authorization design, TLS, rate limits and operational ownership.

Synthetic FHIR resources are validated and mapped in memory only, never stored in CMS facts or joined to facility results. Reports use public aggregates; schedules write files locally and do not send messages. Audit rows record mutations and exports, not every read. They are ordinary database records, not tamper-evident logs.

## Operational runbook

1. Preserve the existing manifest and database backup before a release refresh.
2. Run `python -m etl.download --refresh`; inspect schema/release differences.
3. Run `python -m etl.pipeline`; examine error-level quarantine and warning records.
4. Run dbt and `scripts/verify.py`; reconcile period definitions and reviewed CCNs.
5. Rebuild case-study outputs only after checks pass. Never silently change the evidence behind published claims.

To restore SQLite, stop writers and use SQLite backup/restore rather than copying an active WAL database. For PostgreSQL use a tested `pg_dump`/`pg_restore` procedure. Backups, monitoring, retention, failover and incident response have not been operationally deployed. Compose stops with `docker compose down`; add `--volumes` only when intentionally deleting local data.
