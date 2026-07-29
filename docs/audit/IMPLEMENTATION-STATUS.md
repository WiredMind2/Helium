# Audit implementation status

Tracks pragmatic closures from the prioritized backlog during the `big/implement-audit-fixes` hub run.

## Unit 5 — Plugins & architecture

| ID | Status | Notes |
|----|--------|-------|
| ARCH-001 | Done | `bot_plugins/manifest.py` explicit allowlist; stable load order |
| ARCH-002 | Partial | `PluginRegistry` scaffold; Bot still uses mixin MRO — **follow-up**: replace `*bot_plugins.plugins` inheritance with `PluginManager` composition |
| ARCH-003 | Done | SlashCommand patch documented in `helium.py`; README note deferred to Unit 6 |
| ARCH-006 | Partial | Context helpers unchanged; relation key normalization moved to `import_settings` |
| ARCH-008 | Done | `get_session()` returns session; `Bot.close()` closes session + MC logger |
| ARCH-009 | Done | `HELIUM_CHATBOT_PROVIDER` env; chatbot uses `self.llm` composition |
| ARCH-010 | Done | Rank role IDs from per-guild JSON; global hardcode removed |
| PLUGIN-001 | Done | LLM provider held as `self.llm`, not MRO mixin |
| PLUGIN-003 | Done | Clear log when `googletrans` missing; no empty plugin slot |
| PLUGIN-006 | Done | Same as ARCH-010 |
| PLUGIN-007 | Done | `HELIUM_MC_SOCKET_HOST/PORT`, `HELIUM_MC_LOGGER_SCRIPT` env |
| PLUGIN-008 | Done | Spam capped at 20, cooldown, Manage Messages gate |
| PLUGIN-012 | Done | Relation dict int keys normalized once in `helium.import_settings` |
| PLUGIN-013 | Done | `stop` uses `await self.close()` only (no `exit()`) |
| PLUGIN-014 | Done | `pagetest.py` moved to `experiments/`; excluded from manifest |
| QUAL-010 | Done | `get_session()` returns the session object |

## Deferred (later units)

- **ARCH-002 full**: Eliminate mixin inheritance; delegate commands/events via registry
- **ARCH-003 README**: Document py-cord patch version lock (Unit 6)
- **ARCH-004/005**: SQLite / expanded persistence (partially addressed in Unit 2)
