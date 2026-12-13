# Source and methodology catalog

CareMetrics uses publicly available hospital aggregates and separately generated synthetic fixtures. The source snapshot records exact distribution URLs, retrieval timestamps, released dates, row counts and SHA-256 values in [the manifest](provenance/manifest.json). This catalog identifies method and standards references reviewed on December 13, 2026. Source access labels distinguish full-page review from indexed official excerpts.

## Methodology and standards references

### Hospital Downloadable Database Dictionary
[CMS](https://data.cms.gov/provider-data/sites/default/files/data_dictionaries/hospital/HOSPITAL_Data_Dictionary.pdf)

Use: Field definitions; directory ownership and emergency-service attributes; preserving CCN text
Version/date: October 2026. Access evidence: official search excerpt.
Limit: Match dictionary to loaded release.

### Patient-mix Coefficients for October 2026 Publicly Reported HCAHPS Results
[CMS HCAHPS](https://hcahpsonline.org/globalassets/hcahps/mode-patient-mix-adjustment/october_2026_pma_web_document.pdf)

Use: Public results adjusted for mode and patient mix; Planned Stay added for 2025 discharges
Version/date: Posted 2026-08-20; 2025 discharges. Access evidence: opened PDF.
Limit: Do not apply the current model retrospectively or locally re-adjust published scores.

### Mode and Patient-Mix Adjustment
[CMS HCAHPS](https://www.hcahpsonline.org/en/mode--patient-mix-adj/)

Use: Current and previous adjustment documents; January–December 2025 measurement dates
Version/date: October 2026 public release. Access evidence: official search excerpt.
Limit: Public reference materials, not certification.

### Hospital Readmissions Reduction Program dataset
[CMS](https://data.cms.gov/provider-data/dataset/9n3s-kdb3)

Use: ERR predicted/expected definition and condition families
Version/date: None. Access evidence: official search excerpt; direct open is JavaScript shell.
Limit: Preserve fiscal year and source fields; do not confuse ERR with RSRR.

### Hospital Readmissions Reduction Program FY2027 Fact Sheet
[CMS](https://www.cms.gov/files/document/hospital-readmissions-reduction-program-fiscal-year-2027-fact-sheet-updated-11-23-2026.pdf)

Use: ERR; dual-eligible peer groups; addition of Medicare Advantage data; two-year period
Version/date: FY2027. Access evidence: opened PDF.
Limit: FY2027 methods do not automatically describe FY2026 data.

### Guide to the 2022 Baseline Standardized Infection Ratios
[CDC NHSN](https://www.cdc.gov/nhsn/2022rebaseline/sir-guide.pdf)

Use: Observed/predicted ratio; risk models; predicted minimum 1; baseline incompatibility; published inference
Version/date: Updated January 2026. Access evidence: opened PDF and targeted finds.
Limit: Do not infer that a CMS snapshot uses the 2022 baseline merely from this guide.

### FAQs about HAI Progress Report
[CDC](https://www.cdc.gov/healthcare-associated-infections/php/data/progress-report-faqs.html)

Use: NHSN context and SIR interpretation
Version/date: 2026-07-15. Access evidence: opened page.
Limit: A national report is not an automatically interchangeable CMS benchmark.

### Hospital-Acquired Condition Reduction Program dataset
[CMS](https://data.cms.gov/provider-data/dataset/yq43-i98g)

Use: Separate PSI-90, SIR, Winsorized z-score, Total HAC Score, fiscal year, and payment fields
Version/date: None. Access evidence: official search excerpt; direct open is JavaScript shell.
Limit: Do not derive payment decisions from a local cohort.

### Hospitals: Linking quality to payment
[CMS](https://data.cms.gov/provider-data/topics/hospitals/linking-quality-to-payment)

Use: HAC equal weighting of available measure scores; HRRP and VBP context
Version/date: None. Access evidence: official search excerpt.
Limit: Program rules and time windows vary by fiscal year.

### Hospital VBP performance scoring
[CMS QualityNet](https://qualitynet.cms.gov/inpatient/hvbp/performance)

Use: Achievement/improvement scoring and program-specific performance method
Version/date: None. Access evidence: official search excerpt; direct open yielded no text.
Limit: This research does not reproduce CMS TPS calculations.

### FY2026 IPPS/LTCH PPS final rule
[CMS / Federal Register](https://public-inspection.federalregister.gov/2025-14681.pdf)

Use: Removal of Hospital VBP Health Equity Adjustment effective FY2026
Version/date: 2025 final rule for FY2026. Access evidence: official search excerpt.
Limit: Older CFR editions describing a 110-point cap can be superseded.

### Hospital General Information
[CMS](https://data.cms.gov/provider-data/dataset/xubh-q36u)

Use: Ownership, emergency services, hospital type, geography and birthing designation
Version/date: None. Access evidence: official search excerpt and local CSV header.
Limit: Not a patient case-mix model; does not establish teaching status or bed size.

### ORU_R01 to Bundle Map
[HL7 International](https://www.hl7.org/fhir/uv/v2mappings/ConceptMap-message-oru-r01-to-bundle.html)

Use: Full ORU mapping includes message Bundle and MessageHeader
Version/date: v1.0.0 STU1; R4 based. Access evidence: opened page.
Limit: Map is experimental/informative; a collection of extracted resources is not full ORU conformance.

### PID to Patient Map
[HL7 International](https://www.hl7.org/fhir/uv/v2mappings/ConceptMap-segment-pid-to-patient.html)

Use: Patient identifiers and segment mapping
Version/date: v1.0.0 STU1. Access evidence: opened page.
Limit: Namespace and application profile still require explicit decisions.

### PV1 to Encounter Map
[HL7 International](https://www.hl7.org/fhir/uv/v2mappings/ConceptMap-segment-pv1-to-encounter.html)

Use: Encounter identifier/class mapping
Version/date: v1.0.0 STU1. Access evidence: opened page.
Limit: Do not blindly equate every v2 class/status with FHIR values.

### OBX to Observation Map
[HL7 International](https://www.hl7.org/fhir/uv/v2mappings/ConceptMap-segment-obx-to-observation.html)

Use: Value datatype, quantity units, status and effective-time mapping
Version/date: v1.0.0 STU1. Access evidence: opened page and targeted finds.
Limit: Document supported datatypes and explicit rejection behavior.

### FHIR R4 Observation detailed definitions
[HL7 International](https://hl7.org/fhir/R4/observation-definitions.html)

Use: Observation semantics and value/dataAbsentReason invariant
Version/date: FHIR 4.0.1. Access evidence: opened page.
Limit: Subset checks are not full profile/terminology validation.

### LOINC License
[Regenstrief Institute](https://loinc.org/license)

Use: Free licensed commercial/noncommercial use; conditions and third-party notices
Version/date: Official search page last updated 2026-08-06. Access evidence: official search excerpt.
Limit: Not public domain; review the exact distributed subset and applicable notices.

### UCUM Copyright Notice and License
[Regenstrief Institute](https://ucum.org/license)

Use: No-charge license with attribution and standard-integrity conditions
Version/date: Version 1.1 June 2024. Access evidence: official search excerpt.
Limit: Do not modify meanings or claim all units are validated.

### Licensing SNOMED CT
[US National Library of Medicine](https://www.nlm.nih.gov/healthit/snomedct/snomed_licensing.html)

Use: Affiliate license; no fees in member territories; redistribution/nonmember caveats
Version/date: None. Access evidence: official search excerpt.
Limit: Avoid bundling SNOMED release content without applicable license.

### ICD-10-CM files
[CDC NCHS](https://www.cdc.gov/nchs/icd/icd-10-cm/files.html)

Use: Official downloadable files with date-specific releases
Version/date: FY2027 available at research date. Access evidence: official search excerpt.
Limit: Do not generalize public availability to every ICD-related derivative or commercial description.

### CPT licensing frequently asked questions
[American Medical Association](https://www.ama-assn.org/practice-management/cpt/cpt-licensing-frequently-asked-questions-faqs)

Use: CPT-containing electronic products require appropriate licensing
Version/date: 2026 page. Access evidence: official search excerpt.
Limit: Do not bundle CPT codes/descriptions without license.

### Summary of the HIPAA Security Rule
[HHS Office for Civil Rights](https://www.hhs.gov/hipaa/for-professionals/security/laws-regulations/index.html)

Use: Administrative, physical and technical safeguards; applicability; proposed-rule distinction
Version/date: Effective-rule summary as accessed. Access evidence: opened page.
Limit: Educational control mapping is not a compliance determination.

### Guidance on Risk Analysis Requirements under the HIPAA Security Rule
[HHS Office for Civil Rights](https://www.hhs.gov/hipaa/for-professionals/security/guidance/final-guidance-risk-analysis/index.html)

Use: Systematic assessment of risks to confidentiality, integrity and availability of ePHI
Version/date: None. Access evidence: official search excerpt.
Limit: No organizational risk assessment performed by this project.

### MLN Web-Based Training
[CMS](https://www.cms.gov/training-education/medicare-learning-networkr-mln/resources-training/mln-web-based-training)

Use: Self-paced training; no CMS CE credits for WBT courses
Version/date: None. Access evidence: opened page and targeted finds.
Limit: Free training is not a professional credential; verify individual course access.

### Microsoft Learn FAQ
[Microsoft](https://learn.microsoft.com/en-us/training/support/faq)

Use: Learn training free; profile optional for reading and useful for progress tracking
Version/date: None. Access evidence: official search excerpt.
Limit: Certification exam, product subscription and some exercise resources may have separate costs.

### Prepare data for analysis with Power BI
[Microsoft](https://learn.microsoft.com/en-us/training/paths/prepare-data-power-bi/)

Use: Power Query preparation, cleaning and data-source connections
Version/date: None. Access evidence: official search excerpt of en-gb equivalent.
Limit: Training access is distinct from software/platform availability.

### Query relational data in Azure
[Microsoft](https://learn.microsoft.com/en-us/training/modules/query-relational-data/)

Use: Beginner SQL query module; no prerequisites listed
Version/date: None. Access evidence: official search excerpt.
Limit: Sign-in for profile assessment; Azure exercises may require resources.

### Toolkit for Using the AHRQ Quality Indicators
[AHRQ](https://www.ahrq.gov/patient-safety/settings/hospital/resource/qitool/index.html)

Use: Free hospital quality-improvement toolkit and improvement process
Version/date: None. Access evidence: official search excerpt.
Limit: A plan is not evidence of intervention effectiveness.

### FHIR R4 specification
[HL7 International](https://hl7.org/fhir/R4/)

Use: Public specification for learning
Version/date: FHIR 4.0.1. Access evidence: linked by opened official R4 Observation page.
Limit: Do not claim free formal HL7 certification or course completion.

## Reproducible local evidence

[Clinical evidence](case-study/evidence.json), [SQL results](reports/sql-library-verification.json), [operational scenario](operational-case/evidence.json), [interoperability fixtures](interoperability/fixture-evidence.json) and [artifact reconciliation](reports/artifact-verification.json) report executed work. External sources supply definitions and context, not independent endorsement of this implementation.

## Data and licensing boundaries

No private patient records or internal organizational data are included. CMS source aggregates are kept separate from synthetic examples. LOINC/UCUM and software dependencies retain their own license conditions; see [third-party notices](THIRD_PARTY_NOTICES.md).
