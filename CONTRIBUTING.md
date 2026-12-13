# Contributing

Use a branch for each change. Read METHODOLOGY.md before changing clinical measure semantics. Keep CCNs as text, distinguish publication/retrieval/observation dates, preserve suppression and raw provenance, and avoid inferring ownership from names. Never add patient-level data or secrets.

For a new CMS measure, add explicit units, direction, allowed ranges and definition references in `etl/registry.py`. Supply representative numeric, missing, zero and invalid-value tests. Review schema differences before a source refresh. Do not turn unavailable values into zeros or use a calculated cohort mean as an official CMS reference.

Run `python scripts/verify.py` after acquisition, frontend build/unit tests, and browser workflows after relevant UI changes. PostgreSQL/dbt changes also require dbt build against PostgreSQL. Record actual results and limitations rather than passing over skipped integration tests. Update the dictionary and requirements traceability when behavior changes.

Generated documents must reconcile to `case-study/evidence.json`; refresh provenance with the data snapshot. Keep screenshots free of private user information. The delivered project was developed with AI assistance; maintain transparent attribution and have a human review analytical claims before public release or interviews.
