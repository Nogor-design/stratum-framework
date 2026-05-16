from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

@dataclass
class Hypothesis:
    hypothesis_id: str
    family: str
    instrument: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    status: str = "pending"
    p_value: Optional[float] = None
    is_oos_pass: Optional[bool] = None
