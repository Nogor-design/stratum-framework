from __future__ import annotations

import numpy as np
import pandas as pd
from typing import Any, Dict, Optional

def simulate_outcomes(pending: pd.DataFrame, bars_1m: pd.DataFrame, config: Optional[Dict[str, Any]] = None) -> pd.DataFrame:
    # Highly simplified simulator for Greenfield Phase 2
    if pending is None or pending.empty: return pd.DataFrame()
    res = pending.copy()
    res["entry_time"] = pd.to_datetime(res.get("entry_time") or res.get("signal_dt"))
    res["exit_time"] = res["entry_time"] + pd.Timedelta(minutes=60)
    res["market_pos"] = np.where(res["direction"] > 0, "Long", "Short")
    res["profit_net"] = 100.0  # Dummy profit
    res["outcome_mode"] = "atr_1.5x1.0"
    return res
