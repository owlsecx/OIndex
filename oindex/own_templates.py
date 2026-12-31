from __future__ import annotations

from pathlib import Path
from typing import Tuple
import json
import os

from .dork_db import CATEGORIES, DORK_DB

# ═══════════════════════════════════════════════════════════════
# OWN TEMPLATES
# ═══════════════════════════════════════════════════════════════


# A JSON file adds to the built-in library:
#   {"category": [{"name": "…", "dork": "site:{domain} …", "description": "…"}]}
# New categories are created, existing ones are extended.

def own_templates_file() -> Path:
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
    return Path(base) / "oindex" / "templates.json"


def load_templates(path) -> int:
    """Add the templates of a file; returns how many. Raises OSError / ValueError."""
    try:
        data = json.loads(Path(path).expanduser().read_text(encoding="utf-8-sig"))
    except ValueError as exc:
        raise ValueError(f"{path}: not valid JSON ({exc})") from None
    if not isinstance(data, dict):
        raise ValueError(f"{path}: expected an object with one list per category")
    new = []
    for cat, entries in data.items():
        cat = str(cat).strip().lower()
        if not cat or cat.isdigit() or not isinstance(entries, list):
            raise ValueError(f"{path}: category {cat!r} needs a name and a list of templates")
        for n, entry in enumerate(entries, 1):
            if not isinstance(entry, dict) or not all(
                    isinstance(entry.get(k), str) and entry[k].strip() for k in ("name", "dork")):
                raise ValueError(f"{path}: {cat} #{n} needs a \"name\" and a \"dork\"")
            new.append((cat, _clean(entry)))
    added = 0
    for cat, template in new:
        if cat not in DORK_DB:
            DORK_DB[cat] = []
            CATEGORIES.append(cat)
        if template[1] not in (t[1] for t in DORK_DB[cat]):
            DORK_DB[cat].append(template)
            added += 1
    return added


def _clean(entry: dict) -> Tuple[str, str, str]:
    return tuple(" ".join(str(entry.get(k) or "").split()) for k in ("name", "dork", "description"))


def total_dorks() -> int:
    return sum(len(v) for v in DORK_DB.values())
