from aqt.qt import QCheckBox, QFormLayout, QLabel, QLineEdit, QSpinBox, QVBoxLayout, QWidget

from ..config import get_raw_config
from ..constants import CFG_CONFIG_VERSION, DEFAULTS


class GeneralTabMixin:
    """Builds the General tab from DEFAULTS so new keys appear automatically."""

    def _create_general_tab(self) -> QWidget:
        tab = QWidget()
        form = QFormLayout(tab)
        config = get_raw_config()
        self._config_widgets = {}

        for key, default in DEFAULTS.items():
            if key == CFG_CONFIG_VERSION:
                continue
            value = config.get(key, default)
            if isinstance(default, bool):
                widget = QCheckBox()
                widget.setChecked(bool(value))
            elif isinstance(default, int):
                widget = QSpinBox()
                widget.setRange(0, 50)
                widget.setValue(int(value or 0))
            else:
                widget = QLineEdit(str(value))
            form.addRow(QLabel(f"{key.replace('_', ' ').capitalize()}:"), widget)
            self._config_widgets[key] = widget

        wrapper = QWidget()
        layout = QVBoxLayout(wrapper)
        layout.addLayout(form)
        layout.addStretch(1)
        wrapper.setLayout(layout)
        return wrapper

    def collect_general_values(self) -> dict:
        values = dict(get_raw_config())
        for key, widget in self._config_widgets.items():
            if isinstance(widget, QCheckBox):
                values[key] = widget.isChecked()
            elif isinstance(widget, QSpinBox):
                values[key] = widget.value()
            else:
                values[key] = widget.text().strip()
        return values
