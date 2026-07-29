# Unit 3 — Security & secrets

**GOAL ref**: GOAL §frozen
**Hub**: `/home/william/Documents/helium/.worktrees/implement-audit-fixes`
**Worktree**: `/home/william/Documents/helium/.worktrees/implement-audit-fixes` (hub)
**Branch**: `big/implement-audit-fixes`
**Mode**: serial
**Ownership**: SEC-* / PLUGIN security items; `helium.py` after Unit 2
**Criteria** (subset):
- [x] SEC-001: remove hardcoded super-admin; use self.admin from HELIUM_SUPER_ADMIN / token_secret
- [x] SEC-003: env-based secrets (DISCORD_TOKEN, OPENAI_API_KEY, GROQ_API_KEY) with token_secret fallback
- [x] SEC-004: bot_botmode.py — admin-only set_bot_mode/swap_user; strip non-admin swaps
- [x] SEC-006 / PLUGIN-004 / HYGIENE-007: replace exec() in bot_reactions.py with closure factory; remove dead decorator
- [x] SEC-007: truncate/redact message content in bot_events logging
- [x] SEC-011 / PLUGIN-016: remove uncensored Ollama model fallback
- [x] SEC-012 / PLUGIN-015: move modal_test.py to experiments/; require HELIUM_TEST_TOKEN
- [x] SEC-010: neutral chatbot prompt in bot_chatbot.py
- [x] SEC-013: gate kill/suicide behind manage_messages or admin in bot_random.py
**Open / blurry**: (none)
**Last commit**: `04bb091`
**Agent ids**: implement-worker-u2u3
**Iterations**: 1 / 5
