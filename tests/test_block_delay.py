"""Unit tests for moderation block delay parsing."""

from __future__ import annotations

from unittest.mock import patch

from bot_plugins.bot_moderation import Moderation


def _parser() -> Moderation:
    return Moderation.__new__(Moderation)


@patch("bot_plugins.bot_moderation.time.time", return_value=1_000_000.0)
def test_get_block_delay_seconds(_mock_time: object) -> None:
    amount, unit, length = _parser().get_block_delay("30sec")
    assert amount == 30
    assert unit == "second"
    assert length == 1_000_030.0


@patch("bot_plugins.bot_moderation.time.time", return_value=1_000_000.0)
def test_get_block_delay_hours_shorthand(_mock_time: object) -> None:
    amount, unit, length = _parser().get_block_delay("2h")
    assert amount == 2
    assert unit == "hour"
    assert length == 1_000_000.0 + 2 * 60 * 60


@patch("bot_plugins.bot_moderation.time.time", return_value=1_000_000.0)
def test_get_block_delay_days(_mock_time: object) -> None:
    amount, unit, length = _parser().get_block_delay("5days")
    assert amount == 5
    assert unit == "day"
    assert length == 1_000_000.0 + 5 * 24 * 60 * 60


def test_get_block_delay_invalid_returns_none_triple() -> None:
    amount, unit, length = _parser().get_block_delay("not-a-delay")
    assert amount is None
    assert unit is None
    assert length is None


def test_get_block_delay_none_arg() -> None:
    amount, unit, length = _parser().get_block_delay(None)
    assert amount is None
    assert unit is None
    assert length is None
