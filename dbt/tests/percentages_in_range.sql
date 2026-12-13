select id from {{ ref('hospital_performance') }} where unit='%' and (value<0 or value>100)
