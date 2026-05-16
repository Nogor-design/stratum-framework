from __future__ import annotations

import numpy as np
import pandas as pd
from .models import AnchorSpec

def validate_market_bars(df: pd.DataFrame) -> None:
    if not {"open", "high", "low", "close"}.issubset(df.columns): raise ValueError("Missing price columns")
    idx = df.index if isinstance(df.index, pd.DatetimeIndex) else pd.to_datetime(df.get("dt") or df.get("timestamp"))
    if idx.tz is None: raise ValueError("Market bars must be tz-aware")

def ensure_datetime_index(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    if not isinstance(out.index, pd.DatetimeIndex):
        t_col = "timestamp" if "timestamp" in out.columns else "dt"
        if t_col not in out.columns: raise ValueError("No time column found")
        out.index = pd.to_datetime(out[t_col])
    if out.index.tz is None: raise ValueError("Market bars must be tz-aware")
    return out.sort_index()

def compute_anchor_series(df: pd.DataFrame, spec: AnchorSpec) -> pd.Series:
    s = pd.to_numeric(df[spec.source.lower()], errors="coerce")
    f = spec.family.upper()
    if f == "SMA": return s.rolling(spec.length, min_periods=spec.length).mean()
    if f == "EMA": return s.ewm(span=spec.length, adjust=False, min_periods=spec.length).mean()
    if f == "WMA":
        w = np.arange(1, spec.length + 1, dtype=float)
        w /= w.sum()
        return s.rolling(spec.length, min_periods=spec.length).apply(lambda x: float(np.dot(x, w)), raw=True)
    raise ValueError(f"Unsupported anchor: {f}")

def build_anchors_table(df: pd.DataFrame, specs: list[AnchorSpec]) -> pd.DataFrame:
    bars = ensure_datetime_index(df)
    out = pd.DataFrame(index=bars.index)
    out["timestamp"] = bars.index
    for s in specs: out[s.anchor_id] = compute_anchor_series(bars, s)
    return out.reset_index(drop=True)
