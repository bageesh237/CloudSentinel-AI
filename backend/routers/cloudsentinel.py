import asyncio
import logging
import os
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Query, status

from lib.aws_adapter import AWSAdapterUnavailable, list_resources, list_security_events
from lib.db import db
from lib.detection import SCENARIOS, scenario_to_incident
from lib.runtime import get_operating_mode
from models.cloudsentinel import (
    ChartPoint,
    DashboardSummary,
    HealthResponse,
    Incident,
    IncidentCreate,
    IncidentListResponse,
    IncidentStatusUpdate,
    IntegrationStatus,
    Resource,
    ResourceHealth,
    ResourceListResponse,
    SecurityEvent,
    SecurityEventListResponse,
    SimulateIncidentRequest,
    TrendPoint,
)

logger = logging.getLogger(__name__)
router = APIRouter()
demo_seed_lock = asyncio.Lock()

DEMO_INCIDENTS = [
    {"id": "INC-9402-LAMBDA-TIMEOUT", "title": "Lambda timeout rate above threshold", "description": "Error rate crossed the configured threshold for the payment webhook processor.", "service": "AWS Lambda", "resource_id": "arn:aws:lambda:us-east-1:849201923109:function:payment-webhook-processor", "severity": "Critical", "detected_at": datetime(2026, 2, 14, 14, 32, tzinfo=timezone.utc), "status": "Open", "root_cause": "Downstream payment provider latency consumed the function timeout budget.", "recommended_solution": "Inspect correlated logs, raise an alarm on duration and errors, and move retries behind an idempotent queue.", "source": "DEMO", "detection_rule": "LAMBDA-ERROR-THRESHOLD"},
    {"id": "INC-9398-IAM-ESCALATION", "title": "Unexpected AdministratorAccess attachment", "description": "A privileged policy was attached to a workload role outside the deployment pipeline.", "service": "AWS IAM", "resource_id": "arn:aws:iam::849201923109:role/data-pipeline-worker", "severity": "High", "detected_at": datetime(2026, 2, 14, 12, 18, tzinfo=timezone.utc), "status": "Investigating", "root_cause": "CloudTrail observed AttachRolePolicy without an approved change reference.", "recommended_solution": "Validate the actor, remove excess privilege, and enforce a permission boundary on workload roles.", "source": "DEMO", "detection_rule": "CLOUDTRAIL-IAM-PRIVILEGE-ESCALATION"},
    {"id": "INC-9391-APIGW-502", "title": "Checkout API 502 spike", "description": "API Gateway integration errors increased while the checkout Lambda exceeded its latency budget.", "service": "Amazon API Gateway", "resource_id": "arn:aws:apigateway:us-east-1::/restapis/v2-main-gateway/stages/prod", "severity": "High", "detected_at": datetime(2026, 2, 14, 10, 45, tzinfo=timezone.utc), "status": "Open", "root_cause": "A downstream Lambda integration timed out under load.", "recommended_solution": "Compare p95 latency to timeout settings and introduce an async handoff for slow dependencies.", "source": "DEMO", "detection_rule": "APIGW-5XX-THRESHOLD"},
    {"id": "INC-9387-S3-ACL", "title": "Audit bucket ACL changed", "description": "A synthetic CloudTrail rule flagged a public-read ACL change on the audit bucket.", "service": "Amazon S3", "resource_id": "arn:aws:s3:::cloudsentinel-audit-logs-prod", "severity": "Critical", "detected_at": datetime(2026, 2, 13, 21, 6, tzinfo=timezone.utc), "status": "Resolved", "root_cause": "A bucket ACL modification weakened the intended private storage boundary.", "recommended_solution": "Restore private access, verify Block Public Access, and add IaC policy checks before deployment.", "source": "DEMO", "detection_rule": "CLOUDTRAIL-S3-PUBLIC-ACL"},
    {"id": "INC-9379-LAMBDA-THROTTLE", "title": "Thumbnail generator throttling", "description": "Short-lived Lambda throttles were observed during a batch upload window.", "service": "AWS Lambda", "resource_id": "arn:aws:lambda:us-east-1:849201923109:function:thumbnail-generator", "severity": "Medium", "detected_at": datetime(2026, 2, 13, 16, 52, tzinfo=timezone.utc), "status": "Resolved", "root_cause": "Burst concurrency exceeded the function's reserved concurrency setting.", "recommended_solution": "Tune reserved concurrency and use SQS buffering for bursty image workloads.", "source": "DEMO", "detection_rule": "LAMBDA-INVOCATION-FAILURE"},
]

DEMO_SECURITY_EVENTS = [
    {"id": "SEC-1001", "event_time": datetime(2026, 2, 14, 12, 18, tzinfo=timezone.utc), "event_name": "AttachRolePolicy", "source": "iam.amazonaws.com", "principal": "arn:aws:iam::849201923109:user/deploy-review", "source_ip": "198.51.100.22", "region": "us-east-1", "rule_id": "RULE-SEC-02", "rule_type": "Configured", "risk": "High", "recommendation": "Verify the deployment ticket and remove AdministratorAccess from non-breakglass roles.", "is_demo": True},
    {"id": "SEC-1002", "event_time": datetime(2026, 2, 14, 11, 43, tzinfo=timezone.utc), "event_name": "AuthorizeSecurityGroupIngress", "source": "ec2.amazonaws.com", "principal": "arn:aws:iam::849201923109:role/ops-breakglass", "source_ip": "203.0.113.44", "region": "us-east-1", "rule_id": "RULE-SEC-01", "rule_type": "Configured", "risk": "Critical", "recommendation": "Confirm the temporary ingress rule is approved and restricted to a corporate CIDR.", "is_demo": True},
    {"id": "SEC-1003", "event_time": datetime(2026, 2, 13, 21, 6, tzinfo=timezone.utc), "event_name": "PutBucketAcl", "source": "s3.amazonaws.com", "principal": "arn:aws:iam::849201923109:user/unknown-operator", "source_ip": "192.0.2.17", "region": "us-east-1", "rule_id": "RULE-SEC-03", "rule_type": "Synthetic", "risk": "Critical", "recommendation": "Restore private ACLs and verify S3 Block Public Access on the bucket.", "is_demo": True},
    {"id": "SEC-1004", "event_time": datetime(2026, 2, 13, 18, 27, tzinfo=timezone.utc), "event_name": "ConsoleLogin", "source": "signin.amazonaws.com", "principal": "arn:aws:iam::849201923109:user/ops-audit", "source_ip": "198.51.100.91", "region": "us-east-1", "rule_id": "RULE-SEC-04", "rule_type": "Configured", "risk": "Medium", "recommendation": "Review authentication context and MFA status; this is not proof of compromise.", "is_demo": True},
]

DEMO_RESOURCES = [
    {"id": "lambda-auth-token-issuer", "name": "auth-token-issuer", "service": "AWS Lambda", "status": "Healthy", "region": "us-east-1", "metric_label": "Error rate", "metric_value": "0.08%", "last_event": "No alarm in last 24h", "source": "DEMO"},
    {"id": "lambda-payment-webhook", "name": "payment-webhook-processor", "service": "AWS Lambda", "status": "Degraded", "region": "us-east-1", "metric_label": "Error rate", "metric_value": "4.20%", "last_event": "Errors above threshold", "source": "DEMO"},
    {"id": "s3-audit-logs", "name": "cloudsentinel-audit-logs-prod", "service": "Amazon S3", "status": "Alarm", "region": "us-east-1", "metric_label": "Public access", "metric_value": "Blocked", "last_event": "ACL modification flagged", "source": "DEMO"},
    {"id": "apigw-v2-main", "name": "api-v2-main-gateway", "service": "Amazon API Gateway", "status": "Healthy", "region": "us-east-1", "metric_label": "p95 latency", "metric_value": "82 ms", "last_event": "Operating within budget", "source": "DEMO"},
    {"id": "cw-high-lambda-errors", "name": "HighLambdaErrors-prod", "service": "Amazon CloudWatch", "status": "Alarm", "region": "us-east-1", "metric_label": "State", "metric_value": "ALARM", "last_event": "Evaluation updated 12m ago", "source": "DEMO"},
]


def monitoring_mode() -> str:
    return get_operating_mode()


async def ensure_demo_data() -> None:
    if monitoring_mode() != "demo":
        raise RuntimeError("Demo data can only be initialized in DEMO mode.")
    async with demo_seed_lock:
        incidents = db.collection("incidents", "demo")
        security_events = db.collection("security_events", "demo")
        resources = db.collection("resources", "demo")
        if await incidents.count_documents({}) == 0:
            await incidents.insert_many(DEMO_INCIDENTS)
        if await security_events.count_documents({}) == 0:
            await security_events.insert_many(DEMO_SECURITY_EVENTS)
        if await resources.count_documents({}) == 0:
            await resources.insert_many(DEMO_RESOURCES)


def integration_status() -> IntegrationStatus:
    mode = monitoring_mode()
    if mode == "live":
        message = "LIVE AWS read-only mode is configured server-side. AWS credentials are not exposed to the browser."
    else:
        message = "Deterministic DEMO telemetry is active. AWS live mode is disabled."
    if db.persistence_mode == "memory-demo":
        message += " MongoDB is unavailable; data is held in memory only and will be lost when the backend stops."
    return IntegrationStatus(
        mode=mode,
        adapter="AWS Adapter" if mode == "live" else "Demo Adapter",
        configured=mode == "live",
        credentials_exposed_to_browser=False,
        status="ready" if mode == "live" else "active",
        region=os.environ.get("AWS_REGION", "us-east-1"),
        persistence_mode=db.persistence_mode,
        message=message,
    )


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        service="cloudsentinel-api",
        mode=monitoring_mode(),
        persistence_mode=db.persistence_mode,
    )


@router.get("/dashboard/summary", response_model=DashboardSummary)
async def dashboard_summary() -> DashboardSummary:
    mode = monitoring_mode()
    if mode == "demo":
        await ensure_demo_data()
    resources_collection = db.collection("resources", mode)
    incidents_collection = db.collection("incidents", mode)
    security_events_collection = db.collection("security_events", mode)
    resources = [Resource(**item) for item in await resources_collection.find().to_list(500)]
    incidents = [Incident(**item) for item in await incidents_collection.find().to_list(500)]
    security_count = await security_events_collection.count_documents({})
    if mode == "live":
        try:
            resources = await asyncio.to_thread(list_resources)
            security_count = len(await asyncio.to_thread(list_security_events))
        except AWSAdapterUnavailable as exc:
            raise HTTPException(status_code=503, detail="AWS live adapter is unavailable") from exc
    healthy = sum(resource.status == "Healthy" for resource in resources)
    critical = sum(incident.severity == "Critical" and incident.status != "Resolved" for incident in incidents)
    warning = sum(incident.severity in ("High", "Medium") and incident.status != "Resolved" for incident in incidents)
    services = sorted({resource.service for resource in resources})
    health_rows = [ResourceHealth(service=service, total=sum(resource.service == service for resource in resources), healthy=sum(resource.service == service and resource.status == "Healthy" for resource in resources), degraded=sum(resource.service == service and resource.status != "Healthy" for resource in resources)) for service in services]
    severity_distribution = [ChartPoint(label=severity, value=sum(incident.severity == severity for incident in incidents)) for severity in ("Critical", "High", "Medium", "Low")]
    trend = [TrendPoint(label=label, incidents=max(0, len(incidents) - offset), security_events=max(1, security_count - offset)) for label, offset in (("00:00", 4), ("06:00", 3), ("12:00", 2), ("18:00", 1), ("Now", 0))] if mode == "demo" else []
    incidents.sort(key=lambda item: item.detected_at, reverse=True)
    return DashboardSummary(mode=mode, persistence_mode=db.persistence_mode, monitored_resources=len(resources), healthy_resources=healthy, critical_incidents=critical, warning_incidents=warning, total_incidents=len(incidents), security_events=security_count, infrastructure_health=round((healthy / len(resources) * 100) if resources else 0, 1), last_sync=datetime.now(timezone.utc), severity_distribution=severity_distribution, resource_health=health_rows, incident_trends=trend, recent_activity=incidents[:5])


@router.get("/incidents", response_model=IncidentListResponse)
async def get_incidents(search: str = "", severity: str = "All", status_filter: str = Query("All", alias="status"), service: str = "All", sort: str = "newest") -> IncidentListResponse:
    mode = monitoring_mode()
    if mode == "demo":
        await ensure_demo_data()
    query = [Incident(**item) for item in await db.collection("incidents", mode).find().to_list(500)]
    needle = search.lower().strip()
    if needle:
        query = [item for item in query if needle in f"{item.id} {item.title} {item.resource_id}".lower()]
    if severity != "All":
        query = [item for item in query if item.severity == severity]
    if status_filter != "All":
        query = [item for item in query if item.status == status_filter]
    if service != "All":
        query = [item for item in query if item.service == service]
    if sort == "severity":
        order = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}
        query.sort(key=lambda item: (order[item.severity], -item.detected_at.timestamp()))
    else:
        query.sort(key=lambda item: item.detected_at, reverse=True)
    return IncidentListResponse(items=query, total=len(query), mode=mode)


@router.get("/incidents/{incident_id}", response_model=Incident)
async def get_incident(incident_id: str) -> Incident:
    mode = monitoring_mode()
    if mode == "demo":
        await ensure_demo_data()
    item = await db.collection("incidents", mode).find_one({"id": incident_id})
    if not item:
        raise HTTPException(status_code=404, detail="Incident not found")
    return Incident(**item)


@router.post("/incidents", response_model=Incident, status_code=status.HTTP_201_CREATED)
async def create_incident(payload: IncidentCreate) -> Incident:
    mode = monitoring_mode()
    item = Incident(
        id=f"INC-MANUAL-{uuid4().hex[:8].upper()}",
        detected_at=datetime.now(timezone.utc),
        status="Open",
        source="DEMO" if mode == "demo" else "MANUAL",
        **payload.model_dump(exclude={"source"}),
    )
    await db.collection("incidents", mode).insert_one(item.model_dump())
    logger.info("incident_created id=%s source=%s severity=%s", item.id, item.source, item.severity)
    return item


@router.patch("/incidents/{incident_id}/status", response_model=Incident)
async def update_incident_status(incident_id: str, payload: IncidentStatusUpdate) -> Incident:
    mode = monitoring_mode()
    incidents = db.collection("incidents", mode)
    result = await incidents.update_one({"id": incident_id}, {"$set": {"status": payload.status}})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Incident not found")
    item = await incidents.find_one({"id": incident_id})
    return Incident(**item)


@router.get("/security/events", response_model=SecurityEventListResponse)
async def get_security_events() -> SecurityEventListResponse:
    mode = monitoring_mode()
    if mode == "live":
        try:
            events = await asyncio.to_thread(list_security_events)
        except AWSAdapterUnavailable as exc:
            raise HTTPException(status_code=503, detail="AWS live adapter is unavailable") from exc
    else:
        await ensure_demo_data()
        events = [SecurityEvent(**item) for item in await db.collection("security_events", mode).find().to_list(500)]
    events.sort(key=lambda item: item.event_time, reverse=True)
    return SecurityEventListResponse(items=events, total=len(events), mode=mode)


@router.get("/resources", response_model=ResourceListResponse)
async def get_resources() -> ResourceListResponse:
    mode = monitoring_mode()
    if mode == "live":
        try:
            resources = await asyncio.to_thread(list_resources)
        except AWSAdapterUnavailable as exc:
            raise HTTPException(status_code=503, detail="AWS live adapter is unavailable") from exc
    else:
        await ensure_demo_data()
        resources = [Resource(**item) for item in await db.collection("resources", mode).find().to_list(500)]
    return ResourceListResponse(items=resources, total=len(resources), mode=mode)


@router.post("/simulate-incident", response_model=Incident, status_code=status.HTTP_201_CREATED)
async def simulate_incident(payload: SimulateIncidentRequest) -> Incident:
    if monitoring_mode() != "demo":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Incident simulation is only available in DEMO mode.",
        )
    incident = scenario_to_incident(payload.scenario_id)
    await db.collection("incidents", "demo").insert_one(incident.model_dump())
    logger.info("demo_incident_simulated id=%s scenario=%s", incident.id, payload.scenario_id)
    return incident


@router.get("/integration/status", response_model=IntegrationStatus)
async def get_integration_status() -> IntegrationStatus:
    return integration_status()