from __future__ import annotations

from .colour_design_system import C, color

# ═══════════════════════════════════════════════════════════════
# INPUT HELPERS
# ═══════════════════════════════════════════════════════════════


def _ask(prompt: str, default: str = "") -> str:
    suffix = (color(f" [{default}]", C.DIM) if default else "")
    try:
        raw = input(
            color(f"[»] {prompt}", C.CYAN)
            + suffix
            + color(": ", C.CYAN)
        ).strip()
    except EOFError:
        return default
    return raw if raw else default


def _confirm(prompt: str) -> bool:
    return _ask(prompt + " (y/n)", "n").lower().startswith("y")
