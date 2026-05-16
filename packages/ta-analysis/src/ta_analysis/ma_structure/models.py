from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

@dataclass(frozen=True)
class AnchorSpec:
    family: str
    length: int
    source: str = "close"
    @property
    def anchor_id(self) -> str:
        return f"{self.family.upper()}_{int(self.length)}_{self.source.lower()}"

@dataclass
class EngineConfig:
    instrument: Optional[str] = None
    contract: Optional[str] = None
    timeframe: str = "1m"
    timezone: str = "America/Denver"
    mode: str = "discovery"
    anchor_source: str = "yaml"
    strategy_family: str = ""
    anchors: List[AnchorSpec] = field(default_factory=list)
    cross_mode: str = "close"
    exit_mode: str = "close"
    recross_policy: str = "first_return"
    return_band_atr: float = 0.0
    return_band_ticks: float = 0.0
    min_bars_after_entry: int = 1
    descriptive_sample_floor: int = 100
    regime_sample_floor: int = 75
    tp_sl_enabled: bool = True
    tp_sl_unit: str = "atr"
    tp_grid: List[float] = field(default_factory=lambda: [0.8, 1.0, 1.3, 1.6, 2.0])
    sl_grid: List[float] = field(default_factory=lambda: [0.6, 0.8, 1.0, 1.2])
    tp_sl_fold_mode: str = "anchored_walk_forward"
    tp_sl_min_train_segments: int = 150
    tp_sl_min_test_segments: int = 50
    trade_time_tp_sl_enabled: bool = False
    trade_time_atr_period: int = 14
    trade_time_atr_tf: str = ""
    trade_time_tp_grid: List[float] = field(default_factory=lambda: [0.5, 0.75, 1.0, 1.25, 1.5, 2.0])
    trade_time_sl_grid: List[float] = field(default_factory=lambda: [0.3, 0.5, 0.75, 1.0, 1.25])
    trade_time_max_bars_forward: int = 120

    @classmethod
    def from_options(cls, options: Dict[str, Any]) -> "EngineConfig":
        anchors = [AnchorSpec(str(a.get("family", "SMA")).upper(), int(a.get("length", 20)), str(a.get("source", "close")).lower()) for a in (options.get("anchors") or [])]
        tp_sl = options.get("tp_sl") or {}
        tt = options.get("trade_time_tp_sl") or {}
        mode = str(options.get("mode", "discovery")).lower()
        return cls(
            instrument=options.get("instrument"), timeframe=str(options.get("timeframe", "1m")),
            mode=mode, anchors=anchors,
            tp_sl_enabled=bool(tp_sl.get("enabled", True)),
            tp_grid=[float(x) for x in (tp_sl.get("tp_grid") or [0.8, 1.0, 1.3, 1.6, 2.0])],
            sl_grid=[float(x) for x in (tp_sl.get("sl_grid") or [0.6, 0.8, 1.0, 1.2])],
            trade_time_tp_sl_enabled=bool(tt.get("enabled", mode == "strategy_aware")),
            trade_time_tp_grid=[float(x) for x in (tt.get("tp_grid") or [0.5, 0.75, 1.0, 1.25, 1.5, 2.0])],
            trade_time_sl_grid=[float(x) for x in (tt.get("sl_grid") or [0.3, 0.5, 0.75, 1.0, 1.25])],
        )
