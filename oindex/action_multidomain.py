from __future__ import annotations

from datetime import datetime
from pathlib import Path
import json

from .banner import show_banner
from .colour_design_system import C, _err, _info, _ok, color, pause
from .dork_db import CATEGORIES, CAT_COLORS, DORK_DB
from .identity_constants import TOOL, VERSION
from .input_helpers import _ask, _confirm
from .save_results import _save_html
from .search_url import _search_url
from .session_state import REPORT_DIR
from .validation import _validate_domain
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
        print(f"  {color(str(i), C.DIM):<5}{color(cat, col):<20}{color(f'({n})', C.DIM)}")
    print()
    cc = _ask("Category # (or name)", "1")
    if cc.isdigit():
        try:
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
            domains = [l.strip() for l in Path(path).read_text(encoding="utf-8").splitlines()
                       if l.strip() and not l.startswith("#")]
        except Exception as e:
            _err(str(e)); pause(); return
    else:
        raw = _ask("Domains", "example.com,test.local")
        domains = [d.strip() for d in raw.split(",") if d.strip()]

    domains = [_validate_domain(d) for d in domains]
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
        print(f"  {color(r['domain'], C.WHITE):<22} {color(r['name'][:28], C.CYAN)}")
        print(f"    {color(r['url'][:70], C.DIM)}")
    if len(rows) > 20:
        print(color(f"  … +{len(rows)-20} more", C.DIM))

    print()
    if _confirm("Save all URLs?"):
        REPORT_DIR.mkdir(exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        out_txt = REPORT_DIR / f"oindex_multidomain_{stamp}.txt"
        lines = [f"{TOOL} {VERSION} multi-domain · cat={cat} · {ts}", "=" * 70, ""]
        for r in rows:
            lines += [f"[{r['domain']}] {r['name']}", f"  {r['dork']}", f"  {r['url']}", ""]
        out_txt.write_text("\n".join(lines), encoding="utf-8")
        _ok(f"TXT  → {out_txt}")
        out_json = REPORT_DIR / f"oindex_multidomain_{stamp}.json"
        out_json.write_text(json.dumps({
            "tool": TOOL, "version": VERSION, "category": cat,
            "domains": domains, "engine": state._active_engine, "results": rows,
        }, indent=2), encoding="utf-8")
        _ok(f"JSON → {out_json}")
        if _confirm("Also HTML?"):
            _save_html(f"multidomain:{cat}", ",".join(domains[:5]),
                       [{"dork": r["dork"], "url": r["url"]} for r in rows],
                       cat, ts, is_batch=True)
    pause()


# ═══════════════════════════════════════════════════════════
