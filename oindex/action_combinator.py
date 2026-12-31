from __future__ import annotations

from datetime import datetime

from .banner import show_banner
from .colour_design_system import C, _err, _info, color, pause
from .identity_constants import TOOL
from .input_helpers import _ask, _confirm
from .save_results import _write_text
from .session_state import REPORT_DIR
from .validation import _validate_domain

# ═══════════════════════════════════════════════════════════════
# ACTION 7 — DORK COMBINATOR
# ═══════════════════════════════════════════════════════════════


def action_combinator():
    show_banner()
    print(color("  ┌─ DORK COMBINATOR", C.YELLOW + C.BOLD))
    print()
    _info("Cross-product builder: site + operators + keywords → many dorks.")
    print()

    domain = _validate_domain(_ask("Target domain", "example.com"))
    if not domain:
        _err("Not a valid domain."); pause(); return
    filetypes = _ask("Filetypes (comma, blank=skip)", "pdf,xlsx,sql,env")
    inurls = _ask("inurl terms (comma, blank=skip)", "admin,backup,api")
    intitles = _ask("intitle terms (comma, blank=skip)", "")
    keywords = _ask("Extra keywords (comma, blank=skip)", "password,confidential")

    ft_list = [x.strip() for x in filetypes.split(",") if x.strip()] or [""]
    url_list = [x.strip() for x in inurls.split(",") if x.strip()] or [""]
    title_list = [x.strip() for x in intitles.split(",") if x.strip()] or [""]
    kw_list = [x.strip() for x in keywords.split(",") if x.strip()] or [""]

    combos = []
    for ft in ft_list:
        for iu in url_list:
            for it in title_list:
                for kw in kw_list:
                    parts = [f"site:{domain}"]
                    if ft:
                        parts.append(f"filetype:{ft}")
                    if iu:
                        parts.append(f'inurl:"{iu}"' if " " in iu else f"inurl:{iu}")
                    if it:
                        parts.append(f'intitle:"{it}"')
                    if kw:
                        parts.append(kw)
                    q = " ".join(parts)
                    combos.append(q)

    # de-dupe preserve order
    seen = set()
    unique = []
    for q in combos:
        if q not in seen:
            seen.add(q)
            unique.append(q)

    print()
    print(color(f"  ┌─ {len(unique)} COMBINATIONS", C.YELLOW + C.BOLD))
    for i, q in enumerate(unique[:30], 1):
        print(f"  {color(f'{i:>3}.', C.DIM)} {color(q, C.YELLOW)}")
    if len(unique) > 30:
        print(color(f"  … +{len(unique)-30} more", C.DIM))

    print()
    if _confirm("Export combination list?"):
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        out = REPORT_DIR / f"oindex_combos_{stamp}.txt"
        body = "\n".join(
            [f"# {TOOL} combinator · {domain}", "# one dork per line", ""] + unique
        )
        if _write_text(out, body + "\n"):
            _info("Tip: feed this file into Batch Run (option 3).")
    pause()


# ═══════════════════════════════════════════════════════════
