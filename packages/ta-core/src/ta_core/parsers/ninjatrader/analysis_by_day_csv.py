from __future__ import annotations

from pathlib import Path
import pandas as pd
from ta_core.parsers.base import ParsedArtifact
from ta_core.utils.parsing import parse_money, parse_percent, parse_int, parse_float
from ta_core.time import TZ_DENVER

class NinjaTraderDailyAnalysisCsvParser:
    kind = "daily"

    def can_parse(self, path: Path, header: str) -> bool:
        name_ok = path.name.endswith("_Analysis.csv") or path.name == "Analysis.csv"
        sig_ok = ("Period" in header and "Cum. net profit" in header and "% Trade" in header)
        return name_ok and sig_ok

    def parse(self, path: Path, run_id: Optional[str]) -> ParsedArtifact:
        df = pd.read_csv(path)
        df = df.loc[:, ~df.columns.str.startswith("Unnamed")]

        rename = {
            "Period": "date", "#": "trade_count", "Cum. net profit": "cum_net_profit",
            "Net profit": "net_profit", "Gross profit": "gross_profit", "Gross loss": "gross_loss",
            "Commission": "commission", "Cum. max. drawdown": "cum_max_drawdown",
            "Max. drawdown": "max_drawdown", "% Win": "win_rate", "Avg. trade": "avg_trade",
            "Avg. winner": "avg_winner", "Avg. loser": "avg_loser", "Lrg. winner": "lrg_winner",
            "Lrg. loser": "lrg_loser", "MTR": "mtr", "Avg. MAE": "avg_mae",
            "Avg. MFE": "avg_mfe", "Avg. ETD": "avg_etd", "% Trade": "pct_trade",
        }
        df = df.rename(columns={k: v for k, v in rename.items() if k in df.columns})
        warnings: list[dict] = []

        if "date" in df.columns:
            d = pd.to_datetime(df["date"], errors="coerce").dt.normalize()
            df["date"] = d.dt.tz_localize(TZ_DENVER) if d.dt.tz is None else d.dt.tz_convert(TZ_DENVER)

        if "trade_count" in df.columns:
            df["trade_count"] = df["trade_count"].map(parse_int)

        money_cols = [
            "cum_net_profit", "net_profit", "gross_profit", "gross_loss", "commission",
            "cum_max_drawdown", "max_drawdown", "avg_trade", "avg_winner", "avg_loser",
            "lrg_winner", "lrg_loser", "avg_mae", "avg_mfe", "avg_etd",
        ]
        for c in money_cols:
            if c in df.columns: df[c] = df[c].map(parse_money)

        for c in ["win_rate", "pct_trade"]:
            if c in df.columns: df[c] = df[c].map(parse_percent)

        if "mtr" in df.columns: df["mtr"] = df["mtr"].map(parse_float)

        df["run_id"] = run_id
        return ParsedArtifact(kind="daily", run_id=run_id, source_path=path, df=df, warnings=warnings)
