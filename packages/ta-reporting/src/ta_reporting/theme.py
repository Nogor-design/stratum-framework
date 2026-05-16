from __future__ import annotations

def default_css() -> str:
    return """
    :root {
      --bg: #f1f3f6; --card: #ffffff; --text: #1a1f2e; --muted: #64748b;
      --border: #e2e6ec; --accent: #2563eb; --radius: 12px;
      --sans: ui-sans-serif, system-ui, -apple-system, sans-serif;
    }
    html, body { background: var(--bg); color: var(--text); font-family: var(--sans); font-size: 14px; margin: 0; }
    .wrap { max-width: 1400px; margin: 0 auto; padding: 24px; }
    .card { background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 20px; margin-bottom: 20px; }
    .kpis { display: grid; grid-template-columns: repeat(auto-fill, minmax(160px, 1fr)); gap: 12px; }
    .kpi { background: #f8fafc; border: 1px solid var(--border); border-radius: 8px; padding: 12px; }
    .kpi .label { color: var(--muted); font-size: 11px; font-weight: 600; text-transform: uppercase; }
    .kpi .value { font-size: 18px; font-weight: 700; }
    table { width: 100%; border-collapse: collapse; font-size: 13px; }
    th { background: #1e2a3a; color: #fff; padding: 8px; text-align: left; }
    td { padding: 6px 8px; border-bottom: 1px solid var(--border); }
    img { max-width: 100%; border-radius: 8px; }
    """
