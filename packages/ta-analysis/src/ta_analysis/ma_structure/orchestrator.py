from __future__ import annotations

from typing import Any, Dict, List, Optional
import pandas as pd
from .models import EngineConfig, AnchorSpec
from .anchors import build_anchors_table
from .segment_detection import detect_segments
from .path_metrics import compute_path_metrics
from .aggregation import build_summary_by_anchor
from .tp_sl_engine import score_tp_sl_candidates

def run_anchor_interaction_analysis(pkg: Any, market: Any, options: Dict[str, Any]) -> Dict[str, Any]:
    if not options.get("enabled", False): return {"ok": True, "reason": "disabled"}
    
    config = EngineConfig.from_options(options)
    instrument = config.instrument or pkg.metadata.get("derived", {}).get("instrument")
    if not instrument: return {"ok": False, "reason": "No instrument"}
    
    try:
        bars = market.get_bars(instrument_root=instrument, timeframe=config.timeframe)
        if bars is None or bars.empty: return {"ok": False, "reason": "No bars"}
        
        anchors_tbl = build_anchors_table(bars, config.anchors)
        segments = detect_segments(bars, anchors_tbl, config, run_id=pkg.run_id)
        path_stats = compute_path_metrics(bars, anchors_tbl, segments)
        summary = build_summary_by_anchor(segments, path_stats)
        
        tp_sl_candidates = score_tp_sl_candidates(segments, path_stats, config.tp_grid, config.sl_grid)
        
        derived = pkg.metadata.setdefault("derived", {})
        derived["anchor_interaction"] = {"ok": True, "n_segments": len(segments), "summary": summary.to_dict(orient="records")}
        return {"ok": True, "segments": segments, "summary": summary}
    except Exception as e:
        return {"ok": False, "reason": str(e)}
