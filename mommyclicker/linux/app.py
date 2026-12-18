"""Запуск на Linux из исходников и из архива."""

from __future__ import annotations

import argparse
import tkinter as tk
from tkinter import filedialog, messagebox

from mommyclicker.paths import ASSETS, load_settings, setup_logging
from mommyclicker.ui import theme, win


def run(log_crash):
    parser = argparse.ArgumentParser(description="mommyClicker для Linux")
    parser.add_argument(
        "--screenshot",
        nargs="?",
        const="",
        metavar="PNG",
        help="проверить маршрут по файлу без кликов",
    )
    parser.add_argument("--shortcuts", action="store_true", help="запросить глобальные клавиши")
    args = parser.parse_args()
    setup_logging()
    win.load_fonts((ASSETS / "fonts").glob("*.ttf"))
    root = tk.Tk()
    root.withdraw()
    theme.scale = win.screen_scale(root)
    root.report_callback_exception = log_crash
    try:
        if args.screenshot is not None:
            from mommyclicker.linux.capture import load_image
            from mommyclicker.linux.picker import ScreenshotTest

            path = args.screenshot or filedialog.askopenfilename(
                title="Откройте снимок игры", filetypes=[("Снимки", "*.png *.jpg *.jpeg *.webp")]
            )
            if not path:
                root.destroy()
                return
            ScreenshotTest(root, load_image(path))
        else:
            from mommyclicker.linux.window import LinuxWindow

            window = LinuxWindow(root, load_settings())
            root.deiconify()
            window.show_startup_messages()
            if args.shortcuts:
                window.enable_shortcuts()
            root.focus_force()
    except Exception as error:
        messagebox.showerror("mommyClicker", str(error))
        root.destroy()
        raise
    root.mainloop()
