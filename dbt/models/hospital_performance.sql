select f.*, h.name as hospital_name, h.state, h.system, h.hospital_type,
       m.name as measure_name, m.category, m.unit, m.direction,
       p.start_date, p.end_date
from {{ source('caremetrics','current_performance') }} f
join {{ source('caremetrics','current_hospital') }} h using (ccn)
join {{ source('caremetrics','dim_measure') }} m using (measure_id)
join {{ source('caremetrics','dim_reporting_period') }} p using (period_id)
