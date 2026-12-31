from __future__ import annotations

# ═══════════════════════════════════════════════════════════
# OPTIONAL DEPENDENCIES
# ═══════════════════════════════════════════════════════════
# pyperclip enables clipboard copy. It is optional: callers guard on
# HAVE_CLIP, and the name falls back to None so importing it is safe.

try:
    import pyperclip
    HAVE_CLIP = True
except ImportError:
    pyperclip = None
    HAVE_CLIP = False
