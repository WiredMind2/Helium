# Unit 2 — Persistence

**GOAL ref**: GOAL §frozen
**Hub**: `/home/william/Documents/helium/.worktrees/implement-audit-fixes`
**Worktree**: `/home/william/Documents/helium/.worktrees/implement-audit-fixes` (hub)
**Branch**: `big/implement-audit-fixes`
**Mode**: serial
**Ownership**: `helium.py` save/load paths, `bot_plugins/bot_levels.py`, `bot_plugins/bot_choice.py`
**Criteria** (subset):
- [x] ARCH-004: atomic JSON save (temp + os.replace); expanded save_settings keys (no SQLite)
- [x] ARCH-005 / PLUGIN-010 / PLUGIN-011: persist user_levels and choices_data across restart
- [x] SEC-008: backup on save + chmod 600 on bot_settings
- [x] SEC-009 / QUAL-001: typed exceptions in import_settings; backup restore on corrupt JSON
**Open / blurry**: (none)
**Last commit**: `b298eea`
**Agent ids**: implement-worker-u2u3
**Iterations**: 1 / 5
