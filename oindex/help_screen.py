from __future__ import annotations

from .dork_executor import KEY_VARIABLE
from .own_templates import total_dorks
from .banner import show_banner
from .colour_design_system import C, color, pause
from .dork_db import CATEGORIES, DORK_DB
from .identity_constants import DEV, SITE, TOOL, VERSION
from .session_state import SEARCH_ENGINES
from .terminal_size import _term_width
from . import session_state as state

# ═══════════════════════════════════════════════════════════════
# HELP
# ═══════════════════════════════════════════════════════════════


def show_help():
    show_banner()
    w = min(_term_width() - 4, 68)
    border_top = "  ╔" + "═" * w + "╗"
    border_bot = "  ╚" + "═" * w + "╝"
    border_mid = "  ╠" + "═" * w + "╣"

    def row(txt: str = "") -> str:
        line = f"  ║  {txt}"
        pad  = w - len(txt) - 2
        return line + " " * max(pad, 0) + "║"

    lines = [
        border_top,
        row(f"{TOOL} {VERSION}  —  HELP"),
        border_mid,
        row(),
        row("PURPOSE"),
        row("  OIndex builds and runs Google Dork queries"),
        row("  for authorised OSINT and security research."),
        row(),
        row("MODULES"),
        row(f"  1  Dork Templates    — {total_dorks()} ready templates"),
        row("  2  Dork Builder      — build custom query step-by-step"),
        row("  3  Batch Run         — run dork list from file"),
        row("  4  Template Browser  — view and export all templates"),
        row("  5  History           — view this session's dorks"),
        row("  6  Multi-Domain Gen  — offline URLs for many domains"),
        row("  7  Dork Combinator   — cross-product combinations"),
        row("  8  Favorites         — saved dorks quick-launch"),
        row("  9  Settings          — engine, paths, status"),
        row(),
        row(f"CATEGORIES  ({len(CATEGORIES)})"),
    ]
    for cat in CATEGORIES:
        n = len(DORK_DB[cat])
        lines.append(row(f"  {cat:<16}  {n} dorks"))
    lines += [
        row(),
        row("OPERATORS"),
        row("  site: inurl: intitle: intext: filetype: ext:"),
        row("  OR  -term  \"exact phrase\"  *  before: after:"),
        row(),
        row("SEARCH ENGINES"),
    ]
    for eng in SEARCH_ENGINES:
        marker = "◆ " if eng == state._active_engine else "  "
        lines.append(row(f"  {marker}{eng}"))
    lines += [
        row(),
        row("OWN TEMPLATES"),
        row("  ~/.config/oindex/templates.json, or --templates FILE"),
        row("  {\"category\": [{\"name\": …, \"dork\": …, \"description\": …}]}"),
        row(),
        row("AUTO-SEARCH (optional)"),
        row(f"  set ${KEY_VARIABLE} to your Brave Search API key"),
        row(),
        row("OUTPUT  →  oindex_reports/"),
        row("  TXT  ·  JSON  ·  CSV  ·  HTML  ·  LOG"),
        row(),
        row(f"  {DEV}  ·  {SITE}"),
        row(),
        border_bot,
    ]

    print(color("\n".join(lines), C.CYAN))
    pause()


# ═══════════════════════════════════════════════════════════
