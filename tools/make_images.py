"""Готовит картинки шапки (4 времени года) и значок полоски под каждый масштаб. Нужен ImageMagick.

Запуск из app/: python tools/make_images.py
"""

import base64
import re
import subprocess
from pathlib import Path

TOOLS = Path(__file__).parent
ASSETS = TOOLS.parent / "mommyclicker" / "assets"
KEY = "#010203"  # прозрачный цвет окна, как theme.KEY
BG = "#151922"  # фон окна, как theme.BG
LINE = "#2E3440"  # рамка окна, как theme.LINE
SCALES = (100, 125, 150, 175, 200)
SEASONS = ("winter", "spring", "summer", "autumn")

# Значок без внешнего <svg>, из logo.svg.
LOGO = re.search(r"<svg[^>]*>(.*)</svg>", (ASSETS / "logo.svg").read_text(), re.S).group(1)

# Шапка 340 × 112: снаружи прозрачный цвет, рамка окна, картинка фермы и логотип.
HEADER = f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
 width="{{w}}" height="{{h}}" viewBox="0 0 340 112">
<defs><clipPath id="inside"><rect x="1" y="1" width="338" height="160" rx="15"/></clipPath></defs>
<rect width="340" height="112" fill="{KEY}"/>
<rect width="340" height="180" rx="16" fill="{LINE}"/>
<image clip-path="url(#inside)" x="0" y="0" width="340" height="112" preserveAspectRatio="none"
 xlink:href="data:image/png;base64,{{art}}"/>
<g transform="translate(17 13) scale(0.8333)">{LOGO}</g>
</svg>"""

STRIP_LOGO = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{{w}}" height="{{w}}" viewBox="0 0 48 48">
<rect width="48" height="48" fill="{BG}"/>{LOGO}</svg>"""


def render(svg_text: str, target: Path, w: int, h: int, density: int) -> None:
    svg = target.with_suffix(".svg")
    full = target.with_suffix(".full.png")
    palette = target.with_suffix(".pal.png")
    svg.write_text(svg_text)
    subprocess.run(
        ["magick", "-density", str(density), str(svg), "-resize", f"{w}x{h}!", "-alpha", "off"]
        + ["-depth", "8", str(full)],
        check=True,
    )
    # 256 цветов: картинка втрое легче, на глаз не отличается.
    # KEY добавляем в палитру сами, иначе прозрачный цвет угла может сдвинуться.
    subprocess.run(
        ["magick", str(full), "+dither", "-colors", "255", "-unique-colors"]
        + ["-size", "1x1", f"xc:{KEY}", "+append", str(palette)],
        check=True,
    )
    subprocess.run(
        ["magick", str(full), "+dither", "-remap", str(palette), "PNG8:" + str(target)], check=True
    )
    for temp in (svg, full, palette):
        temp.unlink()


def corner_color(path: Path) -> str:
    out = subprocess.run(
        ["magick", str(path), "-depth", "8", "-format", "%[hex:p{0,0}]", "info:"],
        check=True,
        capture_output=True,
        text=True,
    )
    return "#" + out.stdout.strip()[:6].lower()


def main():
    out = ASSETS / "img"
    out.mkdir(exist_ok=True)
    for old in out.glob("*.png"):
        old.unlink()

    for season in SEASONS:
        art = base64.b64encode((TOOLS / "art" / f"{season}.png").read_bytes()).decode()
        for scale in SCALES:
            w, h = round(340 * scale / 100), round(112 * scale / 100)
            target = out / f"header-{season}-{scale}.png"
            render(HEADER.format(w=w, h=h, art=art), target, w, h, 96 * scale // 100)
            # Если цвет угла поплыл, Windows не сделает его прозрачным.
            if corner_color(target) != KEY:
                raise SystemExit(f"{target.name}: угол не {KEY}")
            print(target.name, w, h)

    for scale in SCALES:
        w = round(40 * scale / 100)
        target = out / f"logo-{scale}.png"
        render(STRIP_LOGO.format(w=w), target, w, w, 96 * 4)
        print(target.name, w, w)


if __name__ == "__main__":
    main()
