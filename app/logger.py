"""Logger setup helper for the demo app.

Provides `setup_logger(name)` which returns a configured logging.Logger.
If `LOGTAIL_SOURCE_TOKEN` is present in the environment, the handler from
`app.logtail_integration` will be attached automatically.
"""
from __future__ import annotations

import logging
import os
from typing import Optional

try:
    # optional integration
    from app.logtail_integration import attach_logtail
except Exception:
    attach_logtail = None  # type: ignore


def setup_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    """Create and return a logger configured with a console handler.

    If `LOGTAIL_SOURCE_TOKEN` is present and the `attach_logtail` helper is
    importable, the Logtail handler will be attached as well.

    Args:
        name: logger name
        level: base log level (default INFO)

    Returns:
        logging.Logger
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)

    # Avoid adding duplicate handlers when called multiple times
    if not any(isinstance(h, logging.StreamHandler) for h in logger.handlers):
        ch = logging.StreamHandler()
        ch.setLevel(level)
        fmt = logging.Formatter(
            "%(asctime)s %(levelname)s [%(name)s] %(message)s",
            datefmt="%Y-%m-%dT%H:%M:%S",
        )
        ch.setFormatter(fmt)
        logger.addHandler(ch)

    # Attach Logtail if available and token present
    token = os.environ.get("LOGTAIL_SOURCE_TOKEN")
    if token and attach_logtail:
        try:
            # attach_logtail returns the logger after attaching
            attach_logtail(logger, source_token=token)
        except Exception:
            # Do not fail the app if remote logging can't be attached
            logger.exception("Failed to attach Logtail handler")

    return logger


__all__ = ["setup_logger"]
