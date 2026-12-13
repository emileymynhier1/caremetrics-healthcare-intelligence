# Power BI and Excel analytical package

The CSV star tables are a reproducible **California extract** from the validated release, with nationwide official benchmarks. They are not patient-level data. `caremetrics-analysis.xlsx` is a seven-tab analytical workbook with four case-study hospitals, 192 source measure rows, 20 benchmark comparisons, formulas, conditional formatting, native charts, a validated review-status dropdown, quality results, dictionary and provenance. Power BI Desktop and Microsoft Excel UI execution were not performed; no `.pbix` or fabricated project file is supplied.

## Import

1. In Power BI Desktop create a text parameter `DataFolder` pointing to this package's `data` directory, including a trailing separator.
2. Create the `LoadCsv` function from `PowerQuery.m`. Create one query for each CSV using `LoadCsv("dim_hospital.csv")`, etc.
3. Set CCN, measure_id, period_id, snapshot_id and id to **Text before automatic type detection**. Preserve CCN `050133`. Disable automatically inferred relationships.
4. Convert fact value to nullable decimal using `Number.FromText(_, "en-US")`; blank remains null. Keep raw_value, footnotes and denominator text. Do not replace errors with zero; investigate them. Use the explicit `HospitalPerformance` query example.
5. Create one-to-many, single-direction relationships from hospital[ccn], measure[measure_id], period[period_id] and source[snapshot_id] to hospital facts. Connect measure, period and source to official benchmarks. No direct fact-to-fact or bidirectional relationships. The summarized `fact_data_quality` export is intentionally disconnected.
6. Add the DAX measures in `measures.dax`. Require one measure and one period selection. Build a hospital selection separate from a California cohort context. Official reference measures ignore hospital context and retain the exact measure-period selection.

## Semantic model and display rules

`Hospital Value` returns a result only at one hospital/measure/period. It must never sum percentages or average across measures. `CA Facility Mean` removes hospital filters, applies CA and excludes blank values; it includes the selected facility. `CA Numeric N` discloses its base. The `CMS National` and `CMS California` measures use the official benchmark table, not the calculated mean. `Gap to US` is value minus benchmark; label % measures in pp and other measures in their own units. `Relative Gap` is a fraction formatted as percent. Apply dynamic unit formatting from `dim_measure[unit]`; a raw percentage such as 22.0 is already on a 0–100 scale, so do not apply Excel/Power BI's fraction-based percent format directly.

## Report design

- Executive page: facility selector, exact-period cards, coverage, descriptive gap table. Drill through using CCN + measure + period.
- Clinical/experience pages: distribution and peer table with unit, favorable direction, numeric n and footnotes. No cross-measure ranking.
- Governance page: summarized rule/severity counts with a link to the local application for original-record investigation. This export is an aggregate, not the full exception queue.
- Source drill-through: snapshot → URL, checksum and retrieval time, plus source row in the fact table. Public-data source URLs are retained as text to support review.

## Expected reconciliation

With CCN050133, READM_30_HF and `2023-07-01_2025-06-30`: hospital22.0; CMS national21.3; CA mean21.4102564; numeric n273; gap+0.7pp. Official CA is blank for this measure. For H_HSP_RATING_9_10 in calendar2025:57,72 and67 respectively for hospital/US/CA. A blank comparison must stay blank.

## Workbook use

Start with Executive summary. Hospital performance is a filterable Excel Table with published inputs and source keys; Benchmark calculations links to those inputs and computes gaps. Sources and Data dictionary explain provenance and interpretation. Counts and source-derived benchmark inputs are snapshots; to refresh them rerun acquisition, validation and the authoring builder. Formulas and chart data are editable; comments and narrative do not auto-rewrite when data change. A verified perturbation of Rideout HF input to zero produced a real zero and −21.3pp gap; clearing it produced unavailable output; the original22.0 was restored before delivery.

The DAX/Power Query text has been reviewed against the relational model and expected values, but not executed in Power BI Desktop. The SQL/Python and workbook calculations are the executed reconciliation evidence.

Review register provides a separate editable workflow. Choose Not started, In review or Reviewed. A reviewed row requires both a reviewer role and follow-up note before its calculated readiness becomes Review recorded. This records a local review; it does not modify or approve CMS data. The saved file starts with all five rows Not started and no invented review activity.

## Refresh and validation procedure

1. Acquire and validate a new source snapshot locally. Run raw-to-fact reconciliation before replacing extracts.
2. Run `python -m scripts.build_case_study` and rebuild the workbook using the documented artifact-authoring runtime. The original raw inputs remain immutable.
3. Refresh the Power Query folder parameter in Power BI Desktop. Reject type errors, preserve leading-zero CCNs and check the fact grain before refresh completion.
4. Re-run `python -m scripts.verify_sql_library`. Compare the same CCN, measure and observation period in Power BI against the SQL results. A different source release may change the expected values; record both source hashes.
5. Verify one hospital, multi-hospital, no-hospital, one-period and multi-period filter contexts. Hospital Value must be blank unless exactly one hospital, measure and period is selected. Official reference cards ignore hospital selection; the unweighted CA mean intentionally removes all hospital attribute filters.
6. Drill through with CCN + measure + period, retaining raw text, footnotes, source row and snapshot URL. Confirm a missing official state value stays blank and a genuine zero stays numeric.

The published DAX defines an all-California mean, not the public demo's configurable ownership/type cohort. Do not label it as a filtered peer mean. Adding those filters requires explicit field-level conflict handling and a new reconciliation check. HCAHPS percentages retain CMS patient-mix and survey-mode adjustment and cannot reconstruct raw response counts.
