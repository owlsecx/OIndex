from __future__ import annotations

# ═══════════════════════════════════════════════════════════
# OPTIONAL DEPENDENCIES
# ═══════════════════════════════════════════════════════════
# googlesearch-python enables automated search; pyperclip enables
# clipboard copy. Both are optional: callers guard on HAVE_GSEARCH /
# HAVE_CLIP, and the names fall back to None so importing them is safe.

try:
    from googlesearch import search as _gsearch
    HAVE_GSEARCH = True
except ImportError:
    _gsearch = None
    HAVE_GSEARCH = False

try:
    import pyperclip
    HAVE_CLIP = True
except ImportError:
    pyperclip = None
    HAVE_CLIP = False
