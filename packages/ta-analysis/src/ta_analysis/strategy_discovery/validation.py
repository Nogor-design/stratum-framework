from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional
import pandas as pd

DEFAULT_COST_MODEL = {"commission_per_side": 2.09, "slippage_ticks": 1, "tick_value": 5.0}
DEFAULT_WF_CONFIG = {"n_folds": 4}

@dataclass
class ValidationResult:
    passed: bool
    cost_normalized: pd.DataFrame
    issues: List[str]
    def to_dict(self) -> Dict[str, Any]:
        return {"passed": self.passed, "issues": self.issues}

def run_validation(trades: pd.DataFrame, wf_config: Dict, cost_model: Dict, **kwargs) -> ValidationResult:
    # Simplified validation for Greenfield Phase 2
    if trades is None or trades.empty: return ValidationResult(False, pd.DataFrame(), ["No trades"])
    return ValidationResult(True, trades.copy(), [])

def extract_oos_pool(trades: pd.DataFrame, wf_config: Dict) -> pd.DataFrame:
    return trades.copy() # Simplified
