from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Any, Dict, Iterable, Optional
import pandas as pd

@dataclass(frozen=True)
class DailyOutcome:
    day: date
    status: str
    net_profit: float
    trades: int

def _find_col(df: pd.DataFrame, candidates: Iterable[str]) -> Optional[str]:
    if df is None or df.empty: return None
    norm = lambda s: "".join(ch for ch in s.lower().strip() if ch.isalnum())
    cols = {norm(c): c for c in df.columns}
    for cand in candidates:
        if norm(cand) in cols: return cols[norm(cand)]
    return None

def derive_daily_outcomes_for_package(pkg: Any) -> Dict[str, Any]:
    daily_df = None
    source = "analysis_by_day"
    for attr in ["analysis_by_day", "daily", "daily_analysis", "analysis_daily"]:
        candidate = getattr(pkg, attr, None)
        if isinstance(candidate, pd.DataFrame) and not candidate.empty:
            daily_df, source = candidate, attr
            break

    if isinstance(daily_df, pd.DataFrame) and not daily_df.empty:
        day_col = _find_col(daily_df, ["Period", "Date", "Day", "date"])
        np_col = _find_col(daily_df, ["Net profit", "net_profit"])
        tr_col = _find_col(daily_df, ["Total trades", "Trades", "trade_count"])
        if day_col and np_col:
            days = pd.to_datetime(daily_df[day_col], errors="coerce").dt.date
            pnl = pd.to_numeric(daily_df[np_col], errors="coerce").fillna(0.0)
            trades = pd.to_numeric(daily_df[tr_col], errors="coerce").fillna(0).astype(int) if tr_col else (pnl != 0.0).astype(int)
            
            by_date = {}
            for d, v, t in zip(days, pnl, trades):
                if pd.isna(d): continue
                status = "NO_TRADE" if t <= 0 else ("WIN" if v > 0 else ("LOSS" if v < 0 else "FLAT"))
                by_date[d.isoformat()] = {"status": status, "net_profit": float(v), "trades": int(t)}
            return {"by_date": by_date, "source": source}

    trades_df = getattr(pkg, "trades", None)
    if isinstance(trades_df, pd.DataFrame) and not trades_df.empty:
        exit_col = _find_col(trades_df, ["Exit time", "ExitTime", "Exit"])
        pnl_col = _find_col(trades_df, ["Profit", "P&L", "PnL"])
        if exit_col and pnl_col:
            df = trades_df.copy()
            df["day"] = pd.to_datetime(df[exit_col], errors="coerce").dt.date
            df["pnl"] = pd.to_numeric(df[pnl_col], errors="coerce").fillna(0.0)
            g = df.dropna(subset=["day"]).groupby("day").agg(net_profit=("pnl", "sum"), trades=("pnl", "size")).reset_index()
            by_date = {}
            for _, r in g.iterrows():
                status = "NO_TRADE" if r["trades"] <= 0 else ("WIN" if r["net_profit"] > 0 else ("LOSS" if r["net_profit"] < 0 else "FLAT"))
                by_date[r["day"].isoformat()] = {"status": status, "net_profit": float(r["net_profit"]), "trades": int(r["trades"])}
            return {"by_date": by_date, "source": "trades"}
    
    return {"by_date": {}, "source": "none"}
