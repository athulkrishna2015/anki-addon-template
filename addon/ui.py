"""Settings dialog wired to the add-on's native ``Config`` button.

Three tabs are included as a starting point: Settings, Logs and Support. The
Support tab is also opened automatically after an update (see
``update_welcome.py``) unless the user opts out.
"""

from __future__ import annotations

import os

from aqt import mw
from aqt.qt import (
    QCheckBox,
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPixmap,
    QPlainTextEdit,
    QPushButton,
    QSpinBox,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from .config import get_raw_config, refresh_settings, save_config
from .constants import (
    ADDON_NAME,
    CFG_ENABLED,
    CFG_GREETING,
    CFG_MAX_ITEMS,
    DEFAULTS,
)
from .logging import clear, log_file_path, snapshot


def _package() -> str:
    try:
        return mw.addonManager.addonFromModule(__name__) or __name__.split(".")[0]
    except Exception:
        return __name__.split(".")[0]


def _exec(dialog: QDialog) -> int:
    # PyQt5 exposes exec_(), PyQt6 exposes exec().
    return dialog.exec() if hasattr(dialog, "exec") else dialog.exec_()


class SettingsTab(QWidget):
    def __init__(self) -> None:
        super().__init__()
        cfg = get_raw_config()
        self.enabled = QCheckBox("Enable add-on behaviour")
        self.enabled.setChecked(bool(cfg.get(CFG_ENABLED, DEFAULTS[CFG_ENABLED])))
        self.greeting = QLineEdit(str(cfg.get(CFG_GREETING, DEFAULTS[CFG_GREETING])))
        self.max_items = QSpinBox()
        self.max_items.setRange(0, 50)
        self.max_items.setValue(int(cfg.get(CFG_MAX_ITEMS, DEFAULTS[CFG_MAX_ITEMS]) or 0))

        form = QFormLayout()
        form.addRow(self.enabled)
        form.addRow("Greeting:", self.greeting)
        form.addRow("Max items:", self.max_items)
        self.setLayout(form)

    def values(self) -> dict:
        return {
            CFG_ENABLED: self.enabled.isChecked(),
            CFG_GREETING: self.greeting.text(),
            CFG_MAX_ITEMS: self.max_items.value(),
        }


class LogsTab(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.view = QPlainTextEdit()
        self.view.setReadOnly(True)
        refresh = QPushButton("Refresh")
        refresh.clicked.connect(self.refresh)
        clear_button = QPushButton("Clear in-memory log")
        clear_button.clicked.connect(lambda: (clear(), self.refresh()))
        layout = QVBoxLayout()
        layout.addWidget(self.view)
        layout.addWidget(refresh)
        layout.addWidget(clear_button)
        self.setLayout(layout)
        self.refresh()

    def refresh(self) -> None:
        self.view.setPlainText("\n".join(snapshot()) or "(no log records yet)")
        self.view.append(f"\nLog file: {log_file_path()}")


class SupportTab(QWidget):
    """One-time post-update tab. Replace the placeholder links with your own."""

    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout()
        layout.addWidget(QLabel(f"Thank you for using {ADDON_NAME}!"))
        layout.addWidget(QLabel("If it helps your studies, you can support development:"))

        kofi = QLineEdit("https://ko-fi.com/your-handle")  # TODO: your link
        kofi.setReadOnly(True)
        layout.addWidget(QLabel("Ko-fi:"))
        layout.addWidget(kofi)

        # Optional: add your OWN QR images to addon/Support/ (see its README).
        # No payment images are shipped with the template.
        qr_row = QHBoxLayout()
        for asset in ("UPI.jpg", "BTC.jpg", "ETH.jpg"):
            path = os.path.join(os.path.dirname(__file__), "Support", asset)
            pixmap = QPixmap(path)
            if not pixmap.isNull():
                label = QLabel()
                label.setPixmap(pixmap.scaledToWidth(160))
                label.setToolTip(asset)
                qr_row.addWidget(label)
        layout.addLayout(qr_row)

        try:
            opted_out = bool(mw.addonManager.addonMeta(_package()).get("supporter_opt_out", False))
        except Exception:
            opted_out = False
        self.supporter_check = QCheckBox("I have supported this add-on — don't show this after updates")
        self.supporter_check.setChecked(opted_out)
        self.supporter_check.toggled.connect(self.on_supporter_toggled)
        layout.addWidget(self.supporter_check)
        self.setLayout(layout)

    def on_supporter_toggled(self, checked: bool) -> None:
        try:
            meta = dict(mw.addonManager.addonMeta(_package()) or {})
            meta["supporter_opt_out"] = bool(checked)
            mw.addonManager.writeAddonMeta(_package(), meta)
        except Exception:
            pass


class SettingsDialog(QDialog):
    def __init__(self, initial_tab: str = "") -> None:
        super().__init__()
        self.setWindowTitle(f"{ADDON_NAME} — Settings")
        self.settings_tab = SettingsTab()
        self.tabs = QTabWidget()
        self.tabs.addTab(self.settings_tab, "Settings")
        self.tabs.addTab(LogsTab(), "Logs")
        self.tabs.addTab(SupportTab(), "Support")

        if initial_tab:
            for index in range(self.tabs.count()):
                if self.tabs.tabText(index) == initial_tab:
                    self.tabs.setCurrentIndex(index)
                    break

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

    def save(self) -> None:
        cfg = get_raw_config()
        cfg.update(self.settings_tab.values())
        save_config(cfg)
        refresh_settings()
        self.accept()


def open_settings(initial_tab: str = "") -> None:
    dialog = SettingsDialog(initial_tab=initial_tab)
    _exec(dialog)


def register_config_action() -> None:
    """Point the add-on's native Config button at our dialog."""
    mw.addonManager.setConfigAction(__name__, open_settings)
