from __future__ import annotations

import re
from typing import Any

_NORMALIZE_RE = re.compile(r"[^a-z0-9]+")

def normalize_kpi_key(key: str) -> str:
    if key is None:
        return ""
    s = key.strip().lower()
    s = _NORMALIZE_RE.sub("", s)
    return s

class NormalizedKpiDict(dict):
    def __init__(self, raw: dict[str, Any] | None = None):
        super().__init__()
        self._raw = raw or {}
        for k, v in self._raw.items():
            nk = normalize_kpi_key(k)
            if nk:
                self[nk] = v

    def get(self, key: str, default: Any = None) -> Any:
        nk = normalize_kpi_key(key)
        return super().get(nk, default)
