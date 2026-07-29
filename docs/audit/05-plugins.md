# 05 — Plugins Deep-Dive

**Scope**: Each `bot_plugins/bot_*.py` module, API wrappers, experimental scripts, and plugin-specific debt.

**Plugin load order**: Determined by filesystem order in `bot_plugins/__init__.py` (non-deterministic across OS).

---

## Plugin inventory

| Module | Doc tag | Admin | Events | Notes |
|--------|---------|-------|--------|-------|
| `bot_admin.py` | Admin | partial | — | Guild introspection |
| `bot_botmode.py` | bot | — | on_message | Webhook impersonation |
| `bot_chatbot.py` | chatbot | partial | on_message | LLM replies |
| `bot_choice.py` | choice | partial | reactions | Polls via reactions |
| `bot_help.py` | test_help | — | — | Paginated help |
| `bot_image_generator.py` | imggen | — | — | DALL-E legacy |
| `bot_levels.py` | levels | yes | on_message | XP (not persisted) |
| `bot_mc_logger.py` | mc | yes | on_message, on_ready | MC bridge |
| `bot_misc.py` | misc | partial | — | Parrot, spam, ping |
| `bot_moderation.py` | moderation | partial | — | Ban, purge, nick |
| `bot_random.py` | rand | — | — | Fight, dice, kill |
| `bot_ranks.py` | role | — | — | MC-themed ranks |
| `bot_reactions.py` | react | — | — | JSON-driven reactions |
| `bot_relations.py` | rels | — | — | Marry/adopt |
| `bot_translate.py` | trans | — | — | googletrans optional |

**Not loaded as plugins**: `openai_api.py`, `groq_api.py`, `ollama_api.py`, `bot_ranks_data.py`, `pagetest.py`, `bot_reactions_data.py` (if exists).

---

## Findings

### PLUGIN-001 — `bot_chatbot`: provider inheritance merges LLM into plugin MRO
- **Severity**: P2
- **Area**: Plugins / chatbot
- **Location**: `bot_plugins/bot_chatbot.py:26`
- **Issue**: `class Chatbot(MANAGER)` inherits Groq/OpenAI/Ollama API class directly into bot MRO.
- **Why it matters**: API methods (`completion`, `api_request`) appear on Bot instance; tight coupling; hard to mock.
- **Recommended fix**: Hold provider as `self.llm` instance attribute set in `initialize()`.
- **Effort**: M

### PLUGIN-002 — `bot_image_generator`: depends on broken OpenAI image API
- **Severity**: P1
- **Area**: Plugins / imggen
- **Location**: `bot_plugins/bot_image_generator.py`; `bot_plugins/openai_api.py:108-167`
- **Issue**: Plugin inherits OpenAI wrapper using deprecated endpoints; prints raw API responses.
- **Why it matters**: Feature likely non-functional for new OpenAI accounts; costs if it works.
- **Recommended fix**: Migrate to DALL-E 3 or disable plugin until migrated; gate behind admin command.
- **Effort**: M

### PLUGIN-003 — `bot_translate`: optional import leaves empty plugin slot
- **Severity**: P3
- **Area**: Plugins / translate
- **Location**: `bot_plugins/bot_translate.py:53-54`
- **Issue**: If `googletrans` missing, `module_class` never defined — plugin skipped silently at import.
- **Why it matters**: `requirements.txt` doesn't list googletrans; deploy without dep = feature vanishes with only log at import.
- **Recommended fix**: Document optional dep; or use maintained `deep-translator`; fail loudly at startup if translate enabled.
- **Effort**: S

### PLUGIN-004 — `bot_reactions`: `exec()` dynamic command factory
- **Severity**: P2
- **Area**: Plugins / react
- **Location**: `bot_plugins/bot_reactions.py:98-122`
- **Issue**: Builds async functions from `reactions_data.json` via string template + `exec`.
- **Why it matters**: Security and maintainability (see SEC-006); dead broken decorator at top of file (lines 14-40) references undefined `ctx`, `target`.
- **Recommended fix**: Remove dead decorator; single handler `async def react_cmd(ctx, target, reaction_id)`.
- **Effort**: M

### PLUGIN-005 — `bot_ranks`: missing font file breaks image generation
- **Severity**: P1
- **Area**: Plugins / ranks
- **Location**: `bot_plugins/bot_ranks.py:140` (`fontname = "comicbd.ttf"`)
- **Issue**: Rank image generation expects `comicbd.ttf` in working directory; file not present in repository.
- **Why it matters**: `.roles` / rank list command fails at PIL font load on clean deploy.
- **Recommended fix**: Bundle font in `bot_plugins/ranks/fonts/` with path via `__file__`; fallback to Pillow default font.
- **Effort**: S

### PLUGIN-006 — `bot_ranks`: hardcoded Discord role ID table
- **Severity**: P2
- **Area**: Plugins / ranks
- **Location**: `bot_plugins/bot_ranks.py:32-62`
- **Issue**: 29-level mapping to specific role IDs from one guild deployment.
- **Why it matters**: Wrong roles updated on other guilds; register_roles may conflict.
- **Recommended fix**: Per-guild config only in `ranks/guilds/{guild_id}.json`.
- **Effort**: M

### PLUGIN-007 — `bot_mc_logger`: hardcoded MC server and desktop script path
- **Severity**: P2
- **Area**: Plugins / mc
- **Location**: `start_mc_logger.sh:1`; `bot_plugins/bot_mc_logger.py:27`
- **Issue**: Shell script points to `~/Desktop/discord/bot_discord_logger.py` and `renegade.exaroton.me:12172`; socket on `localhost:14444`.
- **Why it matters**: Non-portable; breaks on any other machine; subprocess won't find logger on server deploy.
- **Recommended fix**: Config file for MC host, script path, socket port; document optional plugin.
- **Effort**: M

### PLUGIN-008 — `bot_misc`: spam command lacks rate limits
- **Severity**: P2
- **Area**: Plugins / misc
- **Location**: `bot_plugins/bot_misc.py:99-149`
- **Issue**: `.spam` allows arbitrary amount with 1s default delay; no max cap; can flood channel and hit Discord rate limits.
- **Why it matters**: Abuse vector; bot ban risk from Discord API.
- **Recommended fix**: Cap `amount` (e.g. 20); require manage messages; cooldown per user.
- **Effort**: S

### PLUGIN-009 — `bot_misc`: duplicate help implementation disabled but present
- **Severity**: P4
- **Area**: Plugins / misc
- **Location**: `bot_plugins/bot_misc.py:201-290`
- **Issue**: Full help embed builder still in misc while `bot_help` provides paginated help; `help` removed from txt_cmds but method remains.
- **Why it matters**: Dead code confusion.
- **Recommended fix**: Delete unused help method from misc.
- **Effort**: S

### PLUGIN-010 — `bot_choice`: poll state only in memory
- **Severity**: P1
- **Area**: Plugins / choice
- **Location**: `bot_plugins/bot_choice.py:25-26,82`
- **Issue**: `choices_data` dict keyed by message ID; lost on restart (see ARCH-005).
- **Why it matters**: Active votes become orphaned messages with no handler.
- **Recommended fix**: Persist choices to JSON or DB; reload on startup and re-register reaction handlers.
- **Effort**: M

### PLUGIN-011 — `bot_levels`: XP not persisted
- **Severity**: P1
- **Area**: Plugins / levels
- **Location**: `bot_plugins/bot_levels.py:30-50`
- **Issue**: `user_levels` dict updated on every message; never saved.
- **Why it matters**: Feature useless across restarts.
- **Recommended fix**: Add to `save_settings` or separate XP store per guild.
- **Effort**: M

### PLUGIN-012 — `bot_relations`: JSON int-key coercion on every marry call
- **Severity**: P3
- **Area**: Plugins / rels
- **Location**: `bot_plugins/bot_relations.py:55-56,219`
- **Issue**: Rebuilds dict with `int(k)` keys on each marry invocation.
- **Why it matters**: O(n) overhead; indicates JSON serialization loses int keys (should fix at save/load).
- **Recommended fix**: Normalize keys in `import_settings` / `save_settings` once.
- **Effort**: S

### PLUGIN-013 — `bot_moderation`: `stop` calls `exit()` after `close()`
- **Severity**: P2
- **Area**: Plugins / moderation
- **Location**: `bot_plugins/bot_moderation.py:511-519`
- **Issue**: `await self.close()` then bare `exit()` — bypasses cleanup handlers ordering; `atexit` may still run.
- **Why it matters**: Unclean shutdown in Docker (SIGTERM vs exit); may not flush logs.
- **Recommended fix**: Rely on bot close + sys exit only from main; use `os._exit` only if intentional.
- **Effort**: S

### PLUGIN-014 — `pagetest.py`: standalone pages demo not integrated
- **Severity**: P4
- **Area**: Experimental
- **Location**: `bot_plugins/pagetest.py` (294 lines)
- **Issue**: Full SlashCommandGroup demo for `ext.pages`; no `module_class`; not loaded as plugin.
- **Why it matters**: Dead weight in plugin folder; confuses auto-import scan.
- **Recommended fix**: Move to `scripts/pagetest_demo.py` or delete if help plugin covers needs.
- **Effort**: S

### PLUGIN-015 — `modal_test.py`: root-level experimental bot
- **Severity**: P3
- **Area**: Experimental
- **Location**: `modal_test.py`
- **Issue**: Separate Bot subclass with modal/button demos; runs production token; hardcoded guild ID.
- **Why it matters**: Not part of main bot but shares secrets import pattern (SEC-012).
- **Recommended fix**: Relocate to dev scripts with test token only.
- **Effort**: S

### PLUGIN-016 — `ollama_api`: uncensored model fallback
- **Severity**: P2
- **Area**: Plugins / chatbot
- **Location**: `bot_plugins/ollama_api.py:13,41-45`
- **Issue**: `BAD_MODEL = 'wizard-vicuna-uncensored'` used when primary model refuses.
- **Why it matters**: Policy/safety bypass for chatbot channels (SEC-011).
- **Recommended fix**: Remove fallback; return canned refusal message.
- **Effort**: S

---

## Summary

| Severity | Count |
|----------|-------|
| P0 | 0 |
| P1 | 4 |
| P2 | 7 |
| P3 | 2 |
| P4 | 2 |

**Critical plugin fixes**: font file (PLUGIN-005), choose bug in random (QUAL-005), persist choice/levels (PLUGIN-010, PLUGIN-011).
