"""Unit tests for log content sanitization."""

from __future__ import annotations

from bot_events import _sanitize_log_content


def test_sanitize_empty_content() -> None:
    assert _sanitize_log_content("") == ""
    assert _sanitize_log_content(None) is None


def test_sanitize_redacts_discord_token() -> None:
    token = "M" + "A" * 23 + "." + "abcdef" + "." + "x" * 27
    result = _sanitize_log_content(f"leaked {token} here")
    assert token not in result
    assert "[REDACTED_TOKEN]" in result


def test_sanitize_truncates_long_content() -> None:
    long_text = "a" * 200
    result = _sanitize_log_content(long_text)
    assert result is not None
    assert len(result) <= 121
    assert result.endswith("…")
