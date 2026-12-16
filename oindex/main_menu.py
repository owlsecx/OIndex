from __future__ import annotations

import signal
import sys
import time

from .action_batch import action_batch
from .action_browse import action_browse
from .action_builder import action_builder
from .action_combinator import action_combinator
from .action_favorites import action_favorites
from .action_history import action_history
from .action_multidomain import action_multidomain
from .action_settings import action_settings
from .action_templates import action_templates
from .banner import show_banner
from .colour_design_system import C, _sep, _warn, clear, color
from .dork_db import CATEGORIES, TOTAL_DORKS
from .help_screen import show_help
from .history import _save_history
from .identity_constants import DEV, SITE
from .optional_deps import HAVE_CLIP, HAVE_GSEARCH
from .save_results import _load_favorites
from .signal_handler import _on_sigint
from . import session_state as state

# ═══════════════════════════════════════════════════════════════
# MAIN MENU
# ═══════════════════════════════════════════════════════════════


def main_menu():
    signal.signal(signal.SIGINT, _on_sigint)
    _load_favorites()

    while True:
        show_banner()

        gs_s = (color("✔ googlesearch-python  (auto-search enabled)", C.GREEN)
                if HAVE_GSEARCH
                else color("○ googlesearch-python not installed  (browser/list mode only)", C.DIM))
        cl_s = (color("✔ pyperclip  (clipboard enabled)", C.GREEN)
                if HAVE_CLIP
                else color("○ pyperclip not installed", C.DIM))

        print(f"  {gs_s}")
        print(f"  {cl_s}")
        print(color(
            f"  {TOTAL_DORKS} templates  ·  {len(CATEGORIES)} categories  ·  "
            f"engine: {color(state._active_engine, C.CYAN)}",
            C.DIM))
        print()

        items = [
            ("1", "Dork Templates",
             f"browse {TOTAL_DORKS}+ ready-made dorks by category"),
            ("2", "Dork Builder",
             "build a custom dork interactively"),
            ("3", "Batch Run",
             "run a dork list from a text file"),
            ("4", "Template Browser",
             "view and export all templates"),
            ("5", "History",
             "view dorks run this session"),
            ("6", "Multi-Domain Gen",
             "offline URL generator for many domains"),
            ("7", "Dork Combinator",
             "cross-product operator combinations"),
            ("8", "Favorites",
             "saved dorks quick-launch"),
            ("9", "Settings",
             "search engine, status, paths"),
        ]

        for key, name, desc in items:
            k_c = color(f"[{key}]", C.BLUE)
            n_c = color(name, C.WHITE)
            d_c = color(f"─ {desc}", C.DIM)
            print(f"  {k_c}  {n_c:<24} {d_c}")

        print()
        k_h = color("[H]", C.YELLOW)
        k_x = color("[X]", C.RED)
        print(f"  {k_h}  {color('Help', C.YELLOW)}"
              f"                        "
              f"{k_x}  {color('Exit', C.RED)}")
        print()
        print(_sep())

        choice = input(color("[»] Select: ", C.CYAN)).strip().upper()

        if   choice == "1": action_templates()
        elif choice == "2": action_builder()
        elif choice == "3": action_batch()
        elif choice == "4": action_browse()
        elif choice == "5": action_history()
        elif choice == "6": action_multidomain()
        elif choice == "7": action_combinator()
        elif choice == "8": action_favorites()
        elif choice == "9": action_settings()
        elif choice == "H": show_help()
        elif choice in ("X", "Q", "0"):
            clear()
            _save_history()
            print(color(
                f"\n  [✔] OIndex closed.  {DEV}  ·  {SITE}\n",
                C.CYAN))
            sys.exit(0)
        else:
            _warn("Invalid choice.")
            time.sleep(0.5)


# ═══════════════════════════════════════════════════════════
