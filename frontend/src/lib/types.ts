export type Severity = "Critical" | "High" | "Medium" | "Low";
export type IncidentStatus = "Open" | "Investigating" | "Resolved";
export interface HealthResponse { status: string; service: string; mode: string; persistence_mode: "mongodb" | "memory-demo"; }
export interface Incident {
  id: string; title: string; description: string; service: string; resource_id: string;
  severity: Severity; detected_at: string; status: IncidentStatus; root_cause: string;
  recommended_solution: string; source: "DEMO" | "AWS" | "MANUAL"; detection_rule: string;
}
export interface IncidentListResponse { items: Incident[]; total: number; mode: string; }
export interface ChartPoint { label: string; value: number; }
export interface TrendPoint { label: string; incidents: number; security_events: number; }
export interface ResourceHealth { service: string; total: number; healthy: number; degraded: number; }
export interface DashboardSummary {
  mode: string; persistence_mode: "mongodb" | "memory-demo" | "unknown"; monitored_resources: number; healthy_resources: number; critical_incidents: number;
  warning_incidents: number; total_incidents: number; security_events: number;
  infrastructure_health: number; last_sync: string; severity_distribution: ChartPoint[];
  resource_health: ResourceHealth[]; incident_trends: TrendPoint[]; recent_activity: Incident[];
}
export interface SecurityEvent {
  id: string; event_time: string; event_name: string; source: string; principal: string;
  source_ip: string; region: string; rule_id: string; rule_type: "Configured" | "Synthetic" | "Observed";
  risk: Severity; recommendation: string; is_demo: boolean;
}
export interface SecurityEventListResponse { items: SecurityEvent[]; total: number; mode: string; }
export interface Resource {
  id: string; name: string; service: string; status: "Healthy" | "Degraded" | "Alarm" | "Unknown";
  region: string; metric_label: string; metric_value: string; last_event: string; source: "DEMO" | "AWS";
}
export interface ResourceListResponse { items: Resource[]; total: number; mode: string; }
export interface IntegrationStatus {
  mode: string; adapter: "Demo Adapter" | "AWS Adapter"; configured: boolean;
  credentials_exposed_to_browser: boolean; status: "active" | "disabled" | "ready" | "error";
  region: string; persistence_mode: "mongodb" | "memory-demo"; message: string;
}