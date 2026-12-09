"""Цвета, шрифт и стили из утверждённого дизайна. Числа цветов и размеров живут только здесь."""

from PySide6.QtGui import QFont, QFontDatabase

from mommyclicker.paths import ASSETS

BG = "#2B2014"
CARD = "#3A2C1C"
BORDER = "#4A3824"
TEXT = "#FFF3DE"
MUTED = "#D9C7A8"
DISABLED_TEXT = "#B9A784"
YELLOW = "#FFC93C"
YELLOW_SHADOW = "#C99A1E"
GREEN = "#8FD16B"
GREEN_DARK = "#1F2A14"
RED = "#E8483B"
RED_SHADOW = "#B5322A"
SKY_TOP = "#3B2A55"
SKY_BOTTOM = "#D07A5C"
SUN = "#FFD38A"
HILL = "#24391F"
HEADER_BUTTON = "rgba(43, 32, 20, 0.6)"

WIDTH = 340
HEIGHT = 640
STRIP_HEIGHT = 84
RADIUS = 22
STRIP_RADIUS = 20
HEADER_HEIGHT = 64

FONT_FILES = {
    500: "Rubik-Medium.ttf",
    600: "Rubik-SemiBold.ttf",
    700: "Rubik-Bold.ttf",
    800: "Rubik-ExtraBold.ttf",
}

# Имя семейства для каждой толщины. Windows может назвать начертания по-разному
# («Rubik» или «Rubik ExtraBold»), поэтому берём имя, которое вернул Qt.
families: dict[int, str] = {}


def load_fonts() -> None:
    for weight, name in FONT_FILES.items():
        font_id = QFontDatabase.addApplicationFont(str(ASSETS / "fonts" / name))
        found = QFontDatabase.applicationFontFamilies(font_id)
        families[weight] = found[0] if found else "Segoe UI"


def font(size: int, weight: int) -> QFont:
    """Шрифт для рисования QPainter'ом."""
    result = QFont(families.get(weight, "Segoe UI"))
    result.setPixelSize(size)
    result.setWeight(QFont.Weight(weight))
    return result


def css_font(size: int, weight: int) -> str:
    return f"font-family: '{families.get(weight, 'Segoe UI')}'; font-size: {size}px; font-weight: {weight};"


def big_number(value, size: int = 22) -> str:
    """Крупное жёлтое число внутри строки текста (для QLabel с HTML)."""
    family = families.get(800, "Segoe UI")
    return (
        f"<span style=\"font-family:'{family}'; font-size:{size}px; font-weight:800;"
        f' color:{YELLOW}">{value}</span>'
    )


def stylesheet() -> str:
    return f"""
QWidget {{ color: {TEXT}; }}
QToolTip {{ background: {TEXT}; color: {BG}; border: none; padding: 6px; {css_font(14, 500)} }}

QFrame[role="card"] {{ background: {CARD}; border-radius: 18px; }}
QFrame[role="card"][active="true"] {{ border: 2px solid {YELLOW}; }}

QLabel {{ background: transparent; }}
QLabel[role="title"] {{ {css_font(17, 700)} }}
QLabel[role="hint"] {{ color: {MUTED}; {css_font(14, 500)} }}
QLabel[role="ok"] {{ color: {GREEN}; {css_font(14, 600)} }}
QLabel[role="status"] {{ {css_font(15, 600)} }}
QLabel[role="small"] {{ color: {MUTED}; {css_font(13, 600)} }}
QLabel[role="label"] {{ {css_font(14, 600)} }}
QLabel[role="value"] {{ {css_font(18, 800)} }}
QLabel[role="remaining"] {{ color: {YELLOW}; {css_font(30, 800)} }}

QLabel[role="num"] {{
    min-width: 30px; max-width: 30px; min-height: 30px; max-height: 30px;
    border-radius: 15px; {css_font(16, 800)}
    background: {BORDER}; color: {MUTED};
}}
QLabel[role="num"][state="active"], QLabel[role="num"][state="open"] {{ background: {YELLOW}; color: {BG}; }}
QLabel[role="num"][state="done"] {{ background: {GREEN}; color: {GREEN_DARK}; }}


QPushButton {{ border: none; border-radius: 12px; background: {BG}; color: {TEXT}; {css_font(14, 700)} }}
QPushButton:hover {{ background: {BORDER}; }}

QPushButton[kind="primary"] {{
    background: {YELLOW}; color: {BG}; border-radius: 18px;
    border-bottom: 5px solid {YELLOW_SHADOW}; {css_font(20, 800)}
}}
QPushButton[kind="primary"]:hover {{ background: #FFD566; }}
QPushButton[kind="primary"]:pressed {{ border-bottom-width: 2px; }}
QPushButton[kind="primary"]:disabled {{ background: {BORDER}; color: {DISABLED_TEXT}; border-bottom: none; }}
QPushButton[kind="primary"] QLabel {{ color: {BG}; }}
QPushButton[kind="primary"] QLabel:disabled {{ color: {DISABLED_TEXT}; }}

QPushButton[kind="select"] {{
    background: {YELLOW}; color: {BG}; border-radius: 14px;
    border-bottom: 4px solid {YELLOW_SHADOW}; {css_font(18, 800)}
}}
QPushButton[kind="select"]:hover {{ background: #FFD566; }}
QPushButton[kind="select"] QLabel {{ color: {BG}; }}

QPushButton[kind="stop"] {{
    background: {RED}; color: #FFFFFF; border-radius: 18px;
    border-bottom: 5px solid {RED_SHADOW}; {css_font(18, 800)}
}}
QPushButton[kind="stop"]:hover {{ background: #F0605A; }}
QPushButton[kind="stop"] QLabel {{ color: #FFFFFF; }}

QPushButton[kind="outline"] {{
    background: transparent; border: 2px solid {TEXT}; padding: 0 10px; {css_font(15, 700)}
}}
QPushButton[kind="outline"]:hover {{ background: {BORDER}; }}

QPushButton[kind="choice"] {{ border: 2px solid transparent; padding: 0 10px; }}
QPushButton[kind="choice"]:checked {{ background: {BORDER}; border-color: {YELLOW}; }}

QPushButton[kind="step"] {{ {css_font(20, 700)} }}

QPushButton[kind="header"] {{ background: {HEADER_BUTTON}; {css_font(20, 800)} }}
QPushButton[kind="header"]:hover {{ background: {BG}; }}

QPushButton[kind="expand"] {{ background: {CARD}; border-radius: 14px; {css_font(18, 700)} }}

QProgressBar {{ background: {CARD}; border: none; border-radius: 7px; }}
QProgressBar::chunk {{ background: {GREEN}; border-radius: 7px; }}

QPushButton QLabel[role="key"] {{ background: {BG}; color: {YELLOW}; border-radius: 6px; padding: 2px 6px; }}
QPushButton[kind="outline"] QLabel[role="key"] {{ background: transparent; color: {MUTED}; padding: 0; }}
QLabel[role="caption"] {{ color: {MUTED}; }}

QPushButton[kind="mini-yellow"] {{ background: {YELLOW}; border-radius: 14px; }}
QPushButton[kind="mini-yellow"]:hover {{ background: #FFD566; }}
QPushButton[kind="mini-yellow"] QLabel {{ color: {BG}; }}
QPushButton[kind="mini-red"] {{ background: {RED}; border-radius: 14px; }}
QPushButton[kind="mini-red"]:hover {{ background: #F0605A; }}
QPushButton[kind="mini-red"] QLabel {{ color: #FFFFFF; }}

QMessageBox {{ background: {BG}; }}
QMessageBox QLabel {{ {css_font(16, 500)} }}
QMessageBox QPushButton {{ min-width: 110px; min-height: 44px; background: {CARD}; {css_font(16, 700)} }}
"""
