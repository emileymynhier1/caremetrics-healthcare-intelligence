# CareMetrics 2.0 · Release review

For the current candidate see [the hardening results](HARDENING.md) and [maintenance guide](MAINTAINER.md). The original release record follows.

[Open the demonstration](https://emileymynhier1.github.io/caremetrics-healthcare-intelligence/) · [View release notes and downloads](https://github.com/emileymynhier1/caremetrics-healthcare-intelligence/releases/latest) · [Check the release workflow](https://github.com/emileymynhier1/caremetrics-healthcare-intelligence/actions/workflows/verify.yml)

## What changed

The browser demo lets anyone explore 336 California hospitals, select a reporting period, compare a measure with its official reference and inspect the original source. The nine-step tour ends in a printable review. The local application adds nationwide analysis, saved investigations, improvement plans, role checks and report generation.

The clinical case connects the [one-page brief](case-study/executive-brief.pdf) to 192 source rows and 20 comparisons. A separate [emergency department scenario](operational-case/README.md) examines wait times and missing observations using synthetic records. The [interface demonstration](INTEROPERABILITY.md) tests bounded HL7 v2 to FHIR R4 mapping and replay handling.

## Evidence and limits

The pipeline reconciled 213,857 accepted facts and 1,496 official reference values to CMS source rows. The [engineering record](ENGINEERING_VERIFICATION.md) covers the automated tests, repeat PostgreSQL ingestion with dbt views present, rendered reports and workbook checks. The [source inventory](provenance/README.md) explains how to verify a download.

The static site serves an explicit set of public aggregates, synthetic examples, documents and media. Local role selection is for demonstration only. See the [security model](docs/security/README.md) and [license notices](THIRD_PARTY_NOTICES.md). Docker Compose and native Microsoft Office and Power BI Desktop were outside local runtime verification. The comparison gaps are descriptive. No clinical deployment, certification or measured improvement is claimed.

[The initial 2.0 workflow](https://github.com/emileymynhier1/caremetrics-healthcare-intelligence/actions/runs/49173521193) passed the application, PostgreSQL/dbt and deployment jobs. Eleven browser scenarios subsequently passed against the hosted site. All 13 static data, report and media files matched the published source. The 2.0.1 maintenance update removes machine-specific paths from the presentation receipt and waits for the populated mobile comparison before checking width and capturing evidence. The demo dataset and analytical downloads are unchanged. For changes, follow the [contribution guide](CONTRIBUTING.md) and include a reproducible check for any revised measure, period or denominator.

## Synthetic file integrity in 2.0.2

The [2.0.1 workflow](https://github.com/emileymynhier1/caremetrics-healthcare-intelligence/actions/runs/49174585002) passed, but a separate source-archive comparison revealed that Git had normalized line endings in the two synthetic CSV files. For 2.0.0 and 2.0.1, regenerating them restores the recorded encounter checksum. Version 2.0.2 preserves the generator’s exact bytes in the checkout and verifies both files before regeneration in CI. Every CSV field, analytical result and public download is unchanged.
