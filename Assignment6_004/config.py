"""Safe configuration loader reading DATABASE_URL from a .env file."""

import os
from urllib.parse import urlparse, urlunparse

from dotenv import load_dotenv


def mask_database_url(url: str) -> str:
    """Return the database URL with any password replaced by asterisks."""
    parsed = urlparse(url)
    if parsed.password is None:
        return url
    user = parsed.username or ""
    host_port = parsed.hostname or ""
    if parsed.port is not None:
        host_port = f"{host_port}:{parsed.port}"
    netloc = f"{user}:****@{host_port}" if user else f"****@{host_port}"
    return urlunparse(parsed._replace(netloc=netloc))


def load_database_config() -> dict[str, str]:
    """Load environment variables from .env and return safe connection metadata."""
    load_dotenv()
    raw_url = os.getenv("DATABASE_URL")
    if not raw_url:
        raise RuntimeError(
            "DATABASE_URL is not set. Create a .env file based on .env.example."
        )

    parsed = urlparse(raw_url)
    return {
        "scheme": parsed.scheme or "unknown",
        "host": parsed.hostname or "unknown",
        "port": str(parsed.port or "default"),
        "database": parsed.path.lstrip("/") or "unknown",
        "masked_url": mask_database_url(raw_url),
    }


if __name__ == "__main__":
    cfg = load_database_config()
    print("Loaded configuration from .env:")
    print(f"  DATABASE_URL (masked): {cfg['masked_url']}")
    print(f"  Scheme: {cfg['scheme']}, Host: {cfg['host']}, DB: {cfg['database']}")
