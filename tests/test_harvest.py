"""Выбор ульев и запуск сбора без реального окна и щелчков."""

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

    def create(**options):
        window = ui.MainWindow(Mock(), {"pause_ms": 160, "clicks": 2}, **options)
        window.engine.start = Mock()
        window.overlaps_grid = lambda: False
        window.tooltip = Mock()
        return window

    return create


def test_default_collection_uses_all_hives_without_opening_an_overlay(make_window, monkeypatch):
    window = make_window()
    from mommyclicker.ui import points_overlay

    toplevel = Mock(side_effect=AssertionError("Разметка открылась поверх игры"))
    monkeypatch.setattr(points_overlay.tk, "Toplevel", toplevel)
    window.on_field_selected((127, 140), (377, 115))
    assert (window.grid.cols, window.grid.rows) == (3, 4)
    window.on_key("f8")
    window.engine.start.assert_called_once_with(window.grid.points(), 150, 1)
    window.on_finished()
    window.set_shape(False)
    assert window.grid.rows == 2 and window.grid.cols == 7
    window.on_field_selected((10, 10), (90, 90))
    assert window.grid.count == 9 and not window.grid.diamond
    toplevel.assert_not_called()


def test_debug_points_disappear_before_countdown_and_stay_hidden(make_window, monkeypatch):
    window = make_window(show_points=True)
    from mommyclicker.ui import points_overlay

    popup = Mock()
    monkeypatch.setattr(points_overlay.tk, "Toplevel", popup)
    monkeypatch.setattr(points_overlay.tk, "Canvas", Mock())
    monkeypatch.setattr(points_overlay.win, "set_click_through", Mock())
    monkeypatch.setattr(points_overlay.images, "dot", Mock())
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
