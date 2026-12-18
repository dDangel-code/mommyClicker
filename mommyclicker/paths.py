"""Где лежат файлы программы: картинки и шрифты внутри, журнал и настройки в %APPDATA%."""

from __future__ import annotations

import json
import logging
import os
import sys
from pathlib import Path

ASSETS = Path(__file__).parent / "assets"
DATA_DIR = Path(os.environ.get("APPDATA", Path.home())) / "mommyClicker"
if sys.platform == "linux":
    DATA_DIR = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "mommyClicker"
SETTINGS_FILE = DATA_DIR / "settings.json"


def setup_logging() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    handler = logging.FileHandler(DATA_DIR / "log.txt", encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logging.getLogger().addHandler(handler)
    logging.getLogger().setLevel(logging.INFO)


def load_settings() -> dict:
    try:
        return json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_settings(settings: dict) -> None:
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        SETTINGS_FILE.write_text(json.dumps(settings, ensure_ascii=False), encoding="utf-8")
    except OSError:
        logging.exception("Не удалось сохранить настройки")
