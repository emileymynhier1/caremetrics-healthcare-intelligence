select p.* from {{ ref('peer_benchmarks') }} p
join (select state,measure_id,period_id,sum(value)/nullif(count(value),0) expected
      from {{ ref('hospital_performance') }} group by state,measure_id,period_id) x
using(state,measure_id,period_id)
where abs(p.unweighted_facility_mean-x.expected)>0.000000001
