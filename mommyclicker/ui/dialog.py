"""Окно сообщения в стиле программы: крупный текст и одна-две кнопки. Ждёт ответа."""

from __future__ import annotations

import tkinter as tk

from mommyclicker.ui import buttons, theme
from mommyclicker.ui.theme import BG, px
from mommyclicker.ui.view import CanvasView

WIDTH = 440
PAD = 24
LINE = 23


def markdown_paragraphs(text: str) -> list:
    """Простой разбор CHANGELOG: «### Заголовок», «- пункт» и обычные строки."""
    result = []
    for line in text.replace("`", "").splitlines():
        line = line.strip()
        if line.startswith("#"):
            result.append(("h", line.lstrip("# ")))
        elif line.startswith("- "):
            result.append(("li", line[2:]))
        elif line:
            result.append(("p", line))
    return result


class Dialog(CanvasView):
    def __init__(self, master, title: str, paragraphs: list, choices: list):
        """paragraphs: [("p" | "h" | "li", текст)]; choices: [(ответ, надпись, стиль)]."""
        self.top = tk.Toplevel(master)
        self.top.title(title)
        self.top.configure(bg=BG)
        self.top.resizable(False, False)
        self.top.attributes("-topmost", True)
        self.top.protocol("WM_DELETE_WINDOW", self.top.destroy)
        super().__init__(self.top)
        self.canvas.configure(bg=BG)
        self.paragraphs = paragraphs
        self.choices = choices
        self.result = None
        height = self.render()
        w, h = px(WIDTH), px(height)
        self.canvas.configure(width=w, height=h)
        x = (self.top.winfo_screenwidth() - w) // 2
        y = (self.top.winfo_screenheight() - h) // 3
        self.top.geometry(f"{w}x{h}+{x}+{y}")

    def render(self) -> float:
        self.clear()
        p = self.p
        y = PAD
        width = WIDTH - 2 * PAD
        for kind, text in self.paragraphs:
            if kind == "h":
                y += 6
                y += p.rich(PAD, y, width, [(text, 16, 700, theme.YELLOW)], LINE) + 4
            elif kind == "li":
                p.text(PAD + 2, y + LINE / 2, "•", 16, 700, theme.YELLOW)
                y += p.rich(PAD + 18, y, width - 18, [(text, 16, 500, theme.TEXT)], LINE) + 4
            else:
                y += p.rich(PAD, y, width, [(text, 16, 500, theme.TEXT)], LINE) + 12

        y += 8
        gap = 10
        w = (width - gap * (len(self.choices) - 1)) / len(self.choices)
        for i, (answer, label, style) in enumerate(self.choices):
            buttons.big(
                self,
                f"choice{i}",
                PAD + i * (w + gap),
                y,
                w,
                50,
                label,
                17,
                style,
                BG,
                lambda a=answer: self._choose(a),
                r=14,
                lip=4,
            )
        return y + 50 + 4 + PAD

    def _choose(self, answer) -> None:
        self.result = answer
        self.top.destroy()

    def run(self):
        self.top.grab_set()
        self.top.wait_window()
        return self.result


def show(master, title: str, paragraphs: list, choices=None):
    return Dialog(master, title, paragraphs, choices or [(True, "Понятно", "yellow")]).run()
