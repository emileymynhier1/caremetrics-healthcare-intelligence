# Analytical methodology

## Scope and values

Use CMS published facility aggregates without re-estimating clinical risk adjustment. The current catalog release contains 48 supported measures. Unsupported measure rows remain in raw files and are not presented as analyzed. Facility identities preserve six-character CCNs, including leading zeros and permitted letters. Four identities and system associations are reviewed in `etl/facility_crosswalk.csv`.

`value_status` distinguishes available, missing, unavailable, suppressed and not applicable. Original strings and footnotes remain attached. A source zero is a valid numeric observation. A blank, suppressed or unavailable value is SQL NULL. Numeric parsing rejects infinity and NaN. A count, ratio, percentage, program score and time duration cannot be pooled as one metric.

## Comparisons

- **Absolute gap** = facility value − reference. Percentage measures use percentage points; other measures retain their source units.
- **Relative gap (%)** = 100 × absolute gap / |reference|. Missing inputs or a zero reference return null.
- **Unfavorable gap** is positive for lower-is-better measures and negative for higher-is-better measures. This is descriptive, not a significance test.
- **Calculated cohort mean** is the arithmetic mean of numeric facility values with the same measure and exact period. Nulls are excluded and numeric n is reported. It includes the selected facility. It is unweighted and does not approximate a patient-weighted rate.
- **Official CMS reference** comes only from corresponding state/national files, matched by measure and period. Readmission and complications state files contain performance category counts, so they do not provide an official state rate in this implementation.
- **Percentile** = 100 × (count below + 0.5 × count tied)/numeric n. Reverse for lower-is-better measures so higher percentiles mean a more favorable descriptive position. Do not interpret these as clinical league tables.
- **Descriptive outlier**: absolute distance from cohort mean exceeds three sample standard deviations, with at least 20 numeric facilities and nonzero variability. This exploratory rule assumes neither normality nor risk equivalence and is not a statistical alert for clinical operations.

Means, medians, minima, maxima and sample standard deviations are calculated on numeric observations. Selected-CCN peers and the verified system subset are convenience cohorts. Mixed hospital types and denominator availability must be reviewed; there is no automatic clinical peer matching.

## Time and process control

Historical observations deduplicate revisions by CCN/measure/period, retaining the latest snapshot for that observation. Period-over-period changes are withheld even when numeric dated periods do not overlap: a documented review of specification stability and eligible populations is still required. The API returns no automatic change value. Fiscal program scores combine differing component windows and are not treated as simple time series. The loaded release has no adequate comparable history for trend claims.

An exploratory individuals-chart calculation is gated at 20 numeric sequential observations; sigma is mean moving range / 1.128 and limits are center ± 3 sigma. Eligibility also requires an analyst’s review of stable definitions, independent observations and process stability. The current data do not meet this condition; no SPC chart is asserted. HCAHPS instrument changes require explicit comparability review.

## Examples reconciled to source

Rideout READM_30_HF is 22.0% for July 2023–June 2025. CMS US is 21.3%; absolute gap is +0.7 pp and relative gap is approximately +3.29%. The calculated California mean is 21.4102564% across 273 numeric facilities, not an official state rate.

For calendar 2025, Rideout’s overall patient rating 9–10 is 57% versus CMS US 72% and official California 67%. Sonora is 65%. Differences can support follow-up questions; they do not identify causes or establish that an intervention would improve outcomes.

## Reporting coverage and governance

Coverage = numeric results / supported rows for the selected facility and period. It is not compliance with all CMS reporting requirements. Rideout has 44 numeric results among 48 supported rows (91.67%) in the initial snapshot. Network-wide unavailable/suppressed values total 79,215. All 275 quarantined rows fail directory referential integrity, involving 38 CCNs. An exception may reflect differing source population/release dates, so do not infer hospital error.

Resolution status records analyst review without modifying source data. Before admitting a quarantined record, reconcile identity with an authoritative source and rerun the pipeline under a reviewed mapping change. No actual clinical changes, causal benefits or predictive accuracy are claimed.
