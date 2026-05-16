from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from typing import Any, Dict, Iterable, List, Optional, Tuple
import pandas as pd
from zoneinfo import ZoneInfo
from ta_core.time import TZ_DENVER, TZ_ET

@dataclass(frozen=True)
class SessionDef:
    key: str
    label: str
    start_et: time
    end_et: time
    color: str

DEFAULT_SESSIONS: List[SessionDef] = [
    SessionDef("closed", "Closed", time(17, 0), time(18, 0), "#0b0f1a"),
    SessionDef("asia", "Asia", time(19, 0), time(0, 0), "#6b7280"),
    SessionDef("london", "London", time(0, 0), time(8, 0), "#a78bfa"),
    SessionDef("ny_premarket", "NY Pre", time(8, 0), time(9, 30), "#f59e0b"),
    SessionDef("ny_rth", "NY RTH", time(9, 30), time(16, 0), "#22c55e"),
    SessionDef("ny_after", "NY After", time(16, 0), time(17, 0), "#60a5fa"),
    SessionDef("ny_evening", "NY Eve", time(18, 0), time(19, 0), "#93c5fd"),
]

def derive_trade_time_profile_for_package(pkg: Any, bin_minutes: int = 15) -> Dict[str, Any]:
    if bin_minutes <= 0 or 1440 % bin_minutes != 0: raise ValueError(f"Invalid bin_minutes: {bin_minutes}")
    bins = 1440 // bin_minutes
    active = [0] * bins
    trades = getattr(pkg, "trades", None)
    if not isinstance(trades, pd.DataFrame) or trades.empty:
        return {"tz": "America/Denver", "bin_minutes": bin_minutes, "bins": bins, "active": active}

    # Simplified overlap marking
    for _, row in trades.iterrows():
        try:
            start = pd.to_datetime(row.get("entry_time") or row.get("exit_time"))
            end = pd.to_datetime(row.get("exit_time") or row.get("entry_time"))
            if pd.isna(start) or pd.isna(end): continue
            if end < start: start, end = end, start
            
            s_min, e_min = start.hour * 60 + start.minute, end.hour * 60 + end.minute
            if end.date() != start.date() or e_min < s_min:
                for m in range(s_min, 1440, bin_minutes): active[min(bins-1, m//bin_minutes)] = 1
                for m in range(0, e_min+1, bin_minutes): active[min(bins-1, m//bin_minutes)] = 1
            else:
                for m in range(s_min, e_min+1, bin_minutes): active[min(bins-1, m//bin_minutes)] = 1
        except: continue
    return {"tz": "America/Denver", "bin_minutes": bin_minutes, "bins": bins, "active": active}
