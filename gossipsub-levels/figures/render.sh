#!/usr/bin/env bash
# The figures of the note "Gossipsub-Plus and Gossipsub-PushPull in simulation". Unpack the logs first (see ../README.md), then:
#   bash render.sh LOGS
# It computes the tables from the logs, checks every number of the figures against them, and draws the five PNGs.
set -euo pipefail
logs=$(readlink -f "${1:?the folder with the unpacked logs}")
cd "$(dirname "$(readlink -f "$0")")"
tables=$(mktemp)
python3 -I ../tables.py "$logs" > "$tables"
python3 figures.py data "$logs" "$tables" > /dev/null
uv run --no-project --with matplotlib==3.11.2 python3 figures.py plot
rm "$tables"
