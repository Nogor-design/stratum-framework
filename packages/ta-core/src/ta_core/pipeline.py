from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, Dict, List
import pandas as pd

from ta_core.model import AnalysisPackage, SummaryBlock
from ta_core.marketdata.store import MarketDataStore
from ta_core.optimization.model import OptimizationBatch, OptimizationStore
from ta_core.parsers.base import ParsedArtifact
from ta_core.parsers.registry import ParserRegistry, read_header_sample
from ta_core.parsers.run_name import derive_run_id_from_path

@dataclass
class IngestResult:
    packages: Dict[str, AnalysisPackage] = field(default_factory=dict)
    unparsed_files: List[Path] = field(default_factory=list)
    market: MarketDataStore = field(default_factory=MarketDataStore)
    optimization: OptimizationStore = field(default_factory=OptimizationStore)

def ingest_folder(
    folder: Path,
    registry: ParserRegistry,
    *,
    recursive: bool = False,
    market_data_folder: Optional[Path] = None,
) -> IngestResult:
    if not folder.exists(): raise FileNotFoundError(folder)
    
    result = IngestResult()
    
    # 1. Process CSV artifacts (Trades, Analysis, Summary, Settings, Optimization)
    pattern = "**/*.csv" if recursive else "*.csv"
    for path in sorted(folder.glob(pattern)):
        header = read_header_sample(path)
        parser = registry.find_parser(path, header)
        if parser is None:
            result.unparsed_files.append(path)
            continue
        
        run_id = derive_run_id_from_path(path)
        art: ParsedArtifact = parser.parse(path, run_id=run_id)
        
        if art.kind == "optimization":
            _attach_optimization(result.optimization, art)
            continue
            
        if art.run_id is None:
            result.market.ingest_artifact(art)
            continue
            
        pkg = result.packages.get(run_id)
        if pkg is None:
            pkg = AnalysisPackage(run_id=run_id)
            result.packages[run_id] = pkg
            
        _apply_artifact_to_pkg(pkg, art)

    # 2. Process Market Data (Last.txt files)
    m_folder = market_data_folder or folder
    for path in sorted(m_folder.glob("**/*.txt")):
        if "last" not in path.name.lower(): continue
        header = read_header_sample(path)
        parser = registry.find_parser(path, header)
        if parser:
            art = parser.parse(path, run_id=None)
            result.market.ingest_artifact(art)

    result.market.finalize()
    return result

def _apply_artifact_to_pkg(pkg: AnalysisPackage, art: ParsedArtifact):
    if art.warnings: pkg.warnings.extend(art.warnings)
    if art.kind == "trades": pkg.trades = art.df
    elif art.kind == "daily": pkg.daily = art.df
    elif art.kind == "summary": pkg.summary = SummaryBlock(**(art.summary or {}))
    elif art.kind == "settings": pkg.settings = art.df

def _attach_optimization(store: OptimizationStore, art: ParsedArtifact):
    from datetime import datetime, timezone
    summary = art.summary or {}
    batch = OptimizationBatch(
        batch_id=str(summary.get("batch_id") or art.run_id or art.source_path.stem),
        source_path=art.source_path,
        strategy_name=str(summary.get("batch_id") or art.run_id),
        instrument=summary.get("instrument"),
        imported_at=datetime.now(timezone.utc),
        results=art.df if art.df is not None else pd.DataFrame(),
        parameter_names=summary.get("parameter_names", []),
        metric_columns=summary.get("metric_columns", []),
        warnings=art.warnings,
        row_count=summary.get("row_count", 0),
        successfully_parsed_rows=summary.get("successfully_parsed_rows", 0)
    )
    store.add(batch)
