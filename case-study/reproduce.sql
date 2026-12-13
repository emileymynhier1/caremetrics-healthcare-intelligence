-- PostgreSQL or SQLite, after acquisition and ingestion.
-- Same measure and period only. These means are not official CMS rates.
WITH ca AS (
 SELECT measure_id,period_id,AVG(value) AS ca_facility_mean,COUNT(value) AS numeric_n
 FROM analytics_performance WHERE state='CA'
 GROUP BY measure_id,period_id
), latest_official AS (
 SELECT b.*,ROW_NUMBER() OVER (
  PARTITION BY b.measure_id,b.period_id,b.geography ORDER BY s.retrieved_at DESC,b.id
 ) AS rn FROM fact_benchmark b JOIN source_snapshot s ON s.snapshot_id=b.snapshot_id
)
SELECT f.ccn,f.hospital_name,f.measure_id,f.period_label,f.unit,f.direction,
 f.value,us.value AS cms_us,st.value AS cms_ca,ca.ca_facility_mean,ca.numeric_n,
 f.value-us.value AS gap_to_us,
 CASE WHEN us.value IS NULL OR us.value=0 THEN NULL
 ELSE 100.0*(f.value-us.value)/ABS(us.value) END AS relative_gap_percent,
 f.value_status,f.footnote_text,f.snapshot_id,f.source_row
FROM analytics_performance f
JOIN ca ON ca.measure_id=f.measure_id AND ca.period_id=f.period_id
LEFT JOIN latest_official us ON us.measure_id=f.measure_id AND us.period_id=f.period_id AND us.geography='US' AND us.rn=1
LEFT JOIN latest_official st ON st.measure_id=f.measure_id AND st.period_id=f.period_id AND st.geography='CA' AND st.rn=1
WHERE f.ccn IN ('050133','050335','050039','050772')
 AND f.measure_id IN ('READM_30_HF','H_COMP_1_A_P','H_HSP_RATING_9_10','H_RECMND_DY','SEP_1')
ORDER BY f.measure_id,f.ccn;
