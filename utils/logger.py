"""
Nova AI Assistant — Logging Utility
Provides file + console logging with daily rotation.
"""

import sys
import logging
from datetime import datetime
from config import Config


def setup_logger(name: str = "nova") -> logging.Logger:
    """Create and configure the application logger."""
    Config.ensure_dirs()

    logger = logging.getLogger(name)
    if logger.handlers:
        return logger  # already set up

    logger.setLevel(logging.DEBUG)

    # ── File handler ─────────────────────────────────────────
    log_file = Config.LOGS_DIR / f"nova_{datetime.now().strftime('%Y%m%d')}.log"
    fh = logging.FileHandler(log_file, encoding="utf-8")
    fh.setLevel(logging.DEBUG)

    # ── Console handler ──────────────────────────────────────
    # Using a custom handler or ensuring stdout handles utf-8
    try:
        # For Windows console compatibility
        if sys.platform == "win32":
            import io
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    except Exception:
        pass

    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(logging.INFO)

    # ── Formatter ────────────────────────────────────────────
    fmt = logging.Formatter(
        "%(asctime)s | %(name)-8s | %(levelname)-7s | %(message)s",
        datefmt="%H:%M:%S",
    )
    fh.setFormatter(fmt)
    ch.setFormatter(fmt)

    logger.addHandler(fh)
    logger.addHandler(ch)

    return logger


# Module-level singleton
logger = setup_logger()
