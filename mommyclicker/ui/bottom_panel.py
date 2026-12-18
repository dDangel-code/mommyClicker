"""Нижний блок окна: сколько клеток, прогресс и главные кнопки. Перерисовывается отдельно."""

from __future__ import annotations

from mommyclicker.ui import buttons, theme
from mommyclicker.ui.theme import BG
from mommyclicker.ui.words import duration, plural

KEYS_HINT = "F8 — старт и пауза · Esc — стоп · F9 — грядка"
RUN_HINT = "Срочно: Esc или мышку в левый верхний угол"
AGAIN_HINT = "F8 — ещё раз эту же грядку"

X, W = 14, 312
TOP = 536  # линия над нижним блоком
STATUS_Y = 556
TRACK_Y = 572
BUTTONS_Y = 594
HINT_Y = 664


class Info:
    """Что показать внизу. mode: empty, ready, countdown, running, finished."""

    def __init__(self, mode, count=0, done=0, total=0, seconds=0.0, paused=False, reason=""):
        self.mode = mode
        self.count = count
        self.done = done
        self.total = total
        self.seconds = seconds
        self.paused = paused
        self.reason = reason

    def key(self) -> tuple:
        """По нему видно, изменилось ли что-то на экране."""
        return (
            self.mode,
            self.count,
            self.done,
            self.total,
            round(self.seconds),
            self.paused,
            self.reason,
        )


def _status(p, before: str, number, after: str) -> None:
    x = X + p.text(X, STATUS_Y, before, 14, 500, theme.TEXT)
    x += p.text(x, STATUS_Y - 2, str(number), 22, 700, theme.YELLOW)
    p.text(x + 4, STATUS_Y, after, 14, 500, theme.TEXT)


def _progress(p, done: int, total: int) -> None:
    p.rrect(X, TRACK_Y, W, 10, 5, theme.RAISED, BG)
    if done and total:
        p.rrect(X, TRACK_Y, max(10, W * done / total), 10, 5, theme.GREEN, theme.RAISED)


def draw(view, info: Info, on_start, on_pause, on_stop, on_new_field) -> None:
    p = view.p
    mode = info.mode
    hint = getattr(view, "keys_hint", KEYS_HINT)
    p.rect(1, TOP, theme.WIDTH - 2, 1, theme.LINE)

    if mode in ("empty", "marked"):
        p.text(
            X,
            STATUS_Y,
            "Все точки уже нажаты" if mode == "marked" else "Сначала выберите грядку",
            14,
            500,
            theme.MUTED,
        )
        _progress(p, 0, 0)
        buttons.big(
            view,
            "start",
            X,
            BUTTONS_Y,
            W,
            52,
            "Начать сбор",
            17,
            "yellow",
            BG,
            on_start,
            icon="play",
            enabled=False,
        )

    elif mode == "ready":
        _status(p, "Готово к сбору: ", info.count, plural(info.count, "клетка", "клетки", "клеток"))
        p.text(X + W, STATUS_Y + 2, f"≈ {duration(info.seconds)}", 13, 500, theme.MUTED, "e")
        _progress(p, 0, 0)
        buttons.big(
            view,
            "start",
            X,
            BUTTONS_Y,
            W,
            52,
            "Начать сбор",
            17,
            "yellow",
            BG,
            on_start,
            icon="play",
            key="F8",
            tip="Начать сбор (F8)",
        )

    elif mode in ("countdown", "running"):
        if mode == "countdown":
            _status(p, "Старт через ", info.seconds, "")
            eta = "уберите руку с мышки"
        else:
            _status(p, "Кликов ", info.done, f"из {info.total}")
            eta = "на паузе" if info.paused else f"осталось ≈ {duration(info.seconds)}"
        p.text(X + W, STATUS_Y + 2, eta, 13, 500, theme.MUTED, "e")
        _progress(p, info.done, info.total)
        label, icon = ("Дальше", "play") if info.paused else ("Пауза", "pause")
        buttons.big(
            view,
            "pause",
            X,
            BUTTONS_Y,
            151,
            52,
            label,
            16,
            "yellow",
            BG,
            on_pause,
            icon=icon,
            caption="клавиша F8",
            tip="Пауза и продолжение (F8)",
        )
        buttons.big(
            view,
            "stop",
            X + 161,
            BUTTONS_Y,
            151,
            52,
            "Стоп",
            16,
            "red",
            BG,
            on_stop,
            icon="stop",
            caption="клавиша Esc",
            tip="Остановить сбор (Esc)",
        )
        hint = getattr(view, "run_hint", RUN_HINT)

    else:  # finished
        _status(p, "Кликов ", info.done, f"из {info.total}")
        p.text(X + W, STATUS_Y + 2, info.reason or "готово", 13, 500, theme.MUTED, "e")
        _progress(p, info.done, info.total)
        buttons.big(
            view,
            "new",
            X,
            BUTTONS_Y,
            W,
            52,
            "Новая грядка",
            17,
            "yellow",
            BG,
            on_new_field,
            key="F9",
            tip="Выбрать другую грядку (F9)",
        )
        hint = AGAIN_HINT

    p.text(X + W / 2, HINT_Y, hint, 13, 500, theme.MUTED, "center")
