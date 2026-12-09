"""WinAPI для окон: масштаб экрана, окно без фокуса, клики насквозь, границы монитора, шрифты."""

from __future__ import annotations

import ctypes
from ctypes import wintypes

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32

user32.GetParent.restype = wintypes.HWND
user32.GetParent.argtypes = [wintypes.HWND]
user32.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
user32.SetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.LONG]
user32.GetDC.restype = wintypes.HDC
user32.MonitorFromPoint.restype = wintypes.HMONITOR
user32.MonitorFromPoint.argtypes = [wintypes.POINT, wintypes.DWORD]

GWL_EXSTYLE = -20
WS_EX_TRANSPARENT = 0x20
WS_EX_TOOLWINDOW = 0x80
WS_EX_LAYERED = 0x80000
WS_EX_NOACTIVATE = 0x08000000
LOGPIXELSX = 88
FR_PRIVATE = 0x10
MONITOR_DEFAULTTONULL = 0
MONITOR_DEFAULTTONEAREST = 2

# Масштабы, под которые есть готовые картинки шапки и логотипа.
SCALES = (1.0, 1.25, 1.5, 1.75, 2.0)


class MONITORINFO(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("rcMonitor", wintypes.RECT),
        ("rcWork", wintypes.RECT),
        ("dwFlags", wintypes.DWORD),
    ]


def enable_dpi_awareness() -> None:
    """Работать в физических пикселях. Вызывать до создания окон."""
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)  # Windows 8.1+: для каждого монитора
    except (AttributeError, OSError):
        user32.SetProcessDPIAware()  # Windows 7 и 8


def screen_scale() -> float:
    dc = user32.GetDC(0)
    dpi = gdi32.GetDeviceCaps(dc, LOGPIXELSX)
    user32.ReleaseDC(0, dc)
    return min(SCALES, key=lambda s: abs(s - dpi / 96))


def load_fonts(paths) -> None:
    """Шрифты только для этой программы, в Windows не устанавливаются."""
    for path in paths:
        gdi32.AddFontResourceExW(str(path), FR_PRIVATE, 0)


def _hwnd(window) -> int:
    window.update_idletasks()
    return user32.GetParent(window.winfo_id())


def _change_style(window, add: int = 0, remove: int = 0) -> None:
    hwnd = _hwnd(window)
    style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
    user32.SetWindowLongW(hwnd, GWL_EXSTYLE, (style | add) & ~remove)


def make_floating(window, transparent_color: str = "") -> None:
    """Окно поверх всех, без рамки, не забирает фокус у игры."""
    window.overrideredirect(True)
    window.attributes("-topmost", True)
    if transparent_color:
        window.attributes("-transparentcolor", transparent_color)
    _change_style(window, add=WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW)


def set_click_through(window, on: bool) -> None:
    """Клики проходят сквозь окно в игру."""
    if on:
        _change_style(window, add=WS_EX_TRANSPARENT | WS_EX_LAYERED)
    else:
        _change_style(window, remove=WS_EX_TRANSPARENT)


def monitor_rect(x: int, y: int, nearest: bool = True):
    """Границы монитора с точкой (x, y): (left, top, right, bottom) или None."""
    flag = MONITOR_DEFAULTTONEAREST if nearest else MONITOR_DEFAULTTONULL
    monitor = user32.MonitorFromPoint(wintypes.POINT(x, y), flag)
    if not monitor:
        return None
    info = MONITORINFO(cbSize=ctypes.sizeof(MONITORINFO))
    user32.GetMonitorInfoW(monitor, ctypes.byref(info))
    r = info.rcMonitor
    return r.left, r.top, r.right, r.bottom
