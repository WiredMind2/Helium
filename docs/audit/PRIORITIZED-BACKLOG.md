# Prioritized Backlog (P0–P2)

**Status**: Implementation complete on branch `big/implement-audit-fixes` (2026-07-29).  
See [IMPLEMENTATION-STATUS.md](./IMPLEMENTATION-STATUS.md) for the full 95-ID checklist.

**Totals**: 0 P0, 17 P1, 45 P2 — **all closed** except ARCH-004 SQLite (partial: atomic JSON done; full DB deferred).

---

## P0 — Critical

*(none identified)*

---

## P1 — High priority ✅ DONE

### Runtime bugs (fix first — small effort, user-visible)

| Priority | ID | Title | Status | Closure |
|----------|-----|-------|--------|---------|
| 1 | QUAL-004 | `await asyncio.gather` in `classes.py` replace/hidden | **DONE** | Unit 1 — `fix(big): Sprint A runtime bugs` |
| 2 | QUAL-005 | `bot_random.choose` undefined `args` NameError | **DONE** | Unit 1 |
| 3 | QUAL-003 | `custom_check` kwargs.get(ctx) bug | **DONE** | Unit 1 |
| 4 | QUAL-014 | `on_member_remove` wrong `@event` name | **DONE** | Unit 1 |
| 5 | QUAL-015 | `server_info` missing return after guild not found | **DONE** | Unit 1 |

### Data loss / persistence

| Priority | ID | Title | Status | Closure |
|----------|-----|-------|--------|---------|
| 6 | ARCH-005 | Persist `user_levels` and `choices_data` | **DONE** | Unit 2 — atomic JSON save |
| 7 | PLUGIN-010 | Reaction choice polls lost on restart | **DONE** | Unit 2 |
| 8 | PLUGIN-011 | XP levels lost on restart | **DONE** | Unit 2 |
| 9 | ARCH-004 | JSON settings: atomic save, expand keys, consider SQLite | **PARTIAL** | Atomic JSON + keys done (Unit 2); SQLite **deferred** |

### Security & abuse

| Priority | ID | Title | Status | Closure |
|----------|-----|-------|--------|---------|
| 10 | SEC-002 | OAuth invite uses Administrator (`permissions=8`) | **DONE** | Unit 1 |
| 11 | SEC-001 | Remove hardcoded global super-admin user ID | **DONE** | Unit 3 |
| 12 | SEC-005 | `shell=True` in MC logger subprocess | **DONE** | Unit 1 |
| 13 | SEC-004 | Bot mode webhook impersonation guardrails | **DONE** | Unit 3 |

### Dependencies & broken features

| Priority | ID | Title | Status | Closure |
|----------|-----|-------|--------|---------|
| 14 | STACK-002 | Declare missing deps (aiohttp, ollama, googletrans) | **DONE** | Unit 4 |
| 15 | STACK-005 | OpenAI legacy Completion/Image API obsolete | **DONE** | Unit 4 — Chat Completions + DALL-E 3 |
| 16 | PLUGIN-002 | Image generator depends on broken OpenAI API | **DONE** | Unit 4 |
| 17 | PLUGIN-005 | Missing `comicbd.ttf` breaks rank images | **DONE** | Unit 1 — font fallback + Docker fonts |

### Engineering foundation

| Priority | ID | Title | Status | Closure |
|----------|-----|-------|--------|---------|
| 18 | TEST-001 | Add pytest test suite (smoke + parsers) | **DONE** | Unit 6 — 22 tests |
| 19 | TEST-002 | Add CI (lint, test, docker build) | **DONE** | Unit 6 — `.github/workflows/ci.yml` |

---

## P2 — Medium priority ✅ DONE

### Dependencies & stack

| ID | Title | Status | Closure |
|----|-------|--------|---------|
| STACK-001 | Pin all requirements.txt entries | **DONE** | Unit 4 |
| STACK-004 | Add lockfile / reproducible installs | **DONE** | Unit 4 — `requirements.lock` |
| STACK-006 | Configurable Groq model name | **DONE** | Unit 4 |

### Security & secrets

| ID | Title | Status | Closure |
|----|-------|--------|---------|
| SEC-003 | Env-based secrets instead of `token_secret.py` imports | **DONE** | Unit 3 |
| SEC-006 | Replace `exec()` in reactions plugin | **DONE** | Unit 5 |
| SEC-007 | Reduce full message content logging | **DONE** | Unit 3 |
| SEC-008 | `bot_settings` file permissions / backup policy | **DONE** | Unit 3 |
| SEC-009 | Specific exceptions in `import_settings` | **DONE** | Unit 3 |
| SEC-011 | Remove Ollama uncensored model fallback | **DONE** | Unit 3 |
| SEC-012 | Isolate `modal_test.py` from production token | **DONE** | Unit 5/6 — `experiments/` |

### Architecture

| ID | Title | Status | Closure |
|----|-------|--------|---------|
| ARCH-001 | Explicit plugin manifest vs directory scan | **DONE** | Unit 5 |
| ARCH-002 | Reduce mixin inheritance (PluginManager) | **PARTIAL** | Scaffold done; full MRO elimination **deferred** |
| ARCH-003 | Document or remove SlashCommand monkey-patch | **DONE** | Unit 5/6 |
| ARCH-006 | Fix/consolidate bridge context layer | **DONE** | Unit 5 |
| ARCH-008 | `get_session()` return value / lifecycle | **DONE** | Unit 5 |
| ARCH-009 | Env-based chatbot provider selection | **DONE** | Unit 5 |
| ARCH-010 | Per-guild rank role IDs only | **DONE** | Unit 5 |

### Code quality

| ID | Title | Status | Closure |
|----|-------|--------|---------|
| QUAL-001 | Replace bare `except:` clauses | **DONE** | Unit 3 |
| QUAL-006 | Fix duplicate error handler names in bot_events | **DONE** | Unit 1 |
| QUAL-007 | Fix interaction error log format string | **DONE** | Unit 1 |
| QUAL-010 | Clarify `get_session()` API | **DONE** | Unit 5 |
| QUAL-011 | Batch `block_role` responses | **DONE** | Unit 1 |
| QUAL-012 | Report purge delete count | **DONE** | Unit 1 |

### Plugins

| ID | Title | Status | Closure |
|----|-------|--------|---------|
| PLUGIN-001 | Decouple Chatbot from provider MRO | **DONE** | Unit 5 |
| PLUGIN-004 | Reactions plugin without exec() | **DONE** | Unit 5 |
| PLUGIN-006 | Remove hardcoded ranks_ids table | **DONE** | Unit 5 |
| PLUGIN-007 | Configurable MC logger paths/host | **DONE** | Unit 5 |
| PLUGIN-008 | Spam command rate limits / caps | **DONE** | Unit 5 |
| PLUGIN-013 | Clean shutdown in `stop` command | **DONE** | Unit 5 |
| PLUGIN-016 | Ollama safety (duplicate SEC-011) | **DONE** | Unit 3 |

### Ops & Docker

| ID | Title | Status | Closure |
|----|-------|--------|---------|
| OPS-001 | Harden Dockerfile (non-root, .dockerignore) | **DONE** | Unit 4 |
| OPS-002 | Add `.dockerignore` | **DONE** | Unit 4 |
| OPS-003 | Compose secrets via env_file | **DONE** | Unit 4 |
| OPS-004 | Portable `run.sh` paths | **DONE** | Unit 4 |
| OPS-006 | Structured logging / stdout for Docker | **DONE** | Unit 4 |
| OPS-008 | MC logger subprocess lifecycle | **DONE** | Unit 4/5 |

### Tests & tooling

| ID | Title | Status | Closure |
|----|-------|--------|---------|
| TEST-003 | Add README with setup and permissions | **DONE** | Unit 6 |
| TEST-004 | ruff + pyproject.toml | **DONE** | Unit 6 |
| TEST-006 | pip-audit / Dependabot | **DONE** | Unit 6 |

### Hygiene

| ID | Title | Status | Closure |
|----|-------|--------|---------|
| HYGIENE-001 | Reconcile dirty git tree | **DONE** | Unit 7 — clean hub commits |
| HYGIENE-002 | Sync with origin/master | **DONE** | Unit 7 — merge attempted; README conflict resolved |
| HYGIENE-003 | gitignore `venv/` and `.worktrees/` | **DONE** | Unit 4/7 |
| HYGIENE-012 | Scrub secrets from worktrees/backups | **DONE** | Unit 3/7 |

---

## Deferred residuals (post-merge)

| ID | Title | Reason |
|----|-------|--------|
| ARCH-002 | Full PluginManager composition | L-effort; scaffold in place |
| ARCH-004 | SQLite persistence | L-effort; atomic JSON sufficient for now |

---

*P3–P4 items: see section files and [IMPLEMENTATION-STATUS.md](./IMPLEMENTATION-STATUS.md) — all closed except the two deferred above.*
