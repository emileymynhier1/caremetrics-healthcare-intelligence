-- Question: Which arrival shifts have the longest waits in this synthetic scenario?
-- Input: validated encounters and a synthetic shift dimension.
-- Medians use the middle one/two ranked values; P90 uses nearest rank ceil(.9*n).
WITH ranked AS (
 SELECT shift_id, wait_minutes,
        ROW_NUMBER() OVER(PARTITION BY shift_id ORDER BY wait_minutes,encounter_id) rn,
        COUNT(*) OVER(PARTITION BY shift_id) n
 FROM encounter WHERE wait_minutes IS NOT NULL
), wait_stats AS (
 SELECT shift_id,COUNT(*) numeric_wait_n,AVG(wait_minutes) mean_wait_minutes,
        AVG(CASE WHEN rn IN ((n+1)/2,(n+2)/2) THEN wait_minutes END) median_wait_minutes,
        MAX(CASE WHEN rn=(9*n+9)/10 THEN wait_minutes END) p90_wait_minutes
 FROM ranked GROUP BY shift_id
), arrivals AS (
 SELECT shift_id,COUNT(*) arrivals,
        SUM(CASE WHEN disposition='left_before_seen' THEN 1 ELSE 0 END) left_before_seen,
        AVG(CASE WHEN disposition='admitted' THEN boarding_minutes END) mean_boarding_minutes,
        SUM(CASE WHEN disposition='admitted' THEN 1 ELSE 0 END) boarding_n
 FROM encounter GROUP BY shift_id
)
SELECT s.label,a.*,w.numeric_wait_n,w.mean_wait_minutes,w.median_wait_minutes,w.p90_wait_minutes,
       100.0*a.left_before_seen/NULLIF(a.arrivals,0) left_before_seen_percent
FROM arrivals a JOIN dim_shift s ON s.shift_id=a.shift_id
LEFT JOIN wait_stats w ON w.shift_id=a.shift_id ORDER BY s.start_hour;
