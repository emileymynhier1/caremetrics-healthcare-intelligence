select id from {{ ref('hospital_performance') }} where start_date>end_date
