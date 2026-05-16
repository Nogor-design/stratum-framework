from __future__ import annotations

from typing import Any, Dict, List, Optional
import numpy as np

def _safe_float(v: Any, default: Optional[float] = None) -> Optional[float]:
    try:
        f = float(v)
        return f if np.isfinite(f) else default
    except: return default

def compute_scores(sd: Dict[str, Any]) -> Dict[str, float]:
    # Simplified ranking logic for Greenfield Phase 2
    eval = sd.get("evaluation") or {}
    pf = _safe_float(eval.get("profit_factor"), 1.0)
    wr = _safe_float(eval.get("win_rate"), 0.5)
    
    # PF 1.0 -> 0, 2.0 -> 100
    pf_score = max(0, min(100, (pf - 1.0) * 100))
    wr_score = max(0, min(100, (wr - 0.4) / 0.3 * 100))
    
    final = 0.6 * pf_score + 0.4 * wr_score
    return {"quality_score": final, "final_score": final}

def run_ranking(packages: Dict[str, Any]) -> Dict[str, Any]:
    ranked = []
    for rid, pkg in packages.items():
        sd = pkg.metadata.get("derived", {}).get("strategy_discovery", {})
        scores = compute_scores(sd)
        ranked.append({"run_id": rid, "final_score": scores["final_score"], "pf": sd.get("evaluation", {}).get("profit_factor")})
    
    ranked.sort(key=lambda x: x["final_score"], reverse=True)
    return {"ranked": ranked}
