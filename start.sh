#!/bin/bash
# Legacy host bootstrap with screen (OPS-005).
# Prefer Docker for production: docker compose up -d

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

if command -v docker >/dev/null 2>&1 && [ -f "$SCRIPT_DIR/docker-compose.yml" ]; then
	echo "Tip: use 'docker compose up -d' from $SCRIPT_DIR for supervised deploy."
fi

sleep 15
screen -dmS helium bash -c "bash '$SCRIPT_DIR/run.sh'"
