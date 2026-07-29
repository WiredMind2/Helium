# Unit 6 — Tests, CI, docs

**GOAL ref**: GOAL §frozen
**Hub**: `/home/william/Documents/helium/.worktrees/implement-audit-fixes`
**Worktree**: `/home/william/Documents/helium/.worktrees/implement-audit-fixes` (hub)
**Branch**: `big/implement-audit-fixes`
**Mode**: shard
**Ownership**: `tests/`, `.github/`, `README.md`, `pyproject.toml`
**Criteria** (subset):
- [x] TEST-001 / TEST-008: `tests/` with pytest — smoke imports, manifest load, unit tests for helpers
- [x] TEST-002: `.github/workflows/ci.yml` — ruff, pytest, docker build
- [x] TEST-003: root `README.md` — setup, env vars, permissions, Docker, shutdown, launch.json, ARCH-003
- [x] TEST-004: `pyproject.toml` with ruff + mypy; partial type hints on core modules
- [x] TEST-005: README documents `.vscode/launch.json`
- [x] TEST-006: Dependabot + pip-audit in CI
- [x] TEST-007: mypy step in CI (non-blocking)
**Open / blurry**: googletrans stub in `tests/conftest.py` needed for plugin import without httpcore conflict — document if translate tests added later
**Last commit**: `436f034`
**Agent ids**: worker-unit-6
**Iterations**: 1 / 5
