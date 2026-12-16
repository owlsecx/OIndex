from __future__ import annotations

from .banner import show_banner
from .colour_design_system import C, _hit, _ok, _warn, color, pause
from .input_helpers import _ask
from .optional_deps import HAVE_CLIP, HAVE_GSEARCH
from .session_state import REPORT_DIR, SEARCH_ENGINES, _history
from . import session_state as state

# ═══════════════════════════════════════════════════════════════
# ACTION 9 — SETTINGS
# ═══════════════════════════════════════════════════════════════


def action_settings():
    show_banner()
    print(color("  ┌─ SETTINGS", C.YELLOW + C.BOLD))
    print()
    _hit("Active engine", state._active_engine, C.CYAN)
    _hit("googlesearch-python",
         color("installed", C.GREEN) if HAVE_GSEARCH
         else color("not installed", C.RED))
    _hit("pyperclip",
         color("installed", C.GREEN) if HAVE_CLIP
         else color("not installed", C.RED))
    _hit("Report directory", str(REPORT_DIR), C.WHITE)
    _hit("Session dorks run", str(len(_history)), C.WHITE)
    print()

    print(color("  ┌─ CHANGE SEARCH ENGINE", C.YELLOW + C.BOLD))
    engines = list(SEARCH_ENGINES.keys())
    for i, eng in enumerate(engines, 1):
        marker = color("◆", C.GREEN) if eng == state._active_engine else " "
        print(f"  {marker} {color(str(i), C.BLUE)}  {color(eng, C.WHITE)}")
    print()

    sel = _ask("Select engine # (Enter = keep current)", "")
    if sel.isdigit():
        idx = int(sel) - 1
        if 0 <= idx < len(engines):
            state._active_engine = engines[idx]
            _ok(f"Engine set to: {color(state._active_engine, C.CYAN)}")
        else:
            _warn("Invalid selection.")

    pause()


# ═══════════════════════════════════════════════════════════
