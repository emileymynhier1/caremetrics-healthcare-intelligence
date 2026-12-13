# Data, standards and third-party notices

CareMetrics original code is distributed under the [MIT license](LICENSE). That license does not replace licenses for dependencies, source data, standards, trademarks or terminology. The project does not claim endorsement by CMS, any hospital, HL7 or a terminology steward.

## CMS hospital aggregates

The source manifest identifies public CMS Provider Data Catalog distributions, release/retrieval dates, source URLs and checksums. Derived extracts preserve facility identifiers, source rows and non-reporting text. Public availability does not make every referenced specification or third-party code set public domain. See [CMS data](https://data.cms.gov/provider-data/) and the terms and notices associated with each linked resource. No hospital logo, internal system, patient record or employer-owned artifact is distributed.

## HL7 FHIR

The demonstration references the HL7® FHIR® R4 standard, version 4.0.1. Copyright © 2011+ HL7. The R4 specification is available under CC0, with separate trademark and third-party-content conditions described in the [FHIR license and legal terms](https://hl7.org/fhir/R4/license.html). HL7 and FHIR are registered trademarks of Health Level Seven International; their use here does not constitute endorsement. The original synthetic fixtures and bounded validator are not a replacement specification or a full conformance implementation. The HL7 v2 specification is not redistributed.

## LOINC

The synthetic message references code 8310-5, Body temperature, as shown on the [LOINC term page](https://loinc.org/8310-5/). No full LOINC table, ontology or manual is bundled. This notice accompanies the limited terminology content used in the fixture and code.

> This material contains content from LOINC (http://loinc.org). LOINC is copyright © Regenstrief Institute, Inc. and the Logical Observation Identifiers Names and Codes (LOINC) Committee and is available at no cost under the license at http://loinc.org/license. LOINC® is a registered United States trademark of Regenstrief Institute, Inc.

See the [LOINC license](https://loinc.org/license/), updated August 6, 2026. CareMetrics does not modify the code's meaning, create an alternative terminology or reproduce complete documentation. A full release version is not claimed for this single publicly referenced term.

## UCUM

The Unified Code for Units of Measure is copyright © Regenstrief Institute, Inc. All rights reserved. The fixture references `Cel` for degree Celsius without changing its meaning or shipping a full specification. [UCUM Copyright Notice and License](https://ucum.org/license), version 1.2, December 2026, includes its license conditions and disclaimer of warranties. This repository does not extend those rights or make a warranty on the terminology steward's behalf.

## Other terminology and software

SNOMED CT, CPT and ICD code databases are not bundled. Any future use needs review of the specific national edition/version and applicable rights; the FHIR specification does not grant rights to third-party terminology.

Dependency versions are recorded in Python requirement files and the npm lockfile. Preserve their own license files when redistributing installed packages. React, FastAPI, SQLAlchemy, TypeScript, Vite, Recharts, Lucide, ReportLab, dbt and supporting packages retain their upstream licenses. The optional artifact builders depend on an external authoring runtime which is not vendored or relicensed here. No proprietary authoring library is included in the application runtime.

## Dependency metadata inventory

The [declared-license inventory](reports/dependency-license-inventory.json) records 48 application Python packages and 299 npm lockfile entries. It is a metadata review, not legal verification of ownership or redistribution rights. Preserve each dependency’s applicable license/notice when redistributing it; the project MIT license does not replace third-party terms.
