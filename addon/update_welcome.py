"""Open the Config dialog on the Support tab after an update.

Shown once per version (tracked in the add-on's ``meta.json`` as
``last_seen_version``) and skipped when the user ticked ``supporter_opt_out``.
The check is deferred with ``QTimer.singleShot`` so startup stays fast.
"""

from __future__ import annotations

import os

_TAB_TITLE = "Support"


def _current_version() -> str:
    try:
        with open(os.path.join(os.path.dirname(__file__), "VERSION"), encoding="utf-8") as handle:
            return handle.read().strip()
    except Exception:
        return "0"


def _manager_and_package():
    from aqt import mw

    try:
        package = mw.addonManager.addonFromModule(__name__) or __name__.split(".")[0]
    except Exception:
        package = __name__.split(".")[0]
    return mw.addonManager, package


def _read_meta() -> dict:
    try:
        manager, package = _manager_and_package()
        return dict(manager.addonMeta(package) or {})
    except Exception:
        return {}


def _write_meta(meta: dict) -> None:
    try:
        manager, package = _manager_and_package()
        manager.writeAddonMeta(package, meta)
    except Exception:
        pass


def should_show_welcome() -> bool:
    meta = _read_meta()
    if bool(meta.get("supporter_opt_out", False)):
        return False
    return str(meta.get("last_seen_version", "")) != _current_version()


def mark_welcome_seen() -> None:
    meta = _read_meta()
    meta["last_seen_version"] = _current_version()
    _write_meta(meta)


def open_support_tab() -> None:
    try:
        from .ui import open_settings

        open_settings(initial_tab=_TAB_TITLE)
    except Exception:
        pass


def maybe_show() -> None:
    try:
        if should_show_welcome():
            mark_welcome_seen()  # mark first so a crash cannot cause a loop
            open_support_tab()
    except Exception:
        pass


def schedule_update_welcome(delay_ms: int = 1200) -> None:
    """Schedule the check after the profile is open; never block startup."""
    try:
        from aqt import gui_hooks
        from aqt.qt import QTimer
    except Exception:
        return

    def arm() -> None:
        try:
            QTimer.singleShot(int(delay_ms), maybe_show)
        except Exception:
            maybe_show()

    try:
        gui_hooks.profile_did_open.append(lambda: arm())
    except Exception:
        arm()  # fallback for contexts where the hook already fired
