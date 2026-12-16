from __future__ import annotations

from datetime import datetime

from .clipboard import _copy_to_clipboard
from .colour_design_system import C, _info, _ok, _warn, color
from .dork_executor import _run_dork
from .history import _add_history
from .identity_constants import DEV, SITE, TOOL, VERSION
from .input_helpers import _ask, _confirm
from .optional_deps import HAVE_CLIP, HAVE_GSEARCH
from .save_results import _add_favorite, _load_favorites, _save_html, _save_results
from .search_url import _search_url
from .session_state import REPORT_DIR
from . import session_state as state

# ═══════════════════════════════════════════════════════════════
# DORK EXECUTOR WIDGET
# ═══════════════════════════════════════════════════════════════


def _execute_query(query: str, domain: str, cat: str):
    """Present run options and execute the chosen action."""
    ts    = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    g_url = _search_url(query)

    print()
    _info(f"Dork: {color(query, C.YELLOW)}")
    _info(f"URL : {color(g_url[:70], C.DIM)}")
    print()

    # Build option list dynamically
    opts = [("1", "Open in browser (default)", C.GREEN)]
    if HAVE_GSEARCH:
        opts.append(("2", "Auto-search (googlesearch-python)", C.GREEN))
    opts.append(("3", "Copy search URL to clipboard", C.GREEN))
    opts.append(("4", "Export query to file only", C.YELLOW))
    opts.append(("5", "Save to favorites", C.MAGENTA))
    opts.append(("6", "Print URL only (offline / dry-run)", C.CYAN))

    for key, label, col in opts:
        print(f"  {color(f'[{key}]', col)}  {label}")
    print()

    mc = _ask("Action", "1")

    if mc == "1":
        webbrowser.open(g_url)
        _ok("Opened in browser.")
        _add_history(query, domain, cat, 0)

    elif mc == "2" and HAVE_GSEARCH:
        try:
            n = int(_ask("Number of results", "10"))
            d = float(_ask("Delay between requests (s)", "2.0"))
        except ValueError:
            n, d = 10, 2.0
        _info("Searching … (this may take a moment)")
        urls = _run_dork(query, n, d)
        if urls:
            print()
            print(color("  ┌─ RESULTS", C.YELLOW + C.BOLD))
            for i, url in enumerate(urls, 1):
                print(f"  {color(f'{i:>3}.', C.DIM)}"
                      f"  {color(url, C.CYAN)}")
            print()
            _add_history(query, domain, cat, len(urls))
            if _confirm("Save results?"):
                _save_results(query, domain, urls, cat, ts)
                if _confirm("Also export HTML report?"):
                    _save_html(query, domain, urls, cat, ts)
        else:
            _warn("No results returned. Try manual browser search.")

    elif mc == "3":
        if _copy_to_clipboard(g_url):
            _ok("Google URL copied to clipboard.")
        else:
            _info(f"URL:\n  {g_url}")
            if not HAVE_CLIP:
                _warn("Install pyperclip for clipboard support.")

    elif mc == "4":
        REPORT_DIR.mkdir(exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        out   = REPORT_DIR / f"oindex_dork_{stamp}.txt"
        out.write_text(
            f"{TOOL} {VERSION}  ·  {DEV}  ·  {SITE}\n"
            f"Generated : {ts}\n"
            f"Engine    : {state._active_engine}\n\n"
            f"Dork:\n  {query}\n\n"
            f"URL:\n  {g_url}\n",
            encoding="utf-8")
        _ok(f"Saved → {out}")

    elif mc == "5":
        _load_favorites()
        _add_favorite(query, domain, cat)
        _ok("Added to favorites.")

    elif mc == "6":
        print()
        print(color("  ┌─ SEARCH URL (dry-run)", C.YELLOW + C.BOLD))
        print(f"  {color(g_url, C.CYAN)}")
        print()
        _add_history(query, domain, cat, 0)
