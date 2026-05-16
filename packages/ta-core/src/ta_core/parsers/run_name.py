from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Tuple, Optional

ARTIFACT_SUFFIXES: tuple[str, ...] = (
    "_Trades.csv", "_Analysis.csv", "_Summary.csv", "_Summery.csv",
    "_Settings.csv", "_Optimization.csv", "_Summary.png", "_Analysis.png", "_Summery.png",
)

BARE_ARTIFACT_NAMES: frozenset[str] = frozenset({
    "Trades.csv", "Analysis.csv", "Summary.csv", "Summery.csv", "Settings.csv",
})

def is_bare_artifact_name(filename: str) -> bool:
    return filename in BARE_ARTIFACT_NAMES

def strip_artifact_suffix(filename: str) -> str:
    for suffix in ARTIFACT_SUFFIXES:
        if filename.endswith(suffix):
            return filename[: -len(suffix)]
    return Path(filename).stem

def derive_run_id_from_path(path: Path) -> str:
    if is_bare_artifact_name(path.name):
        return path.parent.name
    return strip_artifact_suffix(path.name)

TICK_VALUE_USD: dict[str, float] = {
    "NQ": 5.0, "MNQ": 0.5, "ES": 12.5, "RTY": 5.0, "CL": 10.0, "NG": 10.0, "GC": 10.0, "YM": 5.0,
}

EXPLICIT_MARKET_CODES: frozenset[str] = frozenset(TICK_VALUE_USD.keys())

TOKEN_TO_SYMBOL: list[tuple[str, str]] = [
    ("gassious", "NG"), ("gass", "NG"), ("oily", "CL"), ("oil", "CL"),
    ("slate", "RTY"), ("granit", "YM"), ("granet", "YM"), ("iron", "ES"),
    ("brass", "MNQ"), ("gold", "GC"), ("bronze", "NQ"),
]

@dataclass(frozen=True)
class RunNameInfo:
    raw_run_id: str
    strategy_name: str
    market: str
    tick_value: float
    instrument_source: str

def _first_camel_token(run_id: str) -> str:
    m = re.match(r"[A-Z][a-z]*", run_id)
    return m.group(0).lower() if m else run_id.lower()

def parse_run_name(run_id: str) -> RunNameInfo:
    for code in sorted(EXPLICIT_MARKET_CODES, key=len, reverse=True):
        dash_suffix = f"-{code}"
        if run_id.endswith(dash_suffix) and len(run_id) > len(dash_suffix):
            return RunNameInfo(run_id, run_id[: -len(dash_suffix)], code, TICK_VALUE_USD.get(code, 5.0), "dash_suffix")

    first_token = _first_camel_token(run_id)
    for token, symbol in TOKEN_TO_SYMBOL:
        if token == first_token:
            return RunNameInfo(run_id, run_id, symbol, TICK_VALUE_USD.get(symbol, 5.0), f"token:{token}")

    return RunNameInfo(run_id, run_id, "NQ", TICK_VALUE_USD["NQ"], "default")

def infer_instrument_from_run_id(run_id: str) -> Tuple[str, float, str]:
    info = parse_run_name(run_id)
    return info.market, info.tick_value, info.instrument_source
