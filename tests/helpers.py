"""Helpers shared by the parametrized color tests."""

from rich.color import Color, ColorParseError

from rich_color_ext import get_css_map


def rich_knows(name: str) -> bool:
    """Return True if Rich's own parser accepts ``name`` (Rich wins for these)."""
    try:
        Color.parse(name)
    except ColorParseError:
        return False
    return True


def color_cases() -> tuple[tuple[str, str], ...]:
    """Return sorted CSS color name → hex pairs for parametrization."""
    return tuple(sorted(get_css_map().items()))


def unique_hex_cases() -> tuple[tuple[str, str], ...]:
    """Return the color cases filtered to the first name for each hex value."""
    seen: set[str] = set()
    unique: list[tuple[str, str]] = []
    for name, hex_value in color_cases():
        if hex_value.lower() not in seen:
            seen.add(hex_value.lower())
            unique.append((name, hex_value))
    return tuple(unique)
