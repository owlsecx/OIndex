from __future__ import annotations

from typing import List

from .colour_design_system import _warn
from .logging_setup import _log
from .optional_deps import HAVE_GSEARCH, _gsearch

# ═══════════════════════════════════════════════════════════════
# DORK EXECUTOR
# ═══════════════════════════════════════════════════════════════


def _run_dork(query: str,
              num_results: int = 10,
              delay: float = 2.0) -> List[str]:
    """Execute dork via googlesearch-python. Returns list of URLs."""
    if not HAVE_GSEARCH:
        return []
    try:
        urls = list(_gsearch(
            query,
            num_results=num_results,
            lang="en",
            sleep_interval=delay,
        ))
        _log(f"SEARCH '{query}' → {len(urls)} results")
        return urls
    except Exception as exc:
        _log(f"SEARCH ERROR: {exc}", "error")
        _warn(f"Search error: {exc}")
        return []
