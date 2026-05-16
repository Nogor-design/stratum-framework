from __future__ import annotations

import pandas as pd
from .models import AnchorSpec

def extract_anchors_from_settings(settings_df: Optional[pd.DataFrame], strategy_family: str) -> List[AnchorSpec]:
    if settings_df is None or settings_df.empty: return []
    # Simplified extraction logic
    anchors = []
    for _, row in settings_df.iterrows():
        item = str(row.get("item", "")).lower()
        if "period" in item or "length" in item:
            try:
                val = int(float(row.get("value")))
                if val > 1: anchors.append(AnchorSpec("SMA", val))
            except: continue
    return anchors
