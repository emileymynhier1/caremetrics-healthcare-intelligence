-- Question: How does simulated arrival volume vary, with an explicit rolling denominator?
WITH daily AS (
 SELECT SUBSTR(arrival_time,1,10) day,COUNT(*) arrivals,
        COUNT(wait_minutes) numeric_wait_n,AVG(wait_minutes) mean_wait_minutes
 FROM encounter GROUP BY SUBSTR(arrival_time,1,10)
)
SELECT *,AVG(arrivals) OVER(ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) rolling_7_observed_day_mean,
       COUNT(*) OVER(ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) observed_days_in_window
FROM daily ORDER BY day;
