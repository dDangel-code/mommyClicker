"""Запуск программы: журнал, шрифты, стиль, окно и горячие клавиши."""

import logging
import sys

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from mommyclicker import __version__
from mommyclicker.core import hotkeys
from mommyclicker.paths import ASSETS, setup_logging
from mommyclicker.ui import theme
from mommyclicker.ui.main_window import MainWindow


def log_crash(*exc_info) -> None:
    logging.critical("Сбой программы", exc_info=exc_info)


def main() -> None:
    setup_logging()
    sys.excepthook = log_crash
    logging.info("Запуск, версия %s", __version__)

    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon(str(ASSETS / "logo.ico")))
    theme.load_fonts()
    app.setFont(theme.font(14, 500))
    app.setStyleSheet(theme.stylesheet())

    window = MainWindow()
    window.show()
    window.show_startup_messages()
    hotkeys.listen(window.key_pressed.emit)

    sys.exit(app.exec())
