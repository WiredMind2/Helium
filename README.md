# Helium

Helium is a feature-rich Discord bot built on [py-cord](https://github.com/Pycord-Development/pycord) with prefix and slash (bridge) commands, plugin modules, and persistent JSON settings.

## Requirements

- Python **3.12+** (see `Dockerfile`)
- A Discord bot application and token ([Discord Developer Portal](https://discord.com/developers/applications))

## Quick start

```bash
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.lock
pip install --no-deps googletrans==4.0.0rc1
pip install -r requirements-dev.txt   # optional: tests, ruff, mypy

# Configure secrets (see below), then:
python helium.py
```

For local development without environment variables, create `token_secret.py` at the repo root (gitignored):

```python
helium = "YOUR_DISCORD_BOT_TOKEN"
will_i_am_id = 123456789012345678  # super-admin Discord user ID
# Optional API keys for chatbot plugins:
# GROQ_API_KEY = "..."
# CHAT_GPT_API_KEY = "..."
```

Prefer environment variables in production and Docker.

## Environment variables

| Variable | Required | Description |
|----------|----------|-------------|
| `DISCORD_TOKEN` | Yes (or `token_secret.helium`) | Bot token from the Developer Portal |
| `HELIUM_SUPER_ADMIN` | Yes (or `token_secret.will_i_am_id`) | Discord user ID with global admin override |
| `HELIUM_CHATBOT_PROVIDER` | No | `OpenAI`, `Groq`, or `Ollama` (default: `Groq`) |
| `GROQ_API_KEY` | For Groq chatbot | Groq API key |
| `OPENAI_API_KEY` / `CHAT_GPT_API_KEY` | For OpenAI chatbot | OpenAI API key |
| `HELIUM_LOG_FILE` | No | Log file path; set to empty string for stdout-only (Docker) |
| `HELIUM_MC_SOCKET_HOST` | No | Minecraft logger socket host (default: `localhost`) |
| `HELIUM_MC_SOCKET_PORT` | No | Minecraft logger socket port (default: `14444`) |
| `HELIUM_MC_LOGGER_SCRIPT` | No | Path to MC bridge script if using the logger plugin |

## Discord permissions

When inviting the bot, enable at least:

- **Read Messages / View Channels**
- **Send Messages** and **Embed Links**
- **Add Reactions** (reaction polls, ranks)
- **Manage Messages** (moderation, purge)
- **Manage Roles** (reaction roles, ranks)
- **Use Slash Commands**
- **Attach Files** (image generator, attachments)

Grant only what your server needs; admin-only commands additionally check guild admin / configured super-admin.

## Docker

```bash
docker build -t helium .
docker run --rm -e DISCORD_TOKEN=... -e HELIUM_SUPER_ADMIN=... helium
```

`docker-compose.yml` is available for local stacks. Logs go to stdout when `HELIUM_LOG_FILE=` is unset (see `Dockerfile` / `log_formatter.py`).

## Graceful shutdown (OPS-007)

On SIGTERM/SIGINT, `Bot.close()`:

1. Closes the shared `aiohttp` session
2. Stops the Minecraft logger subprocess (`cleanup_mc_logger` when present)
3. Atomically saves `bot_settings` JSON
4. Closes the Discord client

Use `docker stop` (not `kill -9`) so the process can flush settings.

## VS Code debugging (TEST-005)

`.vscode/launch.json` includes **Python: Module** — launches `python -m helium` with `justMyCode: false`. Set `DISCORD_TOKEN` and `HELIUM_SUPER_ADMIN` in your launch env or `.env` (never commit secrets).

## Architecture note: SlashCommand patch (ARCH-003)

`helium.py` monkey-patches `discord.commands.SlashCommand._check_required_params` so bridge/prefix callbacks that only take `context` pass py-cord’s internal validation. This is **fragile across py-cord upgrades** — keep `py-cord` pinned in `requirements.lock` and re-test after bumps. Long-term: upstream fix or a thin registration wrapper instead of patching globals.

## Plugins

Production plugins are loaded from an explicit allowlist in `bot_plugins/manifest.py` (`PRODUCTION_PLUGINS`). API helper modules (`groq_api`, `openai_api`, etc.) are excluded from auto-load.

## Development

```bash
ruff check .
mypy                    # scoped to core modules in pyproject.toml
pytest
```

CI (`.github/workflows/ci.yml`) runs ruff, pytest, mypy (non-blocking), pip-audit (non-blocking), and `docker build` on push/PR. Dependabot watches `requirements.txt` / lockfile weekly.

## Project layout

```
helium.py           # Bot entry, settings persistence, SlashCommand patch
bot_events.py       # Event handlers, logging, prefix parsing
classes.py          # Custom bridge/context helpers
bot_plugins/        # Plugin modules (moderation, levels, chatbot, …)
bot_settings        # Runtime JSON state (gitignored)
tests/              # pytest suite (no live Discord token required)
```

## License

See repository owner for license terms.
