"""Custom Load tab (#90): its rows reach the design input on save, delete and reset, and saved rows come back."""
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from unittest.mock import patch

from PySide6.QtWidgets import QApplication, QWidget

from osdagbridge_core.core.utils.common import KEY_CUSTOM_LOADS
from osdagbridge_desktop.ui.dialogs.additional_input.tabs.loading import custom_load_tab as T


class Owner(QWidget):
    def __init__(self):
        super().__init__()
        self.working_input_dict = {KEY_CUSTOM_LOADS: [{"load_case": "SIDL", "load_type": "Point", "magnitude": "5", "point_left": "1", "point_bearing": "2"}]}

    def _on_field_edited(self, key, value):
        self.working_input_dict[key] = value


def test_rows_reach_the_design_input():
    app = QApplication.instance() or QApplication([])
    o = Owner()
    with patch.object(T, "CustomMessageBox"):
        tab = T.CustomLoadTab(o)
        assert tab.custom_load_table.rowCount() == 1, "saved row not shown"
        o.custom_load_case_combo.setCurrentText("DL"); o.custom_load_type_combo.setCurrentText("Area")
        o.custom_load_magnitude_input.setText("2.5")
        for w, v in ((o.custom_line_left_start, "1"), (o.custom_line_left_end, "3"), (o.custom_line_bearing_start, "5"), (o.custom_line_bearing_end, "15")):
            w.setText(v)
        tab._on_save_custom_load()
        rows = o.working_input_dict[KEY_CUSTOM_LOADS]
        assert [r["load_case"] for r in rows] == ["SIDL", "DL"], rows
        tab.custom_load_table.selectRow(0); tab._on_delete_custom_load()
        assert [r["load_case"] for r in o.working_input_dict[KEY_CUSTOM_LOADS]] == ["DL"]
        tab.reset_defaults()
        assert o.working_input_dict[KEY_CUSTOM_LOADS] == []
