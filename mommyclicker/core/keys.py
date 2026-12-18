"""Глобальные клавиши F8, F9, Esc: окно опрашивает их раз в 40 мс (без перехвата клавиатуры)."""

from __future__ import annotations

import ctypes

user32 = ctypes.windll.user32 if hasattr(ctypes, "windll") else None

KEYS = {"f8": 0x77, "f9": 0x78, "esc": 0x1B}


class KeyWatcher:
    def __init__(self):
        self.down = set()

    def poll(self) -> list:
        """Клавиши, нажатые с прошлого опроса."""
        pressed = []
        for name, code in KEYS.items():
            is_down = bool(user32.GetAsyncKeyState(code) & 0x8000)
            if is_down and name not in self.down:
                pressed.append(name)
            if is_down:
                self.down.add(name)
            else:
                self.down.discard(name)
        return pressed
