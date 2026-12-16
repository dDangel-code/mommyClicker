"""Выбор участка и запуск сбора без реального окна и щелчков."""

import ctypes
from unittest.mock import Mock

import pytest


@pytest.fixture
def make_window(monkeypatch):
    if not hasattr(ctypes, "windll"):
        monkeypatch.setattr(ctypes, "windll", Mock(), raising=False)
    from mommyclicker.ui import main_window as ui

    monkeypatch.setattr(ui.win, "make_floating", Mock())
    monkeypatch.setattr(ui.CanvasView, "__init__", lambda self, root: None)
    monkeypatch.setattr(ui.MainWindow, "resize", Mock())
    monkeypatch.setattr(ui.MainWindow, "start_position", lambda self: "+0+0")
    monkeypatch.setattr(ui.MainWindow, "render", Mock())
    monkeypatch.setattr(ui, "save_settings", Mock())

    from mommyclicker.ui import points_overlay

    monkeypatch.setattr(points_overlay.tk, "Toplevel", Mock())
    monkeypatch.setattr(points_overlay.tk, "Canvas", Mock())
    monkeypatch.setattr(points_overlay.win, "set_click_through", Mock())
    monkeypatch.setattr(points_overlay.images, "dot", Mock())

    def create(*, show_points=False):
        window = ui.MainWindow(Mock(), {"pause_ms": 160, "clicks": 2}, show_points=show_points)
        window.engine.start = Mock()
        window.overlaps_grid = lambda: False
        window.tooltip = Mock()
        return window

    return create


def test_default_start_collects_all_cells_without_preview(make_window):
    window = make_window()
    from mommyclicker.ui import points_overlay

    window.on_field_selected((127, 140), (377, 115))
    window.on_key("f8")
    points_overlay.tk.Toplevel.assert_not_called()
    assert len(set(window.grid.points())) == 12
    window.engine.start.assert_called_once_with(window.grid.points(), 150, 1)


def test_preview_matches_every_click_after_density_change(make_window):
    window = make_window(show_points=True)
    from mommyclicker.ui import points_overlay

    window.on_field_selected((100, 120), (220, 120))
    popup = points_overlay.tk.Toplevel
    points_overlay.win.set_click_through.assert_called_once_with(popup.return_value, True)
    canvas = points_overlay.tk.Canvas.return_value
    assert canvas.create_image.call_count == 4
    canvas.reset_mock()
    window.change_density(1)
    assert canvas.create_image.call_count == 9
    expected = window.grid.points()
    assert len(set(expected)) == 9
    coords = [c.args for c in canvas.create_image.call_args_list]
    assert [(x - coords[0][0], y - coords[0][1]) for x, y in coords] == [
        (x - 100, y - 120) for x, y in expected
    ]
    window.on_key("f8")
    window.engine.start.assert_called_once_with(expected, 150, 1)


def test_adjusted_spacing_is_reused_per_shape(make_window):
    window = make_window()
    window.on_field_selected((100, 120), (220, 120))
    window.change_density(1)
    window.set_shape(False)
    assert window.grid.cols == 4
    window.set_shape(True)
    assert window.grid.count == 9
    window.on_field_selected((100, 120), (280, 120))
    assert window.grid.count == 16
    window.set_shape(False)
    window.on_field_selected((10, 10), (90, 90))
    window.on_key("f8")
    window.engine.start.assert_called_once_with(window.grid.points(), 150, 1)
    assert window.grid.count == 9


def test_points_disappear_before_countdown_and_stay_hidden(make_window):
    window = make_window(show_points=True)
    from mommyclicker.ui import points_overlay

    popup = points_overlay.tk.Toplevel
    window.on_field_selected((127, 140), (326, 140))
    popup.assert_called_once()

    def start(points, ms, clicks):
        assert window.points_overlay.window is None
        assert len(points) == 9

    window.engine.start.side_effect = start
    window.on_key("f8")
    window.engine.start.assert_called_once()
    popup.return_value.destroy.assert_called_once()
    window.on_finished()
    window.on_select_cancelled()
    popup.assert_called_once()


def test_escape_hides_preview_without_starting(make_window):
    window = make_window(show_points=True)
    window.on_field_selected((127, 140), (377, 115))
    assert window.grid.count == 12
    window.on_key("esc")
    assert window.points_overlay.window is None
    window.engine.start.assert_not_called()


def test_nearly_coincident_marks_do_not_set_spacing_for_next_field(make_window):
    window = make_window()
    window.on_field_selected((100, 100), (104, 100))
    window.change_density(1)
    window.on_field_selected((100, 100), (300, 100))
    assert window.grid.count == 9
