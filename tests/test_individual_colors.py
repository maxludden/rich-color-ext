"""Tests for CSS color name parsing and the CSSColor helpers."""

import pytest
from rich.color import Color

from rich_color_ext import CSSColor, get_css_map
from rich_color_ext.patch import _patched_parse
from tests.helpers import color_cases, rich_knows, unique_hex_cases


@pytest.mark.parametrize("transform", [str.lower, str.upper], ids=["lower", "upper"])
@pytest.mark.parametrize("name,hex_value", color_cases())
def test_patched_parse_css_names(name: str, hex_value: str, transform) -> None:
    """The patched parser resolves every CSS name, case-insensitively (Rich wins for names it knows)."""
    color = _patched_parse(Color, transform(name))
    if rich_knows(name):
        assert color == Color.parse(name)
        return
    assert color.name.lower() == hex_value.lower()
    rgb = color.get_truecolor()
    assert (rgb.red, rgb.green, rgb.blue) == CSSColor.hex_to_rgb(hex_value)


@pytest.mark.parametrize("name,hex_value", unique_hex_cases())
def test_csscolor_from_hex_roundtrip(name: str, hex_value: str) -> None:
    """CSSColor.from_hex should round-trip unique CSS colour hex values."""
    color = CSSColor.from_hex(hex_value)
    assert color.name == name
    assert color.hex.lower() == hex_value.lower()
    assert (color.red, color.green, color.blue) == CSSColor.hex_to_rgb(hex_value)


@pytest.mark.parametrize("name,hex_value", unique_hex_cases())
def test_csscolor_from_rgb_roundtrip(name: str, hex_value: str) -> None:
    """CSSColor.from_rgb should derive the same canonical name and hex."""
    red, green, blue = CSSColor.hex_to_rgb(hex_value)
    color = CSSColor.from_rgb(red, green, blue)
    assert color.name == name
    assert color.hex.lower() == hex_value.lower()
    assert (color.red, color.green, color.blue) == (red, green, blue)


def test_csscolors_exported_from_package() -> None:
    import rich_color_ext

    assert "CSSColors" in rich_color_ext.__all__
    assert rich_color_ext.CSSColors.__name__ == "CSSColors"


def test_csscolor_rich_repr_is_balanced() -> None:
    """The plain text of CSSColor.rich() has matched quotes (no stray ``''``)."""
    text = CSSColor.from_name("rebeccapurple").rich().plain
    assert text == "CSSColor<hex='#663399', rgb='rgb(102,51,153)', name='rebeccapurple'>"


def test_csscolor_bare_3digit_hex_is_rejected() -> None:
    """Like the parser patch, 3-digit hex needs the leading '#'."""
    assert CSSColor.hex_to_rgb("#abc") == (0xAA, 0xBB, 0xCC)
    with pytest.raises(ValueError):
        CSSColor.hex_to_rgb("abc")
    with pytest.raises(ValueError):
        CSSColor.from_hex("bad")
    assert CSSColor.hex_to_rgb("aabbcc") == (0xAA, 0xBB, 0xCC)


@pytest.mark.parametrize("value", ["0xabcd", "ab_cde", "+abcde", "#ggg", "#12345g"])
def test_csscolor_rejects_non_hex_characters(value: str) -> None:
    """Hex parsing is strict: no ``0x`` prefixes, signs or underscores."""
    with pytest.raises(ValueError):
        CSSColor.hex_to_rgb(value)


def test_csscolor_hex_setter_updates_rgb() -> None:
    """Changing ``hex`` keeps the RGB channels in sync."""
    color = CSSColor.from_name("red")
    color.hex = "#0000ff"
    assert (color.red, color.green, color.blue) == (0, 0, 255)


def test_csscolor_channel_setter_updates_hex() -> None:
    """Changing one channel recomputes ``hex``."""
    color = CSSColor.from_name("black")
    color.green = 0x80
    assert color.hex == "#008000"
    assert (color.red, color.green, color.blue) == (0, 0x80, 0)


def test_get_css_map_returns_independent_copy() -> None:
    """Mutating the returned map must not leak into later calls (or the parser)."""
    css_map = get_css_map()
    css_map["notacolor"] = "#123456"
    del css_map["rebeccapurple"]
    fresh = get_css_map()
    assert "notacolor" not in fresh
    assert fresh["rebeccapurple"] == "#663399"
