# Engineering progress

For the current candidate see [the hardening results](HARDENING.md) and [maintenance guide](MAINTAINER.md). The original release record follows.

## 2026-12-13 — source integrity and analytical safeguards

Re-audited the v1 snapshot: 21 distributions, 1,048,302 source rows, 213,857 accepted fact rows, 4,787 analyzed facilities, 48 measures and 1,496 official references. All original fact payloads and benchmark identities/periods/values reconciled. The directory includes 5,435 facilities; these are distinct from analyzed facilities.

Added preflight contracts for all configured distributions, including repeated loads. Missing adapter fields and tampered directory bytes now fail before source data are used. Expanded original-row reconciliation to official benchmarks and fact identifiers, missingness, denominators and source bounds. Historical differences remain disabled until comparability is reviewed; the SPC helper now requires explicit review of stable definitions and independence.

Verification: 63 Python tests passed; all original rows reconciled; repeated ingestion preserved snapshot/fact/exception counts. Baseline frontend build and 4 unit tests passed. Remaining release checks are pending. No v2 public deployment has been performed.

## 2026-12-13 — public snapshot and guided review

Added a read-only California demonstration with 336 analyzed facilities and 15,534 supported records, clearly separated from nationwide pipeline statistics. The public build contains no server API, role selector or shared mutation path. Its snapshot builder selects explicit public columns and checks original sources before export; the browser verifies file checksums. Session proposals can be downloaded, and selected-hospital reviews can be printed to PDF.

Added a nine-step guided review, exact-period benchmarks, source inspection, all 275 nationwide quarantine records, 12 labeled expected-missingness examples, and directory-based peer filters. Hospital profiles now retain source-versioned ownership, emergency, county and birthing-designation fields. Two externally corroborated directory conflicts are documented and excluded when their disputed fields are used as filters. Clinical facts are not overwritten.

Verification: public build passed; 9 frontend unit tests passed, including numeric parity and disputed-field exclusion; 8 public browser workflows passed in 11.6 seconds. Desktop/mobile screenshots reviewed; no browser errors and no page overflow at 390 px. The first browser pass exposed control-label targeting and keyboard skip-navigation issues; these were corrected before the passing run. Final artifacts, interoperability, operational analysis and publication checks remain in progress.

## 2026-12-13 — integrated analytical and engineering release

Added the isolated synthetic ED case and transactional HL7/FHIR example, with explicit denominators, validation failures and replay behavior. Refined the clinical case into a one-page brief, ten-page analysis and ten-slide presentation. Expanded the workbook to seven sheets with a controlled review register; 192 source observations and 20 comparisons reconcile. Added eight reproducible SQL investigations.

Completed systems requirements, acceptance traceability, training/change/rollback documentation, threat model and implemented-versus-recommended control matrix. Refactored local transport and focused views, cancelled superseded reads, removed repeated reference queries and preserved PostgreSQL/dbt view dependencies during refresh. Recorded a 79-second actual product walkthrough and reviewed desktop/mobile screens.

Initial release checks included 79 Python checks, 12 frontend checks, eight local browser workflows and eleven production public browser workflows passed. PostgreSQL ingestion plus two dbt builds passed with existing dependencies. Nine public mobile views fit 390px. Dependency advisory checks returned no known vulnerabilities in the locked versions. These results supersede the earlier milestone counts above. Remote publication verification follows separately.
