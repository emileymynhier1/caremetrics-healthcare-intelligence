SELECT f.ccn,f.measure_id,f.period_id,f.value,f.raw_value,f.value_status,
       f.source_row,s.dataset_id,s.sha256,s.retrieved_at,s.url
FROM fact_hospital_performance f JOIN source_snapshot s ON s.snapshot_id=f.snapshot_id
WHERE f.ccn=:ccn AND f.measure_id=:measure_id AND f.period_id=:period_id
ORDER BY s.retrieved_at;
