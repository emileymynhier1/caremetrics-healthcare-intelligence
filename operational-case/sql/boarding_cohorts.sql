-- Question: What portion of admitted synthetic encounters have a recorded boarding interval?
-- This is a descriptive operational cohort, not a CMS measure or clinical outcome model.
SELECT s.label,COUNT(*) admitted_encounters,COUNT(e.boarding_minutes) recorded_intervals,
       AVG(e.boarding_minutes) mean_boarding_minutes,
       SUM(CASE WHEN e.boarding_minutes>240 THEN 1 ELSE 0 END) intervals_over_scenario_threshold,
       100.0*SUM(CASE WHEN e.boarding_minutes>240 THEN 1 ELSE 0 END)/NULLIF(COUNT(e.boarding_minutes),0) percent_over_scenario_threshold
FROM encounter e JOIN dim_shift s ON s.shift_id=e.shift_id
WHERE e.disposition='admitted' GROUP BY s.label,s.start_hour ORDER BY s.start_hour;
