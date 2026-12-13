# CareMetrics

### Hospital Quality & Performance Intelligence

**Turn public hospital measures into traceable comparisons, investigated data exceptions, and decision-ready reports.**

An independent healthcare analytics portfolio by **Emily Mynhier**, built around the work of clinical performance analysts, quality improvement teams, and healthcare BI professionals.

[![Verify CareMetrics](https://github.com/emileymynhier1/caremetrics-healthcare-intelligence/actions/workflows/verify.yml/badge.svg)](https://github.com/emileymynhier1/caremetrics-healthcare-intelligence/actions/workflows/verify.yml)

**[Executive brief](case-study/executive-brief.pdf) · [Case study](case-study/analytical-report.pdf) · [Excel workbook](bi/caremetrics-analysis.xlsx) · [Presentation](case-study/caremetrics-case-study.pptx) · [Run locally](#run-locally)**

![CareMetrics executive dashboard showing hospital quality measures, published benchmarks and reporting coverage](screenshots/executive-overview.png)

| Public data processed | Validated performance records | Facilities analyzed | Supported measures |
| :--- | :--- | :--- | :--- |
| **1,048,302 rows / 21 distributions** | **213,857** | **4,787** | **48** |

Counts describe the verified CMS snapshot. The directory contains 5,435 facilities; 4,787 have supported performance facts. All clinical data are public facility aggregates. The FHIR lab uses separately labeled synthetic examples.

## The business problem

Hospital quality measures arrive across different files, reporting periods and units. A useful committee report needs more than a chart: analysts must verify facility identities, preserve suppressed values, explain the benchmark, investigate discrepancies and trace every result back to its source.

CareMetrics connects that workflow from immutable CMS downloads through validated SQL models to an interactive application, quality investigations, proposed PDSA initiatives and reproducible reports.

## A two-minute portfolio review

| Start with | What it demonstrates |
| :--- | :--- |
| [Two-page executive brief](case-study/executive-brief.pdf) | Clear, neutral communication of findings and follow-up questions |
| [Detailed case study](case-study/analytical-report.pdf) and [10-slide presentation](case-study/caremetrics-case-study.pptx) | Evidence-backed comparison of two verified Adventist facilities with selected California peers |
| [Excel workbook](bi/caremetrics-analysis.xlsx) and [Power BI model](bi/README.md) | Formula-driven comparisons, charts, source links and a documented star schema |
| [Data governance screen](screenshots/governance-investigation.png) | Investigating an exception through its original fields, failed rule, lineage and disposition |
| [Architecture](ARCHITECTURE.md), [methods](METHODOLOGY.md) and [verification](PROJECT_STATUS.md) | Engineering decisions, analytical judgment and actual test evidence |

**Example finding:** Rideout's published heart-failure readmission value is **22.0%**, compared with the official CMS national reference of **21.3%** for the same July 2023–June 2025 period: a **+0.7 percentage-point descriptive gap**. The application separately labels California's unweighted facility mean. This is a prompt for investigation, not a causal finding or a claim of clinical significance. [Reproduce the comparison](case-study/reproduce.sql).

## Explore the application

| Workspace | Analyst task |
| :--- | :--- |
| Executive overview | Filter facilities, inspect coverage and drill into a published source row |
| Clinical quality | Review definitions, units, reporting periods and official reference values |
| Patient experience | Compare reported HCAHPS favorable responses |
| Hospital benchmarking | Explore distributions, selected CCNs, verified system subsets and descriptive gaps |
| Data governance | Investigate validation failures, quarantine, source lineage and dispositions |
| Improvement workbench | Record proposed targets, actions, milestones and PDSA cycles against published baselines |
| Reporting center | Download five PDF report types and measure-level CSV/XLSX |
| Interoperability lab | Validate and map five isolated synthetic FHIR R4 resource types |
| Administration | Demonstrate role permissions, audit activity and a local report schedule register |

<details>
<summary><strong>View benchmarking, governance and improvement workflows</strong></summary>

### Clinical benchmarking
![Measure-level comparison with official CMS references and independently calculated peers](screenshots/clinical-benchmarking.png)

### Data quality investigation
![Governance workspace showing validation findings and source-level investigation](screenshots/governance-investigation.png)

### Proposed improvement work
![Quality improvement workbench with proposed targets, action items and PDSA documentation](screenshots/improvement-workbench.png)

</details>

## Evidence over claims

| Verification | Recorded result |
| :--- | :--- |
| Source reconciliation | All **213,857** fact values/original rows and **1,496** official reference values matched |
| Repeat ingestion | No added facts, benchmarks, snapshots or findings |
| Python / frontend / browser tests | **52 / 4 / 8 passed** |
| PostgreSQL and dbt | Actual PostgreSQL 16.2 load; **2 views built and 10 data tests passed** |
| Missingness and quarantine | **79,215** expected nulls preserved; **275** unmatched-directory rows excluded for review |
| Excel | Six sheets, two native charts, 90 source links; formula and zero/null checks passed |
| Security checks | No known dependency advisories or credential-pattern findings at the recorded scan time |

These are observed local results, not performance guarantees or coverage percentages. [Full evidence and limitations](PROJECT_STATUS.md) · [Verification reports](reports/) · [Release review](RELEASE_REVIEW.md).

**Stack:** React · TypeScript · Vite · Tailwind CSS · Recharts · FastAPI · Python · PostgreSQL · SQLAlchemy · Pandas · SQL/dbt · Pytest · Vitest · Playwright.

## Run locally

Prerequisites: Python 3.12, Node 22 and npm. Acquisition needs internet access and approximately 1 GB free space including the database. The inspected CMS snapshot is pinned in `etl/sources.json`; CMS may retire distribution URLs. Use `--refresh` only when intentionally adopting a new release and reviewing resulting changes.

```bash
git clone https://github.com/emileymynhier1/caremetrics-healthcare-intelligence.git
cd caremetrics-healthcare-intelligence
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m etl.download
python -m etl.pipeline
uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

In a second terminal:

```bash
cd frontend
npm ci --legacy-peer-deps
npm run dev
```

Open http://127.0.0.1:5173. API reference: http://127.0.0.1:8000/docs. SQLite is the zero-service local fallback. Raw source files and the working database are excluded from Git. The acquisition and ingestion commands above create them from the pinned CMS sources.

### PostgreSQL and Docker Compose

PostgreSQL 16.2 ingestion and dbt were executed successfully. Compose configuration is supplied but **Docker was unavailable here, so container execution is unverified**.

```bash
cp .env.example .env
# Set a new URL-safe POSTGRES_PASSWORD in .env before proceeding.
docker compose up --build -d
docker compose exec api python -m etl.download
docker compose exec api python -m etl.pipeline
```

Open http://127.0.0.1:8080. Services bind to loopback. For an existing native PostgreSQL database, export `DATABASE_URL` before ingestion and API startup. The SQLAlchemy model creates the initial schema; the equivalent initial PostgreSQL migration is `sql/migrations/001_initial.sql`. Do not apply both to a populated schema.

```bash
pip install -r requirements-dbt-lock.txt
# Set PGHOST, PGPORT, PGUSER, PGPASSWORD and PGDATABASE for your database.
dbt build --project-dir dbt --profiles-dir dbt
```

No hosted service or paid infrastructure was provisioned.

## Reproduce verification and reports

```bash
python scripts/verify.py
cd frontend
npm run build
npm test -- --run
npx playwright install chromium
npm run e2e
```

The browser tests require both local servers. [GitHub Actions](https://github.com/emileymynhier1/caremetrics-healthcare-intelligence/actions/workflows/verify.yml) shows current remote verification; the recorded test counts were verified locally on December 12, 2026. Python tests validate source reconciliation, null handling, calculations, permissions, database constraints and reports. The verification script fails if acquisition is missing, checks every stored fact against its retained source payload and compares a second ingestion’s counts.

From the repository root:

```bash
python -m scripts.build_case_study
python -m scripts.run_due_reports
```

The scheduler produces due files locally for the documented Rideout demonstration. It must be invoked by cron/Task Scheduler to run unattended. Recipient roles are metadata only; no email is sent. Workbook and slide builders require the authoring runtime described in `scripts/artifacts/README.md`; the delivered files can be opened without that runtime.

## Architecture and provenance

```mermaid
flowchart LR
  CMS[CMS public CSV distributions] --> RAW[Immutable raw + SHA-256]
  RAW --> ST[Typed staging]
  ST --> VAL[Validation and quarantine]
  VAL --> DB[PostgreSQL facts and dimensions]
  DB --> SQL[SQL and dbt views]
  SQL --> API[FastAPI / OpenAPI]
  API --> UI[React / Recharts]
  API --> REP[PDF / CSV / XLSX]
  SQL --> BI[Power BI star extracts]
```

See [ARCHITECTURE.md](ARCHITECTURE.md), [RESEARCH.md](RESEARCH.md) and [provenance/manifest.json](provenance/manifest.json). Supported families are Hospital General Information, Unplanned Visits, Complications and Deaths, HAI, HCAHPS, Timely and Effective Care, HRRP, HACRP and HVBP. Official state/national files, footnotes and measure dates supplement the hospital files.

## Analytical judgment and boundaries

- **Source traceability:** CCNs establish facility identity; every accepted fact retains its source row, reporting period, footnotes and snapshot hash.
- **Comparable benchmarks:** Official CMS references and independently calculated unweighted means are distinct. Suppression remains null; genuine zero remains zero.
- **No invented history:** Trends and SPC require sufficient comparable observations. This snapshot does not support them.
- **A local portfolio application:** Demo roles do not establish identity. Hosting, production identity, operational controls and clinical deployment are outside the demonstrated scope.
- **Scoped interoperability:** Synthetic FHIR structure/mapping checks are not full conformance validation, Epic integration or EHR certification.
- **Transparent validation:** Docker Compose, Microsoft Office UI and Power BI Desktop execution were not performed. Current remote CI results are available in Actions.

The case study is independent and is **not affiliated with or endorsed by Adventist Health or CMS**. No patient-level data, private clinical records, HIPAA certification or actual patient outcome improvement is claimed. CMS attribution is documented in [RESEARCH.md](RESEARCH.md); the application code is [MIT licensed](LICENSE).

AI assisted research, engineering, analysis and document production. The repository documents methods, evidence and limitations to support independent review and explanation. [Security](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [Demo and interview walkthroughs](DEMO_GUIDE.md) · [Professional experience materials](RESUME_ACCOMPLISHMENTS.md).
