#!/usr/bin/env bash
# Figures 1-3 of the pre-distribution note and its post: the check of the text's mempool numbers against the Xatu
# outputs (../xatu/out), then the PNGs and SVGs in light and dark. Runs from any directory.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
python3 -I pd_figs.py check
uv run --no-project --with matplotlib==3.11.2 python3 pd_figs.py plot
uv run --no-project --with matplotlib==3.11.2 python3 pd_figs.py plot dark
