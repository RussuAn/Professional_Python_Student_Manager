"""Production configuration, health and analytical consistency."""
import pytest
from fastapi.testclient import TestClient
from student_manager.api import app
from student_manager.analytics import statistics_python, statistics_numpy
from student_manager.config import Settings

@pytest.mark.parametrize("value", ["development", "production", "testing"])
def test_environment_config(monkeypatch, value):
    monkeypatch.setenv("APP_ENV", value)
    assert Settings(_env_file=None).app_env == value

def test_health_endpoint():
    client = TestClient(app)
    assert client.get("/health").json() == {"status": "ok"}

def test_numpy_matches_python():
    baseline = statistics_python([50.0, 90.0, 100.0])
    optimized = statistics_numpy([50.0, 90.0, 100.0])
    for key in baseline:
        assert optimized[key] == pytest.approx(baseline[key])

def test_analytics_empty():
    with pytest.raises(ValueError):
        statistics_numpy([])
