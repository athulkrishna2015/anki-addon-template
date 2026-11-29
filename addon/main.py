"""Add-on entry logic: hook registration and the example behaviour.

Replace the two demo callbacks with your own. Keep the defensive pattern:
every optional Anki API is guarded so an Anki upgrade cannot crash the app.
"""

from __future__ import annotations

from aqt import mw, gui_hooks
from anki.hooks import addHook

from .config import get_settings, refresh_settings
from .logging import get_logger, log

logger = get_logger()


def on_profile_did_open() -> None:
    """Modern hook example (``gui_hooks``). Fires once per profile load."""
    settings = get_settings()
    if settings.enabled:
        log("INFO", "Profile opened; %s (max_items=%s)", settings.greeting, settings.max_items)


def on_show_question() -> None:
    """Legacy hook example (``addHook``), still used by many add-ons."""
    settings = get_settings()
    if not settings.enabled:
        return
    # --- your code here ---


def on_config_updated() -> None:
    refresh_settings()


def init() -> None:
    try:
        gui_hooks.profile_did_open.append(on_profile_did_open)
        addHook("showQuestion", on_show_question)
    except Exception:
        logger.exception("Could not register hooks")

    try:
        mw.addonManager.setConfigUpdatedAction(__name__, on_config_updated)
    except Exception:
        logger.exception("Could not register config-update callback")

    try:
        from .ui import register_config_action

        register_config_action()
    except Exception:
        logger.exception("Could not register the Config button")

    try:
        from .update_welcome import schedule_update_welcome

        schedule_update_welcome()
    except Exception:
        logger.exception("Could not schedule the post-update welcome")
