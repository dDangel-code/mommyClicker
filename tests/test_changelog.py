from mommyclicker import __version__
from mommyclicker.changelog import notes

TEXT = """# Что нового

## 0.2.0 — в работе

### Исправлено

- Второе.

## 0.1.0 — 2026-12-10

- Первое.
"""


def test_notes_of_one_version():
    assert notes("0.2.0", TEXT) == "### Исправлено\n\n- Второе."
    assert notes("0.1.0", TEXT) == "- Первое."


def test_unknown_version_is_empty():
    assert notes("0.1", TEXT) == ""
    assert notes("9.9.9", TEXT) == ""


def test_current_version_is_in_changelog():
    assert notes(__version__) != ""
