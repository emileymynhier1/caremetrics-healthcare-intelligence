select id from {{ ref('hospital_performance') }}
where (value_status='available' and value is null)
   or (value_status<>'available' and value is not null)
