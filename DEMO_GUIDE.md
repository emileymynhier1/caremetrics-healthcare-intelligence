# Demonstration and interview guide

## 60–90 second product demo

**0–15 seconds:** Open Executive overview for Adventist Health and Rideout, CCN 050133. Explain the audience: a quality analyst preparing a committee review from public hospital aggregates. State this is an independent portfolio initiative, not employment or clinical deployment.

**15–35 seconds:** Click heart failure readmissions. Show 22.0%, the July 2023–June 2025 period, source row, footnotes and SHA-256. The published US reference is 21.3%; the descriptive gap is +0.7 pp. Emphasize traceability.

**35–55 seconds:** Open Clinical quality. Point out California's unweighted 21.41% across 273 numeric facilities, distinctly labeled from official CMS national data. Historical comparability explains why no trend is drawn.

**55–75 seconds:** Open Data governance, choose Error, and inspect a foreign-key finding with original fields. Explain that review dispositions preserve source data and quarantine.

**75–90 seconds:** Show a proposed PDSA initiative and download the executive PDF. Close with the two-page brief and workbook. Do not claim the hypothesis was implemented or outcomes improved.

## Five-minute technical walkthrough

| Time | Evidence | Explain |
|---|---|---|
|0:00–0:45|Architecture diagram|CSV → immutable raw → typed staging → validation → relational facts → API/reporting|
|0:45–1:40|Manifest and pipeline|21 distributions, checksums, periods, source-row linkage, typed nulls, atomic/idempotent loads|
|1:40–2:30|SQL and dbt|Fact grain, FK/unique constraints, exact-period joins, official vs calculated benchmarks|
|2:30–3:15|API and browser|Server-side demo permissions, source drill-down, filters and error paths|
|3:15–4:10|Tests and reconciliation|Executed PostgreSQL/dbt and local tests; verify stored facts against original CSV rows|
|4:10–5:00|Boundaries|Synthetic FHIR subset, no clinical integration, no production assurance, Docker/remote CI unexecuted|

## Ten-minute healthcare analytics interview

1. **Business question, 1 minute:** Which published gaps warrant follow-up at two verified Adventist facilities? Explain why this is useful for preparation, not a performance verdict.
2. **Data and identity, 1 minute:** Discuss CMS CCNs, public aggregates, independently reviewed facility identities and why a subset is not a system roster.
3. **Validation, 2 minutes:** Explain 275 unmatched-directory rows across 38 CCNs and 79,215 expected null facts. Walk through why null is not zero and why a name match is inadequate.
4. **Findings, 2 minutes:** Read the brief. Contrast Rideout's HF +0.7 pp descriptive gap with Sonora 19.6%. Explain rating 57% versus US 72%, with the 2025 period. Do not infer causes.
5. **Follow-up, 1 minute:** Propose an authorized review of survey and transition processes. Use a hypothetical PDSA question with a future measurement plan; no real intervention occurred.
6. **Reporting/Excel, 1 minute:** Trace a workbook formula to a source value and explain the distinct official/calculated references. Describe Power BI import without claiming Desktop execution.
7. **Judgment, 1 minute:** Explain why insufficient comparable history blocks trends and SPC.
8. **Ownership, 1 minute:** Transparently describe AI-assisted implementation and the parts Emily has independently reviewed and practiced. Discuss remaining operational work candidly.

## Practice questions Emily should answer independently

- Why is 22.0−21.3 a 0.7 percentage-point gap rather than 0.7% relative change?
- Why can a facility SIR mean not be called a statewide infection rate?
- What happens to a source value of“Not Available,”“Too Few to Report,” and“0”?
- How does an identical snapshot avoid adding duplicate records?
- What must be reviewed before comparing a changed HCAHPS instrument across years?
- What would you do before accepting a quarantined CCN?
- Why is the demo role selector not secure user authentication?
- What evidence would be needed to claim that a PDSA intervention improved outcomes?

Rehearse using the actual app and source files. Replace no technical explanation with a claim of employment, EHR access, clinical expertise or an outcome not demonstrated here.
