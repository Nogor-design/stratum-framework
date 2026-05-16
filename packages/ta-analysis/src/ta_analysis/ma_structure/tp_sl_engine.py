from __future__ import annotations

import numpy as np
import pandas as pd

def build_validation_folds(df: pd.DataFrame, min_train: int = 150, min_test: int = 50) -> pd.DataFrame:
    d = df.sort_values("entry_ts").reset_index(drop=True)
    n, rows, start, fid = len(d), [], min_train, 0
    while (start + min_test) <= n:
        train, test = d.index[:start], d.index[start : start + min_test]
        rows.append({"fold_id": fid, "train_start": d.loc[train.min(), "entry_ts"], "train_end": d.loc[train.max(), "entry_ts"], "test_start": d.loc[test.min(), "entry_ts"], "test_end": d.loc[test.max(), "entry_ts"], "n_train": len(train), "n_test": len(test)})
        fid += 1; start += min_test
    return pd.DataFrame(rows)

def _compute_outcome(row, tp, sl):
    mfe, mae = row.get("mfe_atr"), row.get("mae_atr")
    if pd.isna(mfe) or pd.isna(mae): return None
    if mfe >= tp and mae >= sl: return tp if row.get("mfe_before_mae", True) else -sl
    if mfe >= tp: return tp
    if mae >= sl: return -sl
    return None

def _score_candidate(df, tp, sl):
    outcomes = [float(o) for r in df.itertuples() if (o := _compute_outcome(r._asdict(), tp, sl)) is not None]
    if not outcomes: return None
    tp_hits = sum(1 for o in outcomes if o > 0)
    tp_prob = tp_hits / len(outcomes)
    return {"tp_prob": tp_prob, "sl_prob": 1 - tp_prob, "expectancy": tp_prob * tp - (1 - tp_prob) * sl, "decisive": len(outcomes)}

def score_tp_sl_candidates(segments: pd.DataFrame, path_stats: pd.DataFrame, tp_grid: list[float], sl_grid: list[float]) -> pd.DataFrame:
    if segments.empty or path_stats.empty: return pd.DataFrame()
    df = segments.merge(path_stats, on="segment_id", how="left")
    rows = []
    for aid, g in df.groupby("anchor_id"):
        for tp in tp_grid:
            for sl in sl_grid:
                s = _score_candidate(g, tp, sl)
                if s: rows.append({"anchor_id": aid, "tp_atr": tp, "sl_atr": sl, "n_decisive": s["decisive"], "tp_prob": s["tp_prob"], "expectancy": s["expectancy"]})
    return pd.DataFrame(rows).sort_values(["anchor_id", "expectancy"], ascending=[True, False]).reset_index(drop=True)
