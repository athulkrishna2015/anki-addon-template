"""Read, validate and cache the add-on config.

Anki stores shipped defaults in ``config.json`` and user overrides in
``meta.json``; ``addonManager.getConfig()`` merges them for us. Never trust the
raw values — coerce every key before use.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .constants import ADDON_PACKAGE, CFG_ENABLED, CFG_GREETING, CFG_MAX_ITEMS, DEFAULTS

_cache: "Settings | None" = None


def _manager():
    # Imported lazily so this module stays import-safe outside Anki (tests).
    from aqt import mw

    return mw.addonManager


def get_raw_config() -> dict[str, Any]:
    try:
        cfg = _manager().getConfig(ADDON_PACKAGE)
    except Exception:
        cfg = None
    return dict(cfg) if isinstance(cfg, dict) else {}


def save_config(config: dict[str, Any]) -> None:
    _manager().writeConfig(ADDON_PACKAGE, config)


def ensure_defaults() -> dict[str, Any]:
    """Back-fill missing keys and persist the result once."""
    cfg = get_raw_config()
    missing = {key: value for key, value in DEFAULTS.items() if key not in cfg}
    if missing:
        cfg.update(missing)
        try:
            save_config(cfg)
        except Exception:
            pass  # read-only install: still return a usable config in memory
    return cfg


def _as_bool(value: Any, default: bool) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    if isinstance(value, str):
        return value.strip().lower() in {"1", "true", "yes", "on"}
    return default


def _as_int(value: Any, default: int, low: int = 0, high: int = 50) -> int:
    try:
        number = int(value)
    except (TypeError, ValueError):
        return default
    return max(low, min(high, number))


def _as_str(value: Any, default: str) -> str:
    return value if isinstance(value, str) else default


@dataclass(frozen=True)
class Settings:
    enabled: bool
    greeting: str
    max_items: int


def get_settings() -> Settings:
    """Return cached, typed settings. Hot paths should call this, not getConfig."""
    global _cache
    if _cache is None:
        cfg = ensure_defaults()
        _cache = Settings(
            enabled=_as_bool(cfg.get(CFG_ENABLED), DEFAULTS[CFG_ENABLED]),
            greeting=_as_str(cfg.get(CFG_GREETING), DEFAULTS[CFG_GREETING]),
            max_items=_as_int(cfg.get(CFG_MAX_ITEMS), DEFAULTS[CFG_MAX_ITEMS]),
        )
    return _cache


def refresh_settings() -> Settings:
    """Re-read the config after the user saves it (wired via setConfigUpdatedAction)."""
    global _cache
    _cache = None
    return get_settings()
