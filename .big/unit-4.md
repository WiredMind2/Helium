# Unit 4 — Stack, Docker, ops

**GOAL ref**: GOAL §frozen
**Hub**: `/home/william/Documents/helium/.worktrees/implement-audit-fixes`
**Worktree**: `/home/william/Documents/helium/.worktrees/implement-audit-fixes` (hub)
**Branch**: `big/implement-audit-fixes`
**Mode**: shard
**Ownership**: `requirements.txt`, `Dockerfile`, `docker-compose.yml`, `run.sh`, `start.sh`, `.dockerignore`, `.gitignore`, `log_formatter.py`
**Criteria** (subset):
- See `.big/state.md` acceptance criteria for units 4 scope per implement plan
**Open / blurry**:
- `cleanup_mc_logger()` added but not wired to bot shutdown until Unit 3/5 touches `helium.py`
- `googletrans` httpx pin conflicts with groq/ollama — installed `--no-deps` in Docker; translate may need future fork
- Full env-based `DISCORD_TOKEN` requires Unit 3 `token_secret` shim (compose uses `env_file` now)
**Last commit**: `9beefcd`
**Agent ids**: unit-4-worker
**Iterations**: 1 / 5
