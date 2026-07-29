# 03 — Architecture

**Scope**: Bot bootstrap, plugin system, event pipeline, persistence, context bridging, coupling between core and plugins.

---

## Findings

### ARCH-001 — Plugin auto-discovery loads every `bot_*.py` in package directory
- **Severity**: P2
- **Area**: Plugin system
- **Location**: `bot_plugins/__init__.py:6-23`
- **Issue**: `import_plugins()` scans directory and imports any `*.py` except `__` prefix; registers class if `module_class` exists. Non-plugin modules (`openai_api.py`, `groq_api.py`, `ollama_api.py`, `bot_ranks_data.py`) are imported but skipped without `module_class`.
- **Why it matters**: Side effects on import; accidental addition of `module_class` to a helper file auto-registers plugin; no explicit plugin manifest.
- **Recommended fix**: Explicit plugin registry list or `plugins.toml`; lazy import only enabled plugins.
- **Effort**: M

### ARCH-002 — Bot class uses multiple inheritance mixin pattern
- **Severity**: P2
- **Area**: Core design
- **Location**: `helium.py:44`; `bot_events.py:58`
- **Issue**: `class Bot(bridge.Bot, bot_events.Bot_Events, *bot_plugins.plugins)` merges ~18 plugin classes into one instance. `load_plugins()` also calls `p.initialize(self)` on each plugin class.
- **Why it matters**: Method resolution order (MRO) complexity; namespace collisions; hard to test plugins in isolation; `initialize` called twice per plugin (once at class composition, once in `load_plugins`).
- **Recommended fix**: Composition over inheritance: `PluginManager` holding plugin instances; single `Bot` delegates to plugins.
- **Effort**: L

### ARCH-003 — Monkey-patch of py-cord `SlashCommand._check_required_params`
- **Severity**: P2
- **Area**: Framework integration
- **Location**: `helium.py:16-36`
- **Issue**: Global patch replaces py-cord internal method to fix parameter validation for commands without `self` in bridge context.
- **Why it matters**: Fragile across py-cord upgrades; affects all slash commands in process; hard to discover for new contributors.
- **Recommended fix**: Upstream fix or wrapper command registration; document patch version lock; add integration test for slash registration.
- **Effort**: M

### ARCH-004 — JSON file (`bot_settings`) as primary persistence layer
- **Severity**: P1
- **Area**: Persistence
- **Location**: `helium.py:48-49`, `255-288`; plugins using `hasattr` defaults
- **Issue**: Runtime state (bans, marriages, parrot list, bot mode channels, chat channels, MC log channel) saved to single JSON blob on exit via `atexit` and context manager.
- **Why it matters**: No atomic writes (crash mid-save corrupts file); no concurrent access safety; limited query ability; keys list is manual — easy to forget new state fields.
- **Recommended fix**: SQLite or JSON-per-domain files with atomic rename; autosave timer; extend `save_settings` keys deliberately.
- **Effort**: L

### ARCH-005 — `user_levels` and `choices_data` not persisted
- **Severity**: P1
- **Area**: Data loss
- **Location**: `bot_plugins/bot_levels.py:30-31`; `bot_plugins/bot_choice.py:25-26`; `helium.py:269-281` (`save_settings` keys)
- **Issue**: XP levels and reaction-choice polls live only in memory. `save_settings` does not include `user_levels`, `choices_data`, `swaped_users`, or `spam_stop_ids`.
- **Why it matters**: Restart wipes progression and active polls; users lose XP and vote data silently.
- **Recommended fix**: Add fields to persistence layer or separate store; document ephemeral vs persistent features.
- **Effort**: M

### ARCH-006 — Custom bridge context layer (`classes.py`)
- **Severity**: P2
- **Area**: Context abstraction
- **Location**: `classes.py`; `helium.py:181-185`
- **Issue**: `CustomBridgeExtContext` / `CustomBridgeApplicationContext` add `replace`, `hidden`; `CustomContext` mimics application context for legacy path; `custom_check` decorator duplicates `commands.check`.
- **Why it matters**: Additional layer to maintain; bugs in `custom_check` (see QUAL-003) break permission checks silently.
- **Recommended fix**: Consolidate on bridge contexts; fix decorator; add tests for respond/replace/hidden paths.
- **Effort**: M

### ARCH-007 — Event fan-out via decorator wrapper and plugin `events` dict
- **Severity**: P3
- **Area**: Events
- **Location**: `bot_events.py:16-55`; `helium.py:170-175`
- **Issue**: Core events (`on_message`, `on_ready`, etc.) wrapped with `@event` decorator that gathers plugin callbacks from `self.events` registry populated during `load_plugins`.
- **Why it matters**: Ordering non-deterministic; all handlers run even if one fails unless gather propagates; duplicate event names possible across plugins.
- **Recommended fix**: Explicit event bus with error isolation; document handler order; use `return_exceptions=True` where appropriate.
- **Effort**: M

### ARCH-008 — Shared aiohttp session lifecycle incomplete
- **Severity**: P2
- **Area**: Resource management
- **Location**: `helium.py:247-253`; `bot_events.py:64-72`
- **Issue**: `get_session()` creates `aiohttp.ClientSession` on connect/ready but method never returns session; callers use `self.session` directly in `openai_api.py`.
- **Why it matters**: Confusing API; risk of session leak if close path missed; no connector limits or timeout config.
- **Recommended fix**: Return session from `get_session()`; use async context manager on bot shutdown; configure timeouts.
- **Effort**: S

### ARCH-009 — Chatbot provider switch via module-level constant
- **Severity**: P2
- **Area**: Configuration
- **Location**: `bot_plugins/bot_chatbot.py:1-10`
- **Issue**: `CHATBOT = "Groq"` hardcoded at import time; changing provider requires code edit and different deps.
- **Why it matters**: Cannot run Groq in prod and Ollama locally without branch divergence; import side effects choose provider class.
- **Recommended fix**: Env var `HELIUM_CHATBOT_PROVIDER`; lazy provider factory in `initialize()`.
- **Effort**: S

### ARCH-010 — Rank system mixes global hardcoded role IDs with per-guild JSON
- **Severity**: P2
- **Area**: Domain model
- **Location**: `bot_plugins/bot_ranks.py:31-62`; `bot_plugins/bot_ranks_data.py:54-74`
- **Issue**: `ranks_ids` dict maps levels to Discord role IDs for one deployment; per-guild rank definitions in `bot_plugins/ranks/guilds/*.json` and global `rank_data.json`.
- **Why it matters**: Hardcoded IDs break on other guilds; dual sources of truth for rank metadata vs Discord role linkage.
- **Recommended fix**: Store role IDs only in per-guild JSON; remove global `ranks_ids` table or generate from guild config.
- **Effort**: M

### ARCH-011 — `bot_help.txt` superseded by paginated help plugin
- **Severity**: P4
- **Area**: Documentation drift
- **Location**: `bot_plugins/bot_help.py`; `bot_plugins/bot_help.txt` (13 KB untracked); `bot_plugins/bot_misc.py:207-290` (disabled duplicate help)
- **Issue**: Live help uses `ext.pages` paginator; static `bot_help.txt` and misc `help` command remain in tree.
- **Why it matters**: Contributors may edit wrong help source; stale command list.
- **Recommended fix**: Delete or auto-generate `bot_help.txt` from plugin metadata; remove dead help from misc.
- **Effort**: S

---

## Summary

| Severity | Count |
|----------|-------|
| P0 | 0 |
| P1 | 2 |
| P2 | 7 |
| P3 | 1 |
| P4 | 1 |

**Top actions**: Persist levels/choices (ARCH-005), improve settings persistence (ARCH-004), reduce mixin complexity long-term (ARCH-002).
