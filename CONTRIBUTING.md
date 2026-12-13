# Contributing

CareMetrics welcomes focused improvements to data correctness, reproducibility, accessibility and clear interpretation. Open an issue describing the problem, relevant source release and a reproducible example before proposing a large scope change. Keep changes small enough to review.

Use Python 3.12 and Node 22. Run the checks relevant to a change: Python tests and raw-source reconciliation for ingestion/analytics; TypeScript, Vitest and Playwright for interface changes; saved-value reconciliation and rendered review for reports. See [engineering verification](ENGINEERING_VERIFICATION.md).

Preserve original source bytes, CCN text, null-versus-zero semantics, units and observation periods. New measures need an explicit adapter contract, methodology reference, missingness handling and tests. New peer filters need a stated denominator and source-quality policy. Never infer clinical case-mix equivalence from directory fields.

Use only public aggregates or clearly isolated synthetic fixtures. Do not submit patient records, credentials, private correspondence or proprietary systems material. Avoid unsupported affiliation, adoption, certification, causality or outcome claims. See [security](SECURITY.md) and [third-party notices](THIRD_PARTY_NOTICES.md).

Document AI assistance and independently review the resulting code, source claims and calculations. Screenshots must reflect the actual application. Public documentation should explain the product, its methods, evidence and limitations.
