"""Клики мышью через WinAPI SendInput. Координаты в физических пикселях экрана."""

from __future__ import annotations

import ctypes
import time
from ctypes import wintypes

user32 = ctypes.windll.user32 if hasattr(ctypes, "windll") else None

INPUT_MOUSE = 0
MOUSEEVENTF_MOVE = 0x0001
MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004
MOUSEEVENTF_VIRTUALDESK = 0x4000
MOUSEEVENTF_ABSOLUTE = 0x8000

SM_XVIRTUALSCREEN = 76
SM_YVIRTUALSCREEN = 77
SM_CXVIRTUALSCREEN = 78
SM_CYVIRTUALSCREEN = 79

# Короткие паузы внутри клика: без них часть игр не замечает нажатие.
MOVE_TO_PRESS = 0.015
PRESS_TO_RELEASE = 0.02
BETWEEN_DOUBLE = 0.06


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_size_t),
    ]


class INPUT(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("mi", MOUSEINPUT)]


def _send(flags: int, dx: int = 0, dy: int = 0) -> None:
    item = INPUT(type=INPUT_MOUSE, mi=MOUSEINPUT(dx=dx, dy=dy, dwFlags=flags))
    user32.SendInput(1, ctypes.byref(item), ctypes.sizeof(INPUT))


def _to_absolute(value: int, start: int, size: int) -> int:
    # Windows переводит 0..65535 обратно в пиксели с округлением вниз,
    # поэтому округляем вверх — так курсор встаёт ровно в нужный пиксель.
    return ((value - start) * 65536 + size - 1) // size


def move(x: int, y: int) -> None:
    left = user32.GetSystemMetrics(SM_XVIRTUALSCREEN)
    top = user32.GetSystemMetrics(SM_YVIRTUALSCREEN)
    width = user32.GetSystemMetrics(SM_CXVIRTUALSCREEN)
    height = user32.GetSystemMetrics(SM_CYVIRTUALSCREEN)
    _send(
        MOUSEEVENTF_MOVE | MOUSEEVENTF_ABSOLUTE | MOUSEEVENTF_VIRTUALDESK,
        _to_absolute(x, left, width),
        _to_absolute(y, top, height),
    )


def click(x: int, y: int, times: int = 1) -> None:
    move(x, y)
    time.sleep(MOVE_TO_PRESS)
    for i in range(times):
        if i > 0:
            time.sleep(BETWEEN_DOUBLE)
        _send(MOUSEEVENTF_LEFTDOWN)
        time.sleep(PRESS_TO_RELEASE)
        _send(MOUSEEVENTF_LEFTUP)


def cursor_pos() -> tuple[int, int]:
    point = wintypes.POINT()
    user32.GetCursorPos(ctypes.byref(point))
    return point.x, point.y


def in_stop_corner() -> bool:
    """Мышка в левом верхнем углу главного экрана — аварийная остановка."""
    x, y = cursor_pos()
    return abs(x) <= 2 and abs(y) <= 2
