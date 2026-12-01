#!/usr/bin/env bash
# Launch Port Plunder in the current terminal.
cd "$(dirname "$0")" || exit 1
exec python3 -m portplunder "$@"
