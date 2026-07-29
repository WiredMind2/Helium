"""Pytest configuration — no live Discord/API credentials required."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# googletrans is installed --no-deps and breaks on modern httpcore; stub for CI/tests.
if "googletrans" not in sys.modules:
    import types

    _gt = types.ModuleType("googletrans")
    _gt.Translator = object  # type: ignore[attr-defined]
    _gt.LANGUAGES = {}  # type: ignore[attr-defined]
    sys.modules["googletrans"] = _gt


@pytest.fixture(autouse=True)
def _clear_secrets_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Ensure tests never read real tokens from the environment."""
    monkeypatch.delenv("DISCORD_TOKEN", raising=False)
    monkeypatch.delenv("HELIUM_TEST_TOKEN", raising=False)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("CHAT_GPT_API_KEY", raising=False)
    monkeypatch.setenv("HELIUM_SUPER_ADMIN", "0")
    monkeypatch.setenv("HELIUM_LOG_FILE", "")
