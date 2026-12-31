from __future__ import annotations

import sys

from .cli_mode import _cli
from .colour_design_system import C, clear, color
from .history import _save_history
from .identity_constants import DEV, SITE
from .signal_handler import single_interrupt

# ═══════════════════════════════════════════════════════════════
# ENTRY POINT
# ═══════════════════════════════════════════════════════════════


def main():
    single_interrupt()
    try:
        _cli()
    except (KeyboardInterrupt, EOFError):
        if sys.stdin.isatty():
            clear()
        _save_history()
        print(color(
            f"\n  [!] OIndex interrupted.  {DEV}  ·  {SITE}\n",
            C.YELLOW))
        sys.exit(0)
