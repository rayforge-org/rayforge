"""UI tests: snapshots of a real GTK widget."""

import time

import pytest
from gi.repository import Gdk, GLib, Graphene, Gtk
from mcp_server.preview import NothingRenderedError, snapshot_widget_png

pytestmark = pytest.mark.ui

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


class _FilledWidget(Gtk.Widget):
    def do_snapshot(self, snapshot):
        color = Gdk.RGBA()
        color.parse("red")
        bounds = Graphene.Rect().init(
            0, 0, self.get_width(), self.get_height()
        )
        snapshot.append_color(color, bounds)


def _snapshot_when_drawn(widget, timeout=5.0):
    context = GLib.MainContext.default()
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        while context.pending():
            context.iteration(False)
        try:
            return snapshot_widget_png(widget)
        except RuntimeError:
            time.sleep(0.01)
    pytest.fail("The widget was never drawn")


def test_a_queued_redraw_hides_the_content_until_the_next_frame():
    widget = _FilledWidget(hexpand=True, vexpand=True)
    window = Gtk.Window(default_width=200, default_height=150)
    window.set_child(widget)
    window.present()
    try:
        assert _snapshot_when_drawn(widget).startswith(PNG_SIGNATURE)

        widget.queue_draw()
        with pytest.raises(NothingRenderedError):
            snapshot_widget_png(widget)

        assert _snapshot_when_drawn(widget).startswith(PNG_SIGNATURE)
    finally:
        window.destroy()
