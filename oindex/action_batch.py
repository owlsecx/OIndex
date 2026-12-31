from __future__ import annotations

from datetime import datetime
from typing import Dict, List
import time

from .banner import show_banner
from .colour_design_system import C, _err, _info, _ok, _sep, _warn, color, pause
from .dork_executor import KEY_VARIABLE, SearchError, _run_dork, auto_search_ready
from .execute_widget import open_in_browser
from .input_helpers import _ask, _confirm
from .save_results import _save_html, _save_results, merge_results
from .search_url import _search_url
from .validation import _validate_domain, read_lines

# ═══════════════════════════════════════════════════════════════
# ACTION 3 — BATCH DORK RUN
# ═══════════════════════════════════════════════════════════════


def action_batch():
    show_banner()
    print(color("  ┌─ BATCH DORK RUN", C.YELLOW + C.BOLD))
    print()
    _info("Run a list of dorks from a file.")
    _info("File format: one dork per line.  Lines starting with # are ignored.")
    print()

    path_str = _ask("Dork list file", "dorks.txt")
    try:
        dorks = read_lines(path_str)
    except OSError as exc:
        _err(f"Cannot read {path_str}: {exc.strerror or exc}")
        pause(); return

    if not dorks:
        _err("No dorks found in file.")
        pause(); return

    _info(f"Loaded {color(str(len(dorks)), C.WHITE)} dorks from "
          f"{color(path_str, C.CYAN)}")
    print()

    # Optional domain substitution
    raw_domain = _ask(
        "Substitute {domain} with (Enter to skip)", "")
    domain = _validate_domain(raw_domain)
    if raw_domain and not domain:
        _err(f"Not a valid domain: {raw_domain}")
        pause(); return
    if domain:
        dorks = [d.replace("{domain}", domain) for d in dorks]
        _info(f"Domain substitution: {color(domain, C.WHITE)}")
    print()

    mode_opts = "(b)rowser-open"
    if auto_search_ready():
        mode_opts += " / (s)earch-auto"
    mode_opts += " / (l)ist-URLs-only"

    mode = _ask(f"Mode: {mode_opts}", "l").lower()

    if mode.startswith("s") and not auto_search_ready():
        _err(f"Auto-search needs a Brave Search API key in ${KEY_VARIABLE}. Falling back to list mode.")
        mode = "l"

    delay = 3.0
    num   = 5
    if mode[:1] in ("b", "s"):
        try:
            delay = float(_ask("Delay between dorks (s)", "3.0"))
            if mode.startswith("s"):
                num = int(_ask("Results per dork", "5"))
            if num < 1 or not 0 <= delay <= 3600:
                raise ValueError
        except ValueError:
            _warn("Not a usable number, using 3 seconds and 5 results.")
            delay, num = 3.0, 5

    all_urls: List[Dict] = []
    ts      = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    t_start = time.time()
    failed  = 0

    print()
    print(color("  ┌─ RUNNING", C.YELLOW + C.BOLD))
    print()

    for i, dork in enumerate(dorks, 1):
        prefix = color(f"[{i}/{len(dorks)}]", C.DIM)
        print(f"  {prefix}  {color(dork[:60], C.YELLOW)}")

        if mode.startswith("b"):
            open_in_browser(_search_url(dork))
            if i < len(dorks):
                time.sleep(delay)

        elif mode.startswith("s"):
            try:
                urls = _run_dork(dork, num, delay)
            except SearchError as exc:
                _err(f"Search failed: {exc}")
                failed += 1
                continue
            for url in urls:
                all_urls.append({"dork": dork, "url": url})
                print(f"    {color('◆', C.GREEN)}"
                      f"  {color(url[:65], C.CYAN)}")
            if not urls:
                _warn("No results for this dork.")
            if i < len(dorks):
                time.sleep(delay)

        else:  # list mode
            all_urls.append({
                "dork": dork,
                "url":  _search_url(dork),
            })

    elapsed = time.time() - t_start
    print()
    print(_sep())
    _ok(f"{len(dorks)} dorks processed  ({elapsed:.1f}s)")

    if failed:
        _warn(f"{failed} dork(s) could not be searched.")
    all_urls = merge_results(all_urls)
    if all_urls:
        _ok(f"{len(all_urls)} different URL(s) collected.")
        if _confirm("Save results?"):
            _save_results(
                f"batch ({len(dorks)} dorks)",
                domain, all_urls, "batch", ts,
                is_batch=True)
            if _confirm("Also export HTML report?"):
                _save_html(f"batch ({len(dorks)} dorks)", domain,
                           all_urls, "batch", ts, is_batch=True)

    print(_sep())
    pause()
