from __future__ import annotations

import pandas as pd
from ta_core.model import AnalysisPackage

def render_run_kpis(ctx: dict) -> str:
    packages: dict[str, AnalysisPackage] = ctx["packages"]
    blocks = []
    for rid, pkg in packages.items():
        k = pkg.summary.kpis_all if (pkg.summary and pkg.summary.kpis_all) else {}
        def _f(val): return f"{val:,.2f}" if isinstance(val, (int, float)) else str(val or "—")
        
        blocks.append(f"""
        <div class="kpis">
          <div class="kpi"><div class="label">Net Profit</div><div class="value">{_f(k.get("total net profit"))}</div></div>
          <div class="kpi"><div class="label">Profit Factor</div><div class="value">{_f(k.get("profit factor"))}</div></div>
          <div class="kpi"><div class="label">Win Rate</div><div class="value">{_f(k.get("percent profitable"))}</div></div>
        </div>
        """)
    return "\n".join(blocks)
