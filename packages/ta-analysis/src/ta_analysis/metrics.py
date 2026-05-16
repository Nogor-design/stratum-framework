from __future__ import annotations

from typing import Any, Dict, Optional
from pathlib import Path
import pandas as pd
from ta_core.utils.embed import file_to_base64_data_uri
from ta_core.parsers.run_name import parse_run_name

def attach_assets(pkg, folder: Path) -> None:
    exts = (".png", ".jpg", ".jpeg", ".webp", ".gif")
    derived = pkg.metadata.setdefault("derived", {})
    
    # Run image
    for ext in exts:
        p = folder / f"{pkg.run_id}{ext}"
        if p.exists():
            derived["run_image_uri"] = file_to_base64_data_uri(p)
            break
            
    # Background image
    for ext in exts:
        p = folder / f"{pkg.run_id}_Background{ext}"
        if p.exists():
            derived["background_image_uri"] = file_to_base64_data_uri(p)
            break

    # Card image
    p = folder / f"{pkg.run_id}_Card.png"
    if p.exists():
        derived["card_image_uri"] = file_to_base64_data_uri(p)

def compute_derived_metrics(pkg) -> None:
    run_info = parse_run_name(pkg.run_id)
    derived = pkg.metadata.setdefault("derived", {
        "instrument": run_info.market,
        "tick_value_usd": run_info.tick_value,
        "strategy_name": run_info.strategy_name,
        "instrument_source": run_info.instrument_source
    })
    
    # Settings mapping
    sm = {}
    if pkg.settings is not None:
        for _, r in pkg.settings.iterrows():
            item = str(r.get("item", "")).strip().lower()
            if item: sm[item] = r.get("value", "")

    def _f(v):
        try: return float(str(v).replace("$","").replace(",","").replace("%",""))
        except: return None

    derived.update({
        "profit_stop_usd": _f(sm.get("profitstop")),
        "loss_stop_usd": _f(sm.get("lossstop")),
        "max_stop_ticks": _f(sm.get("maxstop")),
        "max_tp_ratio": _f(sm.get("maxtpratio")),
    })
