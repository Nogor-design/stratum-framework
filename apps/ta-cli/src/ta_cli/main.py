import click
import sys
from pathlib import Path
import pandas as pd
from ta_core.parsers.registry import ParserRegistry
from ta_core.parsers.ninjatrader.trades_csv import NinjaTraderTradesCsvParser
from ta_core.parsers.ninjatrader.summary_csv import NinjaTraderSummaryCsvParser
from ta_core.parsers.ninjatrader.analysis_by_day_csv import NinjaTraderDailyAnalysisCsvParser
from ta_core.parsers.ninjatrader.settings_csv import NinjaTraderSettingsCsvParser
from ta_core.parsers.ninjatrader.minute_bars_last_txt import MinuteBarsLastTxtParser
from ta_core.parsers.ninjatrader.tick_last_txt import TickLastTxtParser
from ta_core.pipeline import ingest_folder
from ta_reporting.builder import HtmlReportBuilder, HtmlSection
from ta_reporting.registry import SECTION_REGISTRY

def create_default_registry() -> ParserRegistry:
    reg = ParserRegistry()
    reg.register(NinjaTraderTradesCsvParser())
    reg.register(NinjaTraderSummaryCsvParser())
    reg.register(NinjaTraderDailyAnalysisCsvParser())
    reg.register(NinjaTraderSettingsCsvParser())
    reg.register(MinuteBarsLastTxtParser())
    reg.register(TickLastTxtParser())
    return reg

@click.group()
def main():
    """TA Foundation CLI (Greenfield Monorepo)"""
    pass

@main.command()
@click.argument("folder", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--market", type=click.Path(exists=True, file_okay=False, path_type=Path), help="Folder containing market data")
@click.option("--recursive", is_flag=True, help="Scan recursively")
def ingest(folder: Path, market: Path, recursive: bool):
    """Ingest NinjaTrader exports and market data"""
    click.echo(f"Scanning {folder}...")
    reg = create_default_registry()
    result = ingest_folder(folder, reg, recursive=recursive, market_data_folder=market)
    
    click.echo(f"Ingested {len(result.packages)} packages.")
    for run_id, pkg in result.packages.items():
        trade_count = len(pkg.trades) if pkg.trades is not None else 0
        click.echo(f" - {run_id}: {trade_count} trades")

@main.command()
@click.option("--input", "in_dir", required=True, type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--output", "out_dir", required=True, type=click.Path(file_okay=False, path_type=Path))
@click.option("--title", default="Analysis Report")
def report(in_dir: Path, out_dir: Path, title: str):
    """Ingest and generate an HTML report"""
    out_dir.mkdir(parents=True, exist_ok=True)
    reg = create_default_registry()
    result = ingest_folder(in_dir, reg)
    
    sections = [
        HtmlSection("run_kpis", "Summary KPIs", SECTION_REGISTRY["run_kpis"].render_fn),
        HtmlSection("equity_curve", "Equity Curve", SECTION_REGISTRY["equity_curve"].render_fn),
    ]
    
    builder = HtmlReportBuilder(title, sections)
    html = builder.build({"packages": result.packages})
    
    out_path = out_dir / "report.html"
    out_path.write_text(html, encoding="utf-8")
    click.echo(f"Report generated: {out_path}")

if __name__ == "__main__":
    main()
