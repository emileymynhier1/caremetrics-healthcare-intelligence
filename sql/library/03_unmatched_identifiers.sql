-- Preserve source identities; name similarity is not a repair rule.
SELECT q.ccn,COUNT(*) quarantined_rows,COUNT(DISTINCT q.snapshot_id) source_snapshots
FROM fact_data_quality q LEFT JOIN dim_hospital h ON h.ccn=q.ccn
WHERE q.severity='error' AND h.ccn IS NULL
GROUP BY q.ccn ORDER BY quarantined_rows DESC,q.ccn;
