# Directory characteristics require source review

Reviewed December 13, 2026. Hospital identity is anchored to CMS Certification Number and independently reviewed facility name/address where a case study uses a system label. System membership and the CMS directory's ownership classification are separate concepts.

Two conflicts were found while reviewing the loaded CMS General Information distribution (`xubh-q36u`). The source bytes and SHA-256 remain unchanged.

| CCN | CMS directory field | Conflicting official evidence | Application treatment |
|---|---|---|---|
|050133, Adventist Health and Rideout|Ownership: Government - Federal|The hospital describes itself as not-for-profit on its [About us](https://www.adventisthealth.org/rideout/about-us/) and [history](https://www.adventisthealth.org/rideout/about-us/history/) pages.|Display an unresolved source discrepancy. Exclude this facility whenever an ownership filter is active; retain it in unfiltered descriptive comparisons.|
|050335, Adventist Health Sonora|Emergency Services: No|The official [medical-center page](https://www.adventisthealth.org/sonora/locations/adventist-health-sonora-medical-center-4401/) lists 24-hour emergency care at the matching address; see also [emergency care](https://www.adventisthealth.org/sonora/services/emergency-care/).|Display an unresolved source discrepancy. Exclude this facility whenever an emergency-services filter is active; retain it in unfiltered descriptive comparisons.|

These are manually researched **directory review findings**, separate from the 275 automated fact-quarantine rows. They do not imply that a clinical measure value is incorrect, identify why the discrepancy occurred, or establish which historical directory field should be substituted. No hospital or CMS contact has been made. External pages describe their own current scope and may not match the directory's reference date.

The public snapshot carries the review, original field value, source directory row/snapshot and external citations. A review applies only while the loaded value equals the documented disputed value. Revisit it after a source refresh. The other 334 California facility profiles have not all been independently corroborated; absence of a flag is not certification of accuracy.

Suggested reconciliation: verify CCN/address/campus scope, inspect directory release timing and definitions, compare a newer official record, document a steward's disposition, and retain both versions. Never silently overwrite a source attribute from a hospital-name inference.
