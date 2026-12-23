from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field

Severity = Literal["Critical", "High", "Medium", "Low"]
IncidentStatus = Literal["Open", "Investigating", "Resolved"]

class HealthResponse(BaseModel):
    status: str
    service: str
    mode: str
    persistence_mode: Literal["mongodb", "memory-demo"]

class Incident(BaseModel):
    id: str
    title: str
    description: str
    service: str
    resource_id: str
    severity: Severity
    detected_at: datetime
    status: IncidentStatus
    root_cause: str
    recommended_solution: str
    source: str = "DEMO"
    detection_rule: str

class IncidentCreate(BaseModel):
    title: str
    description: str
    service: str
    resource_id: str
    severity: Severity
    root_cause: str
    recommended_solution: str
    source: str = "DEMO"
    detection_rule: str = "MANUAL"

class IncidentStatusUpdate(BaseModel):
    status: IncidentStatus

class IncidentListResponse(BaseModel):
    items: list[Incident]
    total: int
    mode: str

class ChartPoint(BaseModel):
    label: str
    value: int

class TrendPoint(BaseModel):
    label: str
    incidents: int
    security_events: int

class ResourceHealth(BaseModel):
    service: str
    total: int
    healthy: int
    degraded: int

class DashboardSummary(BaseModel):
    mode: str
    persistence_mode: Literal["mongodb", "memory-demo"]
    monitored_resources: int
    healthy_resources: int
    critical_incidents: int
    warning_incidents: int
    total_incidents: int
    security_events: int
    infrastructure_health: float
    last_sync: datetime
    severity_distribution: list[ChartPoint]
    resource_health: list[ResourceHealth]
    incident_trends: list[TrendPoint]
    recent_activity: list[Incident]

class SecurityEvent(BaseModel):
    id: str
    event_time: datetime
    event_name: str
    source: str
    principal: str
    source_ip: str
    region: str
    rule_id: str
    rule_type: str
    risk: Severity
    recommendation: str
    is_demo: bool = True

class SecurityEventListResponse(BaseModel):
    items: list[SecurityEvent]
    total: int
    mode: str

class Resource(BaseModel):
    id: str
    name: str
    service: str
    status: str
    region: str
    metric_label: str
    metric_value: str
    last_event: str
    source: str = "DEMO"

class ResourceListResponse(BaseModel):
    items: list[Resource]
    total: int
    mode: str

class IntegrationStatus(BaseModel):
    mode: str
    adapter: str
    configured: bool
    credentials_exposed_to_browser: bool = False
    status: str
    region: str
    persistence_mode: Literal["mongodb", "memory-demo"]
    message: str

class SimulateIncidentRequest(BaseModel):
    scenario_id: str = Field(min_length=1)
