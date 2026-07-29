"""Smoke tests: imports and plugin manifest without a Discord token."""

from __future__ import annotations

import importlib

import pytest

from bot_plugins.manifest import EXCLUDED_MODULES, PRODUCTION_PLUGINS, load_production_plugins


def test_import_core_modules() -> None:
    importlib.import_module("classes")
    importlib.import_module("bot_events")
    importlib.import_module("log_formatter")
    importlib.import_module("bot_plugins.manifest")


def test_production_plugin_allowlist_count() -> None:
    assert len(PRODUCTION_PLUGINS) == 15


def test_excluded_modules_not_in_allowlist() -> None:
    overlap = set(PRODUCTION_PLUGINS) & EXCLUDED_MODULES
    assert overlap == set()


def test_load_production_plugins_collects_module_classes() -> None:
    loaded = load_production_plugins("bot_plugins")
    # Some plugins may be skipped when optional API keys are absent.
    assert len(loaded) >= 10
    assert all(hasattr(cls, "initialize") for cls in loaded)


def test_bot_plugins_package_exports_plugins_list() -> None:
    import bot_plugins

    assert isinstance(bot_plugins.plugins, list)
    assert len(bot_plugins.plugins) >= 10


@pytest.mark.filterwarnings("ignore::DeprecationWarning")
def test_helium_module_imports_without_token(monkeypatch: pytest.MonkeyPatch) -> None:
    """Importing helium applies the SlashCommand patch and loads plugins."""
    monkeypatch.delenv("DISCORD_TOKEN", raising=False)
    import discord

    import helium  # noqa: F401

    assert hasattr(discord.commands.SlashCommand, "_check_required_params")
