"""Tiny diagnostic logger: rotating file + in-memory ring.

The log file lives in the add-on's ``user_files/`` folder, which Anki preserves
across upgrades. ``snapshot()`` is what the Logs tab renders. Logging failures
must never break Anki, hence the broad try/except blocks.
"""

from __future__ import annotations

import logging
import os
from collections import deque
from logging.handlers import RotatingFileHandler
from typing import Any

from .constants import ADDON_PACKAGE

RING_SIZE = 500
_logger: logging.Logger | None = None
_ring: deque[str] = deque(maxlen=RING_SIZE)


class _RingHandler(logging.Handler):
    def emit(self, record: logging.LogRecord) -> None:
        try:
            _ring.append(self.format(record))
        except Exception:
            pass


def get_logger() -> logging.Logger:
    global _logger
    if _logger is not None:
        return _logger

    logger = logging.getLogger(f"anki.{ADDON_PACKAGE}")
    logger.setLevel(logging.INFO)
    logger.propagate = False
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")

    try:
        base = os.path.dirname(__file__)
        user_files = os.path.join(base, "user_files")
        os.makedirs(user_files, exist_ok=True)
        handler = RotatingFileHandler(
            os.path.join(user_files, f"{ADDON_PACKAGE}.log"),
            maxBytes=512 * 1024,
            backupCount=2,
            encoding="utf-8",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    except Exception:
        pass

    ring_handler = _RingHandler()
    ring_handler.setFormatter(formatter)
    logger.addHandler(ring_handler)
    _logger = logger
    return logger


def snapshot() -> list[str]:
    return list(_ring)


def clear() -> None:
    _ring.clear()


def log_file_path() -> str:
    return os.path.join(os.path.dirname(__file__), "user_files", f"{ADDON_PACKAGE}.log")


def log(level: int, message: str, *args: Any, **kwargs: Any) -> None:
    try:
        get_logger().log(level, message, *args, **kwargs)
    except Exception:
        pass
