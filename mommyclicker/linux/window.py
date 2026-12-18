"""Выбор участка на одном мониторе GNOME."""

from __future__ import annotations

import logging

from gi.repository import GLib

from mommyclicker.linux.desktop import Desktop
from mommyclicker.linux.placement import StripMoves, placements
from mommyclicker.linux.portal import poll
from mommyclicker.linux.selection import LiveSelection
from mommyclicker.linux.shortcuts import Shortcuts
from mommyclicker.ui import theme
from mommyclicker.ui.main_window import HELP, MainWindow

STOP = "Стоп — кнопкой или через меню GNOME"


class LinuxWindow(MainWindow):
    keys_hint = "F8, F9 и Esc — в окне программы"
    run_hint = STOP

    def __init__(self, root, settings):
        self.desktop = Desktop(self.access_closed)
        self.shortcuts = Shortcuts(self.desktop.portal, self.shortcut)
        self.global_keys = set()
        self.frame = None
        super().__init__(root, settings)
        self.engine.pointer = self.desktop
        root.protocol("WM_DELETE_WINDOW", self.quit)
        poll(root)

    def access_closed(self):
        self.engine.stop("Доступ к экрану закрыт")
        if self.selecting:
            self.selecting.cancel()
        self.frame = self.grid = self.field = None
        self.render()

    def start_position(self):
        left = max(0, self.root.winfo_screenwidth() - theme.px(theme.WIDTH + 16))
        return f"+{left}+{theme.px(48)}"

    def bind_keys(self):
        for name, key in (("F8", "f8"), ("F9", "f9"), ("Escape", "esc")):
            self.root.bind("<" + name + ">", lambda event, k=key: self.local_key(k))

    def local_key(self, key):
        if key == "esc" or key not in self.global_keys:
            self.on_key(key)

    def shortcut(self, key):
        if not self.modal:
            self.root.after_idle(self.on_key, key)

    def enable_shortcuts(self):
        try:
            self.global_keys = self.shortcuts.enable()
            if self.global_keys:
                self.keys_hint = "Глобальные клавиши — в настройках GNOME"
                self.render()
        except (GLib.Error, RuntimeError) as error:
            self.ask("Глобальные клавиши недоступны", [("p", str(error)), ("p", self.keys_hint)])

    def open_selection(self):
        self.modal = True
        self.root.withdraw()
        self.root.update_idletasks()
        try:
            self.frame = self.desktop.capture()
            self.root.deiconify()
            self.root.update_idletasks()
            self.selecting = LiveSelection(self)
        except Exception as error:
            logging.exception("Ошибка выбора участка")
            self.on_select_cancelled()
            self.ask(
                "Не удалось начать выбор", [("p", str(error)), ("p", "Повторите выбор через F9.")]
            )
        finally:
            self.modal = False

    def clear_field(self):
        self.desktop.close()
        self.frame = None
        super().clear_field()

    def on_select_cancelled(self):
        self.desktop.close()
        self.frame = None
        self.root.deiconify()
        super().on_select_cancelled()

    def field_frame(self, first, last):
        return self.frame

    def route(self, grid):
        return [
            p
            for p in grid.points()
            if 0 <= p[0] < self.frame.width and 0 <= p[1] < self.frame.height
        ]

    def on_background_press(self, event):
        if not self.engine.busy:
            super().on_background_press(event)

    def set_collapsed(self, collapsed):
        if not self.engine.busy:
            super().set_collapsed(collapsed)

    def prepare_start(self, points):
        if not self.desktop.session or self.desktop.frame is not self.frame:
            self.ask("Нет доступа к экрану", [("p", "Выберите грядку заново (F9).")])
            return False
        screen = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        strip = theme.px(theme.WIDTH), theme.px(theme.STRIP_HEIGHT)
        (x, y), moves = placements(points, self.frame, screen, strip, theme.px(12))
        self.desktop.strip = StripMoves(self.root, moves)
        self.previous = self.root.geometry()
        self.auto_collapsed = not self.collapsed
        self.collapsed = True
        self.resize()
        self.root.geometry(f"+{x}+{y}")
        self.root.focus_force()
        return True

    def on_finished(self):
        self.desktop.strip = None
        super().on_finished()
        self.root.geometry(self.previous)

    def show_help(self):
        self.ask(
            "Сбор в Linux",
            HELP[:-1]
            + [
                ("p", "Выберите один монитор в системном окне. Не двигайте игру после выбора."),
                (
                    "p",
                    "Для остановки нажмите «Стоп» или отключите показ экрана в GNOME. "
                    "Без глобальных сочетаний клавиши работают только в окне программы.",
                ),
            ],
        )

    def quit(self):
        self.engine.stop()
        if self.engine.busy:
            self.root.after(40, self.quit)
            return
        self.shortcuts.close()
        self.desktop.close()
        self.root.destroy()
