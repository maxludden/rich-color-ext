"""Tests for rich_color_ext.patch (install/uninstall and the patched Color.parse)."""

from concurrent.futures import ThreadPoolExecutor

import pytest
from rich.color import Color, ColorParseError, ColorType

from rich_color_ext.patch import (
    _ORIGINAL_PARSE_ATTR,
    _patched_parse,
    install,
    is_installed,
    uninstall,
)


def test_install_and_uninstall_toggle_is_installed() -> None:
    """install()/uninstall() flip is_installed() and are idempotent."""
    assert not is_installed()
    install()
    install()
    assert is_installed()
    uninstall()
    uninstall()
    assert not is_installed()


def test_parse_3digit_hex() -> None:
    """'#abc' expands to '#aabbcc'."""
    install()
    assert Color.parse("#ABC") == Color.parse("#AABBCC")


def test_parse_css_name() -> None:
    """CSS names Rich doesn't know resolve to their CSS hex."""
    install()
    assert Color.parse("aliceblue") == Color.parse("#f0f8ff")


def test_rich_names_keep_rich_behaviour() -> None:
    """Names Rich knows (ANSI) are parsed by Rich first, not remapped to CSS hex."""
    install()
    assert Color.parse("red").type is ColorType.STANDARD
    assert Color.parse("red").name == "red"
    assert Color.parse("#FF0000").name == "#ff0000"
    assert Color.parse("rebeccapurple").type is ColorType.TRUECOLOR


def test_bare_3digit_words_are_not_colors() -> None:
    """Bare hex-looking words must not parse; only '#'-prefixed 3-digit hex does."""
    install()
    for word in ("bad", "add", "09f", "#abcd"):
        with pytest.raises(ColorParseError):
            Color.parse(word)
    assert Color.parse("#09F") == Color.parse("#0099ff")


def test_parse_on_instance_after_install() -> None:
    """Regression: the patch must not bind the instance as the color argument."""
    install()
    assert Color.from_rgb(1, 2, 3).parse("#abc") == Color.parse("#aabbcc")


def test_uninstall_restores_original_classmethod() -> None:
    """Uninstall restores Rich's own classmethod, usable from instances too."""
    original = Color.__dict__["parse"]
    install()
    uninstall()
    assert Color.__dict__["parse"] is original
    assert Color.from_rgb(1, 2, 3).parse("red").name == "red"


def test_parse_is_cached() -> None:
    """The patched parser is memoised like Rich's."""
    _patched_parse.cache_clear()
    _patched_parse(Color, "#abc")
    _patched_parse(Color, "#abc")
    assert _patched_parse.cache_info().hits == 1


def test_concurrent_install_uninstall_is_consistent() -> None:
    """Hammering install/uninstall from threads never leaves a half-state."""

    def work(i: int) -> None:
        (install if i % 2 else uninstall)()

    with ThreadPoolExecutor(8) as pool:
        list(pool.map(work, range(200)))
    uninstall()
    assert not is_installed()
    assert Color.parse("red").name == "red"


def test_uninstall_leaves_foreign_patch_untouched() -> None:
    """A patch applied by someone else after install() survives uninstall()."""
    install()
    foreign = classmethod(lambda cls, color: cls.from_rgb(1, 2, 3))
    setattr(Color, "parse", foreign)
    uninstall()
    assert Color.__dict__["parse"] is foreign
    setattr(Color, "parse", _ORIGINAL_PARSE_ATTR)


def test_subclass_parse_returns_subclass() -> None:
    """MyColor.parse(...) returns a MyColor, as with Rich's own parser."""

    class MyColor(Color):
        pass

    install()
    for text in ("red", "#abc", "rebeccapurple"):
        assert type(MyColor.parse(text)) is MyColor
        assert type(Color.parse(text)) is Color
    assert type(Color.parse("red").parse("#abc")) is Color
