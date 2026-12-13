# Synthetic interoperability demonstration

The lab accepts a FHIR R4 collection Bundle containing Patient, Encounter, Observation, Measure and MeasureReport examples. All IDs begin `synthetic-` and every resource carries a SYNTHETIC metadata tag. No real names, dates of birth, identifiers or patient records are used.

`GET /api/fhir/sample` returns the example. `POST /api/fhir/validate` accepts JSON, checks the scoped schema and returns `valid`, `errors`, `mapped` and a limitation statement. Executive role cannot submit; the other demonstration roles may. Unknown types, malformed resource objects, duplicate identities, broken subject/encounter references and missing required fields are rejected. An empty collection is rejected. JSON body size is bounded at 100 KB.

| FHIR resource | Required demonstration fields | In-memory mapping |
|---|---|---|
|Patient|resourceType, id, meta|demo_person|
|Encounter|base fields, status, class, subject|demo_visit|
|Observation|base fields, status, code, subject|demo_observation|
|Measure|base fields, status, url|demo_definition|
|MeasureReport|base fields, status, type, measure, period|demo_result|

Mappings always include `cms_link: null`; they never enter CMS tables. MeasureReport status/type checks follow the R4 allowed sets and data-collection reports cannot contain scores. The synthetic measure is not a CMS measure. Mapping is a structural example, not actual population-measure evaluation.

Validation is intentionally limited. It does not implement the full HL7 schema, profiles, terminology bindings, canonical resolution, CQL, authorization between clinical systems or every R4 invariant. It is not a FHIR server, certified interface or Epic integration. See [HL7 R4](https://hl7.org/fhir/R4/) and [MeasureReport](https://hl7.org/fhir/R4/measurereport.html).

To demonstrate the failure path, remove the Observation subject or replace its reference with a nonexistent synthetic ID. Successful mapping has five records and leaves the CMS analytical counts unchanged. Use the supplied synthetic sample only.
