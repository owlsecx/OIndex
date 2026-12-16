from __future__ import annotations

from .colour_design_system import C, _sep, clear, color
from .identity_constants import DEV, SITE, VERSION

# ═══════════════════════════════════════════════════════════════
# BANNER
# ═══════════════════════════════════════════════════════════════


def show_banner():
    clear()
    print(color(r"""
  ██████╗ ██╗███╗   ██╗██████╗ ███████╗██╗  ██╗
 ██╔═══██╗██║████╗  ██║██╔══██╗██╔════╝╚██╗██╔╝
 ██║   ██║██║██╔██╗ ██║██║  ██║█████╗   ╚███╔╝
 ██║   ██║██║██║╚██╗██║██║  ██║██╔══╝   ██╔██╗
 ╚██████╔╝██║██║ ╚████║██████╔╝███████╗██╔╝ ██╗
  ╚═════╝ ╚═╝╚═╝  ╚═══╝╚═════╝ ╚══════╝╚═╝  ╚═╝""",
              C.BLUE))
    print(color("  OIndex", C.BLUE + C.BOLD) +
          color(f"  —  Google Dork Builder & OSINT Search  {VERSION}",
                C.WHITE))
    print(color(f"  {DEV}", C.CYAN) +
          color(f"  ·  {SITE}", C.CYAN))
    print(_sep())
