from __future__ import annotations

import pandas as pd
import numpy as np

def compute_path_metrics(bars: pd.DataFrame, anchors_df: pd.DataFrame, segments: pd.DataFrame) -> pd.DataFrame:
    if segments.empty: return pd.DataFrame()
    rows = []
    close = pd.to_numeric(bars["close"], errors="coerce")
    high = pd.to_numeric(bars["high"], errors="coerce")
    low = pd.to_numeric(bars["low"], errors="coerce")
    
    # Calculate ATR for normalization
    tr = pd.concat([(high - low).abs(), (high - close.shift(1)).abs(), (low - close.shift(1)).abs()], axis=1).max(axis=1)
    atr = tr.rolling(14).mean()

    for _, seg in segments.iterrows():
        entry_i, exit_i = int(seg["entry_bar_index"]), int(seg["exit_bar_index"])
        window = bars.iloc[entry_i : exit_i + 1]
        if window.empty: continue
        
        dir = int(seg["direction_sign"])
        p_entry = float(seg["entry_price"])
        a_val = float(atr.iloc[entry_i]) if not np.isnan(atr.iloc[entry_i]) else 1.0
        
        w_high, w_low = window["high"].max(), window["low"].min()
        mfe = (w_high - p_entry) if dir > 0 else (p_entry - w_low)
        mae = (p_entry - w_low) if dir > 0 else (w_high - p_entry)
        
        rows.append({"segment_id": seg["segment_id"], "mfe_usd": mfe, "mae_usd": mae, "mfe_atr": mfe / a_val, "mae_atr": mae / a_val})
    return pd.DataFrame(rows)
