DROP VIEW IF EXISTS analytics_performance;
DROP VIEW IF EXISTS current_performance;
DROP VIEW IF EXISTS current_hospital;
CREATE VIEW current_hospital AS
SELECT h.ccn,COALESCE(p.name,h.name) AS name,CAST(COALESCE(p.state,h.state) AS VARCHAR(2)) AS state,
COALESCE(p.city,h.city) AS city,h.address,COALESCE(p.hospital_type,h.hospital_type) AS hospital_type,
h.system,h.system_evidence,h.overall_rating,p.ownership,p.emergency_services,p.county,
p.birthing_friendly,p.snapshot_id AS profile_snapshot_id,p.source_row AS profile_source_row
FROM dim_hospital h LEFT JOIN dim_hospital_profile p ON p.ccn=h.ccn
AND p.snapshot_id=(SELECT s.snapshot_id FROM dim_hospital_profile p2 JOIN source_snapshot s ON s.snapshot_id=p2.snapshot_id WHERE p2.ccn=h.ccn ORDER BY s.retrieved_at DESC,s.snapshot_id DESC LIMIT 1);
CREATE VIEW current_performance AS
SELECT f.* FROM fact_hospital_performance f
JOIN source_snapshot s ON s.snapshot_id=f.snapshot_id
WHERE s.retrieved_at=(SELECT MAX(s2.retrieved_at) FROM source_snapshot s2 WHERE s2.dataset_id=s.dataset_id);
CREATE VIEW analytics_performance AS
SELECT f.*,h.name AS hospital_name,h.state,h.city,h.system,h.hospital_type,m.name AS measure_name,m.category,m.unit,m.direction,p.start_date,p.end_date,p.label AS period_label,h.ownership,h.emergency_services,h.county,h.birthing_friendly
FROM current_performance f JOIN current_hospital h ON f.ccn=h.ccn JOIN dim_measure m ON f.measure_id=m.measure_id JOIN dim_reporting_period p ON f.period_id=p.period_id;
