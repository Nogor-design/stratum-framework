from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional
import pandas as pd
from ta_core.parsers.base import ParsedArtifact

@dataclass
class TickLastTxtParser:
    kind: str = "market_ticks"
    source_tz: str = "UTC"
    target_tz: str = "America/Denver"

    def can_parse(self, path: Path, header: str) -> bool:
        if not path.name.endswith("Tick.Last.txt"): return False
        stem = path.name[:-len("Tick.Last.txt")].strip()
        parts = stem.split(" ")
        if len(parts) != 2: return False
        contract = parts[1].strip()
        return len(contract) == 5 and contract[2] == "-"

    def parse(self, path: Path, run_id: Optional[str]) -> ParsedArtifact:
        stem = path.name[:-len("Tick.Last.txt")].strip()
        instrument, contract = stem.split(" ", 1)
        instrument, contract = instrument.strip(), contract.strip()

        rows, warnings = [], []
        with path.open("r", encoding="utf-8", errors="replace") as f:
            for i, line in enumerate(f, start=1):
                raw = line.strip()
                if not raw: continue
                try:
                    fields = raw.split(";")
                    ts_parts = fields[0].strip().split()
                    if len(ts_parts) != 3: continue
                    frac = "".join(ch for ch in ts_parts[2] if ch.isdigit()) or "0"
                    frac = frac[:6].ljust(6, "0")
                    dt = pd.to_datetime(f"{ts_parts[0]}{ts_parts[1]}{frac}", format="%Y%m%d%H%M%S%f", errors="coerce")
                    if not pd.isna(dt):
                        dt_local = dt.tz_localize(self.source_tz).tz_convert(self.target_tz)
                        rows.append((dt_local, float(fields[1]), float(fields[2]), float(fields[3]), int(fields[4])))
                except Exception:
                    warnings.append({"line": i, "message": "Parse error", "raw": raw})

        df = pd.DataFrame(rows, columns=["dt", "last", "bid", "ask", "volume"])
        if not df.empty:
            df = df.sort_values("dt").drop_duplicates().reset_index(drop=True)

        return ParsedArtifact(kind=self.kind, run_id=None, source_path=path, df=df, summary={"instrument": instrument, "contract": contract}, warnings=warnings)
