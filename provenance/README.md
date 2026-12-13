# Reproducing the source snapshot

The [manifest](manifest.json) records 21 CMS distributions. Each entry identifies the dataset, release, download URL, retrieval time, columns, row count and SHA-256 digest. The [acquisition summary](acquisition.json) covers 1,048,302 raw rows across all files, including reference and metadata rows.

From the repository root, run `python -m etl.download` to acquire the configured distributions. Compare each entry in `data/processed/manifest.json` with its recorded dataset ID and SHA-256 here. A new retrieval timestamp is expected. A changed digest requires review before reproducing the published analysis.

Run `python -m etl.pipeline` and `python scripts/verify.py` to reconcile accepted observations and references. The [verification evidence](../reports/reconciliation.json) records the result. The [browser manifest](../frontend/public/data/manifest.json) covers the much smaller derived files used by the public demo.
