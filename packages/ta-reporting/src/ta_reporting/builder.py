from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Callable, Any, Optional
from .theme import default_css

RenderFn = Callable[[dict[str, Any]], str]

@dataclass
class HtmlSection:
    id: str
    title: str
    render_fn: RenderFn
    options: dict[str, Any] = field(default_factory=dict)

class HtmlReportBuilder:
    def __init__(self, report_title: str, sections: list[HtmlSection]) -> None:
        self.report_title = report_title
        self.sections = sections

    def build(self, context: dict) -> str:
        css = default_css()
        gen_at = datetime.now().isoformat(timespec="seconds")
        parts = []
        for s in self.sections:
            ctx = {**context, "section_id": s.id, "options": s.options}
            body = s.render_fn(ctx)
            parts.append(f'<section id="{s.id}" class="card"><h2>{s.title}</h2>{body}</section>')

        return f"""<!doctype html><html><head><meta charset="utf-8"/><title>{self.report_title}</title><style>{css}</style></head>
        <body><div class="wrap"><h1>{self.report_title}</h1><p class="muted">Generated: {gen_at}</p>{''.join(parts)}</div></body></html>"""
