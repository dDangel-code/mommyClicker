"""Выбор участка и запуск сбора без реального окна и щелчков."""

import ctypes
from unittest.mock import Mock

import pytest

from mommyclicker.core import harvest
from mommyclicker.core.frame import Frame

real_texture_step = harvest.texture_step


@pytest.fixture
def make_window(monkeypatch):
    if not hasattr(ctypes, "windll"):
        monkeypatch.setattr(ctypes, "windll", Mock(), raising=False)
    from mommyclicker.ui import main_window as ui

    monkeypatch.setattr(ui, "capture_field", Mock(return_value=Frame(1, 1, b"123", 3)))
    monkeypatch.setattr(harvest, "texture_step", Mock(return_value=(50, 50)))
    monkeypatch.setattr(ui.win, "make_floating", Mock())
    monkeypatch.setattr(ui.CanvasView, "__init__", lambda self, root: None)
    monkeypatch.setattr(ui.MainWindow, "resize", Mock())
    monkeypatch.setattr(ui.MainWindow, "start_position", lambda self: "+0+0")
    monkeypatch.setattr(ui.MainWindow, "render", Mock())
    monkeypatch.setattr(ui, "save_settings", Mock())

    from mommyclicker.ui import points_overlay

    monkeypatch.setattr(points_overlay.tk, "Toplevel", Mock())
    monkeypatch.setattr(points_overlay.tk, "Canvas", Mock())
    monkeypatch.setattr(points_overlay.win, "set_click_through", Mock(), raising=False)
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


def test_debug_preview_matches_new_grid(make_window):
    window = make_window(show_points=True)
    from mommyclicker.ui import points_overlay

    window.on_field_selected((100, 120), (220, 120))
    popup = points_overlay.tk.Toplevel
    points_overlay.win.set_click_through.assert_called_once_with(popup.return_value, True)
    canvas = points_overlay.tk.Canvas.return_value
    assert canvas.create_image.call_count == 4
    canvas.reset_mock()
    window.on_field_selected((100, 120), (300, 120))
    assert canvas.create_image.call_count == 9
    expected = window.grid.points()
    assert len(set(expected)) == 9
    coords = [c.args for c in canvas.create_image.call_args_list]
    assert [(x - coords[0][0], y - coords[0][1]) for x, y in coords] == [
        (x - 100, y - 120) for x, y in expected
    ]
    window.on_key("f8")
    window.engine.start.assert_called_once_with(expected, 150, 1)


def test_new_selection_and_shape_remeasure_spacing(make_window):
    from mommyclicker.ui import main_window as ui

    window = make_window()
    harvest.texture_step.side_effect = [(30, 30), (40, 40), (20, 20)]
    window.on_field_selected((100, 120), (220, 120))
    assert window.grid.count == 9
    window.set_shape(False)
    assert window.grid.cols == 4
    window.on_field_selected((10, 10), (90, 90))
    window.on_key("f8")
    window.engine.start.assert_called_once_with(window.grid.points(), 150, 1)
    assert window.grid.count == 25
    assert ui.capture_field.call_count == 3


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


def test_no_manual_calibration_or_stale_route_when_pattern_missing(make_window):
    window = make_window()
    window.on_field_selected((100, 120), (220, 120))
    harvest.texture_step.return_value = None
    window.finish_selection((100, 120), (300, 120))
    assert window.approximate
    assert window.bottom_info().count == 7
    window.on_key("f8")
    window.engine.start.assert_called_once_with(window.grid.points()[1:-1], 150, 1)


def test_live_selection_excludes_both_marks_even_in_reversed_last_row(make_window):
    window = make_window()
    window.finish_selection((127, 140), (377, 115))
    assert window.grid.points()[-1] != window.grid.last
    assert window.bottom_info().count == 10
    window.start()
    sent = window.engine.start.call_args.args[0]
    assert sent == [p for p in window.grid.points() if p not in window.field]
    window.on_finished()
    window.start()
    assert window.engine.start.call_args.args[0] == window.grid.points()


def test_neighbouring_ends_need_no_extra_clicks(make_window):
    window = make_window()
    window.finish_selection((100, 100), (150, 125))
    assert window.bottom_info().mode == "marked"
    window.start()
    window.engine.start.assert_not_called()


def test_windows_selection_only_observes_clicks(make_window, monkeypatch):
    from mommyclicker.ui import select_overlay as select

    window = make_window()
    window.root.winfo_containing.return_value = None
    pointer = Mock()
    pointer.cursor_pos.side_effect = [(100, 100), (300, 100)]
    monkeypatch.setattr(select, "mouse", pointer)
    states = iter([False, True, False, True, False])
    monkeypatch.setattr(
        select.WindowsSelection, "pressed", staticmethod(lambda k: k == 1 and next(states))
    )
    window.select_field()
    for _ in range(4):
        window.selecting.poll()
    assert window.field == ((100, 100), (300, 100))
    assert window.marked
    pointer.click.assert_not_called()


def test_one_point_does_not_need_capture(make_window):
    from mommyclicker.ui import main_window as ui

    window = make_window()
    window.on_field_selected((30, 50), (30, 50))
    window.on_key("f8")
    ui.capture_field.assert_not_called()
    window.engine.start.assert_called_once_with([(30, 50)], 150, 1)


def test_auto_route_from_screenshot_to_start(make_window, monkeypatch):
    from mommyclicker.core import spacing
    from mommyclicker.ui import main_window as ui

    window = make_window()
    image = bytes(
        ((x + 22 * (y // 11)) % 44 * 19 + y % 11 * 37) % 256
        for y in range(spacing.SIDE)
        for x in range(spacing.SIDE)
    )
    rgb = b"".join(bytes([v, v, v]) for v in image)
    ui.capture_field.return_value = Frame(
        spacing.SIDE, spacing.SIDE, rgb, spacing.SIDE * 3, 132, 88
    )
    monkeypatch.setattr(harvest, "texture_step", real_texture_step)
    window.on_field_selected((200, 200), (288, 200))
    window.on_key("f8")
    window.engine.start.assert_called_once_with(
        [
            (200, 200),
            (222, 211),
            (244, 222),
            (266, 211),
            (244, 200),
            (222, 189),
            (244, 178),
            (266, 189),
            (288, 200),
        ],
        150,
        1,
    )
    ui.capture_field.assert_called_once()


def test_escape_clears_ready_route(make_window):
    window = make_window()
    window.finish_selection((15, 727), (1821, 453))
    window.on_key("esc")
    window.on_key("f8")
    assert window.grid is None and not window.route_points
    window.engine.start.assert_not_called()


def test_drag_includes_both_ends(make_window):
    window = make_window()
    window.drawing = True
    window.finish_selection((100, 100), (300, 100))
    assert window.bottom_info().count == 9
    window.start()
    assert window.engine.start.call_args.args[0] == window.grid.points()


def test_outline_matches_diamond_and_straight_rows():
    from mommyclicker.ui.area import outline

    assert outline((100, 100), (300, 100), True) == (100, 100, 200, 150, 300, 100, 200, 50)
    assert outline((300, 200), (100, 100), False) == (300, 200, 100, 200, 100, 100, 300, 100)
