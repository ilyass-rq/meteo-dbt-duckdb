import requests
import json
import duckdb
import csv
from datetime import date, timedelta

url = "https://archive-api.open-meteo.com/v1/archive"

villes =[]
with open("./meteo/seeds/villes.csv") as f:
    for ligne in csv.DictReader(f):
        villes.append(ligne)




con = duckdb.connect("meteo.duckdb")
con.execute("CREATE TABLE IF NOT EXISTS raw_meteo (ville varchar, payload JSON,loaded_at timestamp )")

end = date.today() - timedelta(days=2)
start = end - timedelta(days=7)


for v in villes:

    params = {

        "latitude":v["lat"],
        "longitude":v["lon"],
        "start_date":start.isoformat(),
        "end_date":end.isoformat() ,
        "daily":"temperature_2m_max,temperature_2m_min",
        "timezone":"Europe/Paris"
    }

    response = requests.get(url, params=params)
    response.raise_for_status()
    data=response.json()
    con.execute("DELETE FROM raw_meteo WHERE ville = ?", [v["ville"]])
    con.execute("INSERT INTO raw_meteo VALUES (?,?,now())", [v["ville"], json.dumps(data),])

con.table("raw_meteo").show()
con.close()












