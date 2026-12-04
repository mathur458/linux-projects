"""Tests for data analysis and environment configuration helpers."""

from analysis import analyze_sample_metrics
from config import mask_database_url


def test_analyze_sample_metrics() -> None:
    stats = analyze_sample_metrics()
    assert stats["max"] == 1950.0
    assert stats["mean"] > 1500.0
    assert stats["std"] > 0.0


def test_mask_database_url_hides_password() -> None:
    masked = mask_database_url(
        "postgresql://sample_user:secret123@localhost:5432/appdb"
    )
    assert "secret123" not in masked
    assert "sample_user:****@localhost:5432/appdb" in masked
