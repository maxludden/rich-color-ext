"""Shared pytest fixtures.

Every test starts and ends with Rich's own ``Color.parse`` in place, so tests
never depend on the order they run in or on patches left behind by others.
"""

from collections.abc import Iterator
from typing import Any

import pytest
from rich.color import Color

# Captured before any test can install the patch.
_RICH_PARSE: Any = Color.__dict__["parse"]


@pytest.fixture(autouse=True)
def _restore_rich_parse() -> Iterator[None]:
    """Reset ``Color.parse`` to Rich's original before and after each test."""
    setattr(Color, "parse", _RICH_PARSE)
    yield
    setattr(Color, "parse", _RICH_PARSE)
