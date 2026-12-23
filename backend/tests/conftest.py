import pytest

@pytest.fixture
def demo_mode(monkeypatch):
    monkeypatch.setenv("MONITORING_MODE", "demo")
    monkeypatch.setenv("AWS_LIVE_ENABLED", "false")
