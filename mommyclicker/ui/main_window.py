"""Главное окно: всегда поверх игры, не забирает фокус. Связывает шаги, оверлеи и движок.

Окно рисуется на одном холсте. Во время сбора перерисовывается только нижний блок
и только когда числа изменились (не чаще 10 раз в секунду).
"""

from __future__ import annotations

from mommyclicker import __version__
from mommyclicker.changelog import notes
from mommyclicker.core.engine import Engine, State, estimate_seconds
from mommyclicker.core.geometry import MAX_CELLS_WITHOUT_WARNING, change_density, make_grid
from mommyclicker.core.keys import KeyWatcher
from mommyclicker.paths import save_settings
from mommyclicker.ui import (
    bottom_panel,
    dialog,
    header,
    step_field,
    step_points,
    step_speed,
    strip,
    theme,
    win,
)
from mommyclicker.ui.bottom_panel import Info
from mommyclicker.ui.mini_grid import MiniGrid
from mommyclicker.ui.points_overlay import DOT, PointsOverlay
from mommyclicker.ui.select_overlay import SelectOverlay
from mommyclicker.ui.theme import px
from mommyclicker.ui.view import CanvasView

KEYS_POLL_MS = 40
TICK_MS = 100

HELP = [
    ("li", "Уменьшите масштаб игры до самого мелкого."),
    (
        "li",
        "Нажмите «Выбрать грядку» (F9). Отметьте центры клеток в противоположных углах. "
        "Для ромба можно выбрать крайнюю левую и крайнюю правую клетки.",
    ),
    (
        "li",
        "Если число клеток не совпадает, проверьте форму грядки. "
        "Изменить число клеток можно кнопками «Меньше клеток» и «Больше клеток».",
    ),
    ("li", "Нажмите F8. Через 3 секунды начнётся обход всех клеток, включая пустые."),
    ("p", "Остановить: клавиша Esc или мышку в левый верхний угол экрана."),
]

WARNING = [
    ("p", "Некоторые игры запрещают автокликеры в своих правилах, за это могут заблокировать."),
    ("p", "Пользуйтесь программой на свой риск."),
]


class MainWindow(CanvasView):
    def __init__(self, root, settings: dict, *, show_points: bool = False):
        self.root = root
        root.title("mommyClicker")
        root.configure(bg=theme.KEY)
        super().__init__(root)
        win.make_floating(root, theme.KEY)

        self.settings = settings
        self.engine = Engine()
        self.keys = KeyWatcher()
        self.points_overlay = PointsOverlay(root, enabled=show_points)
        self.mini = MiniGrid()
        self.steps = {}
        self.grid = None
        self.selecting = None  # окна выбора грядки, пока они открыты
        self.modal = False  # открыто окно сообщения — клавиши не трогаем
        self.collapsed = False
        self.auto_collapsed = False  # свернулись сами на время сбора
        self.click_through = False
        self.show_result = False  # внизу итог прошлого сбора вместо «Готово к сбору»
        self.was_busy = False
        self.last_bottom = None
        self.drag_from = None
        self.diamond = settings.get("diamond", True)
        self.pause_ms = step_speed.PRESETS[step_speed.preset_name(settings.get("pause_ms", 150))]

        self.resize()
        root.geometry(self.start_position())
        self.render()
        root.after(KEYS_POLL_MS, self.poll_keys)

    # --- Окно: размер, место, перетаскивание ---

    def resize(self) -> None:
        h = theme.STRIP_HEIGHT if self.collapsed else theme.HEIGHT
        self.canvas.configure(width=px(theme.WIDTH), height=px(h))
        self.root.geometry(f"{px(theme.WIDTH)}x{px(h)}")

    def start_position(self) -> str:
        x, y = self.settings.get("x"), self.settings.get("y")
        if x is None or win.monitor_rect(x + 20, y + 20, nearest=False) is None:
            x = self.root.winfo_screenwidth() - px(theme.WIDTH) - px(16)
            y = px(16)
        return f"+{x}+{y}"

    def on_background_press(self, event) -> None:
        if self.collapsed or event.y < px(theme.HEADER_HEIGHT):
            self.drag_from = (
                event.x_root - self.root.winfo_x(),
                event.y_root - self.root.winfo_y(),
            )

    def on_drag(self, event) -> None:
        if self.drag_from:
            dx, dy = self.drag_from
            self.root.geometry(f"+{event.x_root - dx}+{event.y_root - dy}")

    def _on_release(self, event) -> None:
        if self.drag_from:
            self.drag_from = None
            self.save(x=self.root.winfo_x(), y=self.root.winfo_y())
        super()._on_release(event)

    def save(self, **values) -> None:
        self.settings.update(values)
        save_settings(self.settings)

    # --- Рисование ---

    def render(self) -> None:
        self.clear()
        if self.collapsed:
            self.render_bottom()  # полоска целиком перерисовывается как нижний блок
            return

        p = self.p
        p.rrect(
            0,
            0,
            theme.WIDTH,
            theme.HEIGHT,
            theme.RADIUS,
            theme.BG,
            theme.KEY,
            border=theme.LINE,
            bw=1,
        )
        header.draw(self, self.show_help, lambda: self.set_collapsed(True), self.quit)

        busy = self.engine.busy
        fade = theme.STEPS_FADE if busy else 1.0
        enabled = not busy
        y = theme.HEADER_HEIGHT + 12
        y += step_field.draw(self, y, self.grid, self.select_field, fade, enabled) + 8
        y += (
            step_points.draw(
                self,
                y,
                self.grid,
                self.mini,
                self.engine.done if (busy or self.show_result) else 0,
                self.set_shape,
                lambda: self.change_density(-1),
                lambda: self.change_density(+1),
                fade,
                enabled,
            )
            + 8
        )
        step_speed.draw(
            self,
            y,
            self.grid is not None,
            self.pause_ms,
            self.set_pause,
            fade,
            enabled,
        )
        self.render_bottom()

    def render_bottom(self) -> None:
        info = self.bottom_info()
        self.last_bottom = info.key()
        self.clear("bottom")
        self.p.tag = "bottom"
        if self.collapsed:
            strip.draw(
                self, info, self.engine.toggle_pause, self.stop, lambda: self.set_collapsed(False)
            )
        else:
            bottom_panel.draw(
                self, info, self.start, self.engine.toggle_pause, self.stop, self.select_field
            )
        self.p.tag = "static"

    def bottom_info(self) -> Info:
        e = self.engine
        if e.state == State.COUNTDOWN:
            return Info("countdown", done=0, total=e.total, seconds=e.countdown)
        if e.busy:
            left = estimate_seconds(e.total - e.done, self.pause_ms, 1)
            return Info(
                "running", done=e.done, total=e.total, seconds=left, paused=e.state == State.PAUSED
            )
        if self.grid is None:
            return Info("empty")
        if self.show_result:
            return Info(
                "finished", count=self.grid.count, done=e.done, total=e.total, reason=e.stop_reason
            )
        count = self.grid.count
        return Info("ready", count=count, seconds=estimate_seconds(count, self.pause_ms, 1))

    def set_collapsed(self, collapsed: bool) -> None:
        self.collapsed = collapsed
        if not collapsed:
            self.auto_collapsed = False
        self.resize()
        self.render()

    def set_click_through(self, on: bool) -> None:
        """Окно пропускает клики насквозь — если полоска всё равно лежит на грядке."""
        if self.click_through != on:
            self.click_through = on
            win.set_click_through(self.root, on)

    # --- Грядка и скорость ---

    def select_field(self) -> None:
        if self.engine.busy or self.selecting or self.modal:
            return
        self.points_overlay.hide()
        self.selecting = SelectOverlay(self.root, self.on_field_selected, self.on_select_cancelled)

    def on_field_selected(self, first, last) -> None:
        self.selecting = None
        self.build_grid(first, last)

    def build_grid(self, first, last) -> None:
        step = self.steps.get(self.diamond)
        self.update_grid(make_grid(first, last, step, diamond=self.diamond))

    def update_grid(self, grid) -> None:
        self.show_result = False
        self.grid = grid
        self.points_overlay.show(grid)
        self.render()

    def on_select_cancelled(self) -> None:
        self.selecting = None
        if self.grid and not self.show_result:
            self.points_overlay.show(self.grid)

    def set_shape(self, diamond: bool) -> None:
        if self.grid is None or self.engine.busy or self.selecting or self.diamond == diamond:
            return
        self.diamond = diamond
        self.save(diamond=diamond)
        self.build_grid(self.grid.first, self.grid.last)

    def change_density(self, delta: int) -> None:
        if self.grid is None or self.engine.busy or self.selecting:
            return
        grid = change_density(self.grid, delta)
        if grid.count != self.grid.count:
            # Не переносим на следующее поле шаг меньше диаметра точки.
            if grid.step is not None and grid.step >= DOT:
                self.steps[self.diamond] = grid.step
            self.update_grid(grid)

    def set_pause(self, ms: int) -> None:
        self.pause_ms = ms
        self.save(pause_ms=ms)
        self.render()

    # --- Сбор ---

    def start(self) -> None:
        if self.grid is None or self.engine.busy or self.selecting or self.modal:
            return
        count = self.grid.count
        if count > MAX_CELLS_WITHOUT_WARNING:
            answer = self.ask(
                "Очень большая грядка",
                [("p", f"В грядке {count} клеток. Это долго. Всё равно начать?")],
                [(True, "Начать", "yellow"), (False, "Отмена", "dark")],
            )
            if not answer:
                return

        self.points_overlay.hide()
        self.tooltip.hide()
        if self.overlaps_grid():
            self.auto_collapsed = True
            self.collapsed = True
            self.resize()
            if self.overlaps_grid():
                self.set_click_through(True)

        self.engine.start(self.grid.points(), self.pause_ms, 1)
        self.was_busy = True
        self.render()
        self.root.after(TICK_MS, self.tick)

    def stop(self) -> None:
        self.engine.stop("остановлено")

    def overlaps_grid(self) -> bool:
        """Лежит ли окно на грядке: тогда клики попадали бы в окно, а не в игру."""
        self.root.update_idletasks()
        x1, y1 = self.root.winfo_rootx(), self.root.winfo_rooty()
        x2, y2 = x1 + self.root.winfo_width(), y1 + self.root.winfo_height()
        left, top, right, bottom = self.grid.bounds
        margin = px(20)
        return not (
            right + margin < x1 or left - margin > x2 or bottom + margin < y1 or top - margin > y2
        )

    def tick(self) -> None:
        if self.engine.busy:
            if self.bottom_info().key() != self.last_bottom:
                self.render_bottom()
                self.mini.update(self.engine.done)
            self.root.after(TICK_MS, self.tick)
        elif self.was_busy:
            self.on_finished()

    def on_finished(self) -> None:
        self.was_busy = False
        self.show_result = True
        self.set_click_through(False)
        if self.auto_collapsed:
            self.auto_collapsed = False
            self.collapsed = False
            self.resize()
        self.render()

    # --- Клавиши, сообщения, выход ---

    def poll_keys(self) -> None:
        for key in self.keys.poll():
            self.on_key(key)
        self.root.after(KEYS_POLL_MS, self.poll_keys)

    def on_key(self, key: str) -> None:
        if self.modal:
            return
        if key == "esc":
            if self.selecting:
                self.selecting.cancel()
            elif self.engine.busy:
                self.engine.stop("остановлено клавишей Esc")
            else:
                self.points_overlay.hide()
        elif key == "f9":
            self.select_field()
        elif key == "f8":
            if self.engine.busy:
                self.engine.toggle_pause()
            else:
                self.start()

    def ask(self, title: str, paragraphs: list, choices=None):
        self.modal = True
        self.tooltip.hide()
        try:
            return dialog.show(self.root, title, paragraphs, choices)
        finally:
            self.modal = False

    def show_help(self) -> None:
        answer = self.ask(
            "Как пользоваться",
            HELP + [("p", f"Версия {__version__}")],
            [(True, "Понятно", "yellow"), ("news", "Что нового", "dark")],
        )
        if answer == "news":
            self.show_news()

    def show_news(self) -> None:
        text = notes(__version__) or "Пока ничего не записано."
        self.ask(f"Что нового в версии {__version__}", dialog.markdown_paragraphs(text))

    def show_startup_messages(self) -> None:
        """Первый запуск — предупреждение о правилах игр. После обновления — «Что нового»."""
        if not self.settings.get("warned"):
            self.ask("Перед началом", WARNING)
            self.save(warned=True)
        elif self.settings.get("seen_version") != __version__:
            self.show_news()
        self.save(seen_version=__version__)

    def quit(self) -> None:
        self.engine.stop()
        self.root.destroy()
