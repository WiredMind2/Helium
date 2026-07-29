# 01 — Stack & Dependencies

**Scope**: `requirements.txt`, runtime Python version, transitive dependencies, provider SDKs, and dependency hygiene for the ~5.6k LOC Helium Discord bot.

**Snapshot**: 29 Python source files (~5,618 LOC excluding `venv/`). Primary framework: **py-cord 2.6.1** (Pycord fork with bridge commands).

---

## Findings

### STACK-001 — Unpinned runtime dependencies
- **Severity**: P2
- **Area**: Dependencies
- **Location**: `requirements.txt:2-4`
- **Issue**: Only `py-cord==2.6.1` is pinned. `Pillow`, `requests`, and `groq` have no version constraints.
- **Why it matters**: Unpinned installs can silently upgrade and break the bot (API changes, removed models, Pillow security fixes with behavior changes). Reproducible deploys and Docker builds are impossible without a lockfile.
- **Recommended fix**: Pin all direct dependencies with compatible ranges (e.g. `Pillow>=10.0,<12`), add `pip-tools`/`uv lock`, or commit a `requirements.lock` generated in CI.
- **Effort**: S

### STACK-002 — Missing declared dependencies for active code paths
- **Severity**: P1
- **Area**: Dependencies
- **Location**: `requirements.txt`; `bot_plugins/bot_translate.py:8`; `bot_plugins/ollama_api.py:6`; `helium.py:10`
- **Issue**: Code imports `googletrans`, `ollama`, and uses `aiohttp` (via py-cord and `helium.py`), but `requirements.txt` lists only four packages. `googletrans` is optional (plugin skipped if missing); `ollama` is required for the Ollama chatbot path; `aiohttp` is a transitive dep of py-cord but not declared for reproducibility.
- **Why it matters**: Fresh `pip install -r requirements.txt` yields a bot that fails at runtime when switching `CHATBOT` provider or enabling translate. Docker image built from `requirements.txt` alone is incomplete.
- **Recommended fix**: Add explicit entries: `aiohttp`, `groq` (already listed), `googletrans==4.0.0-rc1` or replace with maintained alternative, `ollama` if Ollama path is supported. Document optional vs required deps in README.
- **Effort**: S

### STACK-003 — `requests` listed but unused in project code
- **Severity**: P3
- **Area**: Dependencies
- **Location**: `requirements.txt:3`; grep across `*.py` (excluding `venv/`)
- **Issue**: `requests` is in requirements but no project module imports it. HTTP is done via `aiohttp` (`helium.py`, `openai_api.py`) and provider SDKs (`groq`, `ollama`).
- **Why it matters**: Extra dependency surface and install time with no benefit; may confuse maintainers about the HTTP stack.
- **Recommended fix**: Remove `requests` from `requirements.txt` unless a planned feature needs it; verify Pillow/image paths do not require it.
- **Effort**: S

### STACK-004 — No lockfile or reproducible install manifest
- **Severity**: P2
- **Area**: Dependencies
- **Location**: repository root
- **Issue**: No `requirements.lock`, `poetry.lock`, `uv.lock`, or `Pipfile.lock`.
- **Why it matters**: Dev venv (`venv/` with Python 3.12) may differ from Docker (`python:3.12-slim`) or another host. Audit observed both 3.12 and legacy 3.10 paths under `venv/`.
- **Recommended fix**: Adopt `uv pip compile` or `pip freeze` into a lockfile; CI should verify install from lock matches Docker build.
- **Effort**: M

### STACK-005 — OpenAI integration targets deprecated Completion API model
- **Severity**: P1
- **Area**: Dependencies / API surface
- **Location**: `bot_plugins/openai_api.py:79-82`
- **Issue**: Image and completion paths use legacy OpenAI APIs (`text-davinci-003`, `images/generations`, `images/variations`) that OpenAI has deprecated or restricted for new accounts.
- **Why it matters**: Image generator plugin (`bot_image_generator.py`) and OpenAI chatbot path will fail or return quota errors for most modern API keys.
- **Recommended fix**: Migrate to Chat Completions / DALL-E 3 (or document OpenAI path as legacy-only). Align with Groq/Ollama message format already used in `bot_chatbot.py`.
- **Effort**: M

### STACK-006 — Groq model identifier may be stale
- **Severity**: P2
- **Area**: Dependencies
- **Location**: `bot_plugins/groq_api.py:40`
- **Issue**: Hardcoded model `llama3-8b-8192`. Groq periodically deprecates model IDs.
- **Why it matters**: Chatbot silently breaks when Groq retires the model name; no fallback or config.
- **Recommended fix**: Move model name to `bot_settings` or env; add startup validation against Groq models API; document upgrade path.
- **Effort**: S

### STACK-007 — Python 3.12 in Docker vs mixed local venv history
- **Severity**: P3
- **Area**: Runtime
- **Location**: `Dockerfile:1`; `venv/` (local)
- **Issue**: Dockerfile uses `python:3.12-slim`. Local tree contains `venv` artifacts for both 3.12 and 3.10.
- **Why it matters**: Developers on older venvs may hit different typing/stdlib behavior; not a production bug if Docker is canonical.
- **Recommended fix**: Document Python 3.12 as minimum; add `.python-version` or `pyproject.toml` `requires-python = ">=3.12"`.
- **Effort**: S

### STACK-008 — `groq` SDK vs raw aiohttp for OpenAI
- **Severity**: P4
- **Area**: Dependencies / consistency
- **Location**: `bot_plugins/groq_api.py` vs `bot_plugins/openai_api.py`
- **Issue**: Groq uses official `AsyncGroq` client; OpenAI uses hand-rolled aiohttp with manual rate limiting.
- **Why it matters**: Inconsistent error handling, retries, and typing between providers; more maintenance when APIs change.
- **Recommended fix**: Use `openai` async client for OpenAI path or unify behind a single provider interface.
- **Effort**: M

---

## Summary

| Severity | Count |
|----------|-------|
| P0 | 0 |
| P1 | 2 |
| P2 | 4 |
| P3 | 2 |
| P4 | 1 |

**Top actions**: Declare all runtime deps (STACK-002), pin versions (STACK-001), modernize OpenAI usage (STACK-005).
