# Product walkthrough

[Open CareMetrics](https://emileymynhier1.github.io/caremetrics-healthcare-intelligence/) and choose **Take the five-minute tour**. Each of the nine steps is directly selectable, and the tour can be closed at any point.

| Time | Step | What to show | Why it matters |
|---|---|---|---|
| 0:00-0:25 | Quality overview | Rideout, CCN 050133; 44 numeric results among 48 supported rows | Defines scope without implying reporting compliance |
| 0:25-0:55 | Clinical measure | Heart-failure readmissions, 22.0%, July 2023-June 2025 | Keeps value, unit and period together |
| 0:55-1:25 | Definition | Risk-standardized outcome, eligible population and source guidance | Prevents reconstructing event counts from adjusted rates |
| 1:25-1:55 | Benchmarks | CMS US 21.3%; calculated CA mean 21.41%, numeric n 273 | Distinguishes official references from an unweighted mean |
| 1:55-2:25 | Patient experience | Adjusted overall rating 57% versus CMS US 72% | Preserves survey-mode/patient-mix adjustment |
| 2:25-3:00 | Source inspection | CSV row, raw value, footnotes, URL and hash | Makes a result traceable |
| 3:00-3:35 | Data governance | Quarantine and the two directory conflicts | Shows how conflicting evidence remains visible |
| 3:35-4:20 | Improvement proposal | Add a hypothesis, simulated role and prospective PDSA plan | Connects interpretation to an explicitly proposed next step |
| 4:20-5:00 | Reporting | Print selected review or download CSV and case artifacts | Carries context and limitations with the result |

The tour's order is a product workflow, not a claim that a hospital performed these activities. Public proposals are session-only and disappear on reload. Use aggregate, non-sensitive text.

## Additional explorations

The operational scenario uses generated ED encounters. Change the arrival shift, inspect the numeric wait denominator and open rejected records. The afternoon pattern is deliberately encoded; it is not a finding about a real hospital.

The interoperability lab displays recorded fixture runs from a synthetic HL7 message through scoped FHIR validation and separate database storage. Choose an invalid unit, impossible timestamp or conflicting replay to see the failure path. The browser is not connected to an EHR.

## Short project introduction

CareMetrics is an independent open-source exploration of hospital quality data and the systems needed to interpret it responsibly. It combines a reproducible CMS pipeline with exact-period comparisons, source inspection, exception investigation and reporting. The clinical case asks focused questions about public aggregates. Separate synthetic operational and interoperability cases demonstrate workflows without using private patient records. The code, calculations and limitations are available for review.

## Suggested 75-second recording

0-10 seconds: landing page and project scope. 10-25: select Rideout and open heart-failure readmissions. 25-40: compare CMS US and the California cohort, then inspect the source. 40-52: show adjusted HCAHPS interpretation. 52-63: inspect a governance exception. 63-75: open reporting and show the clinical and explicitly synthetic operational artifacts. Use real screen capture, readable captions and no invented customer, deployment or outcome claims. The separate recording package contains the exact script and capture evidence.

## Recorded product tour

[Watch the actual 79-second application recording](frontend/public/media/caremetrics-product-tour.mp4). The [recording package](media/README.md) includes screen states, captions and narration text. The video is silent and captioned.
