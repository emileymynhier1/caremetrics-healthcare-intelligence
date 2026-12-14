# Architecture and operational runbook

CareMetrics provides two deliberate runtime modes. The public site is a static React/TypeScript application that loads an allowlisted, checksummed snapshot. The full local application uses FastAPI, SQLAlchemy and PostgreSQL or SQLite, with a separate React interface for persisted review workflows. Neither is a clinical system.

```mermaid
flowchart LR
  CMS[CMS public CSVs] --> RAW[Immutable raw bytes and manifest]
  RAW --> PRE[Checksum and required-column preflight]
  PRE --> ETL[Typed adapters and quarantine]
  ETL --> DB[(Facts, dimensions and source snapshots)]
  DB --> SQL[SQL analytics and dbt]
  SQL --> API[Local FastAPI service]
  API --> LOCAL[Full local React app]
  SQL --> EXPORT[Allowlisted snapshot builder]
  EXPORT --> PUBLIC[Static public React demo]
  SQL --> REPORTS[Case reports and BI extracts]
  FIX[Synthetic fixture generators] --> ISO[(Separate interoperability and operations stores)]
  ISO --> EVIDENCE[Recorded fixture results]
  EVIDENCE --> EXPORT
```

## Layer contracts

| Layer | Code | Contract |
|---|---|---|
| Raw | etl/download.py | Original bytes, URL, release/retrieval timestamps, row count and SHA-256 |
| Preflight | etl/contracts.py | All configured sources checked, including already-ingested files; required adapter columns enforced |
| Staging | etl/pipeline.py | Typed in-memory adaptation, explicit missingness and measure semantics |
| Validated | backend/db.py | Atomic ingestion, relational keys, unique fact grain, exception preservation |
| Analytics | sql/analytics.sql, backend/analytics.py, dbt | Current snapshot views, exact measure/period comparisons, explicit cohort denominators |
| Reconciliation | etl/reconcile.py | Accepted facts and official references matched to their original checksummed CSV rows |
| Public export | scripts/build_public_snapshot.py | Explicit fields only; no local initiative, disposition, audit, schedule or token data |
| Reporting | backend/reports.py and scripts/ | Values, units, periods, source and limitations retained |

Successful loads are idempotent by content hash. A failed database load rolls back its transaction. Downloads completed before a later acquisition failure remain as raw files; the aggregate manifest is replaced only after the acquisition batch succeeds.

## Relational model

```mermaid
erDiagram
  dim_hospital ||--o{ dim_hospital_profile : ccn
  source_snapshot ||--o{ dim_hospital_profile : snapshot_id
  dim_hospital ||--o{ fact_hospital_performance : ccn
  dim_measure ||--o{ fact_hospital_performance : measure_id
  dim_reporting_period ||--o{ fact_hospital_performance : period_id
  source_snapshot ||--o{ fact_hospital_performance : snapshot_id
  dim_measure ||--o{ fact_benchmark : measure_id
  dim_reporting_period ||--o{ fact_benchmark : period_id
  source_snapshot ||--o{ fact_benchmark : snapshot_id
  source_snapshot ||--o{ fact_data_quality : snapshot_id
  dim_hospital ||--o{ quality_initiative : ccn
```

Clinical fact grain is facility × measure × observation period × source snapshot. A unique constraint prevents duplicate accepted records. Profile snapshots preserve source directory attributes; `current_hospital` selects the latest acquired profile. The four-facility crosswalk records reviewed system associations; it is not a comprehensive system roster. Original directory values remain intact when external official evidence conflicts. Public cohort filters apply the documented field-specific exclusion rules.

Current performance selects the latest acquired snapshot for each source dataset. History keeps the latest revision of each facility/measure/period. Metadata supplies interpretation guidance; it does not establish version equivalence automatically. Earlier observations need specification and overlap review before change calculations.

## Browser and API boundaries

`VITE_PUBLIC_DEMO=true` selects the static entry. It loads local JSON and checks SHA-256 against the shipped manifest before presenting the snapshot. This detects a file mismatch, not a malicious publisher who can replace both file and manifest. Public visitors cannot call local governance writes, token management or schedules. Improvement text stays in component state and disappears on reload. Browser print/CSV export operates on selected public evidence.

The full local UI uses same-origin `/api`; Vite proxies development traffic and nginx handles container traffic. FastAPI checks permissions server-side. Demo mode allows choosing a role and is not authentication. Non-demo API mode supports private role tokens, but has no production identity-provider flow, per-user token lifecycle or clinical authorization model.

Synthetic HL7 resources are stored in `synthetic-interop.db`. Operational fixtures use `synthetic-operations.db`. The separate generic FHIR collection validator maps only in memory. None enters the CMS analytical database. Local report scheduling writes files when invoked; it sends no messages. Audit rows cover mutations and exports and are not tamper-evident.

## PostgreSQL, dbt and Compose

PostgreSQL 16.2 ingestion and two dbt views with ten tests were exercised in the initial verification. Repeat the current release checks before relying on a new schema or source snapshot. Docker was unavailable in the local verification environment, so the supplied Compose deployment is not claimed as executed.

```sh
cp .env.example .env
# Set a new URL-safe POSTGRES_PASSWORD in .env.
docker compose up --build -d
docker compose exec api python -m etl.download
docker compose exec api python -m etl.pipeline
```

Container ports bind to loopback. Open http://127.0.0.1:8080. For native PostgreSQL, set `DATABASE_URL` before ingestion and API startup. SQLAlchemy initializes the schema; equivalent versioned migrations are in `sql/migrations`. Do not apply an initial migration to an already initialized schema.

```sh
pip install -r requirements-dbt-lock.txt
# Configure PGHOST, PGPORT, PGUSER, PGPASSWORD and PGDATABASE.
dbt build --project-dir dbt --profiles-dir dbt
```

## Release refresh and rollback

1. Preserve the current manifest and take a consistent database backup before a refresh.
2. Stage an isolated candidate with `python -m etl.download --refresh`. Review changes and follow [the disposable rehearsal](MAINTAINER.md) before ingestion.
3. Ingest, inspect quarantine and profile conflicts, then run `python scripts/verify.py` and dbt.
4. Review period/method comparability and regenerate analytical artifacts.
5. Build the allowlisted public snapshot, verify artifact hashes, run browser tests and build the Pages site.
6. Publish a versioned release with exact evidence and limitations. A previous static deployment can be redeployed without altering source history.

Stop local writers before SQLite backup/restore; use its backup API rather than copying an active WAL database. For PostgreSQL, use a separately tested pg_dump/pg_restore procedure. Production backups, monitoring, failover and incident response are recommendations, not deployed controls. `docker compose down` stops local services; adding `--volumes` intentionally deletes local data and is not the routine rollback command.
