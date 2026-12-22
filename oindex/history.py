from __future__ import annotations

from datetime import datetime
import json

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
    REPORT_DIR.mkdir(exist_ok=True)
    _history_file.write_text(
        json.dumps(_history, indent=2), encoding="utf-8")
