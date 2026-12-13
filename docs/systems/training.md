# End-user training guide

Allow 15 minutes for a first session. Use only public aggregates or the supplied synthetic examples. You can complete the public exercise without an account.

1. Open the public demo and start the guided tour. Choose Adventist Health and Rideout (050133). Identify the HF readmission value, its July 2023–June 2025 period and the source-published unit.
2. Open clinical quality. Say aloud: “22.0% compared with the official national 21.3%; the 0.7 percentage-point gap is descriptive.” Identify the separate California calculated mean and its numeric sample count.
3. Exclude the selected hospital from peers. Confirm n changes from 273 to 272. Explain why the unweighted facility mean is not a patient-weighted rate.
4. Inspect the source. Find the CSV row, checksum, CMS URL, denominator context and comparison caution. A name match alone is insufficient identity evidence.
5. Select patient experience. Read the adjustment guidance. Select an unsupported period and confirm that absence remains unavailable, not zero.
6. Open data governance. Inspect an unmatched CCN and the original fields. A source-population mismatch is not proof that a hospital submitted an incorrect record.
7. Prepare an improvement proposal. Include the additional internal evidence needed, a hypothetical process test and a balancing measure. This public draft is temporary and is not sent to anyone.
8. Generate the browser report or download the reviewed clinical brief. Confirm the report still carries the period, source and limitations. Save a draft before reloading if needed; the site does not store it.
9. Open the operational case and interface lab. Explain why both use synthetic data and cannot support statements about real emergency-department waits or EHR integration.

## Common recovery paths

| Symptom | Action |
|---|---|
| No row for a period | Choose a supported period; never enter zero manually |
| Cohort has no numeric observations | Remove a restrictive attribute, inspect coverage and document the changed cohort |
| Snapshot integrity error | Retry once; if it persists, report the release/URL and stop interpreting results |
| Public draft disappeared | Expected after reload; create a new session draft or use the local persisted workflow |
| Local write denied | Check the documented demonstration role; this is not a production sign-in system |
| Synthetic message rejected | Read the field-level error and compare the valid fixture; do not weaken validation to force acceptance |

Completion check: independently reproduce one gap, identify one unavailable value, locate one original source row, and explain one claim the data cannot establish. All four are required for this introductory exercise.
