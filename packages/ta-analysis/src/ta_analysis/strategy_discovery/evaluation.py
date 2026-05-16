from __future__ import annotations

from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd
from ta_analysis.sessions.discovery import session_label_from_hour as _session_label

def _safe_float(v: Any) -> Optional[float]:
    try:
        f = float(v)
        return f if np.isfinite(f) else None
    except: return None

def _tz_to_naive_utc(s: pd.Series) -> pd.Series:
    s = pd.to_datetime(s)
    return s.dt.tz_convert("UTC").dt.tz_localize(None) if s.dt.tz else s

def compute_profit_factor(profits: pd.Series) -> Optional[float]:
    gp, gl = float(profits[profits > 0].sum()), abs(float(profits[profits < 0].sum()))
    return _safe_float(gp / gl) if gl > 0 else None

def compute_max_drawdown(profits: pd.Series) -> float:
    arr = pd.to_numeric(profits, errors="coerce").fillna(0.0).values
    if not len(arr): return 0.0
    cum = np.cumsum(arr)
    return float(np.max(np.maximum.accumulate(cum) - cum))

def compute_evaluation_metrics(trades: pd.DataFrame, profit_col: str = "profit_net") -> Dict[str, Any]:
    if trades is None or trades.empty or profit_col not in trades.columns: return {"n_trades": 0}
    p = pd.to_numeric(trades[profit_col], errors="coerce").dropna()
    n = len(p)
    if not n: return {"n_trades": 0}
    
    wr = _safe_float(sum(p > 0) / n)
    avg_t = _safe_float(p.mean())
    
    return {
        "n_trades": n, "n_winners": int(sum(p > 0)), "n_losers": int(sum(p < 0)),
        "net_profit": _safe_float(p.sum()), "profit_factor": compute_profit_factor(p),
        "win_rate": wr, "avg_trade": avg_t, "max_drawdown": compute_max_drawdown(p),
        "expectancy": avg_t # simplified
    }

def compute_regime_breakdown(trades: pd.DataFrame, bars_with_regime: pd.DataFrame, profit_col: str = "profit_net") -> Dict[str, Any]:
    if trades is None or trades.empty or bars_with_regime is None or bars_with_regime.empty: return {}
    try:
        t_work, b_work = trades.copy(), bars_with_regime.copy()
        t_work["_ts"] = _tz_to_naive_utc(pd.to_datetime(t_work["entry_time"]))
        b_work["_ts"] = _tz_to_naive_utc(pd.to_datetime(b_work["dt"]))
        
        merged = pd.merge_asof(t_work.sort_values("_ts"), b_work.sort_values("_ts"), left_on="_ts", right_on="_ts", direction="backward")
        res = {}
        for col in ["regime", "vol_regime", "trend_direction"]:
            if col in merged.columns:
                res[f"by_{col}"] = {str(k): {"n_trades": len(g), "net_profit": float(g[profit_col].sum())} for k, g in merged.groupby(col)}
        return res
    except: return {}
