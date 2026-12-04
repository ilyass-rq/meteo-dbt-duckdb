select ville ,date_meteo,temperature_max
FROM {{ref('fct_meteo_jour')}}
QUALIFY ROW_NUMBER() OVER (PARTITION BY ville ORDER BY temperature_max DESC) <= 2