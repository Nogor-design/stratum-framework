from __future__ import annotations

import numpy as np
import pandas as pd
from ta_analysis.indicators.registry import DEFAULT_INDICATORS

def _parse_hhmm(s: str) -> tuple[int, int]:
    if not s or ":" not in s: return (0, 0)
    hh, mm = s.split(":", 1)
    return (int(hh), int(mm))

def _minutes_since_midnight(dt: pd.Series) -> pd.Series:
    return (dt.dt.hour.astype("int64") * 60 + dt.dt.minute.astype("int64")).astype("int64")

def _session_day_date(dt: pd.Series, session_start: str, globex_start: str) -> pd.Series:
    gh, gm = _parse_hhmm(globex_start)
    globex_start_min = gh * 60 + gm
    dt = pd.to_datetime(dt, errors="coerce")
    mins = _minutes_since_midnight(dt)
    cal_day = dt.dt.floor("D")
    return pd.to_datetime(cal_day.where(mins < globex_start_min, cal_day + pd.Timedelta(days=1))).dt.date

def ema(bars: pd.DataFrame, params: dict) -> pd.DataFrame:
    p, col = int(params.get("period", 20)), str(params.get("col", "close"))
    if col in bars.columns:
        bars[str(params.get("out", f"ema_{p}_{col}"))] = pd.to_numeric(bars[col], errors="coerce").ewm(span=p, adjust=False, min_periods=p).mean()
    return bars

def atr(bars: pd.DataFrame, params: dict) -> pd.DataFrame:
    p = int(params.get("period", 14))
    if not {"high", "low", "close"}.issubset(bars.columns): return bars
    h, l, c = [pd.to_numeric(bars[k], errors="coerce") for k in ["high", "low", "close"]]
    tr = pd.concat([(h - l).abs(), (h - c.shift(1)).abs(), (l - c.shift(1)).abs()], axis=1).max(axis=1)
    bars[str(params.get("out", f"atr_{p}"))] = tr.ewm(alpha=1/p, adjust=False, min_periods=p).mean()
    return bars

def session_vwap(bars: pd.DataFrame, params: dict) -> pd.DataFrame:
    p_col, v_col = str(params.get("price_col", "close")), str(params.get("vol_col", "volume"))
    if "dt" in bars.columns and p_col in bars.columns and v_col in bars.columns:
        dt = pd.to_datetime(bars["dt"], errors="coerce")
        pv = pd.to_numeric(bars[p_col], errors="coerce") * pd.to_numeric(bars[v_col], errors="coerce")
        vol = pd.to_numeric(bars[v_col], errors="coerce")
        bars[str(params.get("out", "vwap_session"))] = (pv.groupby(dt.dt.date).cumsum() / vol.groupby(dt.dt.date).cumsum()).replace([np.inf, -np.inf], np.nan)
    return bars

DEFAULT_INDICATORS.register("ema", ema)
DEFAULT_INDICATORS.register("atr", atr)
DEFAULT_INDICATORS.register("session_vwap", session_vwap)
