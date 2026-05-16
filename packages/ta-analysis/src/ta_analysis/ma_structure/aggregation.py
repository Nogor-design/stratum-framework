from __future__ import annotations

import pandas as pd
from .models import AnchorSpec

def build_summary_by_anchor(segments: pd.DataFrame, path_stats: pd.DataFrame, sample_floor: int = 100) -> pd.DataFrame:
    if segments.empty or path_stats.empty: return pd.DataFrame()
    df = segments.merge(path_stats, on="segment_id", how="left")
    g = df.groupby("anchor_id").agg(n=("segment_id", "size"), med_mfe=("mfe_atr", "median"), med_mae=("mae_atr", "median")).reset_index()
    return g[g["n"] >= sample_floor].sort_values("med_mfe", ascending=False)

def build_summary_by_anchor_regime(segments: pd.DataFrame, path_stats: pd.DataFrame, regime_sample_floor: int = 75) -> pd.DataFrame:
    if segments.empty or path_stats.empty: return pd.DataFrame()
    df = segments.merge(path_stats, on="segment_id", how="left")
    if "regime" not in df.columns: return pd.DataFrame()
    g = df.groupby(["anchor_id", "regime"]).agg(n=("segment_id", "size"), med_mfe=("mfe_atr", "median")).reset_index()
    return g[g["n"] >= regime_sample_floor]
