from __future__ import annotations

from datetime import datetime
import json

from .banner import show_banner
from .colour_design_system import C, _err, _info, _warn, cell, color, pause
from .dork_db import CATEGORIES, CAT_COLORS, DORK_DB
from .identity_constants import TOOL, VERSION
from .input_helpers import _ask, _confirm
from .save_results import _save_html, _write_text
from .search_url import _search_url
from .session_state import REPORT_DIR
from .validation import _validate_domain, read_lines
from . import session_state as state

# ═══════════════════════════════════════════════════════════════
# ACTION 6 — MULTI-DOMAIN URL GENERATOR
# ═══════════════════════════════════════════════════════════════


def action_multidomain():
    show_banner()
    print(color("  ┌─ MULTI-DOMAIN URL GENERATOR", C.YELLOW + C.BOLD))
    print()
    _info("Generate search URLs for many domains × one category (offline-safe).")
    print()

    print(color("  ┌─ CATEGORIES", C.YELLOW + C.BOLD))
    for i, cat in enumerate(CATEGORIES, 1):
        n = len(DORK_DB[cat])
        col = CAT_COLORS.get(cat, C.WHITE)
        print(f"  {cell(i, 5, C.DIM)}{cell(cat, 18, col)}{color(f'({n})', C.DIM)}")
    print()
    cc = _ask("Category # (or name)", "1")
    if cc.isdigit():
        try:
            if int(cc) < 1:
                raise IndexError
            cat = CATEGORIES[int(cc) - 1]
        except IndexError:
            _err("Invalid category."); pause(); return
    elif cc in CATEGORIES:
        cat = cc
    else:
        _err(f"Unknown category: {cc}"); pause(); return

    print()
    print(f"  {color('[1]', C.GREEN)} Enter domains manually (comma-separated)")
    print(f"  {color('[2]', C.GREEN)} Load domains from file")
    src = _ask("Source", "1")
    domains = []
    if src == "2":
        path = _ask("Domains file", "domains.txt")
        try:
            domains = read_lines(path)
        except OSError as e:
            _err(str(e)); pause(); return
    else:
        raw = _ask("Domains", "example.com,test.local")
        domains = [d.strip() for d in raw.split(",") if d.strip()]

    wrong   = [d for d in domains if not _validate_domain(d)]
    if wrong:
        _warn(f"Left out, not a domain: {', '.join(wrong[:5])}" + (" …" if len(wrong) > 5 else ""))
    domains = list(dict.fromkeys(filter(None, map(_validate_domain, domains))))
    if not domains:
        _err("No domains."); pause(); return

    templates = DORK_DB[cat]
    rows = []
    for domain in domains:
        for name, tpl, desc in templates:
            query = tpl.replace("{domain}", domain)
            url = _search_url(query)
            rows.append({"domain": domain, "name": name, "dork": query, "url": url})

    print()
    print(color(f"  ┌─ GENERATED {len(rows)} URLS", C.YELLOW + C.BOLD))
    for r in rows[:20]:
        print(f"  {cell(r['domain'], 22, C.WHITE)} {color(r['name'][:28], C.CYAN)}")
        print(f"    {color(r['url'][:70], C.DIM)}")
    if len(rows) > 20:
        print(color(f"  … +{len(rows)-20} more", C.DIM))

    print()
    if _confirm("Save all URLs?"):
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        out_txt = REPORT_DIR / f"oindex_multidomain_{stamp}.txt"
        lines = [f"{TOOL} {VERSION} multi-domain · cat={cat} · {ts}", "=" * 70, ""]
        for r in rows:
            lines += [f"[{r['domain']}] {r['name']}", f"  {r['dork']}", f"  {r['url']}", ""]
        _write_text(out_txt, "\n".join(lines))
        out_json = REPORT_DIR / f"oindex_multidomain_{stamp}.json"
        _write_text(out_json, json.dumps({
            "tool": TOOL, "version": VERSION, "category": cat,
            "domains": domains, "engine": state._active_engine, "results": rows,
        }, indent=2, ensure_ascii=False))
        if _confirm("Also HTML?"):
            _save_html(f"multidomain:{cat}", ",".join(domains[:5]),
                       [{"dork": r["dork"], "url": r["url"]} for r in rows],
                       cat, ts, is_batch=True)
    pause()


# ═══════════════════════════════════════════════════════════
