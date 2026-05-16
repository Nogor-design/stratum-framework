from __future__ import annotations

import json
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal
from zoneinfo import ZoneInfo

from .client import ExecutionRuntimeClient, RuntimeEndpoint, build_command

DENVER_TZ = ZoneInfo("America/Denver")

@dataclass(frozen=True)
class ResearchDecision:
    instrument: str
    timeframe: str
    early_path: str
    confidence: float
    thesis_id: str
    side: Literal["LONG", "SHORT"] = "LONG"
    quantity: int = 1
    entry_mode: str = "market"
    notes: str = ""
    signal_expiry_seconds: int = 60

def build_signal(decision: ResearchDecision) -> dict:
    side = decision.side.upper()
    return {
        "message_id": str(uuid.uuid4()),
        "timestamp": datetime.now(DENVER_TZ).isoformat(),
        "instrument": decision.instrument,
        "timeframe": decision.timeframe,
        "action": "ENTER_LONG" if side == "LONG" else "ENTER_SHORT",
        "side": side,
        "confidence": round(decision.confidence, 3),
        "entry_mode": decision.entry_mode,
        "quantity": max(1, int(decision.quantity)),
        "thesis_id": decision.thesis_id,
        "notes": decision.notes,
        "signal_expiry_seconds": int(decision.signal_expiry_seconds),
    }

def submit_signal(decision: ResearchDecision, *, endpoint: RuntimeEndpoint | None = None, client: ExecutionRuntimeClient | None = None) -> dict:
    payload = build_signal(decision)
    managed_client = client or ExecutionRuntimeClient(endpoint=endpoint)
    try:
        managed_client.send_command(build_command(payload))
    finally:
        if client is None: managed_client.close()
    return payload
