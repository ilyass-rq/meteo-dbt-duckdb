# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Weather pipeline: Open-Meteo archive API → Python ingestion → DuckDB → dbt transformations. Code, model names, column names and commit messages are in French; keep that convention.

## Commands

Python deps are managed with `uv` (Python ≥ 3.12). dbt commands must run from `meteo/`, because `profiles.yml` lives there and its paths are relative to it.

```bash
uv sync                                   # install deps (dbt-duckdb, requests, sqlfluff)
uv run ingestion/fetch_meteo.py           # run from repo root: loads raw_meteo into ./meteo.duckdb

cd meteo
uv run dbt deps                           # install dbt_utils (needed before first build)
uv run dbt build                          # seed + run + test everything (what CI runs)
uv run dbt build --select stg_meteo       # one model + its tests
uv run dbt test --select temperature_max_superieure_min   # a single test
uv run dbt build --select fct_meteo_jour --full-refresh   # rebuild the incremental model
uv run dbt build --target prod            # prod target -> meteo/prod.duckdb, 4 threads
```

`sqlfluff` and `sqlfluff-templater-dbt` are installed, but the repo has no sqlfluff config yet.

## Architecture

1. **Ingestion** (`ingestion/fetch_meteo.py`): reads the city list from the dbt seed `meteo/seeds/villes.csv` (city, lat, lon), calls the Open-Meteo archive API for each city over a hard-coded date range, and stores the raw JSON response in table `raw_meteo(ville, payload JSON, loaded_at)` in `meteo.duckdb` at the repo root. It deletes and re-inserts per city, so each city has one row. It uses relative paths, so it must run from the repo root.
2. **dbt project** (`meteo/`, profile `meteo`):
   - `dev` target (default) writes to `../meteo.duckdb`, the same file the ingestion writes to. The source `raw.raw_meteo` points to schema `main` in that file.
   - `staging/stg_meteo` (view) unnests the JSON arrays `daily.time`, `daily.temperature_2m_max` and `daily.temperature_2m_min` into one row per (ville, date_meteo).
   - `marts/fct_meteo_jour`: an incremental model with unique key (ville, date_meteo), an enforced contract and `on_schema_change='fail'`. It only adds dates newer than the max date already loaded for each city. Changing its columns means updating the contract in `fct_meteo_jour.yml`.
   - `marts/mart_jours_plus_chauds`: the top 2 hottest days per city (DuckDB `QUALIFY`).
   - Tests: `dbt_utils` uniqueness on (ville, date_meteo), a `relationships` test from `stg_meteo.ville` to the `villes` seed, and the singular test `tests/temperature_max_superieure_min.sql`. Null temperatures are warnings, not errors.
   - The `villes` seed is used both by the ingestion (as config) and by dbt (as a reference table).
3. **CI/CD** (`.github/workflows/`): `ci.yml` runs on every PR: `uv sync` → ingestion (live API call) → `dbt deps` → `dbt build`. `cd.yml` (deploy on push to `main`) is a work in progress.

`*.duckdb` files are gitignored; the database is rebuilt by ingestion plus `dbt build`.
