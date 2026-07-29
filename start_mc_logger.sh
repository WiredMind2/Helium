#!/bin/sh
# MC bridge launcher — configure via env (PLUGIN-007 / OPS-008).
# HELIUM_MC_LOGGER_SCRIPT: path to bot_discord_logger.py (required)
# HELIUM_MC_HOST / HELIUM_MC_PORT: optional MC server (passed to logger if set)

set -e

WEBHOOK_URL="${1:-}"
if [ -z "$WEBHOOK_URL" ]; then
	echo "Usage: $0 <discord_webhook_url>" >&2
	exit 1
fi

LOGGER_SCRIPT="${HELIUM_MC_LOGGER_SCRIPT:-}"
if [ -z "$LOGGER_SCRIPT" ] || [ ! -f "$LOGGER_SCRIPT" ]; then
	echo "Set HELIUM_MC_LOGGER_SCRIPT to the bot_discord_logger.py path." >&2
	exit 1
fi

MC_ARGS=""
if [ -n "${HELIUM_MC_HOST:-}" ]; then
	MC_ARGS="$MC_ARGS --host ${HELIUM_MC_HOST}"
fi
if [ -n "${HELIUM_MC_PORT:-}" ]; then
	MC_ARGS="$MC_ARGS --port ${HELIUM_MC_PORT}"
fi

exec python3 "$LOGGER_SCRIPT" "$WEBHOOK_URL" $MC_ARGS
