# 🏛️ Stratum Framework

A high-performance, strictly layered monorepo for NinjaTrader strategy analysis, backtest reporting, and agentic research.

## 📦 Project Overview

Stratum Framework is the evolution of the `ta_foundation` project, re-architected from scratch to enforce clean separation of concerns and deterministic analytical contracts.

### Core Mandates
- **Strict 4-Layer Architecture**: Parsers → Pipeline → Analysis → Sections. Circular dependencies between packages are forbidden.
- **Time Authority**: All canonical timestamps MUST be timezone-aware `America/Denver`. Naive datetimes are strictly prohibited in the core engine.
- **Dependency Isolation**: Specialized logic (AI Agents, Playwright Reporting, Flask Web) is isolated into sub-packages to maintain a lightweight core.
- **Prinstine Root**: No logs, databases, or temporary outputs in the root. Everything has a dedicated home.

---

## 🏗️ Monorepo Structure

```text
stratum-framework/
├── pyproject.toml           # Root uv workspace configuration
├── packages/
│   ├── ta-core/             # The "Soul": Time logic, Domain models, NT Parsers, Ingestion
│   ├── ta-analysis/         # The "Engine": Metrics, Indicators, MA Structure, Discovery Sweeps
│   ├── ta-reporting/        # The "View": HTML Builder, CSS Theme, Section Registry
│   ├── ta-execution/        # The "Bridge": NT8 WebSocket client and Signal Sender
│   ├── ta-agents/           # The "Brain": LangGraph workflows, Research Ledger (Phase A-D)
│   └── ta-web/              # The "UI": Flask Dashboard and Strategy Composer
├── apps/
│   └── ta-cli/              # Central entry point: `ta ingest` and `ta report`
├── configs/                 # YAML Strategy Probes and Engine configs
├── data/                    # SQLite Research Ledger, DuckDB experiments
├── logs/                    # Standardized JSON/Text logs
└── .ta_artifacts/           # Heavy storage (Parquet artifacts, embedded assets)
```

---

## 🚀 Getting Started (Handoff Instructions)

If you are an AI agent starting a new session in this directory, follow these steps to verify integrity:

### 1. Initialize Workspace
```powershell
uv sync
.venv\Scripts\activate
```

### 2. Verify CLI
```powershell
ta --help
```

### 3. Run Ingestion Test
```powershell
ta ingest <path_to_exports>
```

---

## 🛠️ Package Summary

### `ta-core`
- Authoritative `America/Denver` logic in `ta_core.time`.
- Pydantic models for `AnalysisPackage` and `MarketDataStore`.
- Robust parsers for all NinjaTrader CSV and TXT export formats.

### `ta-analysis`
- `ma_structure`: Moving Average interaction engine and TP/SL optimization.
- `strategy_discovery`: Metrics, feature matrix building, and IS/OOS validation.
- `drawdown`: High-fidelity DD curve and recovery analysis.

### `ta-reporting`
- Self-contained HTML generator using Base64 embedded assets.
- Integrated `matplotlib` plot embedding.
- Modular `HtmlSection` registry.

### `ta-execution`
- `bridge`: Protocol-safe WebSocket client for NinjaTrader 8.
- `sender`: `ResearchDecision` to NT8 Signal translation.

---

## 🧪 Current Migration State (May 2026)
The project is currently in the **"Pre-Test"** phase. Migration from the monolithic foundation is complete, but the full integration test in the new environment is the immediate next step before GitHub deployment.
