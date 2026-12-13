-- Expected empty result. Source snapshots deliberately remain part of the key.
SELECT ccn,measure_id,period_id,snapshot_id,COUNT(*) records
FROM fact_hospital_performance
GROUP BY ccn,measure_id,period_id,snapshot_id HAVING COUNT(*)>1;
