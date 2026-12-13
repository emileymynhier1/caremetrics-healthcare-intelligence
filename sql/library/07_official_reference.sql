-- Official references have their own lineage and are not a mean of facility rows.
SELECT b.geography,b.value,b.raw_value,b.source_row,s.dataset_id,s.sha256
FROM fact_benchmark b JOIN source_snapshot s ON s.snapshot_id=b.snapshot_id
WHERE b.measure_id=:measure_id AND b.period_id=:period_id
AND s.retrieved_at=(SELECT MAX(s2.retrieved_at) FROM source_snapshot s2 WHERE s2.dataset_id=s.dataset_id)
ORDER BY b.geography;
