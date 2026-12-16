from __future__ import annotations

import sys

from .colour_design_system import C, clear, color
from .history import _save_history
from .identity_constants import DEV, SITE

# ═══════════════════════════════════════════════════════════════
# SIGNAL HANDLER
# ═══════════════════════════════════════════════════════════════


def _on_sigint(sig, frame):
    clear()
    _save_history()
    print(color(
        f"\n  [!] OIndex interrupted.  {DEV}  ·  {SITE}\n",
        C.YELLOW))
    sys.exit(0)


# ═══════════════════════════════════════════════════════════
