import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from pymongo.errors import ServerSelectionTimeoutError

from lib import db as db_module
from lib.db import DatabaseProxy, DatabaseUnavailable, MemoryDatabase, db
from lib.runtime import RuntimeConfigurationError, get_operating_mode
from models.cloudsentinel import IncidentCreate, SimulateIncidentRequest
from routers import cloudsentinel
from server import app


def set_live_environment(monkeypatch):
    monkeypatch.setenv("MONITORING_MODE", "live")
    monkeypatch.setenv("AWS_LIVE_ENABLED", "true")
    monkeypatch.setenv("AWS_REGION", "us-east-1")
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "test-access-key")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "test-secret-key")


def incident_record(incident_id, source):
    return {
        "id": incident_id,
        "title": "Test incident",
        "description": "Test record",
        "service": "AWS Lambda",
        "resource_id": "test-resource",
        "severity": "High",
        "detected_at": "2026-01-01T00:00:00Z",
        "status": "Open",
        "root_cause": "Test",
        "recommended_solution": "Review",
        "source": source,
        "detection_rule": "TEST",
    }


def test_live_mode_requires_explicit_aws_enablement(monkeypatch):
    monkeypatch.setenv("MONITORING_MODE", "live")
    monkeypatch.setenv("AWS_LIVE_ENABLED", "false")

    with pytest.raises(RuntimeConfigurationError, match="AWS_LIVE_ENABLED=true"):
        get_operating_mode()


def test_missing_mode_is_not_implicitly_demo(monkeypatch):
    monkeypatch.delenv("MONITORING_MODE", raising=False)

    with pytest.raises(RuntimeConfigurationError, match="MONITORING_MODE"):
        get_operating_mode()


def test_live_mode_requires_a_configured_credential_source(monkeypatch, tmp_path):
    monkeypatch.setenv("MONITORING_MODE", "live")
    monkeypatch.setenv("AWS_LIVE_ENABLED", "true")
    monkeypatch.setenv("AWS_SHARED_CREDENTIALS_FILE", str(tmp_path / "missing-credentials"))
    monkeypatch.setenv("AWS_CONFIG_FILE", str(tmp_path / "missing-config"))
    for name in (
        "AWS_ACCESS_KEY_ID",
        "AWS_SECRET_ACCESS_KEY",
        "AWS_ROLE_ARN",
        "AWS_WEB_IDENTITY_TOKEN_FILE",
        "AWS_CONTAINER_CREDENTIALS_RELATIVE_URI",
        "AWS_CONTAINER_CREDENTIALS_FULL_URI",
    ):
        monkeypatch.delenv(name, raising=False)

    with pytest.raises(RuntimeConfigurationError, match="credential source"):
        get_operating_mode()


def test_live_mode_accepts_explicit_credentials_without_calling_aws(monkeypatch):
    set_live_environment(monkeypatch)

    assert get_operating_mode() == "live"


def test_live_app_startup_fails_clearly_when_aws_is_disabled(monkeypatch):
    monkeypatch.setenv("MONITORING_MODE", "live")
    monkeypatch.setenv("AWS_LIVE_ENABLED", "false")

    with pytest.raises(RuntimeConfigurationError, match="AWS_LIVE_ENABLED=true"):
        with TestClient(app):
            pass


@pytest.mark.asyncio
async def test_database_fallback_is_demo_only(monkeypatch):
    class FailedAdmin:
        async def command(self, _command):
            raise ServerSelectionTimeoutError("unavailable")

    class FailedClient:
        admin = FailedAdmin()

        def __getitem__(self, _name):
            return object()

        def close(self):
            pass

    monkeypatch.setattr(db_module, "client", FailedClient())

    demo_database = DatabaseProxy()
    await demo_database.connect("demo")
    assert demo_database.persistence_mode == "memory-demo"

    live_database = DatabaseProxy()
    with pytest.raises(DatabaseUnavailable, match="No in-memory fallback"):
        await live_database.connect("live")
    assert live_database.persistence_mode == "mongodb"


@pytest.mark.asyncio
async def test_live_incident_queries_exclude_demo_records_and_block_simulation(monkeypatch):
    set_live_environment(monkeypatch)
    monkeypatch.setattr(db, "_database", MemoryDatabase())
    monkeypatch.setattr(db, "persistence_mode", "mongodb")

    await db.collection("incidents", "demo").insert_one(
        incident_record("DEMO-ONLY", "DEMO")
    )
    await db.collection("incidents", "live").insert_one(
        incident_record("LIVE-ONLY", "MANUAL")
    )

    response = await cloudsentinel.get_incidents(status_filter="All")
    assert [item.id for item in response.items] == ["LIVE-ONLY"]
    assert response.mode == "live"

    with pytest.raises(HTTPException) as error:
        await cloudsentinel.simulate_incident(
            SimulateIncidentRequest(scenario_id="lambda_throttle")
        )
    assert error.value.status_code == 409
    assert await db.collection("incidents", "live").count_documents({}) == 1


@pytest.mark.asyncio
async def test_live_manual_incidents_are_not_labeled_demo(monkeypatch):
    set_live_environment(monkeypatch)
    monkeypatch.setattr(db, "_database", MemoryDatabase())
    monkeypatch.setattr(db, "persistence_mode", "mongodb")
    payload = IncidentCreate(
        title="Manual live note",
        description="Engineer-entered observation",
        service="AWS Lambda",
        resource_id="live-resource",
        severity="Low",
        root_cause="Pending investigation",
        recommended_solution="Review evidence",
    )

    incident = await cloudsentinel.create_incident(payload)

    assert incident.source == "MANUAL"
    assert await db.collection("incidents", "live").count_documents({}) == 1
    assert await db.collection("incidents", "demo").count_documents({}) == 0
