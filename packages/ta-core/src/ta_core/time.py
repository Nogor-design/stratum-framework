from __future__ import annotations

from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import pandas as pd
from typing import Union, Optional

# The authoritative timezone for all canonical timestamps
TZ_DENVER = ZoneInfo("America/Denver")
TZ_ET = ZoneInfo("America/New_York")
TZ_UTC = timezone.utc

def ensure_tz_aware(
    dt: Union[datetime, pd.Timestamp, pd.Series], 
    tz: Union[str, ZoneInfo] = TZ_DENVER
) -> Union[datetime, pd.Timestamp, pd.Series]:
    """
    Ensure a datetime object or pandas Series is timezone-aware.
    If naive, it is localized to the provided timezone.
    If already aware, it is converted to the provided timezone.
    """
    if isinstance(dt, pd.Series):
        if dt.dt.tz is None:
            return dt.dt.localize(tz)
        return dt.dt.astimezone(tz)
    
    if dt.tzinfo is None:
        if isinstance(dt, pd.Timestamp):
            return dt.tz_localize(tz)
        return dt.replace(tzinfo=tz)
    
    if isinstance(dt, pd.Timestamp):
        return dt.tz_convert(tz)
    return dt.astimezone(tz)

def to_denver(dt: Union[datetime, pd.Timestamp]) -> Union[datetime, pd.Timestamp]:
    """Shortcut to ensure a datetime is in America/Denver."""
    return ensure_tz_aware(dt, TZ_DENVER)

def now_denver() -> datetime:
    """Return the current time in America/Denver."""
    return datetime.now(TZ_DENVER)
