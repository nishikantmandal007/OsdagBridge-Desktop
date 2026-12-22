"""#49: no utilisation bar keeps the previous girder's value, and a missing value hides its bar instead of showing 0."""
from types import SimpleNamespace

from osdagbridge_desktop.ui.docks.output_dock import DCR_KEYS, OutputDock
from osdagbridge_core.utils.common import KEY_OUTPUT_DOCK_LOAD_COMBINATION, KEY_OUTPUT_DOCK_MEMBER_ID


class Bar:
    def __init__(self):
        self.visible, self.value = True, None

    def setVisible(self, visible):
        self.visible = visible

    def set_value(self, value):
        self.value = value


def dock(responses):
    bars = {key: Bar() for key in DCR_KEYS}
    member = SimpleNamespace(text="G1", currentText=lambda: member.text)
    widgets = {**bars, KEY_OUTPUT_DOCK_MEMBER_ID: member, KEY_OUTPUT_DOCK_LOAD_COMBINATION: SimpleNamespace(currentText=lambda: "Design Envelope")}
    backend = SimpleNamespace(get_dcr_for_selection=lambda girder, case: responses[girder])
    return SimpleNamespace(backend=backend, _w=widgets.get), member, bars


def test_bars_follow_each_selection():
    complete = {key: 50.0 for key in DCR_KEYS}
    partial = {DCR_KEYS[0]: 80.0}
    for g2 in ({}, None, partial):
        fake, member, bars = dock({"G1": complete, "G2": g2})
        OutputDock._on_design_selection_changed(fake)
        assert all(bar.visible and bar.value == 50.0 for bar in bars.values())
        member.text = "G2"
        OutputDock._on_design_selection_changed(fake)
        for key, bar in bars.items():
            expected = (g2 or {}).get(key)
            assert (bar.visible, bar.value if bar.visible else None) == ((True, expected) if expected is not None else (False, None))
