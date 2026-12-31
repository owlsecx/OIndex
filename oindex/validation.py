from __future__ import annotations

from urllib.parse import urlparse
import re

# ═══════════════════════════════════════════════════════════════
# DOMAIN / QUERY VALIDATION
# ═══════════════════════════════════════════════════════════════


def _validate_domain(domain: str) -> str:
    """Strip scheme, port and path; "" when the text is not a host name."""
    domain = domain.strip()
    if not domain:
        return ""
    try:
        host = urlparse(domain if "://" in domain else "https://" + domain).hostname or ""
    except ValueError:
        return ""
    host = host.rstrip(".")
    return host if re.fullmatch(r"[^\W_](?:[\w.-]*[^\W_])?", host) and ".." not in host else ""


def read_lines(path) -> list:
    """Lines of a list file without blanks and # comments."""
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        lines = [line.strip() for line in fh]
    return [line for line in lines if line and not line.startswith("#")]
