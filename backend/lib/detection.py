from datetime import datetime, timezone
from uuid import uuid4
from models.cloudsentinel import Incident

SCENARIOS = {
    "lambda_throttle": {
        "title": "Lambda concurrency exhaustion",
        "description": "Synthetic telemetry indicates throttling and elevated invocation failures.",
        "service": "AWS Lambda", "resource_id": "arn:aws:lambda:us-east-1:000000000000:function:demo-worker",
        "severity": "Critical", "root_cause": "Burst concurrency exceeded the configured concurrency budget.",
        "recommended_solution": "Review concurrency metrics, add queue buffering, and tune reserved concurrency.",
        "detection_rule": "LAMBDA-ERROR-THRESHOLD",
    },
    "s3_public_exposure": {
        "title": "S3 public access configuration changed",
        "description": "A synthetic security event indicates a public-access setting change.",
        "service": "Amazon S3", "resource_id": "arn:aws:s3:::cloudsentinel-demo-audit",
        "severity": "Critical", "root_cause": "A storage access control change may weaken the intended private boundary.",
        "recommended_solution": "Restore private access, verify Block Public Access, and review the change history.",
        "detection_rule": "CLOUDTRAIL-S3-PUBLIC-ACL",
    },
    "apigw_502_spike": {
        "title": "API Gateway 502 error spike",
        "description": "Synthetic gateway telemetry indicates elevated integration failures.",
        "service": "Amazon API Gateway", "resource_id": "demo-api/stage/prod",
        "severity": "High", "root_cause": "A downstream integration is timing out under load.",
        "recommended_solution": "Compare p95 latency with timeout settings and move retries behind an idempotent queue.",
        "detection_rule": "APIGW-5XX-THRESHOLD",
    },
    "iam_wildcard_admin": {
        "title": "Unexpected privileged IAM policy attachment",
        "description": "Synthetic CloudTrail event indicates an unplanned privilege change.",
        "service": "AWS IAM", "resource_id": "arn:aws:iam::000000000000:role/demo-workload",
        "severity": "High", "root_cause": "A broad policy was attached outside the expected deployment workflow.",
        "recommended_solution": "Verify the actor and ticket, remove excess privilege, and add a permission boundary.",
        "detection_rule": "CLOUDTRAIL-IAM-PRIVILEGE-ESCALATION",
    },
}

def classify_severity(score: float) -> str:
    if score >= 90: return "Critical"
    if score >= 70: return "High"
    if score >= 40: return "Medium"
    return "Low"

def scenario_to_incident(scenario_id: str) -> Incident:
    if scenario_id not in SCENARIOS:
        raise ValueError(f"Unknown scenario: {scenario_id}")
    item = SCENARIOS[scenario_id]
    return Incident(id=f"INC-DEMO-{uuid4().hex[:8].upper()}", detected_at=datetime.now(timezone.utc),
                    status="Open", source="DEMO", **item)
