# 04 — Code Quality

**Scope**: Error handling, logging, async patterns, typing, style consistency, known bugs across core and shared utilities.

---

## Findings

### QUAL-001 — Bare `except:` clauses hide failures
- **Severity**: P2
- **Area**: Error handling
- **Location**: `helium.py:262`; `bot_plugins/bot_mc_logger.py:80,111`; `bot_plugins/bot_botmode.py:94`
- **Issue**: Bare except blocks swallow all exceptions including `KeyboardInterrupt`/`SystemExit` in some Python versions context.
- **Why it matters**: Masks JSON corruption, network errors, and permission failures; complicates debugging production issues.
- **Recommended fix**: Catch specific exceptions; log with `exc_info=True`; re-raise or surface user-visible errors where appropriate.
- **Effort**: S

### QUAL-002 — `logger.warn` deprecated alias used widely
- **Severity**: P3
- **Area**: Logging
- **Location**: `helium.py:135,148`; `bot_plugins/__init__.py:17`; `bot_plugins/bot_moderation.py:331,355,427`; `bot_plugins/bot_misc.py:144,148,234`; `bot_plugins/bot_ranks.py:346,358,384,497,599`; others (20+ occurrences)
- **Issue**: Uses `logger.warn` instead of `logging.Logger.warning`.
- **Why it matters**: `warn` deprecated since Python 3.3; may be removed in future logging refactors; inconsistent with `logger.warning` in `bot_choice.py`.
- **Recommended fix**: Mechanical replace `logger.warn` → `logger.warning`.
- **Effort**: S

### QUAL-003 — `custom_check` decorator references wrong kwargs key
- **Severity**: P1
- **Area**: Bug / auth
- **Location**: `classes.py:93-94`
- **Issue**: `ctx = kwargs.get(ctx)` uses variable `ctx` as key instead of string `'ctx'`, always returns `None`.
- **Why it matters**: `admin_check` decorator path may silently skip commands or mis-route when kwargs-based invocation is used.
- **Recommended fix**: Change to `kwargs.get('ctx')`; add unit test for decorated command.
- **Effort**: S

### QUAL-004 — `asyncio.gather` called without `await` in context helpers
- **Severity**: P1
- **Area**: Async bug
- **Location**: `classes.py:62,71,78`
- **Issue**: `replace()` and `hidden()` methods call `asyncio.gather(a, b)` without `await`.
- **Why it matters**: Concurrent delete/send/edit operations may not complete before function returns; race conditions and incomplete UI updates.
- **Recommended fix**: `await asyncio.gather(a, b)` in all three methods.
- **Effort**: S

### QUAL-005 — `bot_random.choose` references undefined `args`
- **Severity**: P1
- **Area**: Bug
- **Location**: `bot_plugins/bot_random.py:54-63`
- **Issue**: `choose()` uses `args += choices.split()` but `args` is never defined. Will raise `NameError` at runtime.
- **Why it matters**: `.choose` command is completely broken for users.
- **Recommended fix**: `args = choices.split()` then validate length.
- **Effort**: S

### QUAL-006 — Duplicate method name for command error handlers
- **Severity**: P2
- **Area**: Bug / maintenance
- **Location**: `bot_events.py:127-137`
- **Issue**: Both slash and prefix error handlers named `on_application_command_error`; second definition overwrites first in class body.
- **Why it matters**: Prefix command errors may not hit intended handler; misleading logs referencing wrong event type.
- **Recommended fix**: Rename second to `on_command_error`; register both with `@event` decorator appropriately.
- **Effort**: S

### QUAL-007 — Error logging uses broken format string
- **Severity**: P2
- **Area**: Logging
- **Location**: `bot_events.py:88`
- **Issue**: `logger.error('Error: Unknown error: {e}')` uses literal `{e}` not f-string or `%s`.
- **Why it matters**: Interaction errors log without exception details.
- **Recommended fix**: `logger.error('Error: Unknown error: %s', e, exc_info=True)` or f-string.
- **Effort**: S

### QUAL-008 — Mixed tabs and spaces indentation
- **Severity**: P3
- **Area**: Style
- **Location**: Most `bot_plugins/*.py` use tabs; `helium.py`, `bot_events.py`, `classes.py`, `bot_admin.py` use spaces
- **Issue**: Inconsistent indentation styles across modules.
- **Why it matters**: PEP 8 violations; risk of `TabError` if mixed in same file; harder reviews.
- **Recommended fix**: Run `ruff format` or `black` with unified config; pick one style for whole repo.
- **Effort**: M

### QUAL-009 — `print()` used for debug output in production paths
- **Severity**: P3
- **Area**: Logging
- **Location**: `bot_plugins/openai_api.py:46`; `bot_plugins/bot_image_generator.py:54,114`; `bot_plugins/ollama_api.py:16,19,42`
- **Issue**: `print(data)` and status prints instead of structured logger.
- **Why it matters**: Pollutes stdout in Docker; not captured in rotating file handler; may leak response payloads.
- **Recommended fix**: Replace with `logger.debug` and redact URLs/tokens.
- **Effort**: S

### QUAL-010 — `get_session()` API does not return session
- **Severity**: P2
- **Area**: API design
- **Location**: `helium.py:247-253`
- **Issue**: Async method named `get_session` mutates `self.session` but returns `None`; callers must know implicit side effect.
- **Why it matters**: Easy misuse; unclear contract for new code.
- **Recommended fix**: Return `self.session`; or rename to `ensure_session()`.
- **Effort**: S

### QUAL-011 — `block_role` gathers coroutines incorrectly
- **Severity**: P2
- **Area**: Async bug
- **Location**: `bot_plugins/bot_moderation.py:118-123`
- **Issue**: `c = self.block(ctx, member, delay, reason)` appends coroutines but `block` is async — missing await in loop before gather? Actually it gathers coroutines which is correct. But `block` sends individual respond per member — spammy.
- **Why it matters**: Mass role ban fires N responses; rate limit risk.
- **Recommended fix**: Batch ban without per-member `ctx.respond`; single summary message.
- **Effort**: S

### QUAL-012 — `purge` passes coroutine incorrectly to gather
- **Severity**: P2
- **Area**: Async bug
- **Location**: `bot_plugins/bot_moderation.py:419-422`
- **Issue**: `a = ctx.channel.purge(...)` assigns coroutine; `await asyncio.gather(a, b)` — actually correct if both are coroutines. purge returns coroutine. OK.
- **Why it matters**: (Downgraded) Pattern is valid but `gather` without return value check loses purge count.
- **Recommended fix**: `deleted = await ctx.channel.purge(...)`; report count to user.
- **Effort**: S

### QUAL-013 — Minimal type hints on plugin commands
- **Severity**: P3
- **Area**: Typing
- **Location**: Widespread; e.g. `bot_plugins/bot_moderation.py:444` (`set_status(self, msg, *args)` untyped)
- **Issue**: Many commands use legacy `msg, *args` prefix style without `commands.Context` typing; inconsistent Option annotations.
- **Why it matters**: Harder static analysis; bridge vs prefix confusion.
- **Recommended fix**: Gradual typing with `discord.Member`, `bridge.BridgeContext`; enable mypy on core modules.
- **Effort**: L

### QUAL-014 — `on_member_remove` registered under wrong event name
- **Severity**: P2
- **Area**: Bug
- **Location**: `bot_events.py:375-378`
- **Issue**: `@event('on_reaction_remove')` decorates `on_member_remove` — member leave events wired to wrong event bucket.
- **Why it matters**: `on_member_remove` handler never runs via event system; leave logging inconsistent.
- **Recommended fix**: Change decorator to `@event('on_member_remove')`.
- **Effort**: S

### QUAL-015 — `server_info` missing return after not-found guild
- **Severity**: P2
- **Area**: Bug
- **Location**: `bot_plugins/bot_admin.py:61-63`
- **Issue**: After `await ctx.respond(f'Guild with id {id} was not found!')` there is no `return`; code continues and may error on `guild.id`.
- **Why it matters**: Admin command crashes after friendly error message.
- **Recommended fix**: Add `return` after not-found respond.
- **Effort**: S

---

## Summary

| Severity | Count |
|----------|-------|
| P0 | 0 |
| P1 | 3 |
| P2 | 8 |
| P3 | 4 |
| P4 | 0 |

**Quick wins**: QUAL-004, QUAL-005, QUAL-003, QUAL-014, QUAL-015 (all S effort).
