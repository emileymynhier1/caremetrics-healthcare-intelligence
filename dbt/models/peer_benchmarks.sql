-- Empirical facility summaries, never labeled official state rates.
select state, measure_id, period_id, unit, direction,
       count(value) as numeric_facilities, count(*) as reported_rows,
       avg(value) as unweighted_facility_mean,
       percentile_cont(0.5) within group (order by value) as facility_median,
       stddev_samp(value) as facility_sd
from {{ ref('hospital_performance') }}
group by state,measure_id,period_id,unit,direction
