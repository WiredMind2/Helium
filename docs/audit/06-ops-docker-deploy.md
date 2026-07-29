# 06 — Ops, Docker & Deploy

**Scope**: Untracked deployment artifacts (`Dockerfile`, `docker-compose.yml`, shell scripts), logging, process management, volume mounts, production readiness.

**Status**: Docker and compose files exist locally but are **untracked** in git at audit time (copied into hub worktree for analysis).

---

## Findings

### OPS-001 — Minimal Dockerfile without multi-stage or non-root user
- **Severity**: P2
- **Area**: Docker
- **Location**: `Dockerfile:1-6`
- **Issue**: Single-stage build: `python:3.12-slim`, copy all, `CMD python helium.py`. Runs as root; no `HEALTHCHECK`; copies entire tree including potential secrets if present in build context.
- **Why it matters**: Larger attack surface; accidental secret bake-in if `token_secret.py` in build context; no signal handling documentation.
- **Recommended fix**: Multi-stage optional; `USER` non-root; `.dockerignore` excluding `venv`, `token_secret.py`, `logs`, `.git`; use `tini` or document graceful shutdown.
- **Effort**: M

### OPS-002 — No `.dockerignore` file
- **Severity**: P2
- **Area**: Docker
- **Location**: repository root
- **Issue**: `docker build` may send `venv/` (huge), logs, local `bot_settings`, and `token_secret.py` into build context.
- **Why it matters**: Slow builds; secret leakage into image layers if COPY includes secrets.
- **Recommended fix**: Add `.dockerignore` with `venv/`, `logs/`, `token_secret.py`, `bot_settings`, `__pycache__/`, `.worktrees/`.
- **Effort**: S

### OPS-003 — `docker-compose.yml` bind-mounts secrets file
- **Severity**: P2
- **Area**: Docker Compose
- **Location**: `docker-compose.yml:5-8`
- **Issue**: Mounts `./token_secret.py` read-only into container; also `./bot_settings` and `./logs`.
- **Why it matters**: Correct for dev but documents secret-on-disk pattern; path must exist on host; not suitable for swarm/k8s without equivalent secret mount.
- **Recommended fix**: Prefer env vars in compose `environment:` or `env_file`; document host file layout.
- **Effort**: S

### OPS-004 — `run.sh` hardcodes developer home path
- **Severity**: P2
- **Area**: Shell scripts
- **Location**: `run.sh:3-5`
- **Issue**: `cd /home/william/Documents/helium/` and `source ./venv/bin/activate`.
- **Why it matters**: Script fails on any other machine or user; not portable for ops runbooks.
- **Recommended fix**: Use `cd "$(dirname "$0")"`; document venv creation; or invoke `python3 helium.py` from Docker only.
- **Effort**: S

### OPS-005 — `start.sh` uses `screen` with delayed start
- **Severity**: P3
- **Area**: Process management
- **Location**: `start.sh:3-4`
- **Issue**: `sleep 15` then `screen -dmS helium` wrapping `run.sh`.
- **Why it matters**: Fragile boot (why 15s?); screen session not supervised by systemd/Docker; duplicate starts possible.
- **Recommended fix**: systemd unit or Docker `restart: unless-stopped` (already in compose); remove screen wrapper for container deploy.
- **Effort**: S

### OPS-006 — Logging to local `logs/helium.log` only
- **Severity**: P2
- **Area**: Logging
- **Location**: `log_formatter.py:54-73`; `docker-compose.yml:6`
- **Issue**: Rotating file handler 5 MB × 7; compose mounts `./logs` but no log shipping integration.
- **Why it matters**: Disk fill on long-running host; hard to aggregate in central monitoring; container logs duplicate stdout+file.
- **Recommended fix**: JSON logs to stdout for Docker; optional file rotation on host; integrate with journald or Loki.
- **Effort**: M

### OPS-007 — No graceful shutdown documentation for Discord websocket
- **Severity**: P3
- **Area**: Runtime
- **Location**: `helium.py:54`; `bot_plugins/bot_moderation.py:517-519`
- **Issue**: `atexit.register(self.save_settings)` saves on exit; `stop` command calls `exit()` immediately after `close()`.
- **Why it matters**: Docker SIGTERM may not flush settings if kill timeout short; race with atexit.
- **Recommended fix**: Hook `on_disconnect` save; use py-cord shutdown; set compose `stop_grace_period`.
- **Effort**: S

### OPS-008 — MC logger subprocess spawns unmanaged daemon process
- **Severity**: P2
- **Area**: Process management
- **Location**: `bot_plugins/bot_mc_logger.py:144-147`
- **Issue**: `multiprocessing.Process(..., daemon=True)` starts external shell script without lifecycle tracking or shutdown on bot stop.
- **Why it matters**: Zombie MC bridge processes; port 14444 conflicts on restart.
- **Recommended fix**: Track process handle; terminate on plugin disable/bot shutdown; health check socket.
- **Effort**: M

### OPS-009 — Docker image does not install system deps for Pillow fonts
- **Severity**: P3
- **Area**: Docker
- **Location**: `Dockerfile`; `bot_plugins/bot_ranks.py:140`
- **Issue**: Slim image may lack fontconfig/freetype for some PIL operations; custom `comicbd.ttf` not in repo anyway.
- **Why it matters**: Rank images fail silently or with default fonts in container.
- **Recommended fix**: Install `fonts-dejavu-core` or bundle font; COPY font into image.
- **Effort**: S

### OPS-010 — No health endpoint or uptime probe
- **Severity**: P3
- **Area**: Observability
- **Location**: entire bot
- **Issue**: No HTTP health check; Discord connection state only visible via logs.
- **Why it matters**: Orchestrators can't distinguish hung vs healthy bot.
- **Recommended fix**: Optional aiohttp sidecar or use Discord gateway latency logged periodically; Docker HEALTHCHECK script checking log heartbeat.
- **Effort**: M

### OPS-011 — `restart: unless-stopped` without resource limits
- **Severity**: P3
- **Area**: Docker Compose
- **Location**: `docker-compose.yml:4`
- **Issue**: No CPU/memory limits or ulimits.
- **Why it matters**: Memory leak in image processing or spam commands could exhaust host.
- **Recommended fix**: Add `deploy.resources.limits` (compose v3) or docker run `--memory`.
- **Effort**: S

---

## Summary

| Severity | Count |
|----------|-------|
| P0 | 0 |
| P1 | 0 |
| P2 | 7 |
| P3 | 5 |
| P4 | 0 |

**Deploy checklist**: Add `.dockerignore` (OPS-002), fix `run.sh` paths (OPS-004), env-based secrets (OPS-003), track Docker files in git after review.
