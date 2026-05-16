from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional, Tuple, Literal, Dict, List
import pandas as pd

from ta_core.parsers.base import ParsedArtifact
from ta_core.marketdata.resample import (
    ohlcv_resample_from_ticks,
    ohlcv_resample_from_bars,
    slice_dt,
)

Key = Tuple[str, str]  # (instrument_root, contract)
BarsKey = Tuple[str, str, str, str]  # (instrument_root, contract, timeframe, source_policy)
BarsSource = Literal["auto", "minute", "ticks"]

def _merge_frames(frames: List[pd.DataFrame]) -> Optional[pd.DataFrame]:
    valid = [f for f in frames if f is not None and not f.empty]
    if not valid:
        return None
    merged = pd.concat(valid, ignore_index=True)
    if "dt" in merged.columns:
        merged = merged.sort_values("dt").drop_duplicates(subset=["dt"], keep="first").reset_index(drop=True)
    return merged

@dataclass
class MarketDataStore:
    """
    Shared market reference data across runs.
    All timestamps in "dt" MUST be tz-aware America/Denver.
    """
    minute_bars: Dict[Key, pd.DataFrame] = field(default_factory=dict)
    ticks: Dict[Key, pd.DataFrame] = field(default_factory=dict)
    bars_cache: Dict[BarsKey, pd.DataFrame] = field(default_factory=dict)

    def put_minute_bars(self, instrument_root: str, contract: str, df: pd.DataFrame) -> None:
        self.minute_bars[(instrument_root, contract)] = df
        self._invalidate(instrument_root, contract)

    def put_ticks(self, instrument_root: str, contract: str, df: pd.DataFrame) -> None:
        self.ticks[(instrument_root, contract)] = df
        self._invalidate(instrument_root, contract)

    def _invalidate(self, instrument_root: str, contract: str) -> None:
        dead = [k for k in self.bars_cache.keys() if k[0] == instrument_root and k[1] == contract]
        for k in dead:
            self.bars_cache.pop(k, None)

    def get_minute_bars(self, instrument_root: str, contract: str) -> Optional[pd.DataFrame]:
        df = self.minute_bars.get((instrument_root, contract))
        if df is None and contract:
            df = self.minute_bars.get((instrument_root, ""))
        return df

    def get_ticks(self, instrument_root: str, contract: str) -> Optional[pd.DataFrame]:
        df = self.ticks.get((instrument_root, contract))
        if df is None and contract:
            df = self.ticks.get((instrument_root, ""))
        return df

    def finalize(self) -> None:
        for attr in ["minute_bars", "ticks"]:
            d = getattr(self, attr)
            roots: Dict[str, List[pd.DataFrame]] = {}
            for (root, contract), df in d.items():
                if contract == "": continue
                roots.setdefault(root, []).append(df)
            
            for root, frames in roots.items():
                merged = _merge_frames(frames)
                if merged is not None:
                    d[(root, "")] = merged
                    self._invalidate(root, "")

    def ingest_artifact(self, art: ParsedArtifact) -> bool:
        if art is None or art.df is None or art.run_id is not None:
            return False

        summary = art.summary or {}
        instrument = (summary.get("instrument") or "").strip()
        contract = (summary.get("contract") or "").strip()
        if not instrument or not contract:
            return False

        if art.kind == "market_minute_bars":
            self.put_minute_bars(instrument, contract, art.df)
            return True
        if art.kind == "market_ticks":
            self.put_ticks(instrument, contract, art.df)
            return True
        return False

    def get_bars(
        self,
        instrument_root: str,
        contract: str,
        timeframe: str = "1m",
        start: Optional[pd.Timestamp] = None,
        end: Optional[pd.Timestamp] = None,
        source: BarsSource = "auto",
    ) -> Optional[pd.DataFrame]:
        tf = (timeframe or "").lower().strip()
        src = source

        if src == "auto":
            if tf == "1m" and self.get_minute_bars(instrument_root, contract) is not None:
                src = "minute"
            elif self.get_ticks(instrument_root, contract) is not None:
                src = "ticks"
            elif self.get_minute_bars(instrument_root, contract) is not None:
                src = "minute"
            else:
                return None

        cache_key: BarsKey = (instrument_root, contract, tf, src)
        if cache_key in self.bars_cache:
            return slice_dt(self.bars_cache[cache_key], start, end)

        base_1m: Optional[pd.DataFrame] = None
        if src == "minute":
            mb = self.get_minute_bars(instrument_root, contract)
            if mb is None: return None
            base_1m = mb[["dt", "open", "high", "low", "close", "volume"]].copy()
        elif src == "ticks":
            tk = self.get_ticks(instrument_root, contract)
            if tk is None: return None
            base_1m = ohlcv_resample_from_ticks(tk, "1m")
        
        if base_1m is None or base_1m.empty:
            return None

        bars = base_1m if tf == "1m" else ohlcv_resample_from_bars(base_1m, tf)
        bars = bars.sort_values("dt").reset_index(drop=True)
        self.bars_cache[cache_key] = bars
        return slice_dt(bars, start, end)
