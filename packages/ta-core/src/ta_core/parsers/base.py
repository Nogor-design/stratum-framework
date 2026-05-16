from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol, Any, Optional, runtime_checkable

import pandas as pd

@dataclass
class ParsedArtifact:
    """
    A single parsed output from one file.
    """
    kind: str
    run_id: Optional[str]
    source_path: Path
    df: Optional[pd.DataFrame] = None
    summary: Optional[dict[str, Any]] = None
    warnings: list[dict[str, Any]] = field(default_factory=list)

@runtime_checkable
class Parser(Protocol):
    kind: str

    def can_parse(self, path: Path, header: str) -> bool: ...
    def parse(self, path: Path, run_id: Optional[str]) -> ParsedArtifact: ...
