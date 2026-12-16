from __future__ import annotations

from datetime import datetime
from pathlib import Path
import csv
import html
import json

from .colour_design_system import _ok
from .identity_constants import DEV, SITE, TOOL, VERSION
from .session_state import REPORT_DIR, _favorites_file
from . import session_state as state

# ═══════════════════════════════════════════════════════════════
# SAVE RESULTS
# ═══════════════════════════════════════════════════════════════


def _save_results(query: str, domain: str,
                  urls: list, cat: str, ts: str,
                  is_batch: bool = False):
    REPORT_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    # ── TXT ──────────────────────────────────────────────
    out_txt = REPORT_DIR / f"oindex_{stamp}.txt"
    header = [
        f"{TOOL} {VERSION}  ·  {DEV}  ·  {SITE}",
        "=" * 70,
        f"Query    : {query}",
        f"Domain   : {domain or 'n/a'}",
        f"Category : {cat}",
        f"Engine   : {state._active_engine}",
        f"Started  : {ts}",
        f"Results  : {len(urls)}",
        "=" * 70, "",
    ]
    lines = header[:]
    if is_batch:
        for item in urls:
            lines.append(f"  [{item['dork'][:50]}]")
            lines.append(f"  {item['url']}")
            lines.append("")
    else:
        for url in urls:
            lines.append(f"  {url}")
    lines += ["", "─" * 70,
              f"{TOOL}  ·  {DEV}  ·  {SITE}"]
    out_txt.write_text("\n".join(lines), encoding="utf-8")
    _ok(f"TXT  → {out_txt}")

    # ── JSON ─────────────────────────────────────────────
    out_json = REPORT_DIR / f"oindex_{stamp}.json"
    data = {
        "tool":     TOOL,
        "version":  VERSION,
        "query":    query,
        "domain":   domain,
        "category": cat,
        "engine":   state._active_engine,
        "ts":       ts,
        "results":  (urls if is_batch
                     else [{"url": u} for u in urls]),
    }
    out_json.write_text(json.dumps(data, indent=2),
                        encoding="utf-8")
    _ok(f"JSON → {out_json}")

    # ── CSV ──────────────────────────────────────────────
    out_csv = REPORT_DIR / f"oindex_{stamp}.csv"
    with out_csv.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["#", "dork", "url"])
        if is_batch:
            for i, item in enumerate(urls, 1):
                writer.writerow([i, item["dork"], item["url"]])
        else:
            for i, url in enumerate(urls, 1):
                writer.writerow([i, query, url])
    _ok(f"CSV  → {out_csv}")



def _save_html(query: str, domain: str, urls: list, cat: str, ts: str,
               is_batch: bool = False) -> Path:
    """Export results as a standalone HTML report."""
    REPORT_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = REPORT_DIR / f"oindex_{stamp}.html"
    rows = []
    if is_batch:
        for i, item in enumerate(urls, 1):
            rows.append(
                f"<tr><td>{i}</td><td><code>{_html_esc(item.get('dork',''))}</code></td>"
                f"<td><a href=\"{_html_esc(item.get('url',''))}\" target=\"_blank\">"
                f"{_html_esc(item.get('url',''))}</a></td></tr>"
            )
    else:
        for i, url in enumerate(urls, 1):
            rows.append(
                f"<tr><td>{i}</td><td><code>{_html_esc(query)}</code></td>"
                f"<td><a href=\"{_html_esc(url)}\" target=\"_blank\">{_html_esc(url)}</a></td></tr>"
            )
    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>{TOOL} Report</title>
<style>
body{{font-family:system-ui,sans-serif;background:#0b1220;color:#e8eefc;margin:2rem}}
h1{{color:#6cb6ff}} table{{border-collapse:collapse;width:100%}}
th,td{{border:1px solid #243049;padding:.5rem .75rem;text-align:left}}
th{{background:#152038}} a{{color:#7dd3fc}} code{{color:#fbbf24}}
.meta{{color:#94a3b8;margin-bottom:1.5rem}}
</style></head><body>
<h1>{TOOL} {VERSION} — OSINT Report</h1>
<div class="meta">
<div>Query: <code>{_html_esc(query)}</code></div>
<div>Domain: {_html_esc(domain or 'n/a')} · Category: {_html_esc(cat)} · Engine: {_html_esc(state._active_engine)}</div>
<div>Started: {_html_esc(ts)} · Results: {len(urls)}</div>
<div>{DEV} · {SITE}</div>
</div>
<table><thead><tr><th>#</th><th>Dork</th><th>URL</th></tr></thead>
<tbody>
{''.join(rows)}
</tbody></table>
</body></html>"""
    out.write_text(html, encoding="utf-8")
    _ok(f"HTML → {out}")
    return out


def _html_esc(s: str) -> str:
    return (str(s).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def _load_favorites():
    if _favorites_file.exists():
        try:
            state._favorites = json.loads(_favorites_file.read_text(encoding="utf-8"))
        except Exception:
            state._favorites = []


def _save_favorites():
    REPORT_DIR.mkdir(exist_ok=True)
    _favorites_file.write_text(json.dumps(state._favorites, indent=2), encoding="utf-8")


def _add_favorite(query: str, domain: str, cat: str):
    entry = {
        "ts": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "query": query,
        "domain": domain,
        "cat": cat,
    }
    # de-dupe by query
    state._favorites[:] = [f for f in state._favorites if f.get("query") != query]
    state._favorites.insert(0, entry)
    _save_favorites()
