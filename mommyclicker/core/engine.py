"""Обход точек в отдельном потоке. Окно само читает состояние раз в 100 мс."""

from __future__ import annotations

import logging
import random
import threading
from enum import Enum

from mommyclicker.core import mouse

COUNTDOWN_SECONDS = 3
JITTER = 0.2  # случайный разброс паузы ±20%

log = logging.getLogger(__name__)


def estimate_seconds(count: int, pause_ms: int, clicks: int) -> float:
    """Примерное время сбора: пауза плюс само нажатие на каждой клетке."""
    click = (
        mouse.MOVE_TO_PRESS + clicks * mouse.PRESS_TO_RELEASE + (clicks - 1) * mouse.BETWEEN_DOUBLE
    )
    return count * (pause_ms / 1000 + click)


class State(Enum):
    IDLE = "idle"
    COUNTDOWN = "countdown"
    RUNNING = "running"
    PAUSED = "paused"
    DONE = "done"  # прошли все точки
    STOPPED = "stopped"  # остановили раньше


class Engine:
    def __init__(self, pointer=mouse):
        self.pointer = pointer
        self.state = State.IDLE
        self.done = 0
        self.total = 0
        self.countdown = 0
        self.stop_reason = ""
        self._stop = threading.Event()
        self._resume = threading.Event()
        self._thread = None

    @property
    def busy(self) -> bool:
        return self.state in (State.COUNTDOWN, State.RUNNING, State.PAUSED)

    def start(self, points: list[tuple[int, int]], pause_ms: int, clicks: int) -> None:
        if self.busy:
            return
        self.done = 0
        self.total = len(points)
        self.stop_reason = ""
        self._stop.clear()
        self._resume.set()
        self.state = State.COUNTDOWN
        log.info(
            "Старт: %d точек, от %s до %s, пауза %d мс, нажатий %d",
            len(points),
            points[0],
            points[-1],
            pause_ms,
            clicks,
        )
        self._thread = threading.Thread(
            target=self._run, args=(points, pause_ms, clicks), daemon=True
        )
        self._thread.start()

    def toggle_pause(self) -> None:
        if self.state == State.RUNNING:
            self._resume.clear()
            self.state = State.PAUSED
        elif self.state == State.PAUSED:
            self.state = State.RUNNING
            self._resume.set()

    def stop(self, reason: str = "") -> None:
        if not self.busy:
            return
        self.stop_reason = reason
        self._stop.set()
        self._resume.set()  # будим поток, если он стоит на паузе

    def _run(self, points, pause_ms, clicks):
        try:
            for left in range(COUNTDOWN_SECONDS, 0, -1):
                self.countdown = left
                if self._stop.wait(1):
                    break
            else:
                self.state = State.RUNNING
                self._click_all(points, pause_ms, clicks)
        except Exception:
            log.exception("Ошибка во время сбора")
            self.stop_reason = "Ошибка, подробности в log.txt"

        self.state = State.DONE if self.done == self.total else State.STOPPED
        log.info("Конец: %d из %d. %s", self.done, self.total, self.stop_reason)

    def _click_all(self, points, pause_ms, clicks):
        for x, y in points:
            self._resume.wait()
            if self._stop.is_set():
                return
            if self.pointer.in_stop_corner():
                self.stop_reason = "Мышка в углу экрана"
                return
            self.pointer.click(x, y, clicks)
            self.done += 1
            pause = pause_ms * random.uniform(1 - JITTER, 1 + JITTER) / 1000
            if self._stop.wait(pause):
                return
