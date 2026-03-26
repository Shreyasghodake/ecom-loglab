"""
logtail_integration.py
Sends logs to BetterStack Logtail (free tier: 1GB/month, 3-day retention on free)
Sign up at: https://logs.betterstack.com

SETUP:
1. Create account at https://betterstack.com/logs
2. Create a new "Source" → choose Python
3. Copy your Source Token
4. Set env var: export LOGTAIL_SOURCE_TOKEN=your_token_here
"""

import logging
import os
import json
import urllib.request
import urllib.error
from datetime import datetime


class LogtailHandler(logging.Handler):
    """
    Custom logging handler that ships logs to BetterStack Logtail via HTTP.
    Drop-in addition to any existing logger setup.
    """

    LOGTAIL_ENDPOINT = "https://in.logs.betterstack.com"

    def __init__(self, source_token: str = None):
        super().__init__()
        self.source_token = source_token or os.environ.get("LOGTAIL_SOURCE_TOKEN")
        if not self.source_token:
            raise ValueError(
                "Logtail source token required. "
                "Set LOGTAIL_SOURCE_TOKEN env var or pass source_token="
            )

    def emit(self, record: logging.LogRecord):
        try:
            log_entry = {
                "dt": datetime.utcfromtimestamp(record.created).isoformat() + "Z",
                "level": record.levelname.lower(),
                "message": self.format(record),
                "logger": record.name,
                "module": record.module,
                "function": record.funcName,
                "line": record.lineno,
            }

            if record.exc_info:
                log_entry["exception"] = self.formatException(record.exc_info)

            # Extract key=value pairs from message for structured search
            msg = record.getMessage()
            for part in msg.split():
                if "=" in part:
                    k, v = part.split("=", 1)
                    log_entry[k.lstrip("[")] = v.rstrip("]")

            payload = json.dumps(log_entry).encode("utf-8")
            req = urllib.request.Request(
                self.LOGTAIL_ENDPOINT,
                data=payload,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {self.source_token}",
                },
            )
            urllib.request.urlopen(req, timeout=3)

        except Exception:
            self.handleError(record)  # silently fail - don't break app for logging


def attach_logtail(logger: logging.Logger, source_token: str = None) -> logging.Logger:
    """
    Attach Logtail handler to an existing logger.

    Usage:
        from app.logger import setup_logger
        from app.logtail_integration import attach_logtail

        logger = setup_logger("main")
        logger = attach_logtail(logger)  # reads LOGTAIL_SOURCE_TOKEN from env
    """
    token = source_token or os.environ.get("LOGTAIL_SOURCE_TOKEN")
    if not token:
        print("⚠️  LOGTAIL_SOURCE_TOKEN not set - skipping Logtail integration")
        return logger

    handler = LogtailHandler(token)
    handler.setLevel(logging.DEBUG)
    logger.addHandler(handler)
    print("✅ Logtail handler attached - logs streaming to BetterStack")
    return logger
