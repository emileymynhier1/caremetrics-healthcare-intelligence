# Maintaining CareMetrics

The release unit is one reviewed CMS snapshot plus two isolated synthetic examples. Keep raw distributions and running databases outside source control. Keep a dated copy of the approved manifest, immutable CSVs, release artifacts and verification results. A new CMS publication does not automatically authorize an analytical change.

## Run locally

From the repository root use Python 3.12 and Node 22. On macOS or Linux run the following in a terminal. Use separate terminals for the API and UI.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m etl.download
python -m etl.pipeline
uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

```sh
cd frontend
npm ci --legacy-peer-deps
npm run dev
```

Open [the full UI](http://127.0.0.1:5173) and [API docs](http://127.0.0.1:8000/docs). For only the public experience, use `npm run dev:public` from `frontend` on port 5174. No data download or API is needed for that preview. SQLite defaults to `data/processed/caremetrics.db`. For PostgreSQL set `DATABASE_URL` with the `postgresql+psycopg` driver and matching PG variables in [the dbt profile](dbt/profiles.yml). Never point a rehearsal at a shared database.

## Review a new CMS release

1. Start from a clean, committed revision. Restore the pinned raw files or run `python -m etl.download`. A changed digest, changed headers, incomplete catalog or count mismatch must stop the load. If a pinned URL has retired, recover that exact CSV and verify its SHA-256 against [provenance](provenance/manifest.json). Do not relabel new bytes as old evidence.
2. Run `python -m etl.download --refresh`. This requests the current catalog and writes a new `work/refresh-*` directory. Review `changes.json`, the proposed `etl/sources.json` and `provenance/manifest.json` there. Check new, retired or renamed measures, fiscal years, dates, column changes, release lag, changed URLs and all row deltas. The period inventory uses raw source names for programs. A failed run can leave partial files. Require the completed `data/processed/manifest.json` before testing.
3. Rehearse **inside the new candidate only**. Set `review` to the exact directory printed in step 2. The following copies the committed source without overwriting staged manifests. Run on a clean machine or shell with no external database credentials configured.

```sh
test -f "$review/data/processed/manifest.json" && git archive HEAD . ':(exclude)etl/sources.json' ':(exclude)provenance/manifest.json' | tar -x -k -C "$review"
cd "$review"
unset DATABASE_URL
python -m etl.pipeline
python scripts/verify.py
python scripts/verify_sql_library.py
```

4. Compare `reports/reconciliation.json`, `data/processed/validation-summary.json`, `reports/sql-library-verification.json`, directory conflicts and null/zero counts with the prior release. Inspect both source and rule before changing an assertion. A change in code, question wording, eligibility, risk adjustment, period overlap, hospital identity or benchmark method requires a documented comparability decision. Use a fresh database when the facility directory changes. Incremental runs retain historical evidence and are unsuitable for exporting a mixed-release snapshot.
5. After review, promote only the approved catalog, manifest, reviewed code and derived artifacts in a normal change. Retain the previous raw archive separately. Rebuild in a fresh environment from the new pins. Update the snapshot date, narrative, fixed KPI periods, count assertions, report text and any impacted captions. Repeat every gate below. Review the resulting Git diff. Publishing remains a separate decision.

## Change a calculation or filter

- **New measure** — check its official definition, source column, scale, range, desirable direction, periods and adjustment. Register only reviewed IDs in `etl/registry.py`. Add interpretation and source links in `etl/measure_catalog.py`. Check `etl/contracts.py`, `etl/pipeline.py` and the independent projection in `etl/reconcile.py`. Test numeric zero, suppression, malformed inputs, duplicates, absent periods and unavailable benchmarks in `tests/`. Use a fresh database because an identical snapshot ID is skipped.
- **Benchmarks** — trace `sql/analytics.sql`, `backend/analytics.py`, `dbt/models/peer_benchmarks.sql`, `frontend/src/public/data.ts` and `bi/measures.dax`. Preserve geography, measure, period and source version. Keep official values separate from numeric-only facility statistics. Test both inclusion and exclusion of the selected CCN, ties, all-null groups and no reference.
- **Hospital filters** — use the versioned profile in `backend/db.py` and `sql/analytics.sql`. Update `scripts/build_public_snapshot.py`, `frontend/src/public/types.ts`, `data.ts` and `Comparison.tsx` in that directory. Extend the `/api/hospitals` handler in `backend/main.py` and the corresponding local UI if both surfaces support it. Bind SQL values and allowlist field names. Test missing or disputed profile fields and reset behavior.
- **Investigate a failure** — begin with dataset ID, snapshot hash and source record number (header is 1). Inspect `fact_data_quality`, raw payload and directory release before resolving a mismatch. Compare the distribution with its manifest and check `etl/profile_reviews.json`. Preserve suppressed data as null and true zeros as numeric. Local dispositions never change raw values. A checksum failure, changed denominator or unexplained cohort change blocks publication.

## Rebuild and verify

Use a disposable checkout and test database. Integration and browser tests perform local writes. Run from the root with the environment activated.

```sh
python scripts/verify.py
python scripts/verify_sql_library.py
python -m scripts.build_operational_case
python -m scripts.build_interop_evidence
python -m scripts.build_case_study
python -m scripts.build_operational_report
python bi/build_import.py
python bi/build_import.py --check
```

The case builder also writes the five sample PDFs and CSV extracts. Rebuild affected native Office artifacts using [the separate authoring instructions](scripts/artifacts/README.md). If that authoring runtime is unavailable, retain only independently reconciled existing files. Follow [Windows acceptance](bi/README.md) for Power BI. Check PDF links, page breaks, deck notes and workbook formulas before the following steps.

```sh
python scripts/verify_artifacts.py
python scripts/build_public_snapshot.py
python scripts/verify_public_snapshot.py
python scripts/verify_release_data.py
python scripts/verify_document_links.py
python scripts/scan_secrets.py
git diff --check
```

Check the original committed snapshot **before** regenerating it, too. Confirm only the named assets in `scripts/verify_public_snapshot.py` appear. Inspect the final archive, document metadata and built JavaScript. Keep generated raw test logs in ignored `work/checks`. The committed evidence under `reports` is a reviewed record and must be refreshed deliberately.

For PostgreSQL install `requirements-dbt-lock.txt` in the project environment, configure both connection sets, then run `python -m etl.pipeline` followed by `dbt build --project-dir dbt --profiles-dir dbt` twice in succession. The second load must leave dependent views usable. Compare counts and plans with [the query notes](sql/library/README.md).

In `frontend` run `npm audit`, `npm run build`, `npm test` and `npx playwright install chromium`. With the API and normal Vite server active, run `npm run e2e`. Build the static version with `GITHUB_PAGES=true npm run build:public`, then `GITHUB_PAGES=true npm run preview:public`. In a second terminal run the command below.

```sh
PUBLIC_DEMO_URL=http://127.0.0.1:4174/caremetrics-healthcare-intelligence/ npx playwright test --config playwright.public.config.ts
```

If the UI is blank check the base path, default ports, browser console, manifest schema and payload digests. Retry after a completed deployment. A mixed asset set should fail visibly. For an unavailable database verify the URL, migrations and the existence of `analytics_performance`. For BI header errors compare the extract to the generated M contract before changing a type.

## Deploy and recover

Review the explicit file list, proposed version, checksums, tests and data decisions. After approval, merge a normal change to `main`. [The workflow](.github/workflows/verify.yml) gates GitHub Pages on both verification jobs. Verify the live URL including direct hash routes, report downloads, small screens and console in a clean context. Tag the exact verified commit, publish the reviewed release assets with SHA-256 sums, then re-download and compare the bytes and source archives. Keep authorization and secrets outside the repository.

If the deploy fails, leave the last successful deployment serving. If an incorrect snapshot was deployed, revert the offending change in a reviewed forward commit, redeploy and retest. Preserve tags. Stop writers before backup or restore. Use SQLite's backup API for a consistent copy and verify `PRAGMA integrity_check` plus `PRAGMA foreign_key_check` in an isolated restore. For PostgreSQL use `pg_dump -Fc` and restore with `pg_restore` into a **new** database. Confirm counts, run the dbt build, reconcile and switch only after verification. Retain the original until recovery is confirmed. Revisit dependencies, source cadence and link accessibility at each release.
