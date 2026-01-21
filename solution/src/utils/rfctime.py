from datetime import datetime, timezone, UTC

def to_tz_aware(dt: datetime, tz: timezone = UTC) -> datetime:
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=tz)
        
    return dt
