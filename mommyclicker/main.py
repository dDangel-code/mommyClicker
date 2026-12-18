"""Запуск программы: масштаб экрана, журнал, шрифты и главное окно."""

from __future__ import annotations

import logging
import sys
import tkinter as tk

from mommyclicker import __version__
from mommyclicker.paths import ASSETS, load_settings, setup_logging
from mommyclicker.ui import theme, win
from mommyclicker.ui.main_window import MainWindow


def log_crash(*exc_info) -> None:
    logging.critical("Сбой программы", exc_info=exc_info)


def main() -> None:
    if sys.platform == "linux":
        from mommyclicker.linux.app import run

        run(log_crash)
        return
    win.enable_dpi_awareness()  # до создания окон
    setup_logging()
    sys.excepthook = log_crash
    theme.scale = win.screen_scale()
    logging.info("Запуск, версия %s, масштаб %s", __version__, theme.scale)

    win.load_fonts(sorted((ASSETS / "fonts").glob("*.ttf")))
    root = tk.Tk()
    root.withdraw()
    root.report_callback_exception = log_crash
    root.iconbitmap(default=str(ASSETS / "logo.ico"))

    window = MainWindow(root, load_settings(), show_points="--show-points" in sys.argv[1:])
    root.deiconify()
    window.show_startup_messages()
    root.mainloop()
