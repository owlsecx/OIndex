from __future__ import annotations

from pathlib import Path
from typing import Dict, List

# ═══════════════════════════════════════════════════════════
# SESSION STATE  (search engine, history, favorites)
# ═══════════════════════════════════════════════════════════
# _active_engine and _favorites are reassigned at runtime, so other
# modules access them qualified (session_state._active_engine, ...)
# to see the live value; _history is appended in place.

REPORT_DIR = Path("oindex_reports")

# Search engine backends
SEARCH_ENGINES: Dict[str, str] = {
    "google":     "https://www.google.com/search?q={query}&num=20",
    "bing":       "https://www.bing.com/search?q={query}",
    "duckduckgo": "https://duckduckgo.com/?q={query}",
    "startpage":  "https://www.startpage.com/search?q={query}",
    "brave":      "https://search.brave.com/search?q={query}",
    "yandex":     "https://yandex.com/search/?text={query}",
}

_active_engine: str = "google"

# In-memory dork history (cleared on exit)
_history: List[Dict] = []
_history_file = REPORT_DIR / "oindex_history.json"
_favorites: List[Dict] = []
_favorites_file = REPORT_DIR / "oindex_favorites.json"
