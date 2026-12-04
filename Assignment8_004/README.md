# Assignment 8: Project (Reproducibility)

## Objective
Build a reproducible multi-container Python data-processing stack using Docker Compose, PostgreSQL, Redis, and Poetry with pinned image versions, dependency lockfiles, health checks, and persistent database storage.

## Tools & Pinned Versions
- Docker Compose v5 (`v5.8.1`), Docker Engine `29.10.1`
- Python base image: `python:3.13.2-slim-bookworm`
- PostgreSQL image: `postgres:16.6-alpine`
- Redis image: `redis:7.4.2-alpine`
- Poetry: `2.5.2` (`POETRY_VIRTUALENVS_CREATE=false`)
- Python packages (locked in `poetry.lock`): `psycopg[binary]` (`3.3.9`), `redis` (`8.2.0`)

## What Was Implemented
1. **`docker-compose.yml`:** Defines `db`, `redis`, and `app` services on dedicated bridge network `repro_net`, with health checks (`pg_isready` and `redis-cli ping`), `depends_on: condition: service_healthy`, and named volume `postgres_data:/var/lib/postgresql/data`. *(Host port `5433` maps to container `5432` to avoid conflicting with a local PostgreSQL instance on `5432`, while `app` connects internally via `db:5432`.)*
2. **`app.py`:** Connects to PostgreSQL (`sensor_readings` table), inserts sample sensor metrics (`24.5`, `28.0`, `31.5`), computes batch and overall averages, stores and retrieves results in Redis (`latest_batch_average`, `overall_db_average`, `total_db_records`), and exposes JSON status on port `8080`.
3. **`Dockerfile`, `pyproject.toml`, `poetry.lock`:** Installs pinned Poetry `2.5.2` and locks dependencies reproducibly without creating a nested virtualenv inside the image.
4. **`.env.example` & `.gitignore`:** Keeps dummy/placeholder configuration cleanly separated from tracked source files (`.env` was removed from the submission folder after verification).

## Commands Executed
All executed commands are recorded in `commands_executed.txt`, and live service outputs are saved in `connection_verification.txt` and `reproducibility_report.md`.

## How to Reproduce & Verify
```zsh
cp .env.example .env
# Edit .env if you want to customize the sample password
docker compose up -d --build
docker compose ps
docker compose logs app
curl -s http://localhost:8080
```
