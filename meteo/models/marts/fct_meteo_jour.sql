{{ config(materialized='incremental', unique_key=['ville','date_meteo'], on_schema_change='fail') }}

select ville, date_meteo, temperature_max, temperature_min
from {{ ref('stg_meteo') }} s

{% if is_incremental() %}
where date_meteo > (select coalesce(max(date_meteo), '1900-01-01') from {{ this }} t  where s.ville = t.ville)
{% endif %}