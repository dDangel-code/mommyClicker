"""Окна Tk под XWayland."""

import ctypes
import os

from mommyclicker.ui import theme


def screen_scale(root):
    # Подбираем готовый размер шапки с запасом под панель GNOME.
    target = root.winfo_fpixels("1i") / 96
    height = root.winfo_screenheight()
    available = [s for s in (1, 1.25, 1.5, 1.75, 2) if (theme.HEIGHT + 60) * s <= height]
    return min(available, key=lambda s: abs(s - target), default=1)


def make_floating(window, transparent_color=""):
    window.overrideredirect(True)
    window.attributes("-topmost", True)


def load_fonts(paths):
    try:
        fc = ctypes.CDLL("libfontconfig.so.1")
        for path in paths:
            fc.FcConfigAppFontAddFile(None, os.fsencode(path))
    except OSError:
        pass
