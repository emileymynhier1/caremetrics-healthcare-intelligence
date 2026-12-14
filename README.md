# CareMetrics

**Open-source hospital quality and performance intelligence**

[![Verify CareMetrics](https://github.com/emileymynhier1/caremetrics-healthcare-intelligence/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/emileymynhier1/caremetrics-healthcare-intelligence/actions/workflows/verify.yml)

CareMetrics is an independent open-source exploration of healthcare data, clinical quality measurement, healthcare information systems and responsible software engineering. Follow a hospital result from the dashboard back to its original CMS record, then inspect what the comparison can support.

[Launch the interactive demo](https://emileymynhier1.github.io/caremetrics-healthcare-intelligence/) · [Five-minute walkthrough](DEMO_GUIDE.md) · [Clinical brief](case-study/executive-brief.pdf) · [Source and methods](METHODOLOGY.md)

[Watch the 79-second product tour](https://emileymynhier1.github.io/caremetrics-healthcare-intelligence/media/caremetrics-product-tour.mp4) · [Recording and captions](media/README.md)

Created and maintained by **Emily Mynhier** as an independent healthcare informatics initiative. AI-assisted research, engineering and artifact production are disclosed. No healthcare organization, CMS or standards body endorses this project.

![CareMetrics analytical workspace](screenshots/public-overview.png)

## Explore at your own depth

- **Two minutes:** open the demo, select a hospital and inspect the source behind a result.
- **Five minutes:** follow the nine-step guided review from quality overview to an exported report.
- **Technical review:** read the [architecture](ARCHITECTURE.md), [SQL library](sql/library/README.md), [engineering evidence](ENGINEERING_VERIFICATION.md) and [systems analysis](docs/systems/README.md).

## What the platform does

| Capability | Public browser demo | Full local application |
|---|---|---|
| Quality and patient experience | 336 California facilities, 48 supported measures, 15,534 rows | Nationwide validated data through FastAPI and SQL |
| Benchmarking | Exact-period CMS references, configurable directory-based cohorts and coverage | State, selected-CCN and verified-system subset comparisons |
| Evidence inspection | CMS URL, source row, snapshot hash, footnotes and interpretation | Original stored payload and relational lineage |
| Data governance | Read-only exception investigation and directory conflict disclosures | Persisted dispositions with role checks and an audit register |
| Improvement workflow | Ephemeral session proposal and printable review | Stored initiatives, actions, milestones and PDSA cycles |
| Reporting | CSV, browser PDF and downloadable analytical artifacts | Generated PDF/CSV/XLSX and locally invoked due-report schedules |
| Interoperability | Actual precomputed synthetic HL7/FHIR fixture results | Named synthetic fixtures, scoped validation and separate SQLite storage |
| Operational analysis | Interactive synthetic ED shift scenario | Reproducible generated encounters, SQL metrics and exception tables |

The public demo requires no account, backend credentials or installation. It is a static, read-only snapshot; session drafts disappear on reload. Its directory filters describe facility characteristics, not clinical case-mix matching.

## Two analytical cases

**California clinical quality.** A focused, independently reproduced comparison of Adventist Health and Rideout, Adventist Health Sonora, Enloe Health and Kaiser Roseville. Rideout's heart-failure readmission rate is 22.0% versus the same-period CMS national reference of 21.3%. Its adjusted HCAHPS overall rating is 57% versus 72%. These descriptive gaps motivate questions; they establish neither causes nor statistical superiority.

[One-page brief](case-study/executive-brief.pdf) · [Detailed report](case-study/analytical-report.pdf) · [Editable presentation](case-study/caremetrics-case-study.pptx) · [Evidence and SQL](case-study/reproduce.sql)

**Synthetic emergency department flow.** A deterministic 90-day scenario yields 4,303 accepted encounters and 29 quarantined source rows. The afternoon wait pattern is deliberately generated, with explicit wait, arrival and admitted-boarding denominators. It demonstrates workflow analysis and validation without representing any real hospital or patient.

[Operational report](operational-case/operational-report.pdf) · [Case methods and queries](operational-case/README.md) · [Reproducible evidence](operational-case/evidence.json)

## Data and analytical safeguards

The nationwide pipeline processes **1,048,302 source rows** from **21 CMS distributions**, producing **213,857 accepted measure records**, **4,787 analyzed facilities**, **48 measures** and **1,496 official reference rows**. Supported measures cover clinical outcomes, infections, patient experience, timely care and CMS payment-program reporting. Unsupported raw measures are not counted as analyzed.

Every source is checksummed before ingestion. Facts retain their original value, period, source row and footnotes. Expected unavailable/suppressed results remain null; genuine zeros remain numeric. The 275 quarantined rows reference 38 CCNs absent from the loaded directory. Two separately researched directory conflicts remain visible and affect attribute-filter eligibility. See [directory reconciliation](docs/methods/directory-reconciliation.md).

HCAHPS results preserve CMS survey-mode and patient-mix adjustment. Official reference values and calculated unweighted facility means remain distinct. The current snapshot does not support reviewed longitudinal change or SPC claims. See [measure methods](METHODOLOGY.md), [data dictionary](DATA_DICTIONARY.md) and [source catalog](RESEARCH.md).

## Run the public demo locally

Node 22 and npm are sufficient because the reviewed public snapshot is included.

```sh
git clone https://github.com/emileymynhier1/caremetrics-healthcare-intelligence.git
cd caremetrics-healthcare-intelligence/frontend
npm ci --legacy-peer-deps
npm run dev:public
```

Open http://127.0.0.1:5174. `npm run build:public` produces the static site. Set `GITHUB_PAGES=true` when building for the repository Pages path.

## Reproduce the analysis

[Maintainer handbook](MAINTAINER.md) · [Verification and limitations](HARDENING.md) · [SQL questions and results](sql/library/README.md) · [Power BI report kit](bi/README.md)

## Run the full local application

Start in the repository root with Python 3.12 and Node 22. Acquisition requires internet access and approximately 1 GB of free space including the database. Raw files, databases, dependencies and secrets are excluded from Git. CMS can retire source URLs; `--refresh` stages a separate candidate for review without replacing the pinned inputs.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m etl.download
python -m etl.pipeline
uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

In another terminal, run `cd frontend && npm ci --legacy-peer-deps && npm run dev`. Open http://127.0.0.1:5173; API documentation is at http://127.0.0.1:8000/docs. SQLite is the local fallback. PostgreSQL/dbt and Compose instructions are in [the architecture runbook](ARCHITECTURE.md).

## Verify and reproduce

```sh
python scripts/verify.py
python -m scripts.verify_sql_library
python -m scripts.build_operational_case
python -m scripts.build_interop_evidence
python -m scripts.verify_artifacts
python scripts/verify_release_data.py
python bi/build_import.py --check
cd frontend
npm run build
npm run build:public
npm test -- --run
npx playwright install chromium
npx playwright test -c playwright.public.config.ts
```

Public browser tests require `npm run dev:public`. Full local browser tests use `npm run e2e` with the API and normal Vite server running. [Engineering verification](ENGINEERING_VERIFICATION.md) records executed checks and remaining environment limitations; [GitHub Actions](https://github.com/emileymynhier1/caremetrics-healthcare-intelligence/actions) records remote runs.

The [Excel workbook](bi/caremetrics-analysis.xlsx) contains seven sheets, native formulas/tables/charts, source links and a validated review register. [The Power BI kit](bi/README.md) includes a model script, ten typed imports, 26 measures, a five-page design and Windows acceptance checks. Native Desktop execution remains unverified.

## Project boundaries and contribution

This is an independent open-source exploration, not a deployed clinical service. No private patient data, internal EHR access, organizational adoption, patient outcome improvement, regulatory certification or HIPAA compliance is claimed. Synthetic modules are isolated. Local demo roles demonstrate permissions rather than personal identity.

[Contributing](CONTRIBUTING.md) · [Security and privacy](SECURITY.md) · [Threat model](docs/security/README.md) · [MIT license](LICENSE) · [Data and third-party notices](THIRD_PARTY_NOTICES.md) · [Release notes](RELEASE_REVIEW.md)
