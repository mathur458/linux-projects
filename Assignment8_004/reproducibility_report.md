# Reproducibility Report — Assignment 8

## 1. Project Architecture
The project uses a three-service containerized architecture orchestrated by Docker Compose over an isolated bridge network (`repro_net`):
- `app` (`python:3.13.2-slim-bookworm`) waits for `db` and `redis` health checks, runs `app.py` to process sample sensor data, persists records to PostgreSQL, caches computed aggregates in Redis, and serves summary JSON on port `8080`.
- `db` (`postgres:16.6-alpine`) stores relational records in persistent volume `postgres_data`.
- `redis` (`redis:7.4.2-alpine`) acts as an in-memory cache for processed averages and record counts.

## 2. Purpose of Each Service
- **`app`:** Executes the Python data-processing pipeline (`batch_average = 28.00` across sample values `24.5`, `28.0`, `31.5`) and coordinates database persistence and Redis caching.
- **`db`:** Provides durable ACID storage for `sensor_readings(id, batch_label, metric_value, created_at)` so historical data survives container restarts.
- **`redis`:** Stores fast-access key-value metrics (`latest_batch_average`, `overall_db_average`, `total_db_records`) computed by the Python service.

## 3. How Python Connects to PostgreSQL
`app.py` uses `psycopg` (`3.3.9`) via `psycopg.connect(...)` configured from environment variables (`POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST=db`, `POSTGRES_PORT=5432`). Docker Compose's internal DNS resolves `db` to the PostgreSQL container on `repro_net`.

## 4. How Python Connects to Redis
`app.py` creates a `redis.Redis` client (`redis` `8.2.0`) targeting `REDIS_HOST=redis` and `REDIS_PORT=6379` over `repro_net`, verifies connectivity with `PING` (`True`), writes summary metrics with `.set()`, and reads them back with `.get()`.

## 5. Why Poetry Is Used
Poetry (`2.5.2`) provides declarative dependency management in `pyproject.toml`, strict Python version constraints (`>=3.13,<3.14`), and deterministic resolution across host and container environments. Inside the `Dockerfile`, `POETRY_VIRTUALENVS_CREATE=false` installs locked dependencies directly into the container's Python environment without creating an unnecessary nested `.venv`.

## 6. How `poetry.lock` Ensures Consistency
`poetry.lock` records exact resolved package versions and cryptographic hashes for `psycopg`, `psycopg-binary`, `redis`, and transitive dependencies. Copying `pyproject.toml` and `poetry.lock` into the Docker build ensures every rebuild installs identical packages.

## 7. Why Image Versions Are Pinned
Floating tags such as `:latest` can silently introduce breaking upstream changes between builds. Pinning `python:3.13.2-slim-bookworm`, `postgres:16.6-alpine`, `redis:7.4.2-alpine`, and `POETRY_VERSION=2.5.2` guarantees repeatable builds and identical runtime behavior.

## 8. How Environment Variables Are Configured
Service settings are stored in a local `.env` file (excluded via `.gitignore`) and loaded into containers with Compose's `env_file: .env`. A placeholder template `.env.example` documents required keys without exposing credentials.

## 9. How Docker Compose Manages the Services
`docker-compose.yml` defines service builds/images, port mappings (`8080:8080`, `5433:5432`, `6379:6379`), bridge networking (`repro_net`), named volume (`postgres_data`), and health checks (`pg_isready` and `redis-cli ping`) combined with `depends_on: condition: service_healthy` so `app` never starts before `db` and `redis` are ready.

## 10. Reproducibility & Persistence Test Results (Actual Observed Outputs)
1. **Initial Startup (`docker compose up -d`):**
   - `db` and `redis` passed health checks (`Up (healthy)`), followed by `app` starting cleanly.
   - `docker compose logs app` confirmed:
     - `PostgreSQL connected: PostgreSQL 16.6 on aarch64-unknown-linux-musl`
     - `Inserted 3 new records into sensor_readings.`
     - `Total persisted PostgreSQL records: 3`
     - `Batch average: 28.00 | Overall DB average: 28.00`
     - `Redis PING response: True`
     - `Retrieved from Redis cache: {'latest_batch_average': '28.00', 'overall_db_average': '28.00', 'total_db_records': '3'}`
   - Direct `psql` check returned rows `1..3` (`24.5`, `28`, `31.5`), and `redis-cli MGET` returned `"28.00"`, `"28.00"`, `"3"`.
2. **Stop, Rebuild, and Restart Persistence (`docker compose down` -> `docker compose up -d --build`):**
   - All three services rebuilt and restarted cleanly (`Up`).
   - Because `postgres_data` named volume persisted across `docker compose down`, the restarted `app` retained rows `1..3`, inserted rows `4..6`, and reported:
     - `Total persisted PostgreSQL records: 6`
     - `Retrieved from Redis cache: {'latest_batch_average': '28.00', 'overall_db_average': '28.00', 'total_db_records': '6'}`
