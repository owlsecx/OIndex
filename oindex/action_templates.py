from __future__ import annotations

from .own_templates import total_dorks
from .banner import show_banner
from .colour_design_system import C, _err, _info, _sep, cell, color, pause
from .dork_db import CATEGORIES, CAT_COLORS, DORK_DB
from .execute_widget import _execute_query
from .input_helpers import _ask
from .validation import _validate_domain
from . import session_state as state

# ═══════════════════════════════════════════════════════════════
# ACTION 1 — DORK TEMPLATES
# ═══════════════════════════════════════════════════════════════


def action_templates():
    show_banner()
    print(color("  ┌─ DORK TEMPLATE LIBRARY", C.YELLOW + C.BOLD))
    print()
    print(color(
        f"  {total_dorks()} templates  ·  {len(CATEGORIES)} categories  ·  "
        f"engine: {state._active_engine}",
        C.WHITE))
    print()

    # Category selection
    print(color("  ┌─ CATEGORIES", C.YELLOW + C.BOLD))
    for i, cat in enumerate(CATEGORIES, 1):
        n   = len(DORK_DB[cat])
        col = CAT_COLORS.get(cat, C.WHITE)
        print(f"  {cell(i, 5, C.DIM)}"
              f"{cell(cat, 18, col)}"
              f"{color(f'({n} dorks)', C.DIM)}")
    print()

    cc = _ask("Category # (or name)", "1")
    if cc.isdigit():
        try:
            if int(cc) < 1:
                raise IndexError
            cat = CATEGORIES[int(cc) - 1]
        except IndexError:
            _err("Invalid category number.")
            pause(); return
    elif cc in CATEGORIES:
        cat = cc
    else:
        _err(f"Unknown category: {cc}")
        pause(); return

    raw_domain = _ask("Target domain", "example.com")
    domain     = _validate_domain(raw_domain)
    if not domain:
        _err(f"Not a valid domain: {raw_domain}")
        pause(); return
    if domain != raw_domain:
        _info(f"Domain normalised → {color(domain, C.WHITE)}")

    templates = DORK_DB[cat]
    print()
    print(color(
        f"  ┌─ {cat.upper()} TEMPLATES  "
        f"({len(templates)} dorks)", C.YELLOW + C.BOLD))
    print()

    for i, (name, tpl, desc) in enumerate(templates, 1):
        query = tpl.replace("{domain}", domain)
        print(f"  {color(f'[{i}]', C.BLUE)}"
              f"  {color(name, C.WHITE)}")
        print(f"    {color(query, C.YELLOW)}")
        print(f"    {color(desc, C.DIM)}")
        print()

    print(_sep())
    sel = _ask("Select # to run/open (Enter = skip)", "")
    if not sel.isdigit():
        pause(); return

    idx = int(sel) - 1
    if idx < 0 or idx >= len(templates):
        _err("Invalid selection.")
        pause(); return

    name, tpl, desc = templates[idx]
    query = tpl.replace("{domain}", domain)
    _execute_query(query, domain, cat)
    pause()
