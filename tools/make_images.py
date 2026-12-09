"""Готовит картинки шапки для каждого масштаба экрана. Нужен ImageMagick (только разработчику).

Запуск из app/: python tools/make_images.py
"""

import re
import subprocess
from pathlib import Path

ASSETS = Path(__file__).parent.parent / "mommyclicker" / "assets"
KEY = "#010203"  # прозрачный цвет окна, как theme.KEY
SCALES = (100, 125, 150, 175, 200)

# Значок без внешнего <svg>, из logo.svg.
LOGO = re.search(r"<svg[^>]*>(.*)</svg>", (ASSETS / "logo.svg").read_text(), re.S).group(1)

# Шапка 340 × 65: снаружи прозрачный цвет, рамка окна, закат, логотип и подложки трёх кнопок.
HEADER = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{{w}}" height="{{h}}" viewBox="0 0 340 65">
<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#3B2A55"/><stop offset="1" stop-color="#D07A5C"/></linearGradient>
<clipPath id="inside"><rect x="1" y="1" width="338" height="120" rx="21"/></clipPath>
</defs>
<rect width="340" height="65" fill="{KEY}"/>
<rect x="0" y="0" width="340" height="130" rx="22" fill="#4A3824"/>
<g clip-path="url(#inside)">
<g transform="translate(1 1) scale(0.99412 1)">
<rect width="340" height="64" fill="url(#sky)"/>
<circle cx="250" cy="64" r="22" fill="#FFD38A"/>
<path d="M0 56 C80 46 160 52 240 54 S320 46 340 50 V64 H0Z" fill="#24391F"/>
</g>
<rect x="196" y="13" width="40" height="40" rx="12" fill="#2B2014" fill-opacity=".6"/>
<rect x="242" y="13" width="40" height="40" rx="12" fill="#2B2014" fill-opacity=".6"/>
<rect x="288" y="13" width="40" height="40" rx="12" fill="#2B2014" fill-opacity=".6"/>
</g>
<g transform="translate(17 13) scale(0.8333)">{LOGO}</g>
</svg>"""


def main():
    out = ASSETS / "img"
    out.mkdir(exist_ok=True)
    for scale in SCALES:
        w, h = round(340 * scale / 100), round(65 * scale / 100)
        svg = out / "header.svg"
        svg.write_text(HEADER.format(w=w, h=h))
        target = out / f"header-{scale}.png"
        subprocess.run(
            [
                "magick",
                "-background",
                "none",
                "-density",
                str(96 * scale // 100),
                str(svg),
                "-resize",
                f"{w}x{h}!",
                "-alpha",
                "off",
                str(target),
            ],
            check=True,
        )
        svg.unlink()
        print(target.name, w, h)


if __name__ == "__main__":
    main()
