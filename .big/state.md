# /big state

**GOAL**: Implement all 95 audit findings (pragmatic L-effort closures per plan)
**Mode**: serial (with parallel where noted)
**Hub worktree**: `/home/william/Documents/helium/.worktrees/implement-audit-fixes`
**Hub branch**: `big/implement-audit-fixes`
**Worker model**: `composer-2.5-fast`
**Max parallel**: 4
**Iterations**: 0 / 15
**Criteria checked**: 0 / 9

## Acceptance criteria
- [ ] Every finding ID P1–P4 has a closure (code change, config, test, doc, or explicit duplicate-of)
- [ ] Confirmed P1 bugs fixed: QUAL-003/004/005/014/015, SEC-002/005, STACK-002
- [ ] Levels + choice polls persist across restart (atomic JSON)
- [ ] `requirements.txt` pinned + missing deps; `.dockerignore`; `.gitignore` includes `venv/`, `.worktrees/`
- [ ] Minimal `tests/` pass; CI workflow runs lint+test; root `README.md` exists
- [ ] Env-based secrets supported (with fallback to `token_secret.py` for local compat)
- [ ] No secrets committed; `token_secret.py` contents never in git
- [ ] Backlog/README audit docs updated with DONE status
- [ ] Hub-final verifier PASS

## Work units
| # | Title | Mode | Branch | Worktree | Ownership | Status |
|---|-------|------|--------|----------|-----------|--------|
| 1 | Sprint A runtime bugs | serial | big/implement-audit-fixes | hub | `classes.py`, `bot_events.py`, `bot_plugins/bot_random.py`, `bot_plugins/bot_admin.py`, `bot_plugins/bot_moderation.py` (partial) | pending |
| 2 | Persistence | serial | big/implement-audit-fixes | hub | `helium.py`, `bot_plugins/bot_levels.py`, `bot_plugins/bot_choice.py` | pending |
| 3 | Security & secrets | serial | big/implement-audit-fixes | hub | security-related core + plugins (see unit-3.md) | pending |
| 4 | Stack, Docker, ops | shard | big/implement-audit-fixes | hub | `requirements.txt`, `Dockerfile`, `docker-compose.yml`, `run.sh`, `start.sh`, `.dockerignore`, `.gitignore`, `log_formatter.py` | pending |
| 5 | Plugins & architecture | serial | big/implement-audit-fixes | hub | `bot_plugins/**`, `helium.py` (manifest/registry) | pending |
| 6 | Tests, CI, docs | shard | big/implement-audit-fixes | hub | `tests/`, `.github/`, `README.md`, `pyproject.toml` | pending |
| 7 | P3/P4 hygiene + backlog DONE | serial | big/implement-audit-fixes | hub | repo-wide touch-up + `docs/audit/PRIORITIZED-BACKLOG.md` | pending |

## Open items
- Units 2–3 both touch `helium.py` — run serial on hub per plan
- SQLite migration and full mixin elimination deferred (document residual)

## Cheat log
- (none)
