-- COUNT(value) excludes NULL and retains genuine numeric zero.
SELECT measure_id,period_id,COUNT(*) supported_rows,COUNT(value) numeric_rows,
       SUM(CASE WHEN value IS NULL THEN 1 ELSE 0 END) missing_rows,
       SUM(CASE WHEN value=0 THEN 1 ELSE 0 END) genuine_zero_rows,
       1.0*COUNT(value)/COUNT(*) AS numeric_coverage
FROM analytics_performance WHERE state=:state
GROUP BY measure_id,period_id ORDER BY measure_id,period_id;
