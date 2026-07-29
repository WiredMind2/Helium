# Helium Codebase Audit

**Branch**: `big/full-codebase-audit`  
**Date**: 2026-07-29  
**Scope**: Full sweep of ~5.6k LOC Python Discord bot (29 modules, py-cord 2.6.1)  
**Mode**: Documentation only — no product fixes in this pass

---

## Executive summary

Helium is a feature-rich py-cord **bridge** bot with ~15 plugins (moderation, ranks, chatbot, MC logger, relations, etc.). A full audit (95 findings) was completed on branch `big/full-codebase-audit`, then **implemented on `big/implement-audit-fixes`** (hub run, 2026-07-29).

**Implementation outcome**: **93 findings closed**, **1 duplicate** (PLUGIN-016 = SEC-011), **2 deferred** (ARCH-002 full mixin elimination, ARCH-004 SQLite migration). Atomic JSON persistence, env-based secrets, pytest + CI, Docker hardening, P1 runtime bug fixes, and plugin architecture improvements are in place.

**Finding totals (original audit)**: **0 P0**, **17 P1**, **45 P2**, **24 P3**, **9 P4** (95 findings across section files).

**Status**: See [IMPLEMENTATION-STATUS.md](./IMPLEMENTATION-STATUS.md) for per-ID checklist. [PRIORITIZED-BACKLOG.md](./PRIORITIZED-BACKLOG.md) P0–P2 items marked DONE.

---

## Severity legend

| Level | Meaning | Examples in this audit |
|-------|---------|------------------------|
| **P0** | Critical — exploit, token leak, data loss in production | None identified at P0 (several P1 data-loss items) |
| **P1** | High — likely breakage, serious debt, or major security | Broken commands, missing deps, unpersisted state, OAuth admin bit |
| **P2** | Medium — clear improvement, moderate risk | Unpinned deps, logging PII, Docker hygiene |
| **P3** | Low — polish, style, minor debt | `logger.warn`, dead code, tracked IDE files |
| **P4** | Nice-to-have | Doc drift, experimental script relocation |

Each finding includes **Effort**: **S** (hours), **M** (days), **L** (week+).

---

## Audit sections

| # | Document | Focus |
|---|----------|-------|
| 1 | [01-stack-and-deps.md](./01-stack-and-deps.md) | `requirements.txt`, py-cord, provider SDKs, lockfiles |
| 2 | [02-security-and-secrets.md](./02-security-and-secrets.md) | Auth, secrets, bot mode, subprocess, logging |
| 3 | [03-architecture.md](./03-architecture.md) | Plugins, persistence, events, bridge contexts |
| 4 | [04-code-quality.md](./04-code-quality.md) | Bugs, async, logging, style |
| 5 | [05-plugins.md](./05-plugins.md) | Per-plugin deep dive |
| 6 | [06-ops-docker-deploy.md](./06-ops-docker-deploy.md) | Dockerfile, compose, scripts, logging |
| 7 | [07-tests-ci-tooling.md](./07-tests-ci-tooling.md) | Tests, CI, README, linters |
| 8 | [08-dead-code-and-hygiene.md](./08-dead-code-and-hygiene.md) | Git state, duplicates, experimental files |

**Consolidated fix order**: [PRIORITIZED-BACKLOG.md](./PRIORITIZED-BACKLOG.md)

---

## How to read findings

Each finding follows:

```
### ID — Title
- Severity / Area / Location
- Issue / Why it matters
- Recommended fix (guidance only)
- Effort: S | M | L
```

Cross-references use IDs (e.g. `QUAL-005` ↔ `PLUGIN` choose bug).

---

## Out of scope (this audit)

- Dependency version bumps, refactors, or Docker production hardening (documented only)
- Secret rotation or `token_secret.py` contents
- Pushing branches or opening PRs
