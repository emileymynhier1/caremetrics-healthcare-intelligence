-- SQLite-only diagnostic. Run against the primary fact key, not an arbitrary sample.
EXPLAIN QUERY PLAN SELECT value,source_row,snapshot_id
FROM fact_hospital_performance
WHERE ccn=:ccn AND measure_id=:measure_id AND period_id=:period_id;
