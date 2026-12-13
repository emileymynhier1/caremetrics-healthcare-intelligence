DROP VIEW IF EXISTS analytics_performance;
DROP VIEW IF EXISTS current_performance;
CREATE VIEW current_performance AS
SELECT f.* FROM fact_hospital_performance f
JOIN source_snapshot s ON s.snapshot_id=f.snapshot_id
WHERE s.retrieved_at=(SELECT MAX(s2.retrieved_at) FROM source_snapshot s2 WHERE s2.dataset_id=s.dataset_id);
CREATE VIEW analytics_performance AS
SELECT f.*,h.name AS hospital_name,h.state,h.city,h.system,h.hospital_type,m.name AS measure_name,m.category,m.unit,m.direction,p.start_date,p.end_date,p.label AS period_label
FROM current_performance f JOIN dim_hospital h ON f.ccn=h.ccn JOIN dim_measure m ON f.measure_id=m.measure_id JOIN dim_reporting_period p ON f.period_id=p.period_id;
