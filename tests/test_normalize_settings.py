"""Unit tests for settings normalization (relation key coercion, choice IDs)."""

from __future__ import annotations

from helium import Bot


def _normalize(data: dict) -> dict:
    return Bot._normalize_settings(Bot.__new__(Bot), data)


def test_coerces_married_users_keys_and_values() -> None:
    data = {
        "married_users": {
            "111": ["222", 333],
            "444": 555,
        }
    }
    result = _normalize(data)
    assert result["married_users"] == {111: [222, 333], 444: 555}


def test_coerces_adopt_requests() -> None:
    data = {"adopt_requests": {"99": ["100"]}}
    result = _normalize(data)
    assert result["adopt_requests"] == {99: [100]}


def test_coerces_choices_data_message_ids() -> None:
    data = {
        "choices_data": {
            "12345": {
                "id": "12345",
                "guild": "1",
                "channel": "2",
                "title": "Poll",
                "description": "Pick one",
                "color": 255,
                "reactions": [{"emoji": "✅", "role": "99", "description": "Yes"}],
            }
        }
    }
    result = _normalize(data)
    choice = result["choices_data"][12345]
    assert choice["id"] == 12345
    assert choice["guild"] == 1
    assert choice["channel"] == 2
    assert choice["reactions"][0]["role"] == 99


def test_coerces_user_levels() -> None:
    data = {"user_levels": {"42": 100, "7": 3}}
    result = _normalize(data)
    assert result["user_levels"] == {42: 100, 7: 3}
