"""Explicit production plugin allowlist (ARCH-001).

Non-plugin modules (API wrappers, data files, experiments) are excluded.
Plugin load order is stable and defined here instead of filesystem order.
"""

from __future__ import annotations

import importlib
import logging
from typing import Iterable, List, Type

logger = logging.getLogger('helium_logger')

# Production plugins loaded into the Bot MRO. Order is intentional but not critical
# while mixin composition remains (ARCH-002 follow-up: composition via PluginRegistry).
PRODUCTION_PLUGINS: tuple[str, ...] = (
    'bot_admin',
    'bot_botmode',
    'bot_chatbot',
    'bot_choice',
    'bot_help',
    'bot_image_generator',
    'bot_levels',
    'bot_mc_logger',
    'bot_misc',
    'bot_moderation',
    'bot_random',
    'bot_ranks',
    'bot_reactions',
    'bot_relations',
    'bot_translate',
)

# Never auto-load these from the plugin package (helpers, demos, experiments).
EXCLUDED_MODULES: frozenset[str] = frozenset({
    'pagetest',
    'openai_api',
    'groq_api',
    'ollama_api',
    'bot_ranks_data',
    'bot_reactions_data',
    'manifest',
})


class PluginRegistry:
    """Scaffold for future composition-based plugin loading (ARCH-002).

    Today the Bot class still inherits plugin mixins; this registry records which
    plugin classes were loaded from the manifest so a later refactor can attach
    plugin instances without changing the allowlist.
    """

    def __init__(self) -> None:
        self._plugins: List[Type] = []

    def register(self, plugin_class: Type) -> Type:
        self._plugins.append(plugin_class)
        return plugin_class

    @property
    def plugins(self) -> List[Type]:
        return list(self._plugins)

    def clear(self) -> None:
        self._plugins.clear()


def load_production_plugins(
    package: str,
    *,
    allowlist: Iterable[str] = PRODUCTION_PLUGINS,
    registry: PluginRegistry | None = None,
) -> list:
    """Import allowlisted plugin modules and collect their ``module_class`` values."""
    if package is None:
        return []

    loaded: list = []
    reg = registry or PluginRegistry()

    for module_name in allowlist:
        if module_name in EXCLUDED_MODULES:
            continue
        try:
            module = importlib.import_module(f'.{module_name}', package=package)
        except ImportError as exc:
            logger.warning('Failed to import plugin module %s: %s', module_name, exc)
            continue

        plugin_class = getattr(module, 'module_class', None)
        if plugin_class is None:
            logger.info(
                'Plugin module %s has no module_class (optional dependency missing?)',
                module_name,
            )
            continue

        reg.register(plugin_class)
        loaded.append(plugin_class)

    return loaded
