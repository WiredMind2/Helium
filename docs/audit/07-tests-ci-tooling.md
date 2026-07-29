# 07 — Tests, CI & Tooling

**Scope**: Automated tests, CI pipelines, lint/format config, developer documentation, local dev workflow.

---

## Findings

### TEST-001 — No project test suite
- **Severity**: P1
- **Area**: Testing
- **Location**: repository root (no `tests/`, no `pytest.ini`, no `test_*.py` in project code)
- **Issue**: Zero automated tests for ~5.6k LOC bot. Only test artifacts are `modal_test.py` and `pagetest.py` (manual demos).
- **Why it matters**: Regressions like `choose()` NameError, `custom_check` bug, and event name mismatch ship unnoticed.
- **Recommended fix**: Add `tests/` with pytest + pytest-asyncio; start with pure functions (`get_block_delay`, `format_reaction`) and mock Discord objects for command handlers.
- **Effort**: L

### TEST-002 — No CI configuration
- **Severity**: P1
- **Area**: CI
- **Location**: no `.github/workflows/`, `.gitlab-ci.yml`, etc.
- **Issue**: No automated lint, test, or Docker build on push.
- **Why it matters**: Dirty tree and behind-origin master observed at audit; no gate for broken deps or syntax errors.
- **Recommended fix**: GitHub Actions: `ruff check`, `pytest`, `docker build` on PR; optional discord.py mock job.
- **Effort**: M

### TEST-003 — No README or contributor docs
- **Severity**: P2
- **Area**: Documentation
- **Location**: repository root (no `README.md`)
- **Issue**: No setup instructions, env vars, permission list, or plugin overview for new developers.
- **Why it matters**: Onboarding relies on tribal knowledge; Docker/scripts paths are personal (`/home/william/...`).
- **Recommended fix**: Add `README.md` with quickstart, `token_secret.py` template, required Discord permissions, plugin list.
- **Effort**: S

### TEST-004 — No linter or formatter config
- **Severity**: P2
- **Area**: Tooling
- **Location**: repository root
- **Issue**: No `ruff.toml`, `pyproject.toml`, `.flake8`, or `mypy.ini`.
- **Why it matters**: Tab/space mix and deprecated `logger.warn` persist; no pre-commit hooks.
- **Recommended fix**: Add `pyproject.toml` with ruff rules; pre-commit hook for format + lint.
- **Effort**: S

### TEST-005 — VS Code launch config present but not documented
- **Severity**: P4
- **Area**: Tooling
- **Location**: `.vscode/launch.json` (tracked, modified)
- **Issue**: IDE debug config exists; not referenced in docs.
- **Why it matters**: Minor; helpful if documented in README.
- **Recommended fix**: Link from README; ensure launch uses env vars not committed secrets.
- **Effort**: S

### TEST-006 — No dependency vulnerability scanning
- **Severity**: P2
- **Area**: Security tooling
- **Location**: CI (absent)
- **Issue**: No `pip-audit`, Dependabot, or Renovate configured.
- **Why it matters**: Unpinned deps may include known CVEs (Pillow, aiohttp, py-cord).
- **Recommended fix**: Add `pip-audit` to CI weekly; enable Dependabot for `requirements.txt`.
- **Effort**: S

### TEST-007 — No type checking in CI
- **Severity**: P3
- **Area**: Tooling
- **Location**: repository
- **Issue**: Minimal type hints; no mypy/pyright run.
- **Why it matters**: Async and Option typing errors caught only at runtime.
- **Recommended fix**: Gradual mypy on `helium.py`, `classes.py`, `bot_events.py`.
- **Effort**: M

### TEST-008 — Proposed minimal test roadmap (guidance only)
- **Severity**: P4
- **Area**: Planning
- **Location**: —
- **Issue**: No incremental test plan documented.
- **Why it matters**: Large bot needs phased coverage strategy.
- **Recommended fix**: Phase 1: unit tests for moderation delay parser, relation JSON key coercion, reaction formatting. Phase 2: pytest-asyncio command tests with dpytest or discord.py test utils. Phase 3: smoke test `Bot` import and plugin load count. Phase 4: Docker build CI.
- **Effort**: L

---

## Summary

| Severity | Count |
|----------|-------|
| P0 | 0 |
| P1 | 2 |
| P2 | 4 |
| P3 | 1 |
| P4 | 2 |

**Minimum viable tooling**: README (TEST-003), ruff (TEST-004), pytest smoke tests (TEST-001), GitHub Actions (TEST-002).
