# Pipeline météo : dbt + DuckDB + CI/CD

[![CI](https://github.com/ilyass-rq/meteo-dbt-duckdb/actions/workflows/ci.yml/badge.svg)](https://github.com/ilyass-rq/meteo-dbt-duckdb/actions/workflows/ci.yml)
[![CD](https://github.com/ilyass-rq/meteo-dbt-duckdb/actions/workflows/cd.yml/badge.svg)](https://github.com/ilyass-rq/meteo-dbt-duckdb/actions/workflows/cd.yml)

Documentation dbt en ligne : https://ilyass-rq.github.io/meteo-dbt-duckdb/

## Ce que fait le projet

Un script Python récupère les températures journalières de plusieurs villes françaises depuis l'API gratuite Open-Meteo et les charge brutes (JSON) dans DuckDB.
dbt nettoie et modélise ces données (staging, table de faits incrémentale, marts), les teste à chaque exécution, et génère une documentation publiée automatiquement.
Chaque changement passe par une pull request testée par la CI ; chaque merge sur `main` redéploie la documentation.

## Architecture

```text
API Open-Meteo
     │  (Python, requests)
     ▼
raw_meteo (DuckDB, JSON brut, rechargement idempotent par ville)
     │  (dbt)
     ▼
stg_meteo        vue : JSON → une ligne par ville et par jour
     ▼
fct_meteo_jour   table de faits incrémentale (grain : ville × jour), contrat de modèle
     ▼
mart_jours_plus_chauds   les 2 jours les plus chauds par ville
```

La liste des villes (nom, latitude, longitude) est un seed dbt (`villes.csv`), lu aussi par le script d'ingestion.

## Stack

- Python 3 + uv (environnement et dépendances)
- DuckDB (base analytique locale)
- dbt-core + dbt-duckdb, dbt_utils
- GitHub Actions (CI/CD), GitHub Pages (documentation)

## Qualité des données

- Tests dbt : `not_null`, unicité de (ville, date) avec `dbt_utils.unique_combination_of_columns`, `relationships` vers le seed des villes, test singulier (température max ≥ température min).
- Contrat de modèle sur `fct_meteo_jour` : noms et types de colonnes garantis.
- Incrémental `delete+insert` : on ne recharge que les nouveaux jours, ville par ville, sans doublons.

## Lancer le projet

Prérequis : [uv](https://docs.astral.sh/uv/) installé.

```bash
git clone https://github.com/ilyass-rq/meteo-dbt-duckdb.git
cd meteo-dbt-duckdb
uv sync
uv run ingestion/fetch_meteo.py
cd meteo
uv run dbt deps
uv run dbt build
```

Pour voir la documentation en local :

```bash
uv run dbt docs generate
uv run dbt docs serve
```

## CI/CD

- **CI** (`.github/workflows/ci.yml`) : à chaque pull request, une machine neuve installe le projet, lance l'ingestion puis `dbt build` (modèles + tests). On ne merge que si tout est vert.
- **CD** (`.github/workflows/cd.yml`) : à chaque merge sur `main` à chaque lundi à 9h UTC (planning) (ou à la main avec « Run workflow »), reconstruit la base, génère la documentation dbt et la publie sur GitHub Pages.


## Prochaines étapes

- Base `meteo.duckdb` téléchargeable via une Release
- Image Docker du projet
- Linter SQL (sqlfluff)
- Mise à jour des actions GitHub (avertissement Node 20)

## qualité des données

- Test de fraîcheur `villes_sans_donnees_recentes` (severity warn) : signale les villes sans donnée depuis plus de 7 jours.

