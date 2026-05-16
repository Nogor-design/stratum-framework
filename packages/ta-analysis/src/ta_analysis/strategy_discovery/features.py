from __future__ import annotations

from typing import Any, Dict, List, Optional
import pandas as pd
import numpy as np
from ta_analysis.sessions.discovery import session_label_from_hour as _session_label

def _tz_to_naive_utc(s: pd.Series) -> pd.Series:
    s = pd.to_datetime(s)
    return s.dt.tz_convert("UTC").dt.tz_localize(None) if s.dt.tz else s

def build_feature_matrix(trades: pd.DataFrame, *, bars_with_regime: Optional[pd.DataFrame] = None) -> pd.DataFrame:
    res = trades.copy()
    if "entry_time" in res.columns:
        dt = pd.to_datetime(res["entry_time"])
        local = dt.dt.tz_convert("America/Denver") if dt.dt.tz else dt
        res["entry_hour"] = local.dt.hour
        res["session_label"] = res["entry_hour"].apply(lambda h: _session_label(int(h)) if pd.notna(h) else "other")
        
    if bars_with_regime is not None and not bars_with_regime.empty and "entry_time" in res.columns:
        try:
            t_ts, b_ts = _tz_to_naive_utc(res["entry_time"]), _tz_to_naive_utc(bars_with_regime["dt"])
            tmp_t = pd.DataFrame({"_ts": t_ts}, index=res.index).sort_values("_ts")
            tmp_b = bars_with_regime.copy()
            tmp_b["_ts"] = b_ts
            tmp_b = tmp_b.sort_values("_ts")
            
            merged = pd.merge_asof(tmp_t, tmp_b, on="_ts", direction="backward").reindex(res.index)
            for c in ["regime", "vol_regime", "trend_direction", "adx", "atr"]:
                if c in merged.columns: res[c] = merged[c].values
        except: pass
    return res
