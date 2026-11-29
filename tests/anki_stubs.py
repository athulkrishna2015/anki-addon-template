"""Minimal in-memory stand-ins for ``aqt``/``anki`` so tests run without Anki."""

from __future__ import annotations

import sys
import types
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
_FLAG = "_anki_addon_template_stubs_installed"


class FakeHook(list):
    def append(self, item):  # keep the same call style as gui_hooks
        super().append(item)


class FakeAddonManager:
    def __init__(self) -> None:
        self.config: dict = {}
        self.meta: dict = {}
        self.config_actions: dict = {}
        self.update_actions: dict = {}

    def getConfig(self, package):
        return dict(self.config)

    def writeConfig(self, package, config):
        self.config = dict(config)

    def addonMeta(self, package):
        return dict(self.meta)

    def writeAddonMeta(self, package, meta):
        self.meta = dict(meta)

    def addonFromModule(self, module_name):
        return module_name.split(".")[0]

    def setConfigAction(self, package, action):
        self.config_actions[package] = action

    def setConfigUpdatedAction(self, package, action):
        self.update_actions[package] = action


def install() -> FakeAddonManager:
    """Install stubs into sys.modules; return the shared fake addonManager."""
    if sys.modules.get(_FLAG):
        return sys.modules["aqt"].mw.addonManager

    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))

    manager = FakeAddonManager()
    mw = SimpleNamespace(
        addonManager=manager,
        isVisible=lambda: True,
        progress=SimpleNamespace(busy=lambda: False),
    )

    anki = types.ModuleType("anki")
    anki_hooks = types.ModuleType("anki.hooks")
    anki_hooks.addHook = lambda *args, **kwargs: None
    anki_hooks.wrap = lambda old, new, mode="around": old
    anki_errors = types.ModuleType("anki.errors")
    anki_errors.NotFoundError = type("NotFoundError", (Exception,), {})
    anki.hooks = anki_hooks
    anki.errors = anki_errors

    aqt = types.ModuleType("aqt")
    aqt.mw = mw
    qt = types.ModuleType("aqt.qt")
    for name in (
        "QAction", "QCheckBox", "QDialog", "QFormLayout", "QHBoxLayout",
        "QLabel", "QLineEdit", "QPixmap", "QPlainTextEdit", "QPushButton",
        "QSpinBox", "QTabWidget", "QVBoxLayout", "QWidget",
    ):
        setattr(qt, name, type(name, (), {}))
    qt.QTimer = SimpleNamespace(singleShot=lambda *args, **kwargs: None)
    aqt.qt = qt

    gui_hooks = types.ModuleType("aqt.gui_hooks")
    for name in (
        "profile_did_open", "profile_will_close", "reviewer_will_show",
        "browser_menus_did_init", "browser_will_show_context_menu",
        "editor_did_init", "webview_will_set_content",
    ):
        setattr(gui_hooks, name, FakeHook())
    aqt.gui_hooks = gui_hooks

    utils = types.ModuleType("aqt.utils")
    utils.showInfo = lambda *args, **kwargs: None
    aqt.utils = utils

    sys.modules.update({
        "anki": anki,
        "anki.hooks": anki_hooks,
        "anki.errors": anki_errors,
        "aqt": aqt,
        "aqt.qt": qt,
        "aqt.gui_hooks": gui_hooks,
        "aqt.utils": utils,
    })
    sys.modules[_FLAG] = True
    return manager
