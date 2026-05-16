from __future__ import annotations

from pathlib import Path
from datetime import datetime
from typing import Any, Optional
import pandas as pd

from ta_core.parsers.base import ParsedArtifact
from ta_core.utils.parsing import parse_money, parse_percent, parse_float
from ta_core.utils.kpi import NormalizedKpiDict
from ta_core.time import TZ_DENVER

class NinjaTraderSummaryCsvParser:
    kind = "summary"

    def can_parse(self, path: Path, header: str) -> bool:
        name_ok = (path.name.endswith("_Summery.csv") or path.name.endswith("_Summary.csv") or 
                   path.name == "Summary.csv" or path.name == "Summery.csv")
        sig_ok = ("Performance" in header and "All trades" in header and "Long trades" in header)
        return name_ok and sig_ok

    def parse(self, path: Path, run_id: Optional[str]) -> ParsedArtifact:
        df = pd.read_csv(path)
        df = df.loc[:, ~df.columns.str.startswith("Unnamed")]

        warnings: list[dict[str, Any]] = []

        def parse_value(v: Any) -> Any:
            if v is None or (isinstance(v, float) and pd.isna(v)): return None
            s = str(v).strip()
            if "$" in s or (s.startswith("(") and s.endswith(")")):
                m = parse_money(s)
                return m if m is not None else s
            if s.endswith("%"):
                p = parse_percent(s)
                return p if p is not None else s
            f = parse_float(s)
            if f is not None:
                return int(f) if abs(f - int(f)) < 1e-12 else f
            return s

        kpis_all_raw, kpis_long_raw, kpis_short_raw = {}, {}, {}
        start_date, start_time, end_date, end_time = None, None, None, None

        for _, row in df.iterrows():
            perf = row.get("Performance")
            if not perf or pd.isna(perf): continue
            key = str(perf).strip()
            all_v, long_v, short_v = row.get("All trades"), row.get("Long trades"), row.get("Short trades")

            if key.lower() == "start date": start_date = str(all_v).strip()
            elif key.lower() == "start time": start_time = str(all_v).strip()
            elif key.lower() == "end date": end_date = str(all_v).strip()
            elif key.lower() == "end time": end_time = str(all_v).strip()
            
            if not pd.isna(all_v): kpis_all_raw[key] = parse_value(all_v)
            if not pd.isna(long_v): kpis_long_raw[key] = parse_value(long_v)
            if not pd.isna(short_v): kpis_short_raw[key] = parse_value(short_v)

        def combine_dt(d, t):
            if not d or not t: return None
            for fmt in ("%m/%d/%Y %I:%M %p", "%m/%d/%Y %H:%M", "%m/%d/%Y %H:%M:%S", "%m/%d/%Y %I:%M:%S %p"):
                try:
                    return datetime.strptime(f"{d} {t}", fmt).replace(tzinfo=TZ_DENVER)
                except ValueError: continue
            return None

        summary = {
            "kpis_all": NormalizedKpiDict(kpis_all_raw),
            "kpis_long": NormalizedKpiDict(kpis_long_raw),
            "kpis_short": NormalizedKpiDict(kpis_short_raw),
            "start_dt": combine_dt(start_date, start_time),
            "end_dt": combine_dt(end_date, end_time),
        }

        return ParsedArtifact(kind="summary", run_id=run_id, source_path=path, summary=summary, warnings=warnings)
