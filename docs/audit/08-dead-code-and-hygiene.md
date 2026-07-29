# 08 — Dead Code & Hygiene

**Scope**: Git state, ignored vs committed artifacts, experimental files, duplicate data, repository cleanliness.

**Audit snapshot (2026-07-29)**: `master` behind `origin/master` by 1 commit; large unstaged diff across core and plugins; untracked Docker/scripts/venv.

---

## Findings

### HYGIENE-001 — Dirty working tree with broad unstaged changes
- **Severity**: P2
- **Area**: Git hygiene
- **Location**: `git status` on `/home/william/Documents/helium`
- **Issue**: 30+ modified tracked files; untracked `Dockerfile`, `docker-compose.yml`, `run.sh`, `start.sh`, `ollama_api.py`, `bot_help.txt`, `venv/`, `.cursor/`.
- **Why it matters**: Unclear which state is production; audit based on workspace copy via rsync into hub; risk of losing work or shipping wrong mix.
- **Recommended fix**: Commit or stash logical units; branch per feature; pull origin/master and reconcile.
- **Effort**: M

### HYGIENE-002 — Local branch behind origin
- **Severity**: P2
- **Area**: Git hygiene
- **Location**: `master` vs `origin/master`
- **Issue**: Local `master` can fast-forward 1 commit behind remote.
- **Why it matters**: Hub worktree branched from stale tip (`74a3dfa`); may miss remote fixes.
- **Recommended fix**: `git pull` on master before future worktrees; document deploy branch.
- **Effort**: S

### HYGIENE-003 — `venv/` not gitignored
- **Severity**: P2
- **Area**: `.gitignore`
- **Location**: `.gitignore`; untracked `venv/`
- **Issue**: `.gitignore` covers `__pycache__`, `logs/`, `token_secret.py`, `bot_settings` but not `venv/`. Git status shows `venv/` as untracked (not ignored).
- **Why it matters**: Accidental `git add venv` bloats repo; `.dockerignore` also missing (see OPS-002).
- **Recommended fix**: Add `venv/` and `.worktrees/` to `.gitignore`.
- **Effort**: S

### HYGIENE-004 — `test.png` deleted locally but was tracked
- **Severity**: P3
- **Area**: Artifacts
- **Location**: `git status` shows `deleted: test.png`; hub rsync restored a small `test.png`
- **Issue**: Tracked test image removed in working tree; purpose unclear (OpenAI variation test in `openai_api.py` references `img.png`).
- **Why it matters**: Noise in git status; possible OpenAI dev leftover.
- **Recommended fix**: Remove from git if unused; or move to `tests/fixtures/`.
- **Effort**: S

### HYGIENE-005 — Duplicate rank JSON files
- **Severity**: P3
- **Area**: Data hygiene
- **Location**: `bot_plugins/rank_data.json`; `bot_plugins/ranks/rank_data.json`; `bot_plugins/ranks/guilds/*.json`
- **Issue**: Multiple rank data sources; `bot_ranks_data.py` reads guild-specific or falls back to `./bot_plugins/ranks/rank_data.json`; separate `bot_plugins/rank_data.json` also tracked.
- **Why it matters**: Editors may update wrong file; drift between copies.
- **Recommended fix**: Single canonical path; delete duplicate `rank_data.json` at plugin root if unused.
- **Effort**: S

### HYGIENE-006 — Guild-specific JSON committed with production IDs
- **Severity**: P3
- **Area**: Data hygiene
- **Location**: `bot_plugins/ranks/guilds/724303646443044995.json` (and others); `modal_test.py:34` same guild ID
- **Issue**: Real Discord guild IDs and rank structures committed to repo.
- **Why it matters**: Not secret but ties repo to specific communities; fork reuse needs cleanup.
- **Recommended fix**: Sample data in `examples/` with fake IDs; production data in gitignored `data/` directory.
- **Effort**: S

### HYGIENE-007 — Dead broken decorator in `bot_reactions.py`
- **Severity**: P3
- **Area**: Dead code
- **Location**: `bot_plugins/bot_reactions.py:14-40`
- **Issue**: `reaction()` decorator function references undefined variables; never used (superseded by `reaction_wrapper`).
- **Why it matters**: Misleading for readers; could be copy-pasted incorrectly.
- **Recommended fix**: Delete lines 14-40.
- **Effort**: S

### HYGIENE-008 — `on_message_cmds` and smart command path unused
- **Severity**: P3
- **Area**: Dead code
- **Location**: `bot_events.py:197-244`; commented code `helium.py:180-181`
- **Issue**: Legacy manual command parsing (`on_message_cmds`, `format_arg`) not wired; bridge/process_commands handles commands.
- **Why it matters**: ~100 lines dead code in hot path file.
- **Recommended fix**: Remove after confirming no external callers.
- **Effort**: S

### HYGIENE-009 — `__init__.py` empty at repo root
- **Severity**: P4
- **Area**: Structure
- **Location**: `__init__.py` (0 bytes, tracked)
- **Issue**: Empty package marker at root without package layout.
- **Why it matters**: Harmless but unnecessary for script-style bot entry.
- **Recommended fix**: Remove or document if needed for namespace packages.
- **Effort**: S

### HYGIENE-010 — `workspace.code-workspace` tracked
- **Severity**: P4
- **Area**: IDE config
- **Location**: `workspace.code-workspace`; `.gitignore` has `*.code-workspace` but file still tracked
- **Issue**: Gitignore doesn't untrack already-committed workspace file.
- **Recommended fix**: `git rm --cached workspace.code-workspace` if personal.
- **Effort**: S

### HYGIENE-011 — Large `bot_help.txt` untracked duplicate
- **Severity**: P3
- **Area**: Dead documentation
- **Location**: `bot_plugins/bot_help.txt` (13 KB, untracked)
- **Issue**: Static help text while dynamic help plugin is canonical.
- **Why it matters**: Stale docs if someone reads TXT file.
- **Recommended fix**: Delete or generate from plugins.
- **Effort**: S

### HYGIENE-012 — `token_secret.py` present in workspace (correctly gitignored)
- **Severity**: P2
- **Area**: Secrets hygiene
- **Location**: `token_secret.py` (gitignored); copied to hub via rsync for audit
- **Issue**: File exists on disk with live credentials pattern; rsync/docker can duplicate outside git control.
- **Why it matters**: Backups and hub worktree may contain secrets even if not committed.
- **Recommended fix**: Ensure hub/CI never commits; scrub worktree copies post-audit; use env vars long-term.
- **Effort**: S

### HYGIENE-013 — `reactions_data.json` committed user-facing strings
- **Severity**: P4
- **Area**: Content
- **Location**: `bot_plugins/reactions_data.json` (~7 KB)
- **Issue**: Large JSON driving social commands; some content may be immature (expected for fun bot).
- **Why it matters**: Public repo tone; moderation policy.
- **Recommended fix**: Content review if open-sourcing; separate optional content pack.
- **Effort**: S

---

## Summary

| Severity | Count |
|----------|-------|
| P0 | 0 |
| P1 | 0 |
| P2 | 4 |
| P3 | 6 |
| P4 | 3 |

**Repo cleanup first**: gitignore venv (HYGIENE-003), reconcile dirty tree (HYGIENE-001), remove dead code blocks (HYGIENE-007, HYGIENE-008).
