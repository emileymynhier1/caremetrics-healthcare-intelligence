-- A clinical result and independent facility mean must share measure and period.
WITH cohort AS (
  SELECT ccn,value FROM analytics_performance
  WHERE state=:state AND measure_id=:measure_id AND period_id=:period_id
), peer AS (
  SELECT COUNT(*) supported_rows,COUNT(value) numeric_n,AVG(value) facility_mean
  FROM cohort
)
SELECT h.ccn,h.name,f.value,p.supported_rows,p.numeric_n,p.facility_mean,
       f.value-p.facility_mean AS descriptive_gap
FROM current_hospital h
JOIN cohort f ON f.ccn=h.ccn
CROSS JOIN peer p
WHERE h.ccn=:ccn;
