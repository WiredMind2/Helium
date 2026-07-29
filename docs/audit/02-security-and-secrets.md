# 02 — Security & Secrets

**Scope**: Credential handling, privilege model, impersonation surfaces, injection, logging of sensitive data, subprocess usage.

**Note**: This audit references `token_secret.py` by path only. Contents of that file are not reproduced here.

---

## Findings

### SEC-001 — Hardcoded global super-admin Discord user ID
- **Severity**: P1
- **Area**: Authorization
- **Location**: `helium.py:193-194`
- **Issue**: `is_admin()` returns `True` for a fixed user ID (`309008287888834571`) on every guild, bypassing guild permission checks.
- **Why it matters**: Permanent backdoor-style privilege; survives permission revokes on any server; ID is visible in source and audit logs.
- **Recommended fix**: Remove hardcoded ID; use `owner_id` from env/`token_secret.py` admin list only at startup; or Discord application `owner_id` via py-cord.
- **Effort**: S

### SEC-002 — Bot invite URL requests Administrator permission (`permissions=8`)
- **Severity**: P1
- **Area**: OAuth / onboarding
- **Location**: `bot_plugins/bot_moderation.py:441`
- **Issue**: `get_link` advertises OAuth URL with `permissions=8` (Administrator) for client ID `720860720509485088`.
- **Why it matters**: Users adding the bot grant full guild control. Principle of least privilege violated; increases blast radius if token is compromised.
- **Recommended fix**: Compute minimal permission bitmask from actual features (manage webhooks, manage messages, manage nicknames, etc.); use Discord permission calculator; document required perms in README.
- **Effort**: S

### SEC-003 — Secrets file pattern (`token_secret.py`) — good gitignore, risky deploy copies
- **Severity**: P2
- **Area**: Secrets management
- **Location**: `token_secret.py` (gitignored); `docker-compose.yml:8`; `helium.py:301`; `bot_plugins/openai_api.py:10`; `bot_plugins/groq_api.py:10`; `modal_test.py:80`
- **Issue**: Bot token, admin ID, and API keys live in a local Python module imported via `from token_secret import *`. `.gitignore` correctly excludes it, but Docker compose bind-mounts the file into the container.
- **Why it matters**: Pattern works for solo dev but encourages secrets on disk beside code; bind-mount path leaks into backups; `modal_test.py` also imports secrets for a standalone test bot.
- **Recommended fix**: Move to environment variables (`DISCORD_TOKEN`, `GROQ_API_KEY`, etc.) with `.env` excluded from git; Docker secrets or env_file; never mount secret file read-only in shared images.
- **Effort**: M

### SEC-004 — Bot mode enables webhook-based user impersonation
- **Severity**: P1
- **Area**: Abuse surface
- **Location**: `bot_plugins/bot_botmode.py:104-145`; `helium.py:214-245`
- **Issue**: In bot mode, user messages are deleted and re-sent via webhook with arbitrary `username` and `avatar_url`, including swap-user feature (`swaped_users`).
- **Why it matters**: Any user in bot-mode channel can impersonate others visually (Discord shows webhook name/avatar). Combined with weak permission checks, enables harassment/phishing inside guilds.
- **Recommended fix**: Restrict bot mode to admins; add audit log entries; disable swap-user for non-admins; consider Discord's identity constraints (webhook impersonation is intentional but needs guardrails).
- **Effort**: M

### SEC-005 — `subprocess.run(..., shell=True)` with constructed command string
- **Severity**: P1
- **Area**: Command execution
- **Location**: `bot_plugins/bot_mc_logger.py:149-153`
- **Issue**: `remote_process` builds `cmd_file_path + ' ' + webhook` and runs via `shell=True`. Webhook URL comes from Discord API (generally trusted) but injection is possible if URL parsing breaks.
- **Why it matters**: Shell metacharacters in webhook URL or path could execute arbitrary commands on host running the bot.
- **Recommended fix**: Use `subprocess.run([cmd_file_path, webhook], shell=False)`; validate webhook URL scheme/host; avoid concatenating into shell string.
- **Effort**: S

### SEC-006 — Dynamic `exec()` for reaction command registration
- **Severity**: P2
- **Area**: Code injection surface
- **Location**: `bot_plugins/bot_reactions.py:99-117`
- **Issue**: Reaction commands are created by formatting Python source from JSON metadata and `exec(func_temp)`.
- **Why it matters**: If `reactions_data.json` is ever editable via command or compromised on disk, attacker-controlled strings could execute code at import time. Currently JSON is static/committed.
- **Recommended fix**: Replace `exec` with a single generic command handler keyed by reaction name; keep data in JSON without code generation.
- **Effort**: M

### SEC-007 — Full message content logged (including DMs)
- **Severity**: P2
- **Area**: Privacy / data retention
- **Location**: `bot_events.py:186-195`; `log_formatter.py:57-73`
- **Issue**: All non-bot messages log full `msg.content` to stdout and rotating `logs/helium.log` (5 MB × 7 backups). DMs and guild channels treated similarly.
- **Why it matters**: PII, tokens pasted in chat, and private conversations accumulate on disk; log files may be less protected than `bot_settings`.
- **Recommended fix**: Redact or truncate content in production; separate DM logging policy; structured logging with retention limits; exclude sensitive channels.
- **Effort**: M

### SEC-008 — `bot_settings` JSON stores relational/moderation state without encryption
- **Severity**: P2
- **Area**: Data protection
- **Location**: `helium.py:255-288`; `bot_settings` (gitignored runtime file)
- **Issue**: Marriage graphs, ban lists, parrot lists, chat channel IDs persisted in plaintext JSON with default file permissions.
- **Why it matters**: File readable by other users on shared host; backup exposure; no integrity checks.
- **Recommended fix**: Restrict file permissions (`chmod 600`); consider SQLite with app-level access; document backup handling.
- **Effort**: S

### SEC-009 — Bare `except` swallows settings import failures
- **Severity**: P2
- **Area**: Error handling / availability
- **Location**: `helium.py:262-263`
- **Issue**: `import_settings()` uses bare `except:` on JSON parse/load errors, only logging generic error.
- **Why it matters**: Corrupt `bot_settings` may leave bot in partial state without clear failure; harder to detect tampering.
- **Recommended fix**: Catch `json.JSONDecodeError`, `OSError`; fail fast or restore backup on corruption.
- **Effort**: S

### SEC-010 — Chatbot prompt encourages targeted harassment
- **Severity**: P3
- **Area**: Policy / abuse
- **Location**: `bot_plugins/bot_chatbot.py:17-23`
- **Issue**: System prompt instructs bot to be "very mean" to users named 'dead' or 'deadkid'.
- **Why it matters**: Automated harassment against identifiable users; moderation/policy risk for hosted bot.
- **Recommended fix**: Remove targeted harassment from prompt; use neutral personality guidelines.
- **Effort**: S

### SEC-011 — Ollama fallback to uncensored model on refusal
- **Severity**: P2
- **Area**: Content safety
- **Location**: `bot_plugins/ollama_api.py:41-45`
- **Issue**: On refusal match, switches to `wizard-vicuna-uncensored` model.
- **Why it matters**: Bypasses safety refusals; may generate harmful content in Discord channels marked as chatbot zones.
- **Recommended fix**: Return safe fallback message instead of alternate model; configurable safety tier per channel.
- **Effort**: S

### SEC-012 — `modal_test.py` standalone bot with production token pattern
- **Severity**: P2
- **Area**: Secrets / test hygiene
- **Location**: `modal_test.py:80-81`
- **Issue**: Experimental modal UI test script imports from `token_secret` and runs `bot.run(helium)` with hardcoded `guild_ids=[724303646443044995]`.
- **Why it matters**: Easy accidental execution of test bot against production token; expands attack surface of secret file imports.
- **Recommended fix**: Move to `tests/` or `scripts/` with env-only test token; guard with `if os.environ.get("HELIUM_TEST_TOKEN")`.
- **Effort**: S

### SEC-013 — Moderation `kill`/`suicide` auto-ban without role checks
- **Severity**: P3
- **Area**: Authorization
- **Location**: `bot_plugins/bot_random.py:220-251`
- **Issue**: `.kill` and `.suicide` add entries to `banned_list` (message deletion mute) without checking if caller has moderation rights.
- **Why it matters**: Any user can mute another for 3 minutes via game commands; griefing vector.
- **Recommended fix**: Require manage messages permission or restrict to fun channels; cap frequency.
- **Effort**: S

---

## Summary

| Severity | Count |
|----------|-------|
| P0 | 0 |
| P1 | 4 |
| P2 | 7 |
| P3 | 2 |
| P4 | 0 |

**Top actions**: Reduce OAuth permissions (SEC-002), harden bot mode (SEC-004), fix shell=True (SEC-005), remove hardcoded super-admin (SEC-001).
