"""Где лежат файлы программы: картинки и шрифты внутри, журнал в %APPDATA%."""

import logging
import os
from pathlib import Path

ASSETS = Path(__file__).parent / "assets"
DATA_DIR = Path(os.environ.get("APPDATA", Path.home())) / "mommyClicker"


def setup_logging() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        filename=DATA_DIR / "log.txt",
        encoding="utf-8",
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )
