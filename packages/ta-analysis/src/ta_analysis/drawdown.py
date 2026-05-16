from __future__ import annotations

from dataclasses import dataclass
from typing import Optional
import numpy as np
import pandas as pd
from ta_core.time import TZ_DENVER

@dataclass(frozen=True)
class MaxDrawdownRecovery:
    run_id: str
    max_drawdown: float
    peak_time: pd.Timestamp
    trough_time: pd.Timestamp
    recovery_time: Optional[pd.Timestamp]
    recovery_duration: Optional[pd.Timedelta]
    recovered: bool

def _ensure_tz_aware(series: pd.Series, tz: str = "America/Denver") -> pd.Series:
    idx = series.index
    if not isinstance(idx, pd.DatetimeIndex):
        raise TypeError("Equity series index must be a DatetimeIndex.")
    if idx.tz is None:
        series = series.copy()
        series.index = series.index.tz_localize(tz)
    return series

def get_equity_series_from_package(pkg) -> Optional[pd.Series]:
    daily = getattr(pkg, "daily", None)
    if daily is not None and isinstance(daily, pd.DataFrame) and not daily.empty:
        colmap = {c.lower().strip(): c for c in daily.columns}
        date_col = colmap.get("date") or colmap.get("period")
        equity_col = next((colmap.get(k) for k in ["cum_net_profit", "cum. net profit", "cum net profit"] if k in colmap), None)
        if date_col and equity_col:
            df = daily[[date_col, equity_col]].dropna()
            if not df.empty:
                s = pd.Series(df[equity_col].astype(float).values, index=pd.to_datetime(df[date_col]))
                s = s.sort_index()
                s = _ensure_tz_aware(s)
                return s[~s.index.duplicated(keep="last")]

    trades = getattr(pkg, "trades", None)
    if trades is not None and isinstance(trades, pd.DataFrame) and not trades.empty:
        colmap = {c.lower().strip(): c for c in trades.columns}
        t_col = next((colmap.get(k) for k in ["exit_time", "exit time", "time"] if k in colmap), None)
        p_col = next((colmap.get(k) for k in ["profit", "pnl", "net_profit", "net profit"] if k in colmap), None)
        if t_col and p_col:
            df = trades[[t_col, p_col]].dropna()
            if not df.empty:
                s = pd.Series(np.cumsum(df[p_col].astype(float).values), index=pd.to_datetime(df[t_col])).sort_index()
                s = _ensure_tz_aware(s)
                return s[~s.index.duplicated(keep="last")]
    return None

def compute_drawdown_curve(equity: pd.Series) -> pd.DataFrame:
    equity = _ensure_tz_aware(equity.astype(float).copy())
    peak = equity.cummax()
    dd = equity - peak
    with np.errstate(divide="ignore", invalid="ignore"):
        dd_pct = np.where(peak.values != 0.0, dd.values / peak.values, np.nan)
    return pd.DataFrame({"equity": equity.values, "peak": peak.values, "drawdown": dd.values, "drawdown_pct": dd_pct}, index=equity.index)

def max_drawdown_and_recovery(run_id: str, dd: pd.DataFrame) -> Optional[MaxDrawdownRecovery]:
    if dd is None or dd.empty: return None
    trough_idx = dd["drawdown"].idxmin()
    trough_row = dd.loc[trough_idx]
    peak_val = float(trough_row["peak"])
    pre = dd.loc[:trough_idx]
    peak_times = pre.index[pre["equity"] == peak_val]
    peak_time = peak_times[-1] if len(peak_times) else pre.index[0]
    
    post = dd.loc[trough_idx:]
    rec_candidates = post.index[post["equity"] >= peak_val]
    rec_time = rec_candidates[0] if len(rec_candidates) > 0 else None
    
    return MaxDrawdownRecovery(
        run_id=run_id,
        max_drawdown=float(-trough_row["drawdown"]),
        peak_time=pd.Timestamp(peak_time),
        trough_time=pd.Timestamp(trough_idx),
        recovery_time=pd.Timestamp(rec_time) if rec_time else None,
        recovery_duration=(rec_time - trough_idx) if rec_time else None,
        recovered=rec_time is not None
    )
