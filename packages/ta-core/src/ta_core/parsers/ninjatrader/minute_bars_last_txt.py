from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional
import pandas as pd
from ta_core.parsers.base import ParsedArtifact
from ta_core.time import TZ_DENVER

@dataclass
class MinuteBarsLastTxtParser:
    kind: str = "market_minute_bars"
    source_tz: str = "UTC"
    target_tz: str = "America/Denver"

    def can_parse(self, path: Path, header: str) -> bool:
        if not path.name.endswith(".Last.txt"): return False
        stem = path.name[:-len(".Last.txt")]
        parts = stem.split(" ")
        if len(parts) != 2: return False
        contract = parts[1].strip()
        return len(contract) == 5 and contract[2] == "-"

    def parse(self, path: Path, run_id: Optional[str]) -> ParsedArtifact:
        stem = path.name[:-len(".Last.txt")]
        instrument, contract = stem.split(" ", 1)
        instrument, contract = instrument.strip(), contract.strip()

        rows, warnings = [], []
        def _parse_dt(date_part: str, time_part: str) -> Optional[pd.Timestamp]:
            dt_utc = pd.to_datetime(f"{date_part.strip()}{time_part.strip().replace(':', '')}", format="%Y%m%d%H%M%S", utc=True, errors="coerce")
            return dt_utc.tz_convert(self.target_tz) if not pd.isna(dt_utc) else None

        with path.open("r", encoding="utf-8", errors="replace") as f:
            for i, line in enumerate(f, start=1):
                raw = line.strip()
                if not raw or any(x in raw.lower() for x in ["date", "time", "datetime"]): continue
                
                try:
                    if " " in raw and ";" in raw:
                        date_part, rest = raw.split(" ", 1)
                        fields = rest.split(";")
                        if len(fields) >= 6:
                            dt = _parse_dt(date_part, fields[0])
                            if dt: rows.append((dt, float(fields[1]), float(fields[2]), float(fields[3]), float(fields[4]), int(float(fields[5]))))
                            else: warnings.append({"line": i, "message": "Bad datetime", "raw": raw})
                    elif ";" in raw:
                        parts = raw.split(";")
                        if len(parts) >= 7:
                            dt = _parse_dt(parts[0], parts[1])
                            if dt: rows.append((dt, float(parts[2]), float(parts[3]), float(parts[4]), float(parts[5]), int(float(parts[6]))))
                            else: warnings.append({"line": i, "message": "Bad datetime", "raw": raw})
                except Exception:
                    warnings.append({"line": i, "message": "Parse error", "raw": raw})

        df = pd.DataFrame(rows, columns=["dt", "open", "high", "low", "close", "volume"])
        if not df.empty:
            df = df.sort_values("dt").drop_duplicates(subset=["dt"], keep="last").reset_index(drop=True)

        return ParsedArtifact(kind=self.kind, run_id=None, source_path=path, df=df, summary={"instrument": instrument, "contract": contract, "n_rows": len(df)}, warnings=warnings)
