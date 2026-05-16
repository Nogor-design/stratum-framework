from __future__ import annotations

from typing import Dict, List
import numpy as np
import pandas as pd
from .models import EngineConfig

def _sign(x: float) -> int:
    return 1 if x > 0 else (-1 if x < 0 else 0)

def _crossed(prev_diff: float, curr_diff: float) -> bool:
    if np.isnan(prev_diff) or np.isnan(curr_diff): return False
    return _sign(prev_diff) != _sign(curr_diff)

def detect_segments(bars: pd.DataFrame, anchors_df: pd.DataFrame, config: EngineConfig, *, run_id: str) -> pd.DataFrame:
    rows: List[Dict] = []
    bars, anchors_df = bars.copy().reset_index(drop=True), anchors_df.copy().reset_index(drop=True)
    close = pd.to_numeric(bars["close"], errors="coerce")
    
    for anchor_col in [c for c in anchors_df.columns if c != "timestamp"]:
        anchor = pd.to_numeric(anchors_df[anchor_col], errors="coerce")
        active, seg_n = None, 0
        for i in range(1, len(bars)):
            a_p, a_n = anchor.iloc[i-1], anchor.iloc[i]
            c_p, c_n = close.iloc[i-1], close.iloc[i]
            if np.isnan(a_p) or np.isnan(a_n) or np.isnan(c_p) or np.isnan(c_n): continue
            
            p_diff, c_diff = c_p - a_p, c_n - a_n
            if active is None:
                if _crossed(p_diff, c_diff):
                    dir = 1 if c_diff > 0 else -1
                    active = {"segment_id": f"{run_id}::{anchor_col}::{seg_n}", "run_id": run_id, "anchor_id": anchor_col, "direction": "long" if dir > 0 else "short", "direction_sign": dir, "entry_ts": bars.loc[i, "timestamp"], "entry_bar_index": i, "entry_price": float(c_n), "entry_anchor_value": float(a_n), "re_cross_count": 0, "censored": True}
                    seg_n += 1
                continue

            active["re_cross_count"] += int(_crossed(p_diff, c_diff))
            if (i - active["entry_bar_index"]) >= config.min_bars_after_entry and (_sign(c_diff) == 0 or _crossed(p_diff, c_diff)):
                rows.append({**active, "exit_ts": bars.loc[i, "timestamp"], "exit_bar_index": i, "exit_price": float(c_n), "exit_anchor_value": float(a_n), "bars_held": int(i - active["entry_bar_index"]), "censored": False})
                active = None
        if active: rows.append({**active, "exit_ts": bars.iloc[-1]["timestamp"], "exit_bar_index": len(bars)-1, "exit_price": float(close.iloc[-1]), "exit_anchor_value": float(anchor.iloc[-1]), "bars_held": int(len(bars)-1-active["entry_bar_index"]), "censored": True})

    out = pd.DataFrame(rows)
    if not out.empty:
        for c in ["entry_ts", "exit_ts"]: out[c] = pd.to_datetime(out[c], utc=True).dt.tz_convert("America/Denver")
    return out
