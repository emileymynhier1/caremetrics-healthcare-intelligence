-- Window functions reveal earlier periods, but do not authorize a trend calculation.
-- Specification, population, adjustment and overlap still require analyst review.
SELECT ccn,measure_id,period_id,start_date,end_date,value,
       LAG(period_id) OVER (PARTITION BY ccn,measure_id ORDER BY end_date,start_date) prior_period,
       LAG(end_date) OVER (PARTITION BY ccn,measure_id ORDER BY end_date,start_date) prior_end_date
FROM analytics_performance
WHERE ccn=:ccn ORDER BY measure_id,end_date;
