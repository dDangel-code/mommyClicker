"""Чтение CHANGELOG.md: текст изменений одной версии."""

from __future__ import annotations

from pathlib import Path

# Из исходников это корень app/, в собранном .exe — папка распаковки.
CHANGELOG = Path(__file__).parent.parent / "CHANGELOG.md"


def notes(version: str, text: str | None = None) -> str:
    """Раздел «## 0.1.0 — …» без заголовка. Пустая строка, если такой версии нет."""
    if text is None:
        text = CHANGELOG.read_text(encoding="utf-8")
    lines = []
    inside = False
    for line in text.splitlines():
        if line.startswith("## "):
            if inside:
                break
            inside = line[3:].split()[0] == version
        elif inside:
            lines.append(line)
    return "\n".join(lines).strip()
