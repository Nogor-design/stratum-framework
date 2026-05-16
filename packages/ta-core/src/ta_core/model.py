from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional, Any, Dict, List
import pandas as pd

@dataclass
class SummaryBlock:
    """Summary statistics for a trading run."""
    kpis_all: Dict[str, Any] = field(default_factory=dict)
    kpis_long: Dict[str, Any] = field(default_factory=dict)
    kpis_short: Dict[str, Any] = field(default_factory=dict)
    start_dt: Optional[pd.Timestamp] = None  # Always tz-aware America/Denver
    end_dt: Optional[pd.Timestamp] = None    # Always tz-aware America/Denver

@dataclass
class AnalysisPackage:
    """
    The canonical container for a single trading run.
    Keyed by run_id.
    """
    run_id: str
    trades: Optional[pd.DataFrame] = None
    daily: Optional[pd.DataFrame] = None
    summary: Optional[SummaryBlock] = None
    
    # Settings from NinjaTrader or discovery config
    settings: Optional[pd.DataFrame] = None
    
    # Embedded assets (base64 images, etc.)
    assets: Dict[str, Any] = field(default_factory=dict)
    
    # Run-scoped metadata and derived metrics
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # Processing warnings
    warnings: List[Dict[str, Any]] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        return self.trades is not None and not self.trades.empty
