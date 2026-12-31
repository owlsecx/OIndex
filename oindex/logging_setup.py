from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Optional
import logging

# ═══════════════════════════════════════════════════════════════
# LOGGING
# ═══════════════════════════════════════════════════════════════


LOG_DIR  = Path("oindex_reports")
_logfile: Optional[Path] = None

def _init_log():
    global _logfile
    stamp    = datetime.now().strftime("%Y%m%d_%H%M%S")
    _logfile = LOG_DIR / f"oindex_{stamp}.log"
    try:
        LOG_DIR.mkdir(exist_ok=True)
        logging.basicConfig(
            filename=str(_logfile),
            level=logging.INFO,
            format="%(asctime)s [%(levelname)s] %(module)s:%(lineno)d %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
            encoding="utf-8",
        )
    except OSError:
        # a folder without write access must not stop the tool
        logging.basicConfig(handlers=[logging.NullHandler()])

def _log(msg: str, level: str = "info"):
    fn = getattr(logging, level, logging.info)
    # Log events and severity without recording searches, URLs or error text.
    if msg.startswith("SEARCH ERROR:"):
        event = "Search failed"
    elif msg.startswith("SEARCH "):
        event = "Search completed"
    else:
        event = "Session event"
    fn(event, stacklevel=2)
