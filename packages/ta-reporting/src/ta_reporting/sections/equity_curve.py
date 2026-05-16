from __future__ import annotations

import pandas as pd
import matplotlib.pyplot as plt
from ta_core.utils.embed import fig_to_base64_png
from ta_core.model import AnalysisPackage

def render_equity_curve_all_runs(ctx: dict) -> str:
    packages: dict[str, AnalysisPackage] = ctx["packages"]
    fig, ax = plt.subplots()
    plotted = 0
    for rid, pkg in packages.items():
        s, x = None, None
        if pkg.daily is not None and not pkg.daily.empty:
            x, s = pkg.daily["date"], pd.to_numeric(pkg.daily["cum_net_profit"], errors="coerce")
        elif pkg.trades is not None and not pkg.trades.empty:
            t = pkg.trades.sort_values("exit_time")
            x, s = t["exit_time"], pd.to_numeric(t["profit"], errors="coerce").cumsum()
        
        if s is not None:
            ax.plot(x, s, label=rid)
            plotted += 1
            
    if not plotted: return "<div class='muted'>No equity data.</div>"
    ax.legend()
    return f'<img src="{fig_to_base64_png(fig)}"/>'
