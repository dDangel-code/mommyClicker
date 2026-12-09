"""Числа словами: «96 клеток», «≈ 1 мин 5 с»."""


def plural(n: int, one: str, few: str, many: str) -> str:
    """plural(1, "клетка", "клетки", "клеток") → «клетка»."""
    if n % 10 == 1 and n % 100 != 11:
        return one
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return few
    return many


def duration(seconds: float) -> str:
    seconds = max(1, round(seconds))
    if seconds < 60:
        return f"{seconds} с"
    minutes, rest = divmod(seconds, 60)
    return f"{minutes} мин {rest} с" if rest else f"{minutes} мин"


def seconds_text(ms: int) -> str:
    """150 → «0,15 с»."""
    return f"{ms / 1000:g}".replace(".", ",") + " с"
