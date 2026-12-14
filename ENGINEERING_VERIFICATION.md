# Engineering verification — 2.0

For the current candidate see [the hardening results](HARDENING.md) and [maintenance guide](MAINTAINER.md). The original release record follows.

Local verification completed on 13 December 2026 using Python 3.12, Node and Chromium. Results below describe executed checks, not test coverage percentages or production certification. Machine-specific runner paths are normalized in public logs; outcomes and assertions are retained.

| Check | Actual result | Evidence |
|---|---|---|
| Source reconciliation | All 21 distributions; 213,857 fact rows and 1,496 references reconciled to original files | [Reconciliation](reports/reconciliation.json) |
| Repeat ingestion | Fact/reference/source/exception counts unchanged | [Reconciliation](reports/reconciliation.json) |
| Python | 79 passed, zero skipped/failures; one upstream TestClient deprecation warning | [JUnit results](reports/pytest-results.xml) |
| Frontend unit checks | 12 passed across three files | [Frontend verification](reports/frontend-verification.json) |
| Full local browser workflows | Eight passed | [Local browser results](reports/playwright-results.json) |
| Production public browser workflows | Eleven passed with the static CSP enabled | [Public browser results](reports/public-playwright-results.json) |
| Public mobile layouts | Nine views at 390px, no document overflow | [Layout evidence](reports/public-layout-verification.json) |
| PostgreSQL 16.2 / dbt | Two view models and ten tests per build; ingestion and dbt repeated with dependencies already present | [PostgreSQL evidence](reports/postgres-verification.json), [dbt results](reports/dbt-run-results.json) |
| SQL library | Eight business-question queries executed and reconciled | [SQL results](reports/sql-library-verification.json) |
| Synthetic interoperability | Valid, invalid, replay and storage-isolation scenarios executed | [Interface evidence](reports/interoperability-verification.json) |
| Synthetic operations | 4,332 source rows → 4,303 accepted + 29 rejected | [Operational evidence](reports/operational-verification.json) |
| Analytical artifacts | 192 workbook source rows / 20 comparisons reconciled; 117 formulas; ten-slide deck; PDFs of 1, 10 and 3 pages | [Artifact verification](reports/artifact-verification.json) |
| Dependency advisories | No known advisories returned for exact locked application, dbt and npm packages at scan time | [Python](reports/pip-audit.json), [dbt](reports/dbt-pip-audit.json), [npm](reports/npm-audit.json) |
| Credential / public-content checks | Pattern-based current-tree checks; inspect latest results | [Credential scan](reports/secret-scan.json), [Content scan](reports/public-content-scan.json) |
| Product video | 79-second actual app capture, captioned, no audio; no capture errors | [Video evidence](reports/video-verification.json) |

## Engineering changes with observable effects

Source contracts now check every configured file, including repeat loads. Original-row verification includes identities, periods, values, missingness, geography and payloads. Unsupported historical change remains disabled. Hospital profiles retain source versions and researched attribute conflicts remain explicit.

The local API fetches reference values once per opportunity response instead of once per measure; a regression test checks correct HF references and bounded query count. Record inspectors use the same adjustment catalog as measure lists. Core reads abort superseded requests, transport errors preserve useful server details, and separate loading flags avoid hiding unfinished work. Comparison, reporting and interoperability views are extracted from the workbench; the chart-heavy comparison code is loaded on demand. Build sizes are recorded, but no end-user speed benchmark is claimed. Some legacy detail/form typing remains a future maintenance improvement.

PostgreSQL refresh now preserves dependent views with additive CREATE OR REPLACE definitions and stable column types/order. The existing database was tested with dbt dependencies present, catching a failure that a fresh database alone would miss.

## Artifact verification

Every page of the one-page clinical brief, ten-page clinical report and three-page operational report was visually inspected. All ten presentation slides and seven workbook sheets were reviewed through authoring-runtime renders. Native formulas, structured tables, validation, conditional formats, chart objects and speaker notes received saved-file checks. Zero/null and incomplete-review scenarios were exercised and restored. This is not a claim of native Microsoft Office interaction.

## Limits and reproducibility

Docker was not installed on the local host, so Docker Compose runtime execution is unverified. Native Power BI Desktop and Microsoft Office UI editing were unavailable. No real hospital stakeholder UAT, production load test, penetration test, complete assistive-technology audit or clinical outcome evaluation occurred. Shared demonstration roles remain unsuitable for internet-facing authentication.

Run the commands in [README](README.md), [SQL library](sql/library/README.md), [artifact reproduction](scripts/artifacts/README.md) and [acceptance plan](docs/systems/uat.md). GitHub Actions runs both database and browser verification before Pages deployment. Remote execution and live-site observations are reported in the final release notes; local success alone is not remote-deployment evidence.
