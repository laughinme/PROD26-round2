from datetime import datetime, timedelta, UTC
from utils.rfctime import to_tz_aware

from ..errors import FieldError, raise_validation_error


def normalize_dates(
    from_: datetime | None,
    to: datetime | None,
    *,
    gap: int = 30,
    days_maximum: int = 90,
) -> tuple[datetime, datetime]:
    to = to_tz_aware(to) if to is not None else datetime.now(UTC)
    from_ = to_tz_aware(from_) if from_ is not None else to - timedelta(days=gap)
    
    if from_ >= to:
        raise_validation_error([
            FieldError(field="from", issue="from must be less than to", rejectedValue=from_.isoformat()),
            FieldError(field="to", issue="to must be more than from", rejectedValue=to.isoformat()),
        ])
    if (to - from_) > timedelta(days=days_maximum):
        raise_validation_error([
            FieldError(field="from", issue=f"gap must be less than {days_maximum} days", rejectedValue=from_.isoformat()),
            FieldError(field="to", issue=f"gap must be less than {days_maximum} days", rejectedValue=to.isoformat()),
        ])

    return from_, to
