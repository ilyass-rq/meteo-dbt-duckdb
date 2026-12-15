{{config(severity='warn')}}
SELECT v.ville
FROM {{ref('villes')}} v
WHERE NOT EXISTS (

    SELECT 1 FROM {{ref('fct_meteo_jour')}} l
    WHERE l.ville = v.ville
    AND l.date_meteo >= current_date - 7

) 
