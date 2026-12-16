from __future__ import annotations

from datetime import datetime

from .banner import show_banner
from .colour_design_system import C, _ok, color, pause
from .dork_db import CATEGORIES, CAT_COLORS, DORK_DB, TOTAL_DORKS
from .identity_constants import DEV, SITE, TOOL, VERSION
from .input_helpers import _ask, _confirm
from .session_state import REPORT_DIR

# ═══════════════════════════════════════════════════════════════
# ACTION 4 — TEMPLATE BROWSER
# ═══════════════════════════════════════════════════════════════


def action_browse():
    show_banner()
    print(color(
        f"  ┌─ ALL TEMPLATES  ({TOTAL_DORKS} dorks  ·  "
        f"{len(CATEGORIES)} categories)",
        C.YELLOW + C.BOLD))
    print()

    # Optional filter
    filt = _ask("Filter by name/desc keyword (Enter = show all)", "").lower()
    print()

    for cat in CATEGORIES:
        templates = DORK_DB[cat]
        col = CAT_COLORS.get(cat, C.WHITE)
        matched = [
            (n, t, d) for n, t, d in templates
            if not filt or filt in n.lower() or filt in d.lower()
        ]
        if not matched:
            continue
        print(color(f"  ┌─ {cat.upper()} ({len(matched)})", col + C.BOLD))
        for name, tpl, desc in matched:
            print(f"    {color(name, C.WHITE):<34}"
                  f"  {color(desc, C.DIM)}")
        print()

    if _confirm("Export all templates to file?"):
        REPORT_DIR.mkdir(exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        out   = REPORT_DIR / f"oindex_templates_{stamp}.txt"
        lines = [
            f"{TOOL} {VERSION}  ·  {DEV}  ·  {SITE}",
            f"Dork Template Library  ·  {TOTAL_DORKS} dorks",
            "=" * 70, "",
        ]
        for cat in CATEGORIES:
            lines.append(f"\n── {cat.upper()} ──")
            for name, tpl, desc in DORK_DB[cat]:
                lines += [
                    f"  {name}",
                    f"  {tpl}",
                    f"  # {desc}", "",
                ]
        out.write_text("\n".join(lines), encoding="utf-8")
        _ok(f"Exported → {out}")

    pause()
