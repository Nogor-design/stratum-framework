from __future__ import annotations

from pathlib import Path
from typing import Any, Optional
import pandas as pd
from ta_core.parsers.base import ParsedArtifact
from ta_core.utils.parsing import parse_money, parse_percent, parse_float

class NinjaTraderSettingsCsvParser:
    kind = "settings"

    def can_parse(self, path: Path, header: str) -> bool:
        name_ok = path.name.endswith("_Settings.csv") or path.name == "Settings.csv"
        sig_ok = ("Item" in header and "Value" in header)
        return name_ok and sig_ok

    def parse(self, path: Path, run_id: Optional[str]) -> ParsedArtifact:
        df = pd.read_csv(path)
        df = df.loc[:, ~df.columns.str.startswith("Unnamed")]
        warnings: list[dict[str, Any]] = []

        col_item = next((c for c in df.columns if str(c).strip().lower() == "item"), None)
        col_value = next((c for c in df.columns if str(c).strip().lower() == "value"), None)

        if col_item is None or col_value is None:
            if len(df.columns) < 2:
                return ParsedArtifact(kind="settings", run_id=run_id, source_path=path, df=pd.DataFrame(columns=["section", "item", "value"]), warnings=warnings)
            col_item, col_value = df.columns[0], df.columns[1]

        def parse_value(v: Any) -> Any:
            if v is None or (isinstance(v, float) and pd.isna(v)): return ""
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

        current_section = None
        rows = []
        for _, row in df.iterrows():
            item, value = row.get(col_item), row.get(col_value)
            if item is None or (isinstance(item, float) and pd.isna(item)): continue
            item_s = str(item).strip()
            if value is None or (isinstance(value, float) and pd.isna(value)):
                current_section = item_s
                continue
            rows.append({"section": current_section or "General", "item": item_s, "value": parse_value(value)})

        settings_df = pd.DataFrame(rows, columns=["section", "item", "value"])
        if not settings_df.empty:
            settings_df = settings_df.sort_values(["section", "item"], kind="stable").reset_index(drop=True)

        return ParsedArtifact(kind="settings", run_id=run_id, source_path=path, df=settings_df, warnings=warnings)
