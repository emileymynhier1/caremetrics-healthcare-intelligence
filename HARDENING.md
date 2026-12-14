# CareMetrics | 2.0.3 candidate review

**13 December 2026** · [Live demonstration](https://emileymynhier1.github.io/caremetrics-healthcare-intelligence/) · [Published v2.0.2](https://github.com/emileymynhier1/caremetrics-healthcare-intelligence/releases/tag/v2.0.2) · [Reproduction](MAINTAINER.md)

This review separates checks of the published site at `8d5a0c3` from a local candidate built from the same clinical snapshot. [Recorded results](reports/hardening.json) complement [the initial verification](ENGINEERING_VERIFICATION.md). A hosted deployment of this candidate has not been tested.

## Findings and changes

- On the live site an empty heart-failure card under FY2026 reset the selected period. The candidate keeps the explicit period on card navigation and measure changes, shows no supported record, and waits for a deliberate selection. The overview keeps the numeric denominator visible. Missing hospital results no longer carry a percent sign in the printable values.
- Acquisition defaults to the reviewed hashes and can reuse verified local CSVs. The update command writes to an isolated folder. Count, header and distribution checks precede activation. A blank facility identifier cannot create an official reference. Unknown IDs that resemble a registered measure remain outside the reviewed registry. Integer zero stays numeric. Retired directory identities cannot admit new facility facts.
- Ranked comparisons reuse tied ranks and apply stable pagination. PDF reference lookups now use one current-snapshot query. Survey report coverage uses the displayed survey rows. Sample generation excludes all local initiative text.
- Synthetic message validation checks the sender and receiver, order, field restrictions, numeric form, timestamp offset, resource identity and Encounter subject. Duplicate delivery is serialized before checking stored content. A conflicting replay selected first now exercises the original delivery and its conflicting retry. The mapped quantity subset pairs LOINC 8310-5 with UCUM Cel. [Scope and limitations](INTEROPERABILITY.md) apply.
- The static reader requires every data file, checks its digest and limits source links to HTTPS without embedded credentials. Data exports guard formula-like text, including leading whitespace and full-width operators. Raw test output goes to ignored storage. Read [security notes](SECURITY.md) before running local writes.

## Verified results

| Gate | Published baseline | Local candidate |
|---|---|---|
| Python | 79 | 100 passed, 0 skipped. One upstream Starlette TestClient deprecation warning |
| Frontend | 12 | 15 passed, both TypeScript/Vite builds passed |
| Full-stack Chromium | 8 | 8 passed with local API |
| Static Chromium | 11, also rerun live | 12 passed at root and again at the Pages subpath |
| PostgreSQL and dbt | Two builds | PostgreSQL 16.2, 213,857 facts, 2,647 peer rows, two passes of 2 models + 10 tests. Existing dbt views survived the second load |
| Data and reports | Published December snapshot | All five public JSON payloads and manifest identical after regeneration. 48 catalog entries, all 15,534 CA rows, 66 CA/US references and 20 stored workbook gaps compared to SQLite |
| Dependencies | Snapshot-specific | npm audit and pip-audit on the two pinned files (48 and 44 entries) returned zero known advisories, no skipped Python pins. The inventories overlap |

The candidate has **135 distinct automated test cases** across the first four rows. Repeated executions, dbt and separate script assertions are outside that count. [SQL verification](sql/library/README.md) covers the eight library queries, case reproduction, three operational queries and [PostgreSQL plan](reports/postgres-plan.json). Full SQLite reconciliation matched 21 distributions, 213,857 fact values and source rows including 79,215 nulls, plus 1,496 references. Repeat ingestion preserved source, fact, benchmark and issue counts. SQLite foreign key check returned no violations. The review used cached, checksummed source bytes. A controlled update was tested with changed synthetic source dates. No new CMS vintage was adopted.

## Visitor checks

Five independent empty-storage Chromium contexts used 1440×960, 1024×768, 768×1024, 390×844 and 320×640. The landing page and nine workspace views showed no horizontal document overflow in either run. The observed normal path had no failed requests, console errors, CSP warnings or writes. The initial live view made 11 requests with about 1.04 MB in encoded resource bodies per sample and no repeated initial request. Recorded ready times were 905–1,357 ms, first paint of content 120–516 ms and workspace entry 74–121 ms. One desktop switch took 18 ms. Local candidate readiness was 822–867 ms. These are individual observations under different serving conditions. They establish no service guarantee.

Checks included native hospital selector type-ahead (ENLOE → 050039), measure search, hospital and cohort selection, definitions, source dialogue, exception review, guided steps, proposals, synthetic operations and interface cases, CSV and report links, history, direct hash routes, refresh and keyboard interaction. Artificially delayed requests and a simulated 503 exercised loading, retry and recovery. Refresh restores default selection and clears drafts. The public app exposes no standalone hospital search field. Accessibility review covered keyboard and viewport behavior, with no screen-reader or formal conformance certification.

Of 53 unique external targets tested, 47 returned HTTP 200 after redirects. Four Adventist Health information pages and two LOINC pages returned 403 to both the HTTP client and Chromium here. Indexed copies were available for the [Rideout overview](https://www.adventisthealth.org/rideout/about-us/), [history](https://www.adventisthealth.org/rideout/about-us/history/), [Sonora location](https://www.adventisthealth.org/sonora/locations/adventist-health-sonora-medical-center-4401/), [emergency care](https://www.adventisthealth.org/sonora/services/emergency-care/), [temperature code](https://loinc.org/8310-5/) and [license](https://loinc.org/license/). Direct access remains unconfirmed from this environment.

## Analytical scope and limits

[The clinical study](case-study/analytical-report.pdf) uses one compatible observation per measure. The 22% heart-failure result for CCN 050133 is 0.7 percentage points above the 21.3% US reference for July 2023–June 2025. The unweighted CA mean is 21.410256% among 273 numeric facilities, including the selected facility. The state category counts cannot supply a state rate. The separate adjusted 2025 hospital rating of 9 or 10 is 57%, compared with 72% US and 67% published CA. Neither difference establishes significance, causality or local process performance. Reporting metadata is guidance at the measure-family level. Confirm detailed eligibility and method versions before longitudinal use.

[The synthetic scenario](operational-case/operational-report.pdf) has 4,303 accepted encounters and 29 rejects. The afternoon and night medians use 1,619 and 414 observed waits. Night has 435 accepted arrivals. No operational conclusion is attributed to a hospital. The one-page brief, ten-page clinical report, three-page operational report and five sample PDFs were rebuilt. The PDF layouts, available Office renderings, deck notes, native workbook features and cached values were reviewed. No native Office recalculation, Power BI Desktop execution, Docker runtime check, clinical deployment or standards certification is implied. [BI import and acceptance](bi/README.md) and [contribution guidance](CONTRIBUTING.md) describe what remains reproducible.
