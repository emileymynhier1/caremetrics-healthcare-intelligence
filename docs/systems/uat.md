# Acceptance testing and defect evidence

This is maintainer-executed acceptance verification using automated browser scenarios and data/API checks. It is not clinical stakeholder sign-off. The final release counts and limitations are recorded in [engineering verification](../../ENGINEERING_VERIFICATION.md).

## Execution procedure

1. Acquire the pinned sources, run ingestion and `python scripts/verify.py` against the local database. Tests use disposable copies for mutations.
2. Start FastAPI on loopback port 8000 and the local frontend on 5173; run `npm run e2e` from `frontend`.
3. Start `npm run dev:public` on 5174; run `npx playwright test --config playwright.public.config.ts`.
4. Review JSON/JUnit results and screenshots. A failed critical requirement prevents deployment. A test runner exit code is necessary but does not replace reviewing the asserted behavior.

| Acceptance scenario | Requirement | Test and execution artifact | Expected result |
|---|---|---|---|
| Choose Sonora | FR01 | Public: `landing shows verified scope and opens a read-only workspace`; reports/public-playwright-results.json | 336 options, 19.6 HF, no API or writes |
| Compare Rideout HF | FR02, FR06 | Public: `clinical comparisons reconcile and disputed profile filters are disclosed` | 21.41, n=273 then 272, disputed ownership excluded |
| Missing period | FR03, FR05 | Public: `patient experience exposes adjustment and a missing period never becomes zero` | Adjustment shown, FY2026 unsupported row has no value |
| Trace rejected row | FR04, FR07 | Public governance test; local `governance record exposes failed rule and original fields` | Original fields and failing rule visible |
| Propose review | FR08, FR10 | Public nine-step test; local `quality improvement persists a proposed PDSA workflow` | Public session resets; local persists after reload |
| Download reports | FR09 | Both browser report tests; tests/test_integration.py PDF/CSV/XLSX checks | Readable PDFs, correctly scoped records |
| Synthetic interface failures | FR11 | tests/test_interop_storage.py; public fixture-selection test | Atomic rejection; replay does not duplicate observation |
| Operational denominator | FR12 | tests/test_operational_case.py; public operational scenario | 414 night wait observations, 21/435 LWBS |
| Public boundary | NFR01 | Public landing / interface network assertions; snapshot builder allowlist | No backend mutation surface |
| Reconciliation and replay | NFR02 | scripts/verify.py; reports/reconciliation.json | 213,857 original facts and 1,496 references reconcile; repeat counts unchanged |
| Corruption and denied write | NFR03 | Public checksum-corruption test; local permission tests | Error/retry state; executive POST rejected |
| Mobile and keyboard | NFR04 | Public/local mobile tests | 390px width; dialog accessible by keyboard |

Public and local browser logs describe actual automated checks, not human approval. Source inspection, PDFs, workbook sheets and presentation slides also receive visual review; these artifacts are independently reconciled by `scripts/verify_artifacts.py`.

## Defect tracking examples

| ID | Severity | Reproduction / impact | Correction | Regression evidence / state |
|---|---|---|---|---|
| D01 | High | A retained source could bypass fresh header/hash validation | Preflight all distributions before transaction | Source-contract tests and full source reconciliation; fixed |
| D02 | High | Period ordering alone could imply valid historical change | Disable automatic changes; require explicit comparability review for SPC | No-invented-history and SPC gating tests; fixed |
| D03 | High | Export inherited the API page limit | Iterate all pages for export | Export pagination regression; fixed |
| D04 | Medium | Browser Back could retain a measure from the wrong section | Synchronize valid category selection on hash navigation | Public browser-history regression; fixed |
| D05 | Medium | Slow local filter response could overwrite a newer selection | Abort superseded reads and guard responses | Transport abort checks and browser workflow rerun; fixed |
| D06 | Medium | HCAHPS metadata could be read as raw survey proportions | Catalog explains CMS mode/patient-mix adjustment | Catalog/API inspection and public adjustment check; fixed |
| D07 | Medium | Directory ownership/emergency-service evidence conflicted | Preserve both sources; disclose and conditionally exclude | Directory-filter acceptance case; recorded exception, not silently corrected |

## Remaining verification limits

No real hospital users approved these workflows. No production load test, penetration test, real EHR message exchange or complete WCAG conformance audit occurred. Power BI Desktop and native Microsoft Office interaction are not represented by browser or file-structure tests. Those distinctions must remain visible when extending the system.
