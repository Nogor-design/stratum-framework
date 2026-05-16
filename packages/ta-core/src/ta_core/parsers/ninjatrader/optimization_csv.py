from __future__ import annotations

from pathlib import Path
from typing import Any, Optional
import pandas as pd
from ta_core.parsers.base import ParsedArtifact
from ta_core.utils.parsing import parse_money, parse_float, parse_int

def _coerce_scalar(raw: str) -> Any:
    s = raw.strip()
    sl = s.lower()
    if sl in {"true", "yes", "1"}: return True
    if sl in {"false", "no", "0"}: return False
    try: return int(s)
    except ValueError: pass
    try: return float(s)
    except ValueError: pass
    return s

def parse_parameters(raw: str) -> tuple[dict[str, Any], list[str]]:
    s = raw.strip()
    if not s: return {}, ["Empty string"]
    close_idx = s.rfind(")")
    if close_idx == -1: return {}, ["No closing )"]
    depth, open_idx = 1, -1
    for i in range(close_idx - 1, -1, -1):
        if s[i] == ")": depth += 1
        elif s[i] == "(":
            depth -= 1
            if depth == 0:
                open_idx = i
                break
    if open_idx == -1: return {}, ["No matching ("]
    values = [v.strip() for v in s[:open_idx].rstrip().split("/")]
    names = s[open_idx + 1 : close_idx].strip().split()
    param_map = {}
    for i in range(min(len(values), len(names))):
        name, val = names[i], _coerce_scalar(values[i])
        if name in param_map:
            j = 2
            while f"{name}_{j}" in param_map: j += 1
            name = f"{name}_{j}"
        param_map[name] = val
    return param_map, []

class NinjaTraderOptimizationCsvParser:
    kind = "optimization"

    def can_parse(self, path: Path, header: str) -> bool:
        return path.name.endswith("_Optimization.csv") and "Parameters" in header and "Performance" in header

    def parse(self, path: Path, run_id: Optional[str]) -> ParsedArtifact:
        try: df = pd.read_csv(path, dtype=str)
        except Exception as e:
            return ParsedArtifact(kind="optimization", run_id=run_id, source_path=path, df=pd.DataFrame(), warnings=[{"code":"READ_ERROR","message":str(e)}])
        
        df = df.loc[:, ~df.columns.str.startswith("Unnamed")]
        if "Instrument" in df.columns: df["Instrument"] = df["Instrument"].replace("", pd.NA).ffill()

        renames = {"Performance":"performance", "Total net profit":"total_net_profit", "Gross profit":"gross_profit", "Gross loss":"gross_loss", "Profit factor":"profit_factor", "Max. drawdown":"max_drawdown", "Total # of trades":"total_trades", "Percent profitable":"pct_profitable"}
        df = df.rename(columns={k:v for k,v in renames.items() if k in df.columns})

        metrics = [("total_net_profit", parse_money), ("gross_profit", parse_money), ("gross_loss", parse_money), ("max_drawdown", parse_money), ("profit_factor", parse_float), ("performance", parse_float), ("total_trades", parse_int), ("pct_profitable", parse_float)]
        for col, fn in metrics:
            if col in df.columns: df[col] = df[col].map(fn)

        param_rows, ok_flags, warn_strs = [], [], []
        if "Parameters" in df.columns:
            for raw_p in df["Parameters"]:
                if pd.isna(raw_p) or str(raw_p).strip() == "":
                    param_rows.append({}); ok_flags.append(False); warn_strs.append("blank")
                else:
                    p_map, p_warns = parse_parameters(str(raw_p))
                    param_rows.append(p_map); ok_flags.append(not p_warns); warn_strs.append("; ".join(p_warns))
            df = df.rename(columns={"Parameters": "raw_parameters"})

        df["parse_ok"], df["parse_warnings"], df["source_file"] = ok_flags or True, warn_strs or "", path.name
        if param_rows:
            p_df = pd.DataFrame(param_rows)
            if not p_df.empty:
                p_df.columns = [f"param_{c}" for c in p_df.columns]
                df = pd.concat([df.reset_index(drop=True), p_df.reset_index(drop=True)], axis=1)

        summary = {"batch_id": run_id, "instrument": str(df["Instrument"].iloc[0]) if "Instrument" in df.columns and not df["Instrument"].dropna().empty else None, "row_count": len(df)}
        return ParsedArtifact(kind="optimization", run_id=run_id, source_path=path, df=df, summary=summary)
