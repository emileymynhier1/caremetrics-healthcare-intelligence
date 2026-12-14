# CareMetrics | Hospital quality report for Power BI

**Import kit · 13 December 2026**

Start with [the five-page design](REPORT.md) and [reference results](verification.json). The package includes a generated [TMDL model script](CareMetrics.tmdl), typed [Power Query imports](queries/), [26 DAX measures](measures.dax) and ten offline tables. The [Excel analysis](caremetrics-analysis.xlsx) is a separate, smaller four-hospital study.

The database and CSV checks ran on macOS. Power BI Desktop, its M and DAX engines, and the report canvas were unavailable. **No native report has been opened, refreshed or visually certified.** The script builds the model only. The report pages require the steps below. Microsoft documents [PBIP projects](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview), the [report definition](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report) and the [semantic model](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-dataset) as separate components. Save a native file only after verification.

## Build in a new file on Windows

1. Install a current 64-bit [Power BI Desktop](https://learn.microsoft.com/en-us/power-bi/fundamentals/desktop-get-the-desktop). Extract this entire directory, for example to `C:\CareMetrics`. Confirm that `data` directly contains ten CSVs. Disable relationship auto-detection and automatic date/time for this file. Use an empty report to avoid replacing other objects.
2. Open [TMDL view](https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-tmdl-view), create a script tab and paste `CareMetrics.tmdl`. Set the single `DataFolder` expression to your absolute folder ending in a backslash. Review the proposed changes before Apply. Refresh from Home. Check ten tables, eight active single-direction relationships and 26 measures. Never enable a connection to a live clinical database.
3. **Manual route if the script is unavailable or raises a diagnostic** — start again in a blank file. Transform data → Manage Parameters → New Parameter. Name it `DataFolder`, type Text, value `C:\CareMetrics\data\` including the last slash. Make a Blank Query, open Advanced Editor, replace all text with [PowerQuery.m](PowerQuery.m), name it `LoadCsv` and disable load for the function. Create ten blank queries, each named for a file in `queries` without `.m`. Paste that file into Advanced Editor. Close & Apply. Preserve identifier and denominator text, including `050133`. Keep nulls. Import errors are review stops.
4. In Model view, build or confirm the relationships below. Set numerical columns to Don't summarize by default. Create each line in `measures.dax` separately using New measure in file order, ignoring the comment. Place ED measures on `ed_encounter` and the others on `fact_hospital_performance`. Use the formats in the report guide. When the script works, skip manual creation.
5. Import [the theme](CareMetrics.json) from View → Themes, construct [the pages](REPORT.md) and run all acceptance checks below. Record Desktop build, locale, results and any discrepancies. Save as `CareMetrics.pbix` locally, or as a Power BI Project where available. Keep local caches, data paths and credentials out of version control.

## Star schema and filter behavior

Every arrow runs from the unique dimension key to the many side, active, single direction. Use matching column names.

| Dimension key | Related fact tables |
|---|---|
| dim_hospital.ccn | fact_hospital_performance |
| dim_measure.measure_id | fact_hospital_performance, fact_benchmark |
| dim_reporting_period.period_id | fact_hospital_performance, fact_benchmark |
| source_snapshot.snapshot_id | fact_hospital_performance, fact_benchmark |
| ed_shift.shift_id | ed_encounter |

The import filters 378 directory rows to 336 CCNs with supported facts. Each clinical row identifies one facility, measure and period in the locked extract. Each reference identifies one geography, measure and period. Facts never filter one another. National validation totals in `fact_data_quality` and rejected synthetic rows in `ed_exception` are disconnected. Invalid IDs cannot be reliably assigned to valid dimensions. ED records have no hospital key. Avoid ownership and emergency-service filters because some directory values conflict with other public evidence.

**Use dimension fields for slicers.** The single-facility value requires one CCN and one fact. The two references require one measure and period, plus one row for their geography. The facility average clears the hospital dimension and retains the period and measure. It includes the selected value if numeric. Do not put source, raw-value or status filters on comparison pages. They would change the populations or isolate a distribution without its reference.

## Acceptance and refresh

| Check | Expected from SQL and the locked extracts |
|---|---|
| Keys and counts | 336 analyzed CCNs, 48 measures, 9 periods, 15,534 CA rows, 66 US/CA references, 21 source rows in the dimension |
| 050133, all measures | 44 numeric of 48 supported, 91.67% coverage |
| READM_30_HF, July 2023 through June 2025 | 22% vs US 21.3%, gap +0.7 pp, official CA blank, numeric n 273, CA mean 21.410256% |
| H_HSP_RATING_9_10, 2025 | 57% vs US 72% and CA 67%, gap to US −15 pp, numeric n 299, CA mean 67.461538% |
| Remove single hospital, period or measure | Hospital KPI blank under ambiguous context. Filtering one hospital changes neither national reference nor statewide mean. Suppressed values stay blank |
| Nationwide | 1,048,302 raw records across distributions, 79,215 expected nulls, 275 errors in this release |
| Synthetic only | 4,332 inputs, 4,303 accepted, 29 rejected, 4,112 numeric waits. Night has 435 arrivals, 414 numeric waits, median 26.9 minutes. Afternoon median is 65.2 minutes for 1,619 waits |

For an approved source revision, work in a disposable checkout using [the maintainer procedure](../MAINTAINER.md). Rebuild the clinical extracts and synthetic evidence, review changes, then update the explicit acceptance numbers, period constants, date and measure definitions. Run `python bi/build_import.py` then `python bi/build_import.py --check` from the project root. Reapply the new script in a blank model or update the queries and measures in a protected copy. Refresh and repeat the full matrix. The checker compares all seven clinical extracts with SQLite, validates the composite grains, relationships and synthetic medians/P90, then checks the generated files. It cannot execute native expressions.
