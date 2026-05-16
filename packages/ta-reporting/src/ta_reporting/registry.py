from __future__ import annotations

from typing import Callable, dataclass
from .sections.run_kpis import render_run_kpis
from .sections.equity_curve import render_equity_curve_all_runs

@dataclass(frozen=True)
class SectionDef:
    id: str
    default_title: str
    render_fn: Callable[[dict], str]

SECTION_REGISTRY: dict[str, SectionDef] = {
    "run_kpis": SectionDef("run_kpis", "Run KPIs", render_run_kpis),
    "equity_curve": SectionDef("equity_curve", "Equity Curve", render_equity_curve_all_runs),
}
