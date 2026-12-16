from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Dict, List
import time

from .banner import show_banner
from .colour_design_system import C, _err, _info, _ok, _sep, _warn, color, pause
from .dork_executor import _run_dork
from .input_helpers import _ask, _confirm
from .optional_deps import HAVE_GSEARCH
from .save_results import _save_results
from .search_url import _search_url
from .validation import _validate_domain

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
    path     = Path(path_str)
    if not path.exists():
        _err(f"File not found: {path}")
        pause(); return

    try:
        raw_lines = path.read_text(encoding="utf-8").splitlines()
        dorks = [
            ln.strip()
            for ln in raw_lines
            if ln.strip() and not ln.strip().startswith("#")
        ]
    except Exception as exc:
        _err(f"Cannot read file: {exc}")
        pause(); return

    if not dorks:
        _err("No dorks found in file.")
        pause(); return

    _info(f"Loaded {color(str(len(dorks)), C.WHITE)} dorks from "
          f"{color(str(path), C.CYAN)}")
    print()

    # Optional domain substitution
    raw_domain = _ask(
        "Substitute {domain} with (Enter to skip)", "")
    domain = _validate_domain(raw_domain)
    if domain:
        dorks = [d.replace("{domain}", domain) for d in dorks]
        _info(f"Domain substitution: {color(domain, C.WHITE)}")
    print()

    mode_opts = "(b)rowser-open"
    if HAVE_GSEARCH:
        mode_opts += " / (s)earch-auto"
    mode_opts += " / (l)ist-URLs-only"

    mode = _ask(f"Mode: {mode_opts}", "l").lower()

    if mode.startswith("s") and not HAVE_GSEARCH:
        _err("googlesearch-python not installed. Falling back to list mode.")
        mode = "l"

    delay = 3.0
    num   = 5
    try:
        delay = float(_ask("Delay between dorks (s)", "3.0"))
        if mode.startswith("s"):
            num = int(_ask("Results per dork", "5"))
    except ValueError:
        pass

    all_urls: List[Dict] = []
    ts      = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    t_start = time.time()

    print()
    print(color("  ┌─ RUNNING", C.YELLOW + C.BOLD))
    print()

    for i, dork in enumerate(dorks, 1):
        prefix = color(f"[{i}/{len(dorks)}]", C.DIM)
        print(f"  {prefix}  {color(dork[:60], C.YELLOW)}")

        if mode.startswith("b"):
            webbrowser.open(_search_url(dork))
            time.sleep(delay)

        elif mode.startswith("s"):
            urls = _run_dork(dork, num, delay)
            for url in urls:
                all_urls.append({"dork": dork, "url": url})
                print(f"    {color('◆', C.GREEN)}"
                      f"  {color(url[:65], C.CYAN)}")
            if not urls:
                _warn("No results for this dork.")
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

    if all_urls:
        _ok(f"{len(all_urls)} URL(s) collected.")
        if _confirm("Save results?"):
            _save_results(
                f"batch ({len(dorks)} dorks)",
                domain, all_urls, "batch", ts,
                is_batch=True)

    print(_sep())
    pause()
