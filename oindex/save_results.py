from __future__ import annotations

from datetime import datetime
from pathlib import Path
import csv
import html
import json

from .colour_design_system import _ok, _warn
from .htmlkit import html_bars, html_page, html_search, html_table, html_tiles
from .identity_constants import DEV, SITE, TOOL, VERSION
from .session_state import REPORT_DIR, _favorites_file
from . import session_state as state

# ═══════════════════════════════════════════════════════════════
# SAVE RESULTS
# ═══════════════════════════════════════════════════════════════


FORMATS = ("txt", "json", "csv", "html")


def merge_results(items: list) -> list:
    """One entry per URL; "dorks" lists every dork that found it."""
    merged: dict = {}
    for item in items:
        entry = merged.setdefault(item["url"], {**item, "dorks": []})
        for dork in item.get("dorks") or [item["dork"]]:
            if dork not in entry["dorks"]:
                entry["dorks"].append(dork)
    return list(merged.values())


def _report_items(query: str, urls: list, is_batch: bool) -> list:
    return merge_results(urls if is_batch else [{"dork": query, "url": u} for u in urls])


def _free_path(ext: str) -> Path:
    """A new file in the reports folder; never an existing one."""
    REPORT_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path, n = REPORT_DIR / f"oindex_{stamp}.{ext}", 2
    while path.exists():
        path, n = REPORT_DIR / f"oindex_{stamp}_{n}.{ext}", n + 1
    return path


def _render(ext: str, out: Path, query: str, domain: str,
            items: list, cat: str, ts: str) -> None:
    if ext == "txt":
        lines = [
            f"{TOOL} {VERSION}  ·  {DEV}  ·  {SITE}",
            "=" * 70,
            f"Query    : {query}",
            f"Domain   : {domain or 'n/a'}",
            f"Category : {cat}",
            f"Engine   : {state._active_engine}",
            f"Started  : {ts}",
            f"Results  : {len(items)}",
            "=" * 70, "",
        ]
        for item in items:
            lines += [f"  [{d}]" for d in item["dorks"]] + [f"  {item['url']}", ""]
        lines += ["─" * 70, f"{TOOL}  ·  {DEV}  ·  {SITE}", ""]
        out.write_text("\n".join(lines), encoding="utf-8")
    elif ext == "json":
        out.write_text(json.dumps({
            "tool":     TOOL,
            "version":  VERSION,
            "query":    query,
            "domain":   domain,
            "category": cat,
            "engine":   state._active_engine,
            "ts":       ts,
            "results":  items,
        }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    elif ext == "csv":
        with out.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(["#", "dork", "url"])
            for i, item in enumerate(items, 1):
                writer.writerow([i, _cell_text(" | ".join(item["dorks"])), item["url"]])
    else:
        out.write_text(_html_report(query, domain, items, cat, ts), encoding="utf-8")


def _cell_text(text: str) -> str:
    """A spreadsheet must not run a dork such as -inurl:… as a formula."""
    return "'" + text if text[:1] in ("=", "+", "-", "@") else text


def _html_report(query: str, domain: str, items: list, cat: str, ts: str) -> str:
    per_dork: dict = {}
    for item in items:
        for dork in item["dorks"]:
            per_dork[dork] = per_dork.get(dork, 0) + 1
    several = sum(len(i["dorks"]) > 1 for i in items)
    body = html_tiles([("Links", len(items), "different ones"),
                       ("Dorks", len(per_dork), ""),
                       ("Found by several dorks", several, "")])
    if any(n > 1 for n in per_dork.values()):
        top = sorted(per_dork.items(), key=lambda kv: -kv[1])[:15]
        body += html_bars("Links per dork", top)

    def link(url: str) -> str:
        shown = html.escape(url)
        if not url.lower().startswith(("http://", "https://")):
            return shown
        return f'<a href="{shown}" target="_blank" rel="noopener noreferrer">{shown}</a>'

    body += "<h2>Links</h2>" + html_search("Filter dorks and links…") + html_table(
        ["#", "Dork", "Link"],
        [[(str(i), "n"), ("<br>".join(html.escape(d) for d in item["dorks"]), "b"), (link(item["url"]), "b")]
         for i, item in enumerate(items, 1)], find=True)
    return html_page(TOOL, VERSION.lstrip("v"), f"{DEV} · {SITE}", "search report",
                     [("Query", query), ("Domain", domain or "n/a"), ("Category", cat),
                      ("Engine", state._active_engine), ("Started", ts)], body)


def _save_results(query: str, domain: str,
                  urls: list, cat: str, ts: str,
                  is_batch: bool = False, output: str = "") -> bool:
    """TXT, JSON and CSV in the reports folder, or the one file in output."""
    items = _report_items(query, urls, is_batch)
    try:
        if output:
            out = Path(output).expanduser()
            out.parent.mkdir(parents=True, exist_ok=True)
            _render(out.suffix.lower()[1:], out, query, domain, items, cat, ts)
            _ok(f"Saved → {out}")
            return True
        for ext in FORMATS[:3]:
            out = _free_path(ext)
            _render(ext, out, query, domain, items, cat, ts)
            _ok(f"{ext.upper():<4} → {out}")
        return True
    except OSError as exc:
        _warn(f"Could not save the report: {exc}")
        return False


def _save_html(query: str, domain: str, urls: list, cat: str, ts: str,
               is_batch: bool = False) -> None:
    """Export results as a standalone HTML report."""
    try:
        out = _free_path("html")
        _render("html", out, query, domain, _report_items(query, urls, is_batch), cat, ts)
        _ok(f"HTML → {out}")
    except OSError as exc:
        _warn(f"Could not save the report: {exc}")


def _write_text(path: Path, text: str) -> bool:
    try:
        path.parent.mkdir(exist_ok=True)
        path.write_text(text, encoding="utf-8")
        _ok(f"Saved → {path}")
        return True
    except OSError as exc:
        _warn(f"Could not save {path}: {exc}")
        return False


def _load_favorites():
    if _favorites_file.exists():
        try:
            data = json.loads(_favorites_file.read_text(encoding="utf-8"))
            if not isinstance(data, list):
                raise ValueError("not a list")
            state._favorites = [f for f in data if isinstance(f, dict) and f.get("query")]
        except (OSError, ValueError) as exc:
            # keep the damaged file: the next save would overwrite it
            state._favorites = []
            kept = _favorites_file.with_name(_favorites_file.name + ".damaged")
            try:
                _favorites_file.replace(kept)
                _warn(f"Favorites file is damaged ({exc}); kept as {kept}")
            except OSError:
                _warn(f"Favorites file cannot be read: {exc}")


def _save_favorites() -> bool:
    try:
        REPORT_DIR.mkdir(exist_ok=True)
        _favorites_file.write_text(json.dumps(state._favorites, indent=2, ensure_ascii=False),
                                   encoding="utf-8")
        return True
    except OSError as exc:
        _warn(f"Favorites not saved: {exc}")
        return False


def _add_favorite(query: str, domain: str, cat: str) -> bool:
    entry = {
        "ts": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "query": query,
        "domain": domain,
        "cat": cat,
    }
    # de-dupe by query
    state._favorites[:] = [f for f in state._favorites if f.get("query") != query]
    state._favorites.insert(0, entry)
    return _save_favorites()
