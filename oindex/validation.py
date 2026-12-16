from __future__ import annotations

from urllib.parse import urlparse

# ═══════════════════════════════════════════════════════════════
# DOMAIN / QUERY VALIDATION
# ═══════════════════════════════════════════════════════════════


def _validate_domain(domain: str) -> str:
    """Strip scheme/path and return bare hostname."""
    if not domain:
        return domain
    if "://" not in domain:
        domain = "https://" + domain
    try:
        parsed = urlparse(domain)
        return parsed.hostname or domain
    except Exception:
        return domain
