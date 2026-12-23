"""Optional read-only AWS adapter. Disabled unless explicitly enabled server-side."""
import os
from datetime import datetime, timezone
from models.cloudsentinel import Resource, SecurityEvent
from lib.runtime import RuntimeConfigurationError, get_operating_mode

class AWSAdapterUnavailable(RuntimeError):
    pass

def _session():
    try:
        mode = get_operating_mode()
    except RuntimeConfigurationError as exc:
        raise AWSAdapterUnavailable(str(exc)) from exc
    if mode != "live":
        raise AWSAdapterUnavailable("AWS reads are unavailable in DEMO mode.")
    try:
        import boto3
        return boto3.Session(region_name=os.getenv("AWS_REGION", "us-east-1"))
    except Exception as exc:
        raise AWSAdapterUnavailable("AWS SDK/session unavailable") from exc

def list_resources() -> list[Resource]:
    session = _session()
    region = session.region_name or "us-east-1"
    result: list[Resource] = []
    try:
        lam = session.client("lambda")
        for item in lam.list_functions().get("Functions", [])[:100]:
            result.append(Resource(id=item["FunctionArn"], name=item["FunctionName"], service="AWS Lambda",
                status="Healthy", region=region, metric_label="Runtime", metric_value=item.get("Runtime") or "unknown",
                last_event="Function metadata read", source="AWS"))
        s3 = session.client("s3")
        for item in s3.list_buckets().get("Buckets", [])[:100]:
            result.append(Resource(id=item["Name"], name=item["Name"], service="Amazon S3", status="Healthy",
                region=region, metric_label="Created", metric_value=str(item.get("CreationDate", "")),
                last_event="Bucket metadata read", source="AWS"))
    except Exception as exc:
        raise AWSAdapterUnavailable("Unable to read AWS resources with configured permissions") from exc
    return result

def list_security_events() -> list[SecurityEvent]:
    session = _session()
    try:
        events = session.client("cloudtrail").lookup_events(MaxResults=50).get("Events", [])
        return [SecurityEvent(id=e.get("EventId") or str(i), event_time=e.get("EventTime") or datetime.now(timezone.utc),
            event_name=e.get("EventName") or "Unknown", source=e.get("EventSource") or "unknown",
            principal="AWS principal (details omitted)", source_ip="unknown", region=session.region_name or "us-east-1",
            rule_id="UNCLASSIFIED", rule_type="Observed", risk="Low",
            recommendation="Review this event in CloudTrail and correlate it with an approved change.", is_demo=False)
            for i, e in enumerate(events)]
    except Exception as exc:
        raise AWSAdapterUnavailable("Unable to read CloudTrail events") from exc
