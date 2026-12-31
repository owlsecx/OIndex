from __future__ import annotations

from datetime import datetime
import json

from .colour_design_system import _warn
from .session_state import REPORT_DIR, _history, _history_file

# ═══════════════════════════════════════════════════════════════
# HISTORY
# ═══════════════════════════════════════════════════════════════


def _add_history(query: str, domain: str,
                 cat: str, results: int):
    _history.append({
        "ts":      datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "query":   query,
        "domain":  domain,
        "cat":     cat,
        "results": results,
    })

def _save_history(*, confirmed: bool = False):
    """Only persist an explicitly requested snapshot, never on exit or interrupt."""
    if not confirmed or not _history:
        return
    try:
        old = json.loads(_history_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        old = []
    entries = [e for e in old if isinstance(e, dict)] if isinstance(old, list) else []
    entries += [e for e in _history if e not in entries]
    try:
        REPORT_DIR.mkdir(exist_ok=True)
        _history_file.write_text(
            json.dumps(entries, indent=2, ensure_ascii=False), encoding="utf-8")
    except OSError as exc:
        _warn(f"History not saved: {exc}")
