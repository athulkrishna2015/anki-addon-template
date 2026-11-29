from aqt.qt import QCheckBox, QHBoxLayout, QLabel, QLineEdit, QVBoxLayout, QWidget

from . import ADDON_PACKAGE


class SupportTabMixin:
    def _create_support_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.addWidget(QLabel("Thank you for using this add-on."))
        layout.addWidget(QLabel("If it helps your studies, you can support development here:"))
        link = QLineEdit("https://ko-fi.com/your-handle")  # TODO: replace with your link
        link.setReadOnly(True)
        layout.addWidget(link)

        try:
            from aqt import mw

            meta = mw.addonManager.addonMeta(ADDON_PACKAGE) or {}
            opted_out = bool(meta.get("supporter_opt_out", False))
        except Exception:
            opted_out = False
        self.supporter_check = QCheckBox("I have supported this add-on — skip the update welcome")
        self.supporter_check.setChecked(opted_out)
        self.supporter_check.toggled.connect(self._on_supporter_toggled)
        row = QHBoxLayout()
        row.addWidget(self.supporter_check)
        layout.addLayout(row)
        layout.addStretch(1)
        return tab

    def _on_supporter_toggled(self, checked):
        try:
            from aqt import mw

            meta = dict(mw.addonManager.addonMeta(ADDON_PACKAGE) or {})
            meta["supporter_opt_out"] = bool(checked)
            mw.addonManager.writeAddonMeta(ADDON_PACKAGE, meta)
        except Exception:
            pass
