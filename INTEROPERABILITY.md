# Synthetic interoperability demonstration

CareMetrics includes an executable, bounded HL7-to-FHIR pipeline and a separate FHIR collection validator. Neither connects to an EHR or processes real patient records. The public demo displays actual fixture-run outputs labeled as precomputed evidence. It does not claim to run a live integration server.

## Executable message flow

```mermaid
flowchart LR
  A[Bundled synthetic ORU R01] --> B[Field and terminology checks]
  B --> C[Patient, Encounter, Observation]
  C --> D[Scoped FHIR R4 validation]
  D --> E[(Separate synthetic SQLite)]
  E --> F[Linked-record and unit coverage analytics]
  B --> X[Exception with message hash]
  D --> X
```

The [transformer](backend/interop_demo.py) accepts exactly one MSH, PID, PV1, OBR and OBX, standard delimiters, HL7 v2.5.1, an ORU^R01 message type, a synthetic sender and test processing flag. Identifiers use the `synthetic-` prefix and a dedicated namespace. Unsupported populated demographic fields are rejected.

| Source field | Extracted FHIR field | Stored representation |
|---|---|---|
| MSH-10 control ID | Observation ID derives from control ID | Message ID, SHA-256 and original message |
| PID-3 identifier | Patient.id and identifier | Person ID and namespace |
| PV1-19 visit ID | Encounter.id and subject reference | Visit ID and person foreign key |
| PV1-2 class I | Encounter.class IMP | Synthetic inpatient class |
| OBX-3 code | Observation.code: LOINC 8310-5 | Code system and code |
| OBX-5 numeric value | valueQuantity.value | Finite numeric value |
| OBX-6 unit | UCUM Cel, degree Celsius | Unit system and code |
| OBX-11 final status | Observation.status final | Validated before insertion |
| OBX-14 time | effectiveDateTime with UTC offset | ISO timestamp |

The output is an **extracted-resource collection Bundle**, not an HL7 message Bundle with MessageHeader or comprehensive conversion. It maps one temperature observation only, with no clinical interpretation.

## Storage and failure behavior

The target is `data/processed/synthetic-interop.db`. The processor refuses the CMS database path. Foreign keys link observations to message, person and visit records. Accepted inserts occur in one transaction. An invalid message rolls back before its exception is recorded in the isolated store.

Identical control ID and content hash returns a replay result without additional records. A control ID with different content is rejected. A visit cannot silently change its associated patient. No synthetic resource enters CMS dimensions, clinical facts or peer populations. Analytics count linked observations and coded-unit coverage, not outcomes.

[Fixture evidence](interoperability/fixture-evidence.json) and [verification](reports/interoperability-verification.json) cover valid insertion, unsupported units, impossible dates and conflicting replay. [Tests](tests/test_interop_storage.py) cover rollback, typed references and safe replay.

```sh
python -m backend.interop_demo
python -m scripts.build_interop_evidence
pytest tests/test_interop_storage.py -q
```

The local API `POST /api/interop/run` accepts only a named bundled fixture: `valid`, `invalid_unit`, `invalid_timestamp` or `conflicting_replay`, under the existing write-role guard. Run the valid fixture before demonstrating its conflicting replay. There is no arbitrary HL7 upload endpoint. The public static demo has no write API.

## Separate FHIR collection validator

The original lab accepts a FHIR R4 collection Bundle containing Patient, Encounter, Observation, Measure and MeasureReport examples. All IDs begin `synthetic-` and every resource carries a SYNTHETIC metadata tag. No real names, dates of birth, identifiers or patient records are used.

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

To demonstrate the failure path, remove the Observation subject or replace its reference with a nonexistent synthetic ID. Successful mapping has five records and leaves the CMS analytical counts unchanged. The collection validator returns mappings in memory, separate from the persistent HL7 pipeline. Use the supplied synthetic sample only.

## Standards and terminology

The tiny fixture references [LOINC 8310-5](https://loinc.org/8310-5/) and [UCUM](https://ucum.org/ucum). It does not redistribute a full terminology database. LOINC and UCUM are licensed works, not public-domain datasets. See the [LOINC license](https://loinc.org/license/), [UCUM license](https://ucum.org/license), and [third-party notices](THIRD_PARTY_NOTICES.md). SNOMED CT and CPT content is not bundled. Review the relevant version, rights and implementation rules before adding or distributing terminology.

## Validation boundary in the hardening pass

The local fixture runner checks field positions, the synthetic namespace, receiver, test processing ID, order and single-result identifiers. Both timestamps require seconds and a numeric offset. The generated Observation ID must fit the resource ID limit including its suffix. Quantity mapping supports the supplied LOINC temperature and Celsius pair only. The structural checker rejects malformed local links and conflicting subjects. An identical message is idempotent. A different payload with the same control ID records a separate exception. The conflicting example first processes the valid fixture to establish a baseline, even on a fresh store.

This demonstration only accepts a subset of [R4 data types](https://hl7.org/fhir/R4/datatypes.html) and [Observation](https://hl7.org/fhir/R4/observation.html). It has no message transport, clinical acknowledgment, terminology server, patient matching service or production interface engine. The public version displays recorded fixture results.
