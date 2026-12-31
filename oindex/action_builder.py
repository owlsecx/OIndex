from __future__ import annotations

from typing import Dict, List

from .banner import show_banner
from .colour_design_system import C, _err, _hit, _info, _sep, _warn, cell, color, pause
from .execute_widget import _execute_query
from .input_helpers import _ask
from .search_url import _search_url

# ═══════════════════════════════════════════════════════════════
# ACTION 2 — INTERACTIVE DORK BUILDER
# ═══════════════════════════════════════════════════════════════


def _part(op: str, val: str) -> str:
    """Write one operator the way search engines expect it."""
    op, bare = op.strip(), op.strip().rstrip(":")
    if not val:
        return op
    phrase = f'"{val}"' if " " in val and not val.startswith(('"', "(")) else val
    if op == "-":
        return "-" + phrase
    if bare.upper() == "OR":
        return f"OR {val}"
    if op in ('"..."', '"'):
        return '"' + val.strip('"') + '"'
    if op == "*":
        return f"* {val}"
    return f"{bare}:{phrase}"


def action_builder():
    show_banner()
    print(color("  ┌─ INTERACTIVE DORK BUILDER", C.YELLOW + C.BOLD))
    print()
    _info("Combine operators step by step.")
    print()

    OPERATORS: Dict[str, str] = {
        "site":     "Restrict to domain",
        "inurl":    "Keyword in URL",
        "intitle":  "Keyword in page title",
        "intext":   "Keyword in page body",
        "filetype": "Specific file type",
        "ext":      "File extension",
        "cache":    "Google cached version (retired in 2024)",
        "related":  "Related websites",
        "OR":       "Boolean OR",
        "-":        "Exclude term",
        '"..."':    "Exact phrase match",
        "*":        "Wildcard",
        "before:":  "Results before date (YYYY-MM-DD)",
        "after:":   "Results after  date (YYYY-MM-DD)",
    }

    print(color("  ┌─ OPERATORS", C.YELLOW + C.BOLD))
    for op, desc in OPERATORS.items():
        print(f"    {cell(op, 12, C.CYAN)}  {color(desc, C.DIM)}")
    print()

    parts: List[str] = []

    print(color("  ┌─ BUILD YOUR DORK", C.YELLOW + C.BOLD))
    print(color("  Add parts one by one. Choose [5] when done.", C.DIM))
    print()

    while True:
        current = " ".join(parts)
        if current:
            print(f"  {color('Current:', C.DIM)}"
                  f"  {color(current, C.YELLOW + C.BOLD)}")
        print()
        print(
            f"  {color('[1]', C.GREEN)} Add operator"
            f"  {color('[2]', C.GREEN)} Add keyword"
            f"  {color('[3]', C.GREEN)} Add exact phrase"
            f"  {color('[4]', C.GREEN)} Remove last part"
            f"  {color('[5]', C.GREEN)} Done"
        )
        print()
        ch = _ask("Choice", "1")

        if ch == "1":
            op  = _ask("Operator (e.g. site, inurl, filetype)", "site")
            val = _ask("Value (e.g. example.com, admin, pdf)", "")
            parts.append(_part(op, val))

        elif ch == "2":
            kw = _ask("Keyword", "")
            if kw:
                parts.append(kw)

        elif ch == "3":
            ph = _ask("Exact phrase", "")
            if ph:
                parts.append(f'"{ph}"')

        elif ch == "4":
            if parts:
                removed = parts.pop()
                _info(f"Removed: {color(removed, C.ORANGE)}")
            else:
                _warn("Nothing to remove.")

        elif ch == "5" or ch.lower() == "done":
            break

    if not parts:
        _err("Empty dork — nothing to run.")
        pause(); return

    query = " ".join(parts)
    print()
    print(_sep())
    print(color("  ┌─ FINAL DORK", C.YELLOW + C.BOLD))
    print()
    print(f"    {color(query, C.YELLOW + C.BOLD)}")
    print()
    g_url = _search_url(query)
    _hit("Search URL", g_url[:65] + ("…" if len(g_url) > 65 else ""), C.DIM)
    print(_sep())

    _execute_query(query, "", "custom")
    pause()
