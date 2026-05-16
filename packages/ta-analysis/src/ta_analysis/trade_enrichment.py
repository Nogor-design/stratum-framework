from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional
import pandas as pd
from ta_analysis.indicators.registry import IndicatorSpec, DEFAULT_INDICATORS

def _norm(s: str) -> str:
    return "".join(ch for ch in (s or "").lower() if ch.isalnum())

def _find_col(df: pd.DataFrame, candidates: List[str]) -> Optional[str]:
    if df is None or df.empty: return None
    nmap = {_norm(c): c for c in df.columns}
    for cand in candidates:
        if _norm(cand) in nmap: return nmap[_norm(cand)]
    return None

@dataclass(frozen=True)
class TradeEnrichmentConfig:
    timeframe: str = "5m"
    indicator_specs: List[IndicatorSpec] = None
    window_prev_bars: int = 1

def enrich_trades_with_bars_and_indicators(trades: pd.DataFrame, bars: pd.DataFrame, cfg: TradeEnrichmentConfig) -> pd.DataFrame:
    if trades is None or trades.empty: return trades
    if bars is None or bars.empty: return trades.copy()
    
    e_col = _find_col(trades, ["entry_time", "entry_dt"])
    if not e_col: return trades.copy()
    
    out = trades.copy()
    out[e_col] = pd.to_datetime(out[e_col])
    b = bars.copy()
    b["dt"] = pd.to_datetime(b["dt"])
    if cfg.indicator_specs: b = DEFAULT_INDICATORS.apply(b, cfg.indicator_specs)
    
    # Simple merge_asof for enrichment
    tmp = out[[e_col]].sort_values(e_col)
    merged = pd.merge_asof(tmp, b, left_on=e_col, right_on="dt", direction="backward")
    
    # Prefix bar columns
    rename = {c: f"entry_bar_{c}" for c in b.columns}
    merged = merged.rename(columns=rename)
    out = pd.concat([out.reset_index(drop=True), merged.drop(columns=[f"entry_bar_{e_col}"]).reset_index(drop=True)], axis=1)
    return out
