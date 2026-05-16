from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional, Any, Dict, List
import pandas as pd

@dataclass
class OptimizationBatch:
    """Represents one imported NinjaTrader Optimization CSV export."""
    batch_id: str
    source_path: Path
    strategy_name: str
    instrument: Optional[str]
    imported_at: datetime
    results: pd.DataFrame
    parameter_names: List[str]
    metric_columns: List[str]
    warnings: List[Dict[str, Any]]
    row_count: int
    successfully_parsed_rows: int

    @property
    def failed_rows(self) -> int:
        return self.row_count - self.successfully_parsed_rows

@dataclass
class OptimizationStore:
    """Holds all imported OptimizationBatch objects, keyed by batch_id."""
    batches: Dict[str, OptimizationBatch] = field(default_factory=dict)

    def add(self, batch: OptimizationBatch) -> None:
        self.batches[batch.batch_id] = batch

    @property
    def is_empty(self) -> bool:
        return len(self.batches) == 0

    def combined_results(self) -> Optional[pd.DataFrame]:
        if self.is_empty: return None
        parts = []
        for bid, batch in self.batches.items():
            if batch.results is not None and not batch.results.empty:
                df = batch.results.copy()
                df.insert(0, "batch_id", bid)
                parts.append(df)
        return pd.concat(parts, ignore_index=True) if parts else None
