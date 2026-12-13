# Verified professional experience materials

Use these as an independent project entry only after reviewing the implementation and being comfortable defending it. AI assisted the research, software, analyses and artifact production. This is not employment at Adventist Health or another healthcare organization.

## Relevant experience entry

**CareMetrics — Independent Healthcare Analytics Initiative | December 2026**
Designed and implemented an AI-assisted hospital quality analytics portfolio using public CMS data, Python, PostgreSQL, SQL/dbt, React, Excel and documented Power BI import models. Built traceable reporting and quality-investigation workflows for a clinical performance analyst use case.

## Five evidence-backed bullets

- Built a reproducible CMS pipeline processing 1,048,302 source rows from 21 distributions into 213,857 validated hospital measure records spanning 4,787 facilities and 48 supported measures.
- Implemented 11 validation rule groups with retained source lineage; preserved 79,215 unavailable/suppressed results as null and quarantined 275 records with unmatched directory identifiers for review.
- Developed PostgreSQL dimensional tables and two dbt views with 10 data tests, separating official CMS benchmarks from exact-period, unweighted peer comparisons.
- Created nine functional analytics/workflow modules, five downloadable PDF report types, CSV/XLSX exports and a formula-driven Excel case-study workbook using verified public data.
- Produced an independent two-facility Adventist Health case study with selected California peers, a two-page executive brief, detailed report and 10-slide presentation, documenting descriptive gaps and proposed follow-up questions without causal outcome claims.

These bullets describe scope and deliverables, not productivity savings or clinical impact. See PROJECT_STATUS.md for actual test counts and timings. Do not add percentages for accuracy, efficiency gains or improved outcomes without new evidence.

## LinkedIn project description

CareMetrics is my independent, AI-assisted healthcare analytics portfolio exploring how public CMS hospital measures can support a traceable quality review. It combines validated data ingestion, PostgreSQL/SQL/dbt, a React application, governance investigations, proposed PDSA workflows, reproducible reports and Excel/Power BI-ready analysis. The case study focuses on verified Adventist Health facilities and selected California peers. It uses public facility aggregates only, is not affiliated with Adventist Health, and makes no claim of clinical deployment or improved patient outcomes.

## GitHub repository description

Traceable CMS hospital quality analytics: Python/FastAPI, PostgreSQL/dbt, React, governance workflows, public-data case study, Excel and Power BI-ready star schema.

## Interview talking points

Explain the business purpose before the stack. Show a metric's source row, period, units and footnote. Explain the distinction between the directory and facilities with analyzed facts. Demonstrate null-versus-zero behavior. Present the case study neutrally and frame a gap as an investigation question. Be explicit about AI assistance and which portions you have independently reviewed.

## STAR examples grounded in actual project work

**Identifier mismatch:** Situation—CMS hospital measures and the current directory did not share every CCN. Task—avoid unreliable joins. Action—validated six-character CCNs, quarantined unmatched rows and retained original payloads for review rather than joining by name. Result—275 rows across 38 CCNs were excluded from analytics with visible reasons; no unsupported identity resolution was claimed.

**Benchmark ambiguity:** Situation—state readmission files reported counts by comparison category rather than a state readmission rate. Task—give analysts useful comparisons without mislabeling them. Action—kept official CMS national references separate from calculated California means and required exact measure/period matching. Result—the Rideout HF view shows 22.0%, CMS US 21.3% and a clearly labeled unweighted CA mean 21.41% with n = 273.

**Missing data and browser validation:** Situation—public data contained unavailable values, and initial browser testing exposed an interaction timeout and mobile overflow. Task—preserve numerical meaning and make the review usable. Action—kept typed nulls and real zeros, corrected the responsive layout and screenshot/test ordering, and reran user workflows. Result—the browser workflows passed after repair; no missing value was represented as zero.

## Competency mapping

| Clinical Performance Analyst competency | Verified project evidence |
|---|---|
|Data extraction/cleaning/validation|Immutable acquisition, eleven rule groups, original-row reconciliation|
|Standard reporting|Five PDF generators, brief, detailed case study and source references|
|Discrepancy investigation|Governance queue, quarantine, review notes and provenance|
|Spreadsheets/tracking|Formula workbook, QI actions/milestones and PDSA register|
|Committee support|Executive dashboard, presentation and neutral follow-up questions|
|Process documentation|Setup, architecture, methods, runbook and demo guides|
|EHR familiarity (preferred)|Scoped synthetic FHIR R4 structure/mapping demonstration; no EHR access|
|Portfolio extensions|SQL/dbt/PostgreSQL, React/FastAPI and Power BI-ready semantic model|

The role mapping uses a publicly accessible job-posting copy; the original employer-hosted vacancy was not verified. SQL and Power BI depth are portfolio extensions rather than asserted requirements of that specific posting.
