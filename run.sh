#!/bin/sh
# Portable local launcher (OPS-004). Prefer: docker compose up -d

set -e
cd "$(dirname "$0")"

if [ -f ./venv/bin/activate ]; then
	# shellcheck disable=SC1091
	. ./venv/bin/activate
fi

exec python3 helium.py
