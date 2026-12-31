from __future__ import annotations

from .banner import show_banner
from .colour_design_system import C, _ok, _warn, cell, color, pause
from .history import _save_history
from .input_helpers import _confirm
from .session_state import _history, _history_file

# ═══════════════════════════════════════════════════════════════
# ACTION 5 — HISTORY VIEWER
# ═══════════════════════════════════════════════════════════════


def action_history():
    show_banner()
    print(color("  ┌─ SEARCH HISTORY", C.YELLOW + C.BOLD))
    print()

    if not _history:
        _warn("No history in this session.")
        pause(); return

    for i, entry in enumerate(_history, 1):
        print(f"  {cell(i, 5, C.BLUE)}"
              f"{cell(entry['ts'], 21, C.DIM)}"
              f"{color(entry['query'][:50], C.YELLOW)}")
        print(f"       {color('category:', C.DIM)} {entry['cat']}"
              f"  {color('results:', C.DIM)} {entry['results']}")
        print()

    if _confirm("Save this session to disk, replacing any previous history file?"):
        _save_history(confirmed=True)
        if _history_file.exists():
            _ok(f"History → {_history_file}")

    pause()
