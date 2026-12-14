# Hospital quality review | Report canvas

Use five visible 1280 × 720 pages. Set margins of 32 px, a 54 px title row, a 72 px filter strip, a row of four 292 × 100 cards starting at y=146, a 366 px detail area starting at y=268 and a footer at y=660. Use white cards, navy headings, teal for the selected result and slate for references. Keep signed differences neutral. Use 22 pt page titles, 12 pt labels, 26 pt numbers, wrap long text, add alt text and set tab order from selection to evidence. Use explicit labels in addition to color. Turn off automatic scaling and matrix totals across measures. Use the page navigator or visible page tabs.

Set Numeric coverage and ED missing share to `0.0%`. Source percentages already use the 0–100 scale. Use decimal numbers with a literal % suffix or put units in titles. Show signed gaps in percentage points (pp) only for % measures. For other gaps keep the native unit, with up to three decimals and the direction field. Use integer counts and one decimal for waits. Blank means unavailable or ambiguous, never impute a score.

## 01  Executive overview

Single-select searchable `dim_hospital[ccn]`, default 050133. Show the corresponding name and city. The four cards are HF readmissions (%), HF US gap pp, Rating nine or ten (%) and Rating US gap pp. Label the first pair July 2023–June 2025 and the second calendar 2025. These measures pin different periods. Keep measure and period slicers off this page.

Use a matrix on the left (760 px) with `dim_measure[category]` and Supported rows, Numeric rows, Missing rows and Numeric coverage. On the right show National errors and National nulls in a table titled “Nationwide validation • independent of hospital selection”. Disable cross-interactions from this matrix to the cards. Footer explains that coverage counts available results among supported rows and does not assess regulatory compliance.

## 02  Clinical quality

One hospital, one `dim_reporting_period[period_id]`, one `dim_measure[measure_id]`. Exclude Patient experience by category. Default to 050133, 2023-07-01_2025-06-30 and READM_30_HF. Cards show Hospital value, US published, Gap to US and CA published. Label unavailable official comparisons explicitly in the subtitle.

Build a table with dimension CCN, measure ID, period ID, name, unit, direction, Hospital value, CA facility mean and CA numeric facilities. Use exact dimension keys for drillthrough. Give the second half of the detail area to the wrapped definition and methodology link. Footer distinguishes an equal-weight numeric facility mean from a risk-adjusted rate or a significance test. Do not infer raw events from adjusted percentages.

## 03  Patient experience

Restrict the category to Patient experience and period to 2025-01-01_2025-12-31. Single-select the measure, initially H_HSP_RATING_9_10. Allow multiple CCNs for the comparison table. Select the four study hospitals (050133, 050335, 050039, 050772). Cards show US published, CA published, CA facility mean and CA numeric facilities.

Use one row per `dim_hospital[ccn]` with name, measure and period keys, Hospital value and Gap in points. Use the remaining space for the selected question and definition. Caption “Published adjusted HCAHPS response category. Values reflect the specific question and response options. Completed surveys do not necessarily equal item responses.” Do not combine with star ratings, raw survey counts or other questions.

## 04  Data governance

Show the selected measure, CCN and period when arriving from another page. Set the three dimension keys used on pages 02 and 03 as drillthrough fields, Keep all filters off. Add a Back button. Right-click a result row on the source page and choose Drill through → Data governance. Confirm a single supported record appears. On direct access clear filters for missingness by measure.

Cards show Missing rows, Numeric coverage, National errors, National nulls. Table A contains dimension keys, fact raw_value, value_status, footnote_text, denominator, source_row and snapshot_id with source_snapshot dataset_id, released, retrieved_at and landing_page. Filter this table to Supported rows > 0. Use “Don't summarize” on source_row. Table B shows all source titles, Source rows, Release age at snapshot in days and sha256. Disable selection interactions across these tables. The snapshot date is 13 December 2026. Place the disconnected nationwide rule, severity and count table beside the source inventory. Label the locked reconciliation separately — 21 distributions verified, 213,857 accepted performance records and 1,496 references nationwide. Update text when refreshing. Check the HF example against dataset 632h-zaca, record 4,885 with header counted.

## 05  Synthetic emergency department

Use “SYNTHETIC — no hospital attribution” in the page heading. No synced CMS filters. One optional `ed_shift[label]` slicer sorted by start_hour. Use ED arrivals, ED numeric waits, ED missing waits and ED median minutes. Show horizontal bars for ED median minutes by shift beginning at zero, with numeric waits and missing share in tooltips. Pair with the exact-value table by shift, including the denominator. Below, group ED rejected total by `ed_exception[rule]`. This count covers the entire rejected batch and ignores shift selection.

Caption “Arrival to first clinician among observed intervals. A valid left-before-seen encounter remains in arrivals and lacks a wait. Rejected records are separate.” Ask which data should be reviewed before attributing the contrast to staffing. No intervention was tested.
