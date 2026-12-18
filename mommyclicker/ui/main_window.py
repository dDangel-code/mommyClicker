"""Главное окно: всегда поверх игры, не забирает фокус. Связывает шаги, оверлеи и движок.

Окно рисуется на одном холсте. Во время сбора перерисовывается только нижний блок
и только когда числа изменились (не чаще 10 раз в секунду).
"""

from __future__ import annotations

from mommyclicker import __version__
from mommyclicker.changelog import notes
from mommyclicker.core.engine import Engine, State, estimate_seconds
from mommyclicker.core.geometry import MAX_CELLS_WITHOUT_WARNING, make_grid
from mommyclicker.core.harvest import plan
from mommyclicker.core.keys import KeyWatcher
from mommyclicker.core.screen import capture_field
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
from mommyclicker.ui.area import WindowsArea
from mommyclicker.ui.bottom_panel import Info
from mommyclicker.ui.mini_grid import MiniGrid
from mommyclicker.ui.points_overlay import PointsOverlay
from mommyclicker.ui.select_overlay import WindowsSelection
from mommyclicker.ui.theme import px
from mommyclicker.ui.view import CanvasView

KEYS_POLL_MS = 40
TICK_MS = 100

HELP = [
    ("li", "Выберите удобный масштаб игры. Попробуйте 70–80 %."),
    (
        "li",
        "Нажмите «Две точки» (F9). Отметьте центры клеток в противоположных углах. "
        "Для ромба можно выбрать крайнюю левую и крайнюю правую клетки.",
    ),
    ("li", "Оба клика сразу попадут в игру. При первом сборе они не повторятся."),
    (
        "li",
        "Для выделения выберите форму, нажмите «Выделить область» и протяните мышь "
        "с зажатой левой кнопкой. Esc отменяет выбор.",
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
        self.points_overlay = PointsOverlay(root, enabled=show_points)
        self.mini = MiniGrid()
        self.field = None
        self.grid = None
        self.selecting = None
        self.route_points = []
        self.drawing = False
        self.marked = False
        self.approximate = False
        self.modal = False  # открыто окно сообщения — клавиши не трогаем
        self.before_selection = False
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
        self.bind_keys()

    def bind_keys(self):
        self.keys = KeyWatcher()
        self.root.after(KEYS_POLL_MS, self.poll_keys)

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
        if self.selecting:
            strip.draw_selection(self, self.selecting.first is not None, self.drawing)
            return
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
        y += (
            step_field.draw(
                self, y, self.field, self.select_field, self.diamond, self.set_shape, fade, enabled
            )
            + 8
        )
        y += (
            step_points.draw(
                self,
                y,
                self.field,
                self.grid,
                self.diamond,
                self.mini,
                self.progress() if (busy or self.show_result) else 0,
                self.set_shape,
                self.approximate,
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
        count = len(self.route_points) - (len(set(self.field)) if self.marked else 0)
        if count <= 0:
            return Info("marked")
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

    def select_field(self, drawing=False) -> None:
        if self.engine.busy or self.was_busy or self.selecting or self.modal:
            return
        self.points_overlay.hide()
        self.tooltip.hide()
        self.field = self.grid = None
        self.show_result = self.marked = False
        self.drawing = drawing
        self.before_selection = self.collapsed
        self.collapsed = True
        self.resize()
        self.open_selection()
        self.render()

    def open_selection(self):
        if self.drawing:
            self.selecting = WindowsArea(self)
            return
        self.selecting = WindowsSelection(
            self.root, self.render, self.finish_selection, self.on_select_cancelled
        )

    def finish_selection(self, first, last):
        self.marked = not self.drawing
        self.collapsed = self.before_selection
        self.on_field_selected(first, last)
        self.resize()

    def field_frame(self, first, last):
        return capture_field(make_grid(first, last, 1, diamond=self.diamond).bounds)

    def on_field_selected(self, first, last) -> None:
        self.selecting = None
        self.field = first, last
        self.build_grid()

    def build_grid(self) -> None:
        self.points_overlay.hide()
        first, last = self.field
        frame = self.field_frame(first, last) if first != last else None
        grid, self.approximate = plan(frame, first, last, self.diamond)
        self.update_grid(grid)

    def route(self, grid):
        return grid.points()

    def update_grid(self, grid) -> None:
        self.show_result = False
        self.grid = grid
        self.route_points = self.route(grid) if grid else []
        if grid:
            self.points_overlay.show(grid)
        self.render()

    def on_select_cancelled(self) -> None:
        self.selecting = None
        self.collapsed = self.before_selection
        self.resize()
        self.render()

    def set_shape(self, diamond: bool) -> None:
        if self.engine.busy or self.selecting or self.diamond == diamond:
            return
        self.diamond = diamond
        self.save(diamond=diamond)
        if self.field:
            self.build_grid()
        else:
            self.render()

    def set_pause(self, ms: int) -> None:
        self.pause_ms = ms
        self.save(pause_ms=ms)
        self.render()

    # --- Сбор ---

    def start(self) -> None:
        if self.grid is None or self.engine.busy or self.selecting or self.modal:
            return
        count = len(self.route_points)
        if count > MAX_CELLS_WITHOUT_WARNING:
            answer = self.ask(
                "Очень большая грядка",
                [("p", f"В грядке {count} клеток. Это долго. Всё равно начать?")],
                [(True, "Начать", "yellow"), (False, "Отмена", "dark")],
            )
            if not answer:
                return

        points = self.route_points
        if self.marked:
            points = [p for p in points if p not in self.field]
            if not points or count <= 2:
                return
        self.points_overlay.hide()
        self.tooltip.hide()
        if not points or not self.prepare_start(points):
            return
        self.marked = False
        self.engine.start(points, self.pause_ms, 1)
        self.was_busy = True
        self.render()
        self.root.after(TICK_MS, self.tick)

    def prepare_start(self, points):
        if self.overlaps_grid():
            self.auto_collapsed = True
            self.collapsed = True
            self.resize()
            if self.overlaps_grid():
                self.set_click_through(True)

        return True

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

    def progress(self):
        if self.grid and self.engine.done == self.engine.total:
            return self.grid.count
        return self.engine.done

    def tick(self) -> None:
        if self.engine.busy:
            if self.bottom_info().key() != self.last_bottom:
                self.render_bottom()
                self.mini.update(self.progress())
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

    def clear_field(self):
        self.points_overlay.hide()
        self.field = self.grid = None
        self.route_points = []
        self.show_result = self.marked = False
        self.render()

    def on_key(self, key: str) -> None:
        if self.modal:
            return
        if key == "esc":
            if self.selecting:
                self.selecting.cancel()
            elif self.engine.busy:
                self.engine.stop("остановлено клавишей Esc")
            elif self.grid and not self.was_busy:
                self.clear_field()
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
