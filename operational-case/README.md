# Emergency department flow: synthetic operational case

This case demonstrates a reproducible investigation of arrival-to-clinician wait, boarding and incomplete records. Every encounter and timestamp is generated. No hospital, patient, actual staffing pattern or observed improvement is represented.

[Analytical report](operational-report.pdf) · [Actual query results](evidence.json) · [Verification](../reports/operational-verification.json)

## Question and results

How can an analyst compare shifts without confusing absent clinician timestamps with zero-minute waits? A deterministic 90-day scenario produces 4,332 source rows, 4,303 accepted encounters and 29 quarantined rows. Afternoon median wait is 65.2 minutes among 1,619 numeric waits. Night, morning and evening medians are 26.9, 25.25 and 39.2 minutes respectively. The generator deliberately encodes these differences; they are fixtures for analysis, not discoveries about real operations.

![Synthetic wait by shift](wait-by-shift.png)

## Metric definitions

| Metric | Calculation and population | Interpretation boundary |
|---|---|---|
| Arrivals | Count of accepted encounter identifiers by arrival shift | Includes left-before-seen encounters |
| Wait | Clinician timestamp minus arrival, in minutes | Only valid clinician timestamps; null is never zero |
| Median wait | Average of central ranked value(s) within each shift | Encounter-level median, not a mean of facility medians |
| 90th percentile | Nearest rank at ceil(0.9 × numeric n) | A specified percentile convention, not interpolation |
| ED length of stay | Departure minus arrival | Does not reproduce CMS OP_18 eligibility |
| Boarding | Departure minus admission decision for admitted encounters | 240 minutes is a scenario investigation cutoff, not a regulatory threshold |
| Left before seen | Flagged accepted encounters / accepted arrivals | Generated scenario flag, not externally validated disposition |
| Rolling volume | Current and prior six observed daily rows | Window count disclosed; not assumed to contain seven calendar days |

## Storage, SQL and quality

`synthetic/encounters.csv` preserves the generated source rows. `synthetic/shifts.csv` defines four six-hour groups. The encounter fact joins the shift dimension in a dedicated `data/processed/synthetic-operations.db`; it never joins CMS tables.

- [Shift metrics](sql/shift_metrics.sql): joins, CTEs, conditional aggregation, window ranks, median and percentile.
- [Daily volume](sql/daily_volume.sql): bounded rolling window with its actual observation count.
- [Boarding cohorts](sql/boarding_cohorts.sql): admitted denominator and explicit scenario cutoff.
- [Tests](../tests/test_operational_case.py): deterministic row balance, independent timestamp-derived medians, partial rolling windows and null waits.

Quarantine includes 12 duplicate encounter IDs, six departures preceding arrival, seven missing required clinician timestamps and four unknown shift references. The exception table preserves original rows and reasons. An executed SQLite query plan uses `ix_operational_shift_wait` for a shift-filtered query. This is query-plan evidence, not a production performance claim.

## Proposed investigation

A real local team would first validate event definitions, clocks/time zones, cohort assignment and missingness. Appropriate simulated reviewers are ED operations, nursing, informatics, patient access, bed management and data engineering. Acuity, staffing/skill mix, arrival intensity, treatment spaces and downstream bed availability would be needed to choose a hypothesis. None is observed here.

Only after a validated local baseline would a team define a small workflow test and a review interval. Candidate monitoring includes the specified wait metric, a process-adherence measure and balancing measures such as workload, left-before-seen and equitable access. No staffing recommendation, clinical effect, savings estimate or intervention success follows from these fixtures.

## Reproduce

From the repository root, install the Python requirements. Verify the distributed files before regenerating them. Both synthetic CSV files use UTF-8 with CRLF record endings. The encounter file must match the SHA-256 recorded in the case evidence, verification report and public snapshot.

```sh
python scripts/verify_public_snapshot.py
python -m scripts.build_operational_case
python -m scripts.build_operational_report
pytest tests/test_operational_case.py -q
```

Seed `20261213` and fixed dates make generated inputs reproducible. The source hash and actual query results are exported with each run. Rebuild the public snapshot to publish revised case evidence. No real patient data is accepted by the public demo.
