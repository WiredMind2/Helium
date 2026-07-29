"""Unit tests for prefix command argument splitting."""

from __future__ import annotations

from bot_events import Bot_Events


def _split(txt: str, sep: str = " ") -> list[str]:
    return Bot_Events.smart_split(Bot_Events.__new__(Bot_Events), txt, sep)


def test_smart_split_simple_words() -> None:
    assert _split("pasta pizza salad") == ["pasta", "pizza", "salad"]


def test_smart_split_quoted_phrase() -> None:
    assert _split('choose "ice cream" cake') == ["choose", "ice cream", "cake"]


def test_smart_split_choose_style_args() -> None:
    """Mirrors .choose command input: space-separated options."""
    assert _split("pasta pizza") == ["pasta", "pizza"]
    assert len(_split("onlyone")) == 1
