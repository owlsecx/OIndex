from __future__ import annotations

from .banner import show_banner
from .colour_design_system import C, _ok, _warn, cell, color, pause
from .execute_widget import _execute_query
from .input_helpers import _ask, _confirm
from .save_results import _load_favorites, _save_favorites
from . import session_state as state

# ═══════════════════════════════════════════════════════════════
# ACTION 8 — FAVORITES
# ═══════════════════════════════════════════════════════════════


def action_favorites():
    show_banner()
    print(color("  ┌─ FAVORITES", C.YELLOW + C.BOLD))
    print()
    _load_favorites()
    if not state._favorites:
        _warn("No favorites yet. Save some from Templates/Builder (option 5).")
        pause(); return

    for i, entry in enumerate(state._favorites, 1):
        print(f"  {cell(i, 5, C.BLUE)}"
              f"{cell(entry.get('ts',''), 21, C.DIM)}"
              f"{color(entry.get('query','')[:50], C.YELLOW)}")
        print(f"       {color('category:', C.DIM)} {entry.get('cat','')}"
              f"  {color('domain:', C.DIM)} {entry.get('domain','')}")
        print()

    sel = _ask("Select # to open/print (Enter=skip, c=clear)", "")
    if sel.lower() == "c":
        if _confirm("Clear all favorites?"):
            state._favorites.clear()
            if _save_favorites():
                _ok("Favorites cleared.")
    elif sel.isdigit():
        idx = int(sel) - 1
        if 0 <= idx < len(state._favorites):
            q = state._favorites[idx]["query"]
            _execute_query(q, state._favorites[idx].get("domain", ""),
                           state._favorites[idx].get("cat", "favorite"))
    pause()


# ═══════════════════════════════════════════════════════════
