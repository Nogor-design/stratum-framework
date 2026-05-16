from __future__ import annotations

import base64
import mimetypes
from io import BytesIO
from pathlib import Path
from typing import Optional
import matplotlib.pyplot as plt

def file_to_data_uri(path: str | Path) -> Optional[str]:
    p = Path(path)
    if not p.exists() or not p.is_file(): return None
    mime, _ = mimetypes.guess_type(str(p))
    if not mime: mime = "application/octet-stream"
    raw = p.read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:{mime};base64,{b64}"

def file_to_base64_data_uri(path: str | Path, mime: str = "image/png") -> Optional[str]:
    try:
        p = Path(path)
        if not p.exists() or not p.is_file(): return None
        raw = p.read_bytes()
        b64 = base64.b64encode(raw).decode("ascii")
        return f"data:{mime};base64,{b64}"
    except: return None

def fig_to_base64_png(fig: plt.Figure) -> str:
    buf = BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", dpi=100)
    plt.close(fig)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{b64}"
