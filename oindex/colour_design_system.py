from __future__ import annotations

import os
import sys

from .logging_setup import _log
from .terminal_size import _term_width

# ═══════════════════════════════════════════════════════════════
# COLOR / DESIGN SYSTEM
# ═══════════════════════════════════════════════════════════════


class C:
    RED     = "\033[91m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    CYAN    = "\033[96m"
    WHITE   = "\033[97m"
    BOLD    = "\033[1m"
    RESET   = "\033[0m"
    MAGENTA = "\033[95m"
    BLUE    = "\033[94m"
    DIM     = "\033[2m"
    ORANGE  = "\033[38;5;208m"
    UNDER   = "\033[4m"

    # Detect non-color terminals
    _FORCE_PLAIN = not sys.stdout.isatty()

    @classmethod
    def disable(cls):
        for attr in ("RED","GREEN","YELLOW","CYAN","WHITE",
                     "BOLD","MAGENTA","BLUE","DIM","ORANGE","UNDER"):
            setattr(cls, attr, "")
        cls.RESET = ""


def color(text: str, clr: str) -> str:
    if C._FORCE_PLAIN:
        return str(text)
    return clr + str(text) + C.RESET


def cell(text, width: int, clr: str) -> str:
    """Coloured text padded to a column: colour codes do not count."""
    return color(f"{text:<{width}}", clr)


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def pause():
    try:
        input(color("\n[↩] Press Enter to return to main menu…", C.YELLOW))
    except EOFError:
        pass


def _sep(ch: str = "─", col: str = C.CYAN) -> str:
    w = min(_term_width() - 4, 74)
    return color(ch * w, col)

# Kept for compatibility; prefer _sep() for dynamic width
SEP  = None  # resolved at runtime via _sep()
SEP2 = None


def _ok(msg: str):
    print(f"  {color('[✔]', C.GREEN)}  {msg}")
    _log(f"OK  : {msg}")

def _warn(msg: str):
    print(f"  {color('[!]', C.ORANGE)}  {msg}")
    _log(f"WARN: {msg}", "warning")

def _err(msg: str):
    print(f"  {color('[✘]', C.RED)}  {msg}")
    _log(f"ERR : {msg}", "error")

def _info(msg: str):
    print(f"  {color('[*]', C.CYAN)}  {msg}")
    _log(f"INFO: {msg}")

def _hit(label: str, value: str, col: str = C.WHITE):
    print(color(f"  {label:<22}", C.DIM) + color(str(value), col))
