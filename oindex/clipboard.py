from __future__ import annotations

from .optional_deps import HAVE_CLIP, pyperclip

# ═══════════════════════════════════════════════════════════════
# CLIPBOARD HELPER
# ═══════════════════════════════════════════════════════════════


def _copy_to_clipboard(text: str) -> bool:
    if not HAVE_CLIP:
        return False
    try:
        pyperclip.copy(text)
        return True
    except Exception:
        return False
