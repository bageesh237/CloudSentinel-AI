import type { Incident } from "@/lib/types";

export interface AnalysisStep { title: string; body: string; }
export interface IncidentAnalysis { steps: AnalysisStep[]; query: string; remediation: string; }

export function analyzeIncident(incident: Incident): IncidentAnalysis {
  const serviceContext = `${incident.service} resource ${incident.resource_id}`;
  return {
    steps: [
      { title: "1. What happened?", body: `${incident.title} was detected on ${serviceContext}. The recorded signal is: ${incident.description}` },
      { title: "2. Why might it have happened?", body: `${incident.root_cause} Validate the timeline against the deployment record and adjacent service telemetry before changing configuration.` },
      { title: "3. What is the potential impact?", body: `${incident.severity} severity indicates a possible effect on availability, latency, access boundaries, or downstream processing. Confirm the blast radius from CloudWatch and CloudTrail evidence; no live metric is inferred here.` },
      { title: "4. What should the Cloud Engineer investigate?", body: `Review the ${incident.detection_rule} rule inputs, recent CloudWatch logs, relevant CloudTrail API calls, and the owning team's change record for ${incident.resource_id}.` },
      { title: "5. What is the recommended remediation?", body: `${incident.recommended_solution} Require human approval before applying any production change.` },
      { title: "6. How can this issue be prevented?", body: "Add an IaC guardrail, a focused CloudWatch alarm, an EventBridge rule test, and an operational runbook with an explicit rollback owner." },
    ],
    query: `fields @timestamp, @message
| filter @message like /${incident.id}/ or @message like /${incident.service}/
| sort @timestamp desc
| limit 50`,
    remediation: `# Human-approved remediation checklist
# Incident: ${incident.id}
# Resource: ${incident.resource_id}
aws cloudwatch describe-alarms --region us-east-1
# Inspect the owning resource and apply only after review`,
  };
}