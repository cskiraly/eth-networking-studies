#!/usr/bin/env bash
# draw.sh: redraw the post's six figures from the compressed logs in logs/ and the CSVs in data/, and compare each with
# the committed PNG in figures/. Needs bash, xz, Python 3 with pycairo, and the Lato font. Run from anywhere:
# bash draw.sh. It lays out a temporary directory the way the scripts in draw/ expect (fullslot/figures/ for the
# scripts and CSVs, pqspec/ for the reader slotshares.py and the logs), draws there, and prints "same" or "differs"
# for each figure. With --write it then copies the drawn PNGs into figures/.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
T="$(mktemp -d)"
trap 'rm -r -- "$T"' EXIT
mkdir -p "$T/fullslot/figures" "$T/pqspec"
cp "$HERE"/draw/*.py "$HERE"/data/*.csv "$T/fullslot/figures/"
cp "$HERE/read/slotshares.py" "$T/pqspec/"
cd "$HERE/logs"
find . -name '*.xz' | while read -r f; do mkdir -p "$T/pqspec/$(dirname "$f")"; xz -dc "$f" > "$T/pqspec/${f%.xz}"; done
cd "$T/fullslot/figures"
python3 -B post_figures.py
for f in slot seacast delivery time_bytes traffic expiry; do
  if cmp -s "fig_post_$f.png" "$HERE/figures/fig_post_$f.png"; then echo "fig_post_$f.png: same"; else echo "fig_post_$f.png: differs"; fi
done
if [ "${1:-}" = --write ]; then cp fig_post_*.png "$HERE/figures/"; echo "copied into figures/"; fi
