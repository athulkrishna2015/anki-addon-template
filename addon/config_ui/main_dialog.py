"""Settings dialog: General / Logs / Support tabs and the post-update welcome."""

import os

from aqt.qt import QDialog, QPushButton, QTabWidget, QTimer, QVBoxLayout

from ..config import refresh_settings, save_config
from . import ADDON_PACKAGE
from .tab_general import GeneralTabMixin
from .tab_logs import LogTabMixin
from .tab_support import SupportTabMixin

_active_dialog = None


def _current_version() -> str:
    path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "VERSION")
    try:
        with open(path, encoding="utf-8") as handle:
            return handle.read().strip()
    except Exception:
        return "0"


def _meta() -> dict:
    try:
        from aqt import mw

        return dict(mw.addonManager.addonMeta(ADDON_PACKAGE) or {})
    except Exception:
        return {}


class ConfigDialog(QDialog, GeneralTabMixin, LogTabMixin, SupportTabMixin):
    def __init__(self, initial_tab: str = "") -> None:
        super().__init__()
        self.setWindowTitle("My Addon — Settings")
        self.tabs = QTabWidget()
        self.tabs.addTab(self._create_general_tab(), "General")
        self.tabs.addTab(self._create_log_tab(), "Logs")
        self.tabs.addTab(self._create_support_tab(), "Support")
        self.tabs.currentChanged.connect(self._on_tab_changed)
        if initial_tab:
            self._select_tab(initial_tab)

        save = QPushButton("Save")
        save.clicked.connect(self.save)
        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.reject)
        buttons = QVBoxLayout()
        buttons.addWidget(save)
        buttons.addWidget(cancel)

        layout = QVBoxLayout()
        layout.addWidget(self.tabs)
        layout.addLayout(buttons)
        self.setLayout(layout)

    def _select_tab(self, title: str) -> None:
        for index in range(self.tabs.count()):
            if self.tabs.tabText(index) == title:
                self.tabs.setCurrentIndex(index)
                return

    def _on_tab_changed(self, index: int) -> None:
        if self.tabs.tabText(index) == "Logs":
            QTimer.singleShot(0, self.load_log)

    def save(self) -> None:
        config = self.collect_general_values()
        save_config(config)
        refresh_settings()
        self.accept()


def on_config_dialog(*args, **kwargs):
    global _active_dialog
    if _active_dialog is not None:
        try:
            _active_dialog.raise_()
            _active_dialog.activateWindow()
            return _active_dialog
        except Exception:
            pass
    initial_tab = kwargs.get("initial_tab", "")
    _active_dialog = ConfigDialog(initial_tab=initial_tab)
    if hasattr(_active_dialog, "exec"):
        _active_dialog.exec()
    else:
        _active_dialog.exec_()
    _active_dialog = None


def welcome_needed(meta: dict) -> bool:
    return (
        not bool(meta.get("supporter_opt_out", False))
        and str(meta.get("last_seen_version", "")) != _current_version()
    )


def mark_welcome_seen(meta: dict) -> None:
    meta["last_seen_version"] = _current_version()


def check_support_on_update() -> None:
    meta = _meta()
    if not welcome_needed(meta):
        return
    mark_welcome_seen(meta)
    try:
        from aqt import mw

        mw.addonManager.writeAddonMeta(ADDON_PACKAGE, meta)
    except Exception:
        pass
    QTimer.singleShot(1200, lambda: on_config_dialog(initial_tab="Support"))


def close_config_dialog() -> None:
    global _active_dialog
    if _active_dialog is not None:
        try:
            _active_dialog.close()
        except Exception:
            pass
        _active_dialog = None
