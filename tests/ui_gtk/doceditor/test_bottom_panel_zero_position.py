"""
Zero buttons must never look actionable while they would silently do
nothing: without a known machine position they are disabled with an
explanation, unless the driver can zero without a position.
"""

from typing import Any
from unittest.mock import MagicMock

import pytest
from gi.repository import Gtk


@pytest.fixture
def zero_panel(sync_machine):
    """A BottomPanel with the widgets _update_wcs_ui touches mocked."""
    from rayforge.ui_gtk.doceditor.bottom_panel import BottomPanel

    bottom: Any = BottomPanel.__new__(BottomPanel)
    bottom.machine = sync_machine
    assert sync_machine.driver is not None
    bottom.doc = None
    bottom._sync_wcs_model = MagicMock()
    bottom._sync_pointer_alignment_btn = MagicMock()
    bottom._updating_wcs_ui = False
    bottom.wcs_list = ["G54", "G55"]
    bottom.wcs_row = MagicMock()
    bottom.wcs_row.get_selected.return_value = 0
    bottom.zero_row = MagicMock()
    bottom.position_row = MagicMock()
    bottom.wcs_group = MagicMock()
    bottom.zero_x_btn = Gtk.Button()
    bottom.zero_y_btn = Gtk.Button()
    bottom.zero_z_btn = Gtk.Button()
    bottom.zero_here_btn = Gtk.Button()
    bottom.edit_offsets_btn = MagicMock()
    bottom.update_position_menu_sensitivity = MagicMock()
    bottom.pointer_alignment_btn = None
    bottom._pointer_alignment_handler_id = 0
    return bottom


def _check_zero_availability(panel, sensitive: bool, tooltip: str):
    for button in (
        panel.zero_x_btn,
        panel.zero_y_btn,
        panel.zero_z_btn,
        panel.zero_here_btn,
    ):
        assert button.get_sensitive() is sensitive
        assert button.get_tooltip_text() == tooltip


@pytest.mark.ui
def test_unknown_position_disables_zero_buttons(zero_panel):
    machine = zero_panel.machine
    machine.update_wcs_offset("G54", (10.0, 20.0, 3.0))
    machine.device_state.machine_pos = (None, None, None)
    assert machine.driver.supports_positionless_zero is False

    zero_panel._update_wcs_ui()

    _check_zero_availability(
        zero_panel,
        sensitive=False,
        tooltip="Cannot set work origin: machine position is unknown.",
    )


@pytest.mark.ui
def test_known_position_keeps_zero_buttons_enabled(zero_panel):
    machine = zero_panel.machine
    machine.device_state.machine_pos = (110.0, 120.0, 8.0)

    zero_panel._update_wcs_ui()

    assert zero_panel.zero_x_btn.get_sensitive() is True
    assert zero_panel.zero_y_btn.get_sensitive() is True
    assert zero_panel.zero_here_btn.get_sensitive() is True
    assert zero_panel.zero_x_btn.get_tooltip_text() == (
        "Set current X position as 0 for active WCS"
    )
    assert zero_panel.zero_here_btn.get_tooltip_text() == (
        "Set current position as 0"
    )


@pytest.mark.ui
def test_positionless_zeroing_stays_enabled_without_position(zero_panel):
    machine = zero_panel.machine
    machine.device_state.machine_pos = (None, None, None)
    machine.driver.supports_positionless_zero = True

    zero_panel._update_wcs_ui()

    for button in (
        zero_panel.zero_x_btn,
        zero_panel.zero_y_btn,
        zero_panel.zero_z_btn,
        zero_panel.zero_here_btn,
    ):
        assert button.get_sensitive() is True
    assert zero_panel.zero_here_btn.get_tooltip_text() == (
        "Set current position as 0"
    )
    assert zero_panel.zero_x_btn.get_tooltip_text() == (
        "Set current X position as 0 for active WCS"
    )


@pytest.mark.ui
def test_shop_panel_disables_zero_without_position(sync_machine):
    from raygeo.ops.axis import Axis

    from rayforge.ui_gtk.machine.shop_mode_widget import ShopControlPanel

    panel = ShopControlPanel()
    panel.set_machine(sync_machine, None)
    sync_machine.device_state.machine_pos = (None, None, None)
    assert sync_machine.driver.supports_positionless_zero is False

    panel.refresh()

    for axis in (Axis.X, Axis.Y, Axis.Z):
        button = panel._axis_zero_btns[axis]
        assert button.get_sensitive() is False
        assert button.get_tooltip_text() == (
            "Cannot set work origin: machine position is unknown."
        )


@pytest.mark.ui
def test_shop_panel_positionless_zero_stays_enabled(sync_machine):
    from raygeo.ops.axis import Axis

    from rayforge.ui_gtk.machine.shop_mode_widget import ShopControlPanel

    panel = ShopControlPanel()
    panel.set_machine(sync_machine, None)
    sync_machine.device_state.machine_pos = (None, None, None)
    sync_machine.driver.supports_positionless_zero = True

    panel.refresh()

    for axis in (Axis.X, Axis.Y, Axis.Z):
        button = panel._axis_zero_btns[axis]
        assert button.get_sensitive() is True
        assert button.get_tooltip_text() == (
            f"Set current {axis.name} position as 0 for active WCS"
        )
