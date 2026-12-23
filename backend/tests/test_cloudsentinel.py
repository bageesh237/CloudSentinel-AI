from lib.detection import classify_severity, scenario_to_incident
from lib.db import MemoryDatabase, db
from fastapi.testclient import TestClient
from server import app

def test_severity_bands():
    assert classify_severity(95) == "Critical"
    assert classify_severity(75) == "High"
    assert classify_severity(50) == "Medium"
    assert classify_severity(10) == "Low"

def test_scenario_creates_demo_incident():
    incident = scenario_to_incident("lambda_throttle")
    assert incident.service == "AWS Lambda"
    assert incident.source == "DEMO"
    assert incident.status == "Open"

def test_demo_api_starts_and_serves_telemetry_without_aws(monkeypatch):
    monkeypatch.setenv("MONITORING_MODE", "demo")
    monkeypatch.setenv("AWS_LIVE_ENABLED", "false")
    monkeypatch.setattr(db, "_database", MemoryDatabase())
    monkeypatch.setattr(db, "persistence_mode", "memory-demo")

    async def connect_demo(mode):
        assert mode == "demo"
        db.persistence_mode = "memory-demo"

    monkeypatch.setattr(db, "connect", connect_demo)

    with TestClient(app) as client:
        health = client.get("/api/health")
        incidents = client.get("/api/incidents")
        summary = client.get("/api/dashboard/summary")
        integration = client.get("/api/integration/status")
        simulated = client.post("/api/simulate-incident", json={"scenario_id": "lambda_throttle"})

    assert health.status_code == 200
    assert health.json()["mode"] == "demo"
    assert health.json()["persistence_mode"] in {"mongodb", "memory-demo"}
    assert incidents.status_code == 200
    assert incidents.json()["total"] >= 1
    assert summary.status_code == 200
    assert summary.json()["monitored_resources"] >= 1
    assert summary.json()["persistence_mode"] == "memory-demo"
    assert integration.json()["persistence_mode"] == health.json()["persistence_mode"]
    assert simulated.status_code == 201
    assert simulated.json()["source"] == "DEMO"
