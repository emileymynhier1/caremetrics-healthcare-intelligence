# Data dictionary

Identifiers are strings. Numeric nulls preserve source unavailability/suppression; raw strings and footnotes remain authoritative context.

## Core tables

| Table | Grain / fields | Use |
|---|---|---|
|dim_hospital|ccn PK; name, city, state, address, hospital_type, system, system_evidence, overall_rating|Facility identity and reviewed system subset|
|dim_hospital_profile|ccn + snapshot_id PK, name, state, city, hospital_type, ownership, emergency_services, county, birthing_friendly, source_row|Versioned source attributes before review exclusions|
|current_hospital|One row per CCN from the current directory view|Read directory fields from this view when filtering peers. Review disputed fields before comparing groups.|
|dim_measure|measure_id PK; name, category, unit, direction, definition, methodology_url, minimum, maximum|Explicit semantics and range validation|
|dim_reporting_period|period_id PK; start_date/end_date ISO strings, label|Exact observation window or labeled fiscal program|
|source_snapshot|SHA-derived snapshot_id PK; dataset_id, URL, retrieval/release timestamps, SHA-256, rows, columns_json, relative raw path|Immutable provenance|
|fact_hospital_performance|id PK; ccn,measure_id,period_id,snapshot_id FKs; nullable float value; raw_value,value_status,footnote,footnote_text,comparison,denominator,lower_estimate,higher_estimate,source_row,payload|Facility×measure×period×snapshot|
|fact_benchmark|id PK; measure_id,period_id,snapshot_id FKs; geography,value,raw_value,method,footnote,source_row|Official published state/national reference|
|fact_data_quality|id; snapshot_id,source_row,ccn,measure_id,rule,severity,message,payload,status,resolution|Rule finding; unresolved identities intentionally have no hospital FK|
|quality_initiative|id,ccn,measure_id,period_id,title,baseline,target,owner_role,status,hypothesis,actions_json,cycles_json,timestamps|Local proposed improvement workflow|
|audit_log|id,timestamp,role,action,object_id,detail|Mutations and exports; not tamper-evident|
|report_schedule|id,report_type,cadence,recipient_roles,next_due,status|Local due-file schedule; demonstration Rideout default|
|pipeline_run|id,timestamp,duration_seconds,summary_json|Successful ingestion evidence|

Dates use ISO text for SQLite/PostgreSQL portability. Statistical bounds/sample fields stay as source text because unavailable strings occur. No local confidence interval is invented. `source_row` is the CSV line number including its header at line 1. `payload` preserves the complete original row. Source snapshot IDs are deterministic hashes of dataset ID and CSV checksum, not the raw CSV hash itself.

## Scope and interpretation

Keep each CCN as a six-character string, including leading zeros. The nationwide directory contains 5,435 facilities. A facility enters the analyzed population only when it has a supported fact. The browser snapshot contains 15,534 such rows for 336 California facilities. The [directory review](docs/methods/directory-reconciliation.md) identifies disagreements that affect specific filters.

The [public manifest](frontend/public/data/manifest.json) records the SHA-256 digest and byte count of each browser dataset. Its performance file pairs a column-name array with ordered row arrays. Match fields by column name and keep null distinct from numeric zero. The synthetic operations and interface fixtures never join to facility facts.

## Supported measure registry

Names below are copied from the ingested source metadata. Full definitions/specifications are linked from each record and the workbook. Direction is descriptive favorable direction; no cross-measure composite is produced.

| ID | Published name | Category | Unit | Favorable |
|---|---|---|---|---|
|COMP_HIP_KNEE|Rate of complications for hip/knee replacement patients|Complications|%|lower|
|HAC_TOTAL|Hospital-Acquired Condition Reduction Program Total HAC Score|Hospital-acquired conditions|z-score|lower|
|HAI_1_SIR|Central Line Associated Bloodstream Infection (ICU + select Wards)|Infections|SIR|lower|
|HAI_2_SIR|Catheter Associated Urinary Tract Infections (ICU + select Wards)|Infections|SIR|lower|
|HAI_3_SIR|SSI - Colon Surgery|Infections|SIR|lower|
|HAI_4_SIR|SSI - Abdominal Hysterectomy|Infections|SIR|lower|
|HAI_5_SIR|MRSA Bacteremia|Infections|SIR|lower|
|HAI_6_SIR|Clostridium Difficile (C.Diff)|Infections|SIR|lower|
|MORT_30_AMI|Death rate for heart attack patients|Mortality|%|lower|
|MORT_30_CABG|Death rate for CABG surgery patients|Mortality|%|lower|
|MORT_30_COPD|Death rate for COPD patients|Mortality|%|lower|
|MORT_30_HF|Death rate for heart failure patients|Mortality|%|lower|
|MORT_30_PN|Death rate for pneumonia patients|Mortality|%|lower|
|MORT_30_STK|Death rate for stroke patients|Mortality|%|lower|
|H_CARE_STAY_Y_D_P|Patients who reported that staff "Yes, definitely" worked together with family or caregiver about post-discharge care plans|Patient experience|%|higher|
|H_CLEAN_HSP_A_P|Patients who reported that their room and bathroom were "Always" clean|Patient experience|%|higher|
|H_COMP_1_A_P|Patients who reported that their nurses "Always" communicated well|Patient experience|%|higher|
|H_COMP_2_A_P|Patients who reported that their doctors "Always" communicated well|Patient experience|%|higher|
|H_COMP_3_A_P|Patients who reported that staff "Always" gave them help as soon as they needed it|Patient experience|%|higher|
|H_COMP_5_A_P|Patients who reported that staff "Always" explained about medicines before giving it to them|Patient experience|%|higher|
|H_COMP_6_Y_P|Patients who reported that YES, they were given information about what to do during their recovery at home|Patient experience|%|higher|
|H_COMP_8_A_P|Patients who reported that the area around their room was "Always" quiet at night, and "Yes, definitely" staff helped them to rest and recover|Patient experience|%|higher|
|H_COMP_9_A_P|Patients who reported that staff were "Always" informed about their care and worked well together|Patient experience|%|higher|
|H_HSP_RATING_9_10|Patients who gave their hospital a rating of 9 or 10 on a scale from 0 (lowest) to 10 (highest)|Patient experience|%|higher|
|H_RECMND_DY|Patients who reported YES, they would definitely recommend the hospital|Patient experience|%|higher|
|READM-30-AMI-HRRP|READM-30-AMI-HRRP|Readmission program|ERR|lower|
|READM-30-CABG-HRRP|READM-30-CABG-HRRP|Readmission program|ERR|lower|
|READM-30-COPD-HRRP|READM-30-COPD-HRRP|Readmission program|ERR|lower|
|READM-30-HF-HRRP|READM-30-HF-HRRP|Readmission program|ERR|lower|
|READM-30-HIP-KNEE-HRRP|READM-30-HIP-KNEE-HRRP|Readmission program|ERR|lower|
|READM-30-PN-HRRP|READM-30-PN-HRRP|Readmission program|ERR|lower|
|Hybrid_HWR|Hybrid Hospital-Wide All-Cause Readmission Measure (HWR)|Readmissions|%|lower|
|READM_30_AMI|Acute Myocardial Infarction (AMI) 30-Day Readmission Rate|Readmissions|%|lower|
|READM_30_CABG|Rate of readmission for CABG|Readmissions|%|lower|
|READM_30_COPD|Rate of readmission for chronic obstructive pulmonary disease (COPD) patients|Readmissions|%|lower|
|READM_30_HF|Heart failure (HF) 30-Day Readmission Rate|Readmissions|%|lower|
|READM_30_HIP_KNEE|Rate of readmission after hip/knee replacement|Readmissions|%|lower|
|READM_30_PN|Pneumonia (PN) 30-Day Readmission Rate|Readmissions|%|lower|
|IMM_3|Healthcare workers given influenza vaccination|Timely care|%|higher|
|OP_18a|Average (median) time all patients spent in the emergency department before leaving from the visit, including psychiatric/mental health patients and patients who were transferred to another facility. A lower number of minutes is better|Timely care|minutes|lower|
|OP_18b|Average (median) time patients spent in the emergency department before leaving from the visit, excluding patients transferred to another facility or psychiatric care/mental health patients. A lower number of minutes is better|Timely care|minutes|lower|
|OP_18c|Average (median) time psychiatric/mental health patients spent in the emergency department before leaving from the visit. A lower number of minutes is better|Timely care|minutes|lower|
|OP_18d|Average (median) time patients spent in the emergency department before being transferred to another facility. A lower number of minutes is better|Timely care|minutes|lower|
|OP_22|Left before being seen|Timely care|%|lower|
|OP_23|Head CT results|Timely care|%|higher|
|OP_29|Endoscopy/polyp surveillance: appropriate follow-up interval for normal colonoscopy in average risk patients|Timely care|%|higher|
|SEP_1|Appropriate care for severe sepsis and septic shock|Timely care|%|higher|
|HVBP_TPS|Hospital Value-Based Purchasing Total Performance Score|Value-based purchasing|points|higher|

## Value status

`available`: finite numeric published value. `missing`: blank. `unavailable`: source says not available/N/A. `suppressed`: too few to report or suppression language. `not_applicable`: source explicitly says not applicable. Unrecognized numeric text is quarantined. Program scores can have different scales; HAC total z-scores may be negative. SIR and excess readmission ratio are ratios, not percentages. HVBP TPS is points on a 0–100 scale.
