from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Dict, List
import argparse
import sys
import time

from .colour_design_system import C, _err, _info, _ok, color
from .dork_db import CATEGORIES, DORK_DB
from .dork_executor import _run_dork
from .identity_constants import DEV, SITE, TOOL, VERSION
from .logging_setup import _init_log
from .main_menu import main_menu
from .optional_deps import HAVE_GSEARCH
from .save_results import _save_results
from .search_url import _search_url
from .session_state import SEARCH_ENGINES
from .validation import _validate_domain
from . import session_state as state

# ═══════════════════════════════════════════════════════════════
# CLI ARGUMENT PARSER
# ═══════════════════════════════════════════════════════════════


def _cli():
    ap = argparse.ArgumentParser(
        prog="oindex",
        description=(
            f"{TOOL} {VERSION} — Google Dork Builder & OSINT Search\n"
            f"  {DEV}  ·  {SITE}"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument(
        "-d", "--domain",
        metavar="DOMAIN",
        help="Target domain (substitutes {domain} in templates)")
    ap.add_argument(
        "-c", "--category",
        metavar="CAT",
        choices=CATEGORIES,
        help=f"Run all dorks in category (choices: {', '.join(CATEGORIES)})")
    ap.add_argument(
        "-q", "--query",
        metavar="DORK",
        help="Run a single custom dork query")
    ap.add_argument(
        "-b", "--batch",
        metavar="FILE",
        help="Batch file: one dork per line")
    ap.add_argument(
        "-e", "--engine",
        metavar="ENGINE",
        choices=list(SEARCH_ENGINES.keys()),
        default="google",
        help="Search engine backend (default: google)")
    ap.add_argument(
        "-n", "--num",
        metavar="N",
        type=int,
        default=10,
        help="Number of auto-search results (default: 10)")
    ap.add_argument(
        "--delay",
        metavar="SEC",
        type=float,
        default=2.0,
        help="Delay between requests in seconds (default: 2.0)")
    ap.add_argument(
        "--list-categories",
        action="store_true",
        help="List all template categories and exit")
    ap.add_argument(
        "--print-urls",
        action="store_true",
        help="Offline mode: print search URLs only (no browser, no network)")
    ap.add_argument(
        "--no-color",
        action="store_true",
        help="Disable ANSI colour output")
    ap.add_argument(
        "--version",
        action="version",
        version=f"{TOOL} {VERSION}")

    args = ap.parse_args()

    if args.no_color:
        C.disable()
        C._FORCE_PLAIN = True

    state._active_engine = args.engine

    _init_log()

    if args.list_categories:
        print(f"\n{TOOL} {VERSION}  —  template categories\n")
        for cat in CATEGORIES:
            n = len(DORK_DB[cat])
            print(f"  {color(cat, C.CYAN):<20}  {n} dorks")
        print()
        sys.exit(0)

    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if args.query:
        domain = _validate_domain(args.domain or "")
        query  = args.query.replace("{domain}", domain) if domain else args.query
        url    = _search_url(query)
        _info(f"Query : {color(query, C.YELLOW)}")
        _info(f"URL   : {url}")
        if args.print_urls:
            print(url)
            return
        if HAVE_GSEARCH:
            urls = _run_dork(query, args.num, args.delay)
            if urls:
                for u in urls:
                    print(f"  {color('◆', C.GREEN)}  {u}")
                _save_results(query, domain, urls, "cli", ts)
        else:
            webbrowser.open(url)
        return

    if args.category:
        domain = _validate_domain(args.domain or "example.com")
        all_urls: List[Dict] = []
        templates = DORK_DB[args.category]
        _info(f"Running {len(templates)} dorks from category: "
              f"{color(args.category, C.CYAN)}")
        for name, tpl, desc in templates:
            query = tpl.replace("{domain}", domain)
            surl = _search_url(query)
            _info(f"  {name}: {color(query[:60], C.YELLOW)}")
            if args.print_urls:
                print(surl)
                all_urls.append({"dork": query, "url": surl})
                continue
            if HAVE_GSEARCH:
                urls = _run_dork(query, args.num, args.delay)
                for u in urls:
                    all_urls.append({"dork": query, "url": u})
                time.sleep(args.delay)
            else:
                all_urls.append({"dork": query, "url": surl})
        if all_urls and not args.print_urls:
            _save_results(
                f"category:{args.category}", domain,
                all_urls, args.category, ts, is_batch=True)
        elif all_urls and args.print_urls:
            _ok(f"{len(all_urls)} URL(s) printed (offline mode)")
        return

    if args.batch:
        p = Path(args.batch)
        if not p.exists():
            _err(f"File not found: {p}")
            sys.exit(1)
        dorks = [
            ln.strip()
            for ln in p.read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.strip().startswith("#")
        ]
        domain = _validate_domain(args.domain or "")
        if domain:
            dorks = [d.replace("{domain}", domain) for d in dorks]
        _info(f"Loaded {len(dorks)} dorks")
        all_urls = []
        for dork in dorks:
            _info(f"  {color(dork[:60], C.YELLOW)}")
            if HAVE_GSEARCH:
                urls = _run_dork(dork, args.num, args.delay)
                for u in urls:
                    all_urls.append({"dork": dork, "url": u})
                time.sleep(args.delay)
            else:
                all_urls.append({"dork": dork,
                                  "url": _search_url(dork)})
        if all_urls:
            _save_results(
                f"batch ({len(dorks)} dorks)",
                domain, all_urls, "batch", ts, is_batch=True)
        return

    # No CLI args → launch interactive TUI
    main_menu()


# ═══════════════════════════════════════════════════════════
