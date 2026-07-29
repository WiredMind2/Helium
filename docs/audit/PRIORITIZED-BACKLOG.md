# Prioritized Backlog (P0–P2)

Ordered for a follow-up **implement** `/big` run. P0 items first (none), then P1 by theme (bugs → data → security → deps → features), then P2 grouped by theme.

**Totals in backlog**: 0 P0, 17 P1, 45 P2 (P3–P4 in section files only)

---

## P0 — Critical

*(none identified)*

---

## P1 — High priority

### Runtime bugs (fix first — small effort, user-visible)

| Priority | ID | Title | Effort | Section |
|----------|-----|-------|--------|---------|
| 1 | QUAL-004 | `await asyncio.gather` in `classes.py` replace/hidden | S | 04 |
| 2 | QUAL-005 | `bot_random.choose` undefined `args` NameError | S | 04 |
| 3 | QUAL-003 | `custom_check` kwargs.get(ctx) bug | S | 04 |
| 4 | QUAL-014 | `on_member_remove` wrong `@event` name | S | 04 |
| 5 | QUAL-015 | `server_info` missing return after guild not found | S | 04 |

### Data loss / persistence

| Priority | ID | Title | Effort | Section |
|----------|-----|-------|--------|---------|
| 6 | ARCH-005 | Persist `user_levels` and `choices_data` | M | 03 |
| 7 | PLUGIN-010 | Reaction choice polls lost on restart | M | 05 |
| 8 | PLUGIN-011 | XP levels lost on restart | M | 05 |
| 9 | ARCH-004 | JSON settings: atomic save, expand keys, consider SQLite | L | 03 |

### Security & abuse

| Priority | ID | Title | Effort | Section |
|----------|-----|-------|--------|---------|
| 10 | SEC-002 | OAuth invite uses Administrator (`permissions=8`) | S | 02 |
| 11 | SEC-001 | Remove hardcoded global super-admin user ID | S | 02 |
| 12 | SEC-005 | `shell=True` in MC logger subprocess | S | 02 |
| 13 | SEC-004 | Bot mode webhook impersonation guardrails | M | 02 |

### Dependencies & broken features

| Priority | ID | Title | Effort | Section |
|----------|-----|-------|--------|---------|
| 14 | STACK-002 | Declare missing deps (aiohttp, ollama, googletrans) | S | 01 |
| 15 | STACK-005 | OpenAI legacy Completion/Image API obsolete | M | 01 |
| 16 | PLUGIN-002 | Image generator depends on broken OpenAI API | M | 05 |
| 17 | PLUGIN-005 | Missing `comicbd.ttf` breaks rank images | S | 05 |

### Engineering foundation

| Priority | ID | Title | Effort | Section |
|----------|-----|-------|--------|---------|
| 18 | TEST-001 | Add pytest test suite (smoke + parsers) | L | 07 |
| 19 | TEST-002 | Add CI (lint, test, docker build) | M | 07 |

---

## P2 — Medium priority

### Dependencies & stack

| ID | Title | Effort |
|----|-------|--------|
| STACK-001 | Pin all requirements.txt entries | S |
| STACK-004 | Add lockfile / reproducible installs | M |
| STACK-006 | Configurable Groq model name | S |

### Security & secrets

| ID | Title | Effort |
|----|-------|--------|
| SEC-003 | Env-based secrets instead of `token_secret.py` imports | M |
| SEC-006 | Replace `exec()` in reactions plugin | M |
| SEC-007 | Reduce full message content logging | M |
| SEC-008 | `bot_settings` file permissions / backup policy | S |
| SEC-009 | Specific exceptions in `import_settings` | S |
| SEC-011 | Remove Ollama uncensored model fallback | S |
| SEC-012 | Isolate `modal_test.py` from production token | S |

### Architecture

| ID | Title | Effort |
|----|-------|--------|
| ARCH-001 | Explicit plugin manifest vs directory scan | M |
| ARCH-002 | Reduce mixin inheritance (PluginManager) | L |
| ARCH-003 | Document or remove SlashCommand monkey-patch | M |
| ARCH-006 | Fix/consolidate bridge context layer | M |
| ARCH-008 | `get_session()` return value / lifecycle | S |
| ARCH-009 | Env-based chatbot provider selection | S |
| ARCH-010 | Per-guild rank role IDs only | M |

### Code quality

| ID | Title | Effort |
|----|-------|--------|
| QUAL-001 | Replace bare `except:` clauses | S |
| QUAL-006 | Fix duplicate error handler names in bot_events | S |
| QUAL-007 | Fix interaction error log format string | S |
| QUAL-010 | Clarify `get_session()` API | S |
| QUAL-011 | Batch `block_role` responses | S |
| QUAL-012 | Report purge delete count | S |

### Plugins

| ID | Title | Effort |
|----|-------|--------|
| PLUGIN-001 | Decouple Chatbot from provider MRO | M |
| PLUGIN-004 | Reactions plugin without exec() | M |
| PLUGIN-006 | Remove hardcoded ranks_ids table | M |
| PLUGIN-007 | Configurable MC logger paths/host | M |
| PLUGIN-008 | Spam command rate limits / caps | S |
| PLUGIN-013 | Clean shutdown in `stop` command | S |
| PLUGIN-016 | Ollama safety (duplicate SEC-011) | S |

### Ops & Docker

| ID | Title | Effort |
|----|-------|--------|
| OPS-001 | Harden Dockerfile (non-root, .dockerignore) | M |
| OPS-002 | Add `.dockerignore` | S |
| OPS-003 | Compose secrets via env_file | S |
| OPS-004 | Portable `run.sh` paths | S |
| OPS-006 | Structured logging / stdout for Docker | M |
| OPS-008 | MC logger subprocess lifecycle | M |

### Tests & tooling

| ID | Title | Effort |
|----|-------|--------|
| TEST-003 | Add README with setup and permissions | S |
| TEST-004 | ruff + pyproject.toml | S |
| TEST-006 | pip-audit / Dependabot | S |

### Hygiene

| ID | Title | Effort |
|----|-------|--------|
| HYGIENE-001 | Reconcile dirty git tree | M |
| HYGIENE-002 | Sync with origin/master | S |
| HYGIENE-003 | gitignore `venv/` and `.worktrees/` | S |
| HYGIENE-012 | Scrub secrets from worktrees/backups | S |

---

## Suggested sprint grouping

**Sprint A (1–2 days)**: Items 1–5, 10–12, 14, 17, OPS-002, HYGIENE-003  
**Sprint B (3–5 days)**: Items 6–8, 13, 15–16, ARCH-009, TEST-003, TEST-004  
**Sprint C (1–2 weeks)**: Items 9, 18–19, ARCH-002, STACK-004, OPS-001

---

*Generated from full audit under `docs/audit/`. P3–P4 items omitted; see section files.*
