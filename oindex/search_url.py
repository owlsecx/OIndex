from __future__ import annotations

from typing import Optional
from urllib.parse import quote_plus

from .session_state import SEARCH_ENGINES
from . import session_state as state

# ═══════════════════════════════════════════════════════════════
# SEARCH ENGINE URL BUILDER
# ═══════════════════════════════════════════════════════════════


def _search_url(query: str,
                engine: Optional[str] = None) -> str:
    eng = engine or state._active_engine
    tmpl = SEARCH_ENGINES.get(eng, SEARCH_ENGINES["google"])
    return tmpl.format(query=quote_plus(query))
