from __future__ import annotations

from typing import List
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

from .identity_constants import SITE, TOOL
from .logging_setup import _log

# ═══════════════════════════════════════════════════════════════
# DORK EXECUTOR
# ═══════════════════════════════════════════════════════════════


# Google answers programs with a page that needs a browser, so automated
# search uses the official Brave Search API with the user's own key.
SEARCH_API   = "https://api.search.brave.com/res/v1/web/search"
KEY_VARIABLE = "BRAVE_API_KEY"
PER_PAGE     = 20
MAX_PAGES    = 10


class SearchError(Exception):
    """The search service did not answer the query."""


def auto_search_ready() -> bool:
    return bool(os.environ.get(KEY_VARIABLE, "").strip())


def _api_page(query: str, count: int, page: int) -> dict:
    address = SEARCH_API + "?" + urllib.parse.urlencode(
        {"q": query, "count": count, "offset": page})
    request = urllib.request.Request(address, headers={
        "Accept": "application/json",
        "User-Agent": f"{TOOL} (+{SITE})",
        "X-Subscription-Token": os.environ.get(KEY_VARIABLE, "").strip(),
    })
    try:
        with urllib.request.urlopen(request, timeout=20) as reply:
            data = json.loads(reply.read().decode("utf-8"))
        if not isinstance(data, dict):
            raise ValueError("unexpected answer")
        return data
    except urllib.error.HTTPError as exc:
        reason = {401: "the API key was refused", 422: "the API key or the query was refused",
                  429: "too many requests, or the plan is used up"}.get(exc.code, "")
        raise SearchError(f"HTTP {exc.code}" + (f" — {reason}" if reason else "")) from None
    except urllib.error.URLError as exc:
        raise SearchError(f"no connection ({exc.reason})") from None
    except (ValueError, OSError) as exc:
        raise SearchError(str(exc)) from None


def _run_dork(query: str,
              num_results: int = 10,
              delay: float = 2.0) -> List[str]:
    """Run one dork; returns different result URLs or raises SearchError."""
    urls: List[str] = []
    for page in range(MAX_PAGES):
        if page:
            time.sleep(delay)
        data  = _api_page(query, min(PER_PAGE, num_results), page)
        found = [str(x.get("url") or "") for x in (data.get("web") or {}).get("results") or []]
        urls += [u for u in dict.fromkeys(found) if u and u not in urls]
        if len(urls) >= num_results or not (data.get("query") or {}).get("more_results_available"):
            break
    _log(f"SEARCH '{query}' → {len(urls[:num_results])} results")
    return urls[:num_results]
