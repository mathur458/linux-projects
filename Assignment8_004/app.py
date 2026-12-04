"""Multi-container data-processing application connecting to PostgreSQL and Redis."""

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
import sys
from typing import Any

import psycopg
import redis


SAMPLE_READINGS = [
    ("batch_sensor_a", 24.5),
    ("batch_sensor_b", 28.0),
    ("batch_sensor_c", 31.5),
]


def get_pg_connection() -> psycopg.Connection[Any]:
    """Create a PostgreSQL connection using environment variables."""
    return psycopg.connect(
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        host=os.getenv("POSTGRES_HOST", "db"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
    )


def get_redis_client() -> redis.Redis:
    """Create a Redis client using the Docker Compose service hostname."""
    return redis.Redis(
        host=os.getenv("REDIS_HOST", "redis"),
        port=int(os.getenv("REDIS_PORT", "6379")),
        decode_responses=True,
    )


def run_processing_pipeline() -> dict[str, Any]:
    """Process sample values, persist to PostgreSQL, and cache results in Redis."""
    batch_values = [value for _, value in SAMPLE_READINGS]
    batch_average = sum(batch_values) / len(batch_values)

    print("=== Step 1: Connecting to PostgreSQL ===")
    with get_pg_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT version();")
            pg_version = cur.fetchone()[0]
            print(f"PostgreSQL connected: {pg_version.split(',')[0]}")

            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS sensor_readings (
                    id SERIAL PRIMARY KEY,
                    batch_label TEXT NOT NULL,
                    metric_value DOUBLE PRECISION NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                """
            )
            cur.executemany(
                "INSERT INTO sensor_readings (batch_label, metric_value) VALUES (%s, %s);",
                SAMPLE_READINGS,
            )
            conn.commit()

            cur.execute("SELECT COUNT(*), AVG(metric_value) FROM sensor_readings;")
            total_rows, overall_avg = cur.fetchone()

            cur.execute(
                "SELECT id, batch_label, metric_value FROM sensor_readings ORDER BY id DESC LIMIT 6;"
            )
            recent_rows = cur.fetchall()

    print(f"Inserted {len(SAMPLE_READINGS)} new records into sensor_readings.")
    print(f"Total persisted PostgreSQL records: {total_rows}")
    print(f"Batch average: {batch_average:.2f} | Overall DB average: {overall_avg:.2f}")
    print("Recent PostgreSQL rows:")
    for row_id, label, val in recent_rows:
        print(f"  - id={row_id}, label={label}, value={val}")

    print("\n=== Step 2: Connecting to Redis ===")
    r = get_redis_client()
    pong = r.ping()
    print(f"Redis PING response: {pong}")

    r.set("latest_batch_average", f"{batch_average:.2f}")
    r.set("overall_db_average", f"{overall_avg:.2f}")
    r.set("total_db_records", str(total_rows))

    cached = {
        "latest_batch_average": r.get("latest_batch_average"),
        "overall_db_average": r.get("overall_db_average"),
        "total_db_records": r.get("total_db_records"),
    }
    print(f"Retrieved from Redis cache: {cached}")

    return {
        "status": "ok",
        "batch_average": round(batch_average, 2),
        "overall_db_average": round(float(overall_avg), 2),
        "total_db_records": int(total_rows),
        "redis_cached": cached,
    }


def serve_status(latest_summary: dict[str, Any]) -> None:
    """Keep container alive serving the latest processing summary over HTTP."""

    class StatusHandler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            payload = json.dumps(latest_summary, indent=2).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def log_message(self, format: str, *args: object) -> None:
            return

    server = HTTPServer(("0.0.0.0", 8080), StatusHandler)
    print("\nApp service ready and listening on port 8080.")
    server.serve_forever()


if __name__ == "__main__":
    summary = run_processing_pipeline()
    if "--once" not in sys.argv:
        serve_status(summary)
