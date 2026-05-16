from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional, List
import pandas as pd

@dataclass(frozen=True)
class DailyMatrix:
    dates: pd.DatetimeIndex
    pnl: pd.DataFrame
    traded: pd.DataFrame
    cum: pd.DataFrame
    combined_pnl: pd.Series
    combined_cum: pd.Series
    active_count: pd.Series

def _norm_col(c: str) -> str:
    s = "".join(ch if ch.isalnum() else "_" for ch in c.strip().lower())
    while "__" in s: s = s.replace("__", "_")
    return s.strip("_")

def _find_col(cols: List[str], *candidates: str) -> Optional[str]:
    norm_map = {_norm_col(c): c for c in cols}
    for cand in candidates:
        key = _norm_col(cand)
        if key in norm_map: return norm_map[key]
    return None

def _canonicalize_daily(df: pd.DataFrame) -> Optional[pd.DataFrame]:
    cols = list(df.columns)
    date_col = _find_col(cols, "date", "period")
    pnl_col = _find_col(cols, "net_profit", "net profit", "pnl")
    if date_col is None or pnl_col is None: return None
    
    out = pd.DataFrame()
    out["date"] = pd.to_datetime(df[date_col])
    out["net_profit"] = pd.to_numeric(df[pnl_col], errors="coerce")
    
    tr_col = _find_col(cols, "trades", "total trades")
    if tr_col: out["trades"] = pd.to_numeric(df[tr_col], errors="coerce").fillna(0).astype(int)
    
    out = out.sort_values("date").reset_index(drop=True)
    agg = {"net_profit": "sum"}
    if "trades" in out.columns: agg["trades"] = "sum"
    return out.groupby("date", as_index=False).agg(agg).sort_values("date").reset_index(drop=True)

def build_daily_matrix(packages: Dict[str, object]) -> DailyMatrix:
    per_run: Dict[str, pd.DataFrame] = {}
    for rid, pkg in packages.items():
        df = getattr(pkg, "daily", None)
        if df is None or not isinstance(df, pd.DataFrame) or df.empty:
            trades = getattr(pkg, "trades", None)
            if trades is not None and not trades.empty:
                exit_col = _find_col(trades.columns, "exit_time", "exit time")
                pnl_col = _find_col(trades.columns, "profit", "pnl")
                if exit_col and pnl_col:
                    t = trades.copy()
                    t["date"] = pd.to_datetime(t[exit_col]).dt.normalize()
                    df = t.groupby("date")[pnl_col].agg(["sum", "count"]).reset_index()
                    df.columns = ["date", "net_profit", "trades"]
        
        if df is not None:
            canon = _canonicalize_daily(df)
            if canon is not None: per_run[rid] = canon

    if not per_run:
        dates = pd.DatetimeIndex([])
        empty = pd.DataFrame(index=dates)
        return DailyMatrix(dates, empty, empty.astype(bool), empty, pd.Series(dtype=float), pd.Series(dtype=float), pd.Series(dtype=int))

    all_dates = pd.DatetimeIndex(sorted(set().union(*[set(df["date"]) for df in per_run.values()])))
    pnl, traded = pd.DataFrame(index=all_dates), pd.DataFrame(index=all_dates)

    for rid, df in per_run.items():
        s = df.set_index("date")["net_profit"].reindex(all_dates)
        pnl[rid] = s
        if "trades" in df.columns:
            traded[rid] = df.set_index("date")["trades"].reindex(all_dates).fillna(0).astype(int) > 0
        else:
            traded[rid] = s.notna()

    combined_pnl = pnl.fillna(0.0).sum(axis=1)
    return DailyMatrix(
        dates=all_dates, pnl=pnl, traded=traded, cum=pnl.fillna(0.0).cumsum(),
        combined_pnl=combined_pnl, combined_cum=combined_pnl.cumsum(),
        active_count=traded.sum(axis=1).astype(int)
    )
