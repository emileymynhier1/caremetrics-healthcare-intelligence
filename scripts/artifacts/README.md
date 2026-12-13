# Reproducing the workbook and presentation

These builders use the first-party `@oai/artifact-tool` authoring runtime supplied with Codex. They are separate from the web application's Python/npm runtime. The delivered XLSX/PPTX files open without Codex; rebuilding them requires access to the bundled authoring package and presentation skill helpers. No PowerPoint, Excel or Power BI Desktop automation is implied.

First regenerate `case-study/evidence.json` with `python -m scripts.build_case_study`. Make the installed `@oai/artifact-tool` package resolvable to these `.mjs` files (for example, a local `node_modules` symlink to the bundled modules). Set `RUNTIME_NODE_MODULES`, `RUNTIME_PYTHON` and `PRESENTATION_SKILL_DIR` to your installed bundle locations; the finalizer needs absolute paths.

```bash
node --check scripts/artifacts/build_workbook.mjs
node scripts/artifacts/build_workbook.mjs
python scripts/artifacts/add_workbook_links.py .
node --check scripts/artifacts/build_deck.mjs
node scripts/artifacts/build_deck.mjs
node --check scripts/artifacts/finalize_deck.mjs
node scripts/artifacts/finalize_deck.mjs
```

Builders put intermediate previews in ignored `work/artifacts`. The deck finalizer intentionally refuses to replace an existing final file; archive it or choose a new revision path before regenerating. It verifies native chart/table ownership, data references, fonts, geometry and package import, then renders every slide. Chart values are embedded snapshots with source notes, not live links to the companion workbook.

After workbook export, apply the spreadsheet skill's `set_default_font.py --middle` with output print roles for Executive summary, Benchmark calculations and Data quality; input role for Hospital performance; support roles for Data dictionary and Sources. Run the saved-file style and formula checks. The numeric guard on the benchmark formulas enforces the specific requirement that unavailable CMS values remain unavailable. A zero denominator makes the relative gap `n.a.`; a true zero measurement remains numeric.

Every generated sheet and slide must be inspected visually. Reconcile case figures against `case-study/reproduce.sql`. Microsoft Office application-level editing and Power BI execution remain separate verification steps for the owner. The final files were inspected through the authoring runtime and the deck was additionally converted by LibreOffice for review.
