from __future__ import annotations

from datetime import datetime
from pathlib import Path
import argparse
import sys
import time

from .colour_design_system import C, _err, _info, cell, color
from .dork_db import CATEGORIES, DORK_DB
from .dork_executor import SearchError, _run_dork, auto_search_ready
from .execute_widget import open_in_browser
from .identity_constants import DEV, SITE, TOOL, VERSION
from .logging_setup import _init_log
from .main_menu import main_menu
from .own_templates import load_templates, own_templates_file
from .save_results import FORMATS, _save_results, merge_results
from .search_url import _search_url
from .session_state import SEARCH_ENGINES
from .validation import _validate_domain, read_lines
from . import session_state as state

# ═══════════════════════════════════════════════════════════════
# CLI ARGUMENT PARSER
# ═══════════════════════════════════════════════════════════════


def _cli():
    ap = argparse.ArgumentParser(
        prog="OIndex",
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
        help=f"Run all dorks in category ({', '.join(CATEGORIES)}, or one of your own)")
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
        help="Auto-search results per dork (default: 10)")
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

    ap.add_argument(
        "--templates",
        metavar="FILE",
        help="Add your own templates from a JSON file "
             f"({own_templates_file()} is read by itself)")
    ap.add_argument(
        "-o", "--output",
        metavar="FILE",
        help="Save one report; the format comes from its name "
             "(.html .json .csv .txt)")

    args = ap.parse_args()

    if sum(bool(x) for x in (args.query, args.category, args.batch)) > 1:
        ap.error("give only one of --query, --category and --batch")
    if args.query is not None and not args.query.strip():
        ap.error("--query is empty")
    if args.num < 1:
        ap.error("--num must be 1 or more")
    if not 0 <= args.delay <= 3600:
        ap.error("--delay must be between 0 and 3600 seconds")
    running = args.query or args.category or args.batch
    if (args.output or args.print_urls) and not running:
        ap.error("--print-urls and --output need --query, --category or --batch")
    if args.output and Path(args.output).suffix.lower()[1:] not in FORMATS:
        ap.error("--output needs a name ending in .html, .json, .csv or .txt")
    domain = _validate_domain(args.domain or "")
    if args.domain and not domain:
        ap.error(f"not a valid domain: {args.domain}")

    if args.no_color:
        C.disable()
        C._FORCE_PLAIN = True

    state._active_engine = args.engine

    try:
        if args.templates:
            load_templates(args.templates)
    except (OSError, ValueError) as exc:
        print(f"[✘] {exc}", file=sys.stderr)
        sys.exit(1)
    try:
        if own_templates_file().exists():
            load_templates(own_templates_file())
    except (OSError, ValueError) as exc:
        print(f"[!] {exc}", file=sys.stderr)
    if args.category:
        args.category = args.category.lower()
        if args.category not in DORK_DB:
            ap.error(f"unknown category {args.category!r}; see --list-categories")

    if args.list_categories:
        print(f"\n{TOOL} {VERSION}  —  template categories\n")
        for cat in CATEGORIES:
            print(f"  {cell(cat, 18, C.CYAN)}  {len(DORK_DB[cat])} dorks")
        print()
        return

    if not running:
        if args.domain:
            ap.error("--domain needs --query, --category or --batch")
        _init_log()
        main_menu()
        return

    if not args.print_urls:
        _init_log()
    _run_cli(args, domain)


def _run_cli(args, domain: str) -> None:
    """--query, --category and --batch."""
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if args.query:
        jobs, title, cat = [("", args.query)], "", "cli"
    elif args.category:
        cat, title = args.category, f"category:{args.category}"
        jobs = [(name, tpl) for name, tpl, _ in DORK_DB[cat]]
        if not domain and any("{domain}" in tpl for _, tpl in jobs):
            domain = "example.com"
            print("[!] No --domain given, using example.com", file=sys.stderr)
    else:
        try:
            jobs = [("", line) for line in read_lines(args.batch)]
        except OSError as exc:
            print(f"[✘] Cannot read {args.batch}: {exc.strerror or exc}", file=sys.stderr)
            sys.exit(1)
        if not jobs:
            print(f"[✘] No dorks in {args.batch}", file=sys.stderr)
            sys.exit(1)
        cat, title = "batch", f"batch ({len(jobs)} dorks)"
    if domain:
        jobs = [(name, tpl.replace("{domain}", domain)) for name, tpl in jobs]

    if args.print_urls:                 # only addresses on stdout
        items = merge_results([{"dork": q, "url": _search_url(q)} for _, q in jobs])
        for item in items:
            print(item["url"])
        if args.output and not _save_results(title or args.query, domain, items, cat, ts,
                                             is_batch=True, output=args.output):
            sys.exit(1)
        return

    auto   = auto_search_ready()
    items  = []
    failed = 0
    if len(jobs) > 1:
        _info(f"{len(jobs)} dorks from {title}")
    for n, (name, query) in enumerate(jobs, 1):
        _info(f"{name + ': ' if name else ''}{color(query, C.YELLOW)}")
        if not auto:
            items.append({"dork": query, "url": _search_url(query)})
            continue
        try:
            found = _run_dork(query, args.num, args.delay)
        except SearchError as exc:
            _err(f"Search failed: {exc}")
            failed += 1
            continue
        for url in found:
            print(f"  {color('◆', C.GREEN)}  {url}")
        if not found:
            _info("No results.")
        items += [{"dork": query, "url": u} for u in found]
        if n < len(jobs):
            time.sleep(args.delay)

    items = merge_results(items)
    if args.query and not auto:
        _info(f"URL   : {items[0]['url']}")
        if not args.output:
            open_in_browser(items[0]["url"])
            return
    saved = not items or _save_results(title or args.query, domain, items, cat, ts,
                                       is_batch=True, output=args.output or "")
    if failed:
        _err(f"{failed} of {len(jobs)} dork(s) could not be searched.")
    if failed or not saved:
        sys.exit(1)
