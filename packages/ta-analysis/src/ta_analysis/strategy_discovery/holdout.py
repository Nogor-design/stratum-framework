from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
import pandas as pd

@dataclass(frozen=True)
class HoldoutPartition:
    is_df: pd.DataFrame
    val_df: pd.DataFrame
    holdout_df: pd.DataFrame
    is_end_ts: Optional[pd.Timestamp]
    holdout_start_ts: Optional[pd.Timestamp]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "is_count": len(self.is_df),
            "val_count": len(self.val_df),
            "holdout_count": len(self.holdout_df),
            "is_end": self.is_end_ts.isoformat() if self.is_end_ts else None,
            "holdout_start": self.holdout_start_ts.isoformat() if self.holdout_start_ts else None,
        }

def partition_trades(trades: pd.DataFrame, is_frac: float = 0.6, val_frac: float = 0.2, time_col: str = "entry_time") -> HoldoutPartition:
    if trades is None or trades.empty: return HoldoutPartition(pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), None, None)
    d = trades.sort_values(time_col).reset_index(drop=True)
    n = len(d)
    is_n = int(n * is_frac)
    val_n = int(n * val_frac)
    
    is_df = d.iloc[:is_n]
    val_df = d.iloc[is_n : is_n + val_n]
    holdout_df = d.iloc[is_n + val_n :]
    
    is_end = is_df[time_col].max() if not is_df.empty else None
    h_start = holdout_df[time_col].min() if not holdout_df.empty else None
    return HoldoutPartition(is_df, val_df, holdout_df, is_end, h_start)
