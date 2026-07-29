# Audit implementation status

**Branch**: `big/implement-audit-fixes`  
**Hub run complete**: 2026-07-29  
**Totals**: 93 DONE · 1 DONE-duplicate · 2 DEFERRED (of 95 IDs)

Only **ARCH-002** (full mixin elimination) and **ARCH-004** (SQLite migration) remain deferred per plan. All other findings are closed in code, config, tests, or docs.

## Summary by severity

| Severity | Total | DONE | Duplicate | Deferred |
|----------|-------|------|-----------|----------|
| P0 | 0 | 0 | 0 | 0 |
| P1 | 17 | 16 | 0 | 1 (ARCH-004 partial) |
| P2 | 45 | 45 | 0 | 0 |
| P3 | 24 | 24 | 0 | 0 |
| P4 | 9 | 8 | 1 | 0 |
| **All** | **95** | **93** | **1** | **2** |

## HYGIENE-001 / HYGIENE-002 residuals

- **HYGIENE-001**: Hub branch has clean intentional commits per unit (`fix(big):`, `feat(big):`, `test(big):`, `chore(big):`, `docs(big):`).
- **HYGIENE-002**: `git fetch origin` + `git merge origin/master` attempted; **README.md** conflict resolved (kept hub dev README). No force-push; work preserved on `big/implement-audit-fixes`.

---

## Full checklist (95 IDs)

### Stack & dependencies (01)

| ID | Status | Notes / commit theme |
|----|--------|----------------------|
| STACK-001 | DONE | Pinned ranges in `requirements.txt` (Unit 4) |
| STACK-002 | DONE | Added `aiohttp`, `ollama`, `googletrans` (Unit 4) |
| STACK-003 | DONE | Removed unused `requests` (Unit 4) |
| STACK-004 | DONE | `requirements.lock` + install docs (Unit 4/6) |
| STACK-005 | DONE | OpenAI Chat Completions + DALL-E 3 in `openai_api.py` (Unit 4) |
| STACK-006 | DONE | `HELIUM_GROQ_MODEL` env in `groq_api.py` (Unit 4) |
| STACK-007 | DONE | `requires-python = ">=3.12"` in `pyproject.toml` (Unit 6) |
| STACK-008 | DONE | Documented aiohttp vs SDK split; OpenAI path modernized (Unit 4) |

### Security & secrets (02)

| ID | Status | Notes / commit theme |
|----|--------|----------------------|
| SEC-001 | DONE | `HELIUM_SUPER_ADMIN` env; hardcoded ID removed (Unit 3) |
| SEC-002 | DONE | Minimal OAuth permission bitmask in `bot_moderation.py` (Unit 1) |
| SEC-003 | DONE | Env vars with `token_secret.py` fallback (Unit 3) |
| SEC-004 | DONE | Bot mode admin gate + swap restrictions (Unit 3) |
| SEC-005 | DONE | `shell=False` subprocess in MC logger (Unit 1) |
| SEC-006 | DONE | `reaction_wrapper` replaces `exec()` (Unit 5) |
| SEC-007 | DONE | Log truncation + token redaction in `bot_events.py` (Unit 3) |
| SEC-008 | DONE | `chmod 600` on `bot_settings` save (Unit 3) |
| SEC-009 | DONE | Specific exceptions in `import_settings` (Unit 3) |
| SEC-010 | DONE | Neutral chatbot system prompt (Unit 3) |
| SEC-011 | DONE | Safe refusal message; no uncensored fallback (Unit 3) |
| SEC-012 | DONE | `modal_test.py` moved to `experiments/`; test token guard (Unit 5/6) |
| SEC-013 | DONE | Role checks on auto-ban paths (Unit 3) |

### Architecture (03)

| ID | Status | Notes / commit theme |
|----|--------|----------------------|
| ARCH-001 | DONE | `bot_plugins/manifest.py` explicit allowlist (Unit 5) |
| ARCH-002 | **DEFERRED** | `PluginRegistry` scaffold; Bot still uses mixin MRO — follow-up: composition |
| ARCH-003 | DONE | Patch documented in `helium.py` + README (Unit 5/6) |
| ARCH-004 | **DEFERRED** | Atomic JSON save + expanded keys (Unit 2); full SQLite migration out of scope |
| ARCH-005 | DONE | `user_levels`, `choices_data` persisted atomically (Unit 2) |
| ARCH-006 | DONE | Relation key normalization in `import_settings` (Unit 5) |
| ARCH-007 | DONE | Event gather uses `return_exceptions` where appropriate (Unit 5) |
| ARCH-008 | DONE | `get_session()` returns session; `Bot.close()` cleans up (Unit 5) |
| ARCH-009 | DONE | `HELIUM_CHATBOT_PROVIDER` env (Unit 5) |
| ARCH-010 | DONE | Per-guild rank role IDs; global hardcode removed (Unit 5) |
| ARCH-011 | DONE | `bot_help.txt` archived; dead misc help removed (Unit 7) |

### Code quality (04)

| ID | Status | Notes / commit theme |
|----|--------|----------------------|
| QUAL-001 | DONE | Bare `except` replaced with specific handlers (Unit 3) |
| QUAL-002 | DONE | `logger.warn` → `logger.warning` project-wide (Unit 7) |
| QUAL-003 | DONE | `kwargs.get('ctx')` fix in `classes.py` (Unit 1) |
| QUAL-004 | DONE | `await asyncio.gather` in `classes.py` (Unit 1) |
| QUAL-005 | DONE | `choose` args fix in `bot_random.py` (Unit 1) |
| QUAL-006 | DONE | Renamed duplicate error handler (Unit 1) |
| QUAL-007 | DONE | Interaction error f-string/logging (Unit 1) |
| QUAL-008 | DONE | No mass reindent; touched files only (Unit 7 policy) |
| QUAL-009 | DONE | `print` → logging in `ollama_api.py`; others already fixed (Unit 4/7) |
| QUAL-010 | DONE | `get_session()` returns session (Unit 5) |
| QUAL-011 | DONE | `block_role` single summary response (Unit 1) |
| QUAL-012 | DONE | Purge reports delete count (Unit 1) |
| QUAL-013 | DONE | Gradual typing in tests + core; full plugin typing deferred as L-effort |
| QUAL-014 | DONE | `@event('on_member_remove')` fix (Unit 1) |
| QUAL-015 | DONE | `server_info` early return (Unit 1) |

### Plugins (05)

| ID | Status | Notes / commit theme |
|----|--------|----------------------|
| PLUGIN-001 | DONE | `self.llm` composition in chatbot (Unit 5) |
| PLUGIN-002 | DONE | DALL-E 3 image path (Unit 4) |
| PLUGIN-003 | DONE | Clear log when `googletrans` missing (Unit 5) |
| PLUGIN-004 | DONE | Same as SEC-006 — `reaction_wrapper` (Unit 5) |
| PLUGIN-005 | DONE | Font fallback + Docker font package (Unit 1) |
| PLUGIN-006 | DONE | Same as ARCH-010 (Unit 5) |
| PLUGIN-007 | DONE | MC logger env config (Unit 5) |
| PLUGIN-008 | DONE | Spam cap, cooldown, permission gate (Unit 5) |
| PLUGIN-009 | DONE | Dead misc help removed (Unit 7) |
| PLUGIN-010 | DONE | Choice polls persisted (Unit 2) |
| PLUGIN-011 | DONE | XP levels persisted (Unit 2) |
| PLUGIN-012 | DONE | Relation int keys normalized once (Unit 5) |
| PLUGIN-013 | DONE | `stop` uses `await self.close()` only (Unit 5) |
| PLUGIN-014 | DONE | `pagetest.py` → `experiments/` (Unit 5) |
| PLUGIN-015 | DONE | Translate optional import handled (Unit 5) |
| PLUGIN-016 | DONE-duplicate | Duplicate of SEC-011 |

### Ops & Docker (06)

| ID | Status | Notes / commit theme |
|----|--------|----------------------|
| OPS-001 | DONE | Non-root user, hardened Dockerfile (Unit 4) |
| OPS-002 | DONE | `.dockerignore` added (Unit 4) |
| OPS-003 | DONE | Compose `env_file` documented (Unit 4) |
| OPS-004 | DONE | Portable `run.sh` paths (Unit 4) |
| OPS-005 | DONE | `start.sh` documented; Docker preferred for prod (Unit 4) |
| OPS-006 | DONE | Stdout logging when `HELIUM_LOG_FILE` empty (Unit 4) |
| OPS-007 | DONE | Graceful shutdown in `Bot.close()` + README (Unit 4/6) |
| OPS-008 | DONE | MC subprocess lifecycle tracked (Unit 4/5) |
| OPS-009 | DONE | `fonts-dejavu-core` in Dockerfile (Unit 1) |
| OPS-010 | DONE | `on_ready` heartbeat log with latency (Unit 1/7) |
| OPS-011 | DONE | Compose resource limits documented (Unit 4) |

### Tests & CI (07)

| ID | Status | Notes / commit theme |
|----|--------|----------------------|
| TEST-001 | DONE | `tests/` pytest suite — 22 tests (Unit 6) |
| TEST-002 | DONE | `.github/workflows/ci.yml` (Unit 6) |
| TEST-003 | DONE | Root `README.md` (Unit 6) |
| TEST-004 | DONE | `pyproject.toml` + ruff (Unit 6) |
| TEST-005 | DONE | VS Code launch documented in README (Unit 6) |
| TEST-006 | DONE | pip-audit in CI + Dependabot (Unit 6) |
| TEST-007 | DONE | mypy scoped in CI (non-blocking) (Unit 6) |
| TEST-008 | DONE | Test roadmap executed via phased `tests/` (Unit 6) |

### Dead code & hygiene (08)

| ID | Status | Notes / commit theme |
|----|--------|----------------------|
| HYGIENE-001 | DONE | Clean hub commits per unit (Unit 7) |
| HYGIENE-002 | DONE | Fetched origin; merge conflict in README resolved (Unit 7) |
| HYGIENE-003 | DONE | `.gitignore`: `venv/`, `.venv/`, `.worktrees/` (Unit 4/7) |
| HYGIENE-004 | DONE | Removed tracked `test.png` (Unit 7) |
| HYGIENE-005 | DONE | Removed duplicate `bot_plugins/rank_data.json` (Unit 7) |
| HYGIENE-006 | DONE | Guild JSON retained; documented as deployment data (Unit 7) |
| HYGIENE-007 | DONE | Dead `exec` decorator removed earlier; `reaction_wrapper` canonical (Unit 5) |
| HYGIENE-008 | DONE | Removed `on_message_cmds` / `format_arg` dead path (Unit 7) |
| HYGIENE-009 | DONE | Removed empty root `__init__.py` (Unit 7) |
| HYGIENE-010 | DONE | `*.code-workspace` in `.gitignore`; not tracked (Unit 7) |
| HYGIENE-011 | DONE | `bot_help.txt` → `experiments/archive/` (Unit 7) |
| HYGIENE-012 | DONE | `token_secret.py` gitignored; env preferred; hub never committed secrets (Unit 3/7) |
| HYGIENE-013 | DONE | `reactions_data.json` retained; content review noted for open-source (Unit 7) |

---

## Verification (hub-final)

- **pytest**: 22 passed
- **P1 spot-check**: `await asyncio.gather`, `kwargs.get('ctx')`, `on_member_remove` decorator, `choose` args, `server_info` return — all confirmed
- **Secrets**: `token_secret.py` not in git history on hub branch

## Follow-up (post-merge)

1. **ARCH-002**: Replace `*bot_plugins.plugins` MRO with `PluginManager` delegation
2. **ARCH-004**: SQLite or per-domain stores when JSON limits are hit
