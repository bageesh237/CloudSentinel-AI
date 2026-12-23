from datetime import datetime, timezone

def today_iso() -> str:
    return datetime.now(timezone.utc).date().isoformat()
