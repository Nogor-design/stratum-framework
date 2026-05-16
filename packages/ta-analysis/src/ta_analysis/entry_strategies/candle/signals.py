from __future__ import annotations

import numpy as np
import pandas as pd
from typing import Any, Dict, Optional

def _add_standard_cols(df: pd.DataFrame) -> pd.DataFrame:
    rename = {"dt": "signal_dt", "open": "signal_open", "high": "signal_high", "low": "signal_low", "close": "signal_close", "body": "signal_body", "atr": "signal_atr"}
    return df.rename(columns={k: v for k, v in rename.items() if k in df.columns and v not in df.columns})

def emit_next_open(signals_df: pd.DataFrame, bars: pd.DataFrame, params: Optional[Dict[str, Any]] = None) -> pd.DataFrame:
    if signals_df is None or signals_df.empty: return pd.DataFrame()
    b = bars.sort_values("dt").reset_index(drop=True)
    b["_next_open"], b["_next_dt"] = b["open"].shift(-1), b["dt"].shift(-1)
    merged = pd.merge(_add_standard_cols(signals_df), b.dropna(subset=["_next_open"])[["dt", "_next_open", "_next_dt"]], left_on="signal_dt", right_on="dt")
    merged["entry_price"], merged["entry_time"], merged["timing_mode"] = merged["_next_open"], merged["_next_dt"], "next_open"
    return merged.drop(columns=["_next_open", "_next_dt", "dt"]).reset_index(drop=True)

def emit_entries(signals_df: pd.DataFrame, timing_mode: str, bars: Optional[pd.DataFrame] = None, params: Optional[Dict[str, Any]] = None) -> pd.DataFrame:
    if timing_mode == "next_open": return emit_next_open(signals_df, bars, params)
    # Placeholder for other modes
    return pd.DataFrame()
