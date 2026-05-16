from __future__ import annotations

from typing import Any, Dict, List, Optional
import pandas as pd
import json
import numpy as np

from ta_analysis.strategy_discovery.evaluation import compute_evaluation_metrics
from ta_analysis.strategy_discovery.holdout import partition_trades
from ta_analysis.strategy_discovery.slippage_stress import run_slippage_stress
from ta_analysis.strategy_discovery.validation import DEFAULT_COST_MODEL, DEFAULT_WF_CONFIG, run_validation, extract_oos_pool

def attach_hardening_metadata(result: Dict[str, Any], trades: pd.DataFrame, outcome_cfg: Dict[str, Any], hardening_cfg: Optional[Dict[str, Any]] = None, bars_with_regime: Optional[pd.DataFrame] = None) -> Dict[str, Any]:
    # Simplified hardening logic for Greenfield Phase 2
    if trades is None or trades.empty: return result
    
    val = run_validation(trades, DEFAULT_WF_CONFIG, DEFAULT_COST_MODEL)
    res = val.to_dict()
    result.update({"hardening_passed": val.passed, "validation": res})
    return result
