from __future__ import annotations

import re
from datetime import datetime
from zoneinfo import ZoneInfo
from typing import Any, Optional
import pandas as pd

from ta_core.time import TZ_DENVER

_MONEY_RE = re.compile(r"[,\s\$]")
_PCT_RE = re.compile(r"%\s*$")

def _is_blank(x: Any) -> bool:
    if x is None:
        return True
    s = str(x).strip()
    return s == "" or s.lower() in {"nan", "none", "null"}

def parse_int(x: Any) -> Optional[int]:
    if _is_blank(x):
        return None
    s = str(x).strip().replace(",", "")
    try:
        return int(float(s))
    except ValueError:
        return None

def parse_float(x: Any) -> Optional[float]:
    if _is_blank(x):
        return None
    s = str(x).strip().replace(",", "")
    try:
        return float(s)
    except ValueError:
        return None

def parse_money(x: Any) -> Optional[float]:
    if _is_blank(x):
        return None
    s = str(x).strip()
    neg = False
    if s.startswith("(") and s.endswith(")"):
        neg = True
        s = s[1:-1].strip()
    s = _MONEY_RE.sub("", s)
    if s.startswith("-"):
        neg = True
        s = s[1:]
    try:
        val = float(s)
    except ValueError:
        return None
    return -val if neg else val

def parse_percent(x: Any) -> Optional[float]:
    if _is_blank(x):
        return None
    s = str(x).strip()
    has_pct = s.endswith("%")
    s = _PCT_RE.sub("", s).strip().replace(",", "")
    try:
        v = float(s)
    except ValueError:
        return None
    return v / 100.0 if has_pct else v

def parse_local_dt(x: Any, tz: ZoneInfo = TZ_DENVER) -> Optional[datetime]:
    if _is_blank(x):
        return None
    s = str(x).strip()
    fmts = [
        "%m/%d/%Y %I:%M:%S %p",
        "%m/%d/%Y %H:%M:%S",
        "%m/%d/%Y %H:%M",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
    ]
    for fmt in fmts:
        try:
            naive = datetime.strptime(s, fmt)
            return naive.replace(tzinfo=tz)
        except ValueError:
            continue
    raise ValueError(f"Unrecognized datetime format: {s!r}")
