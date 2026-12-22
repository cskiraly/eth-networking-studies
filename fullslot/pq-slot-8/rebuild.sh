#!/usr/bin/env bash
# rebuild.sh: rebuild the readings in out/ behind update 9 of the full-slot report from the compressed logs, and compare
# each with the committed file. Needs bash, xz and Python 3 (no packages). Run from anywhere: bash rebuild.sh. It
# decompresses the logs of logs/ and of ../four-arms/logs/ (the post's, which this update reads too) into a temporary
# directory, keeping their paths, writes each reading there, and prints "same" or the differences for each. With
# --write it first copies the readings into out/.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
FA="$HERE/../four-arms"
T="$(mktemp -d)"
trap 'rm -r -- "$T"' EXIT
for L in "$FA/logs" "$HERE/logs"; do
  (cd "$L" && find . -name '*.log.xz' | while read -r f; do mkdir -p "$T/$(dirname "$f")"; xz -dc "$f" > "$T/${f%.xz}"; done)
done
cd "$T"
R="$FA/read"
one() { local f; f=$(ls $1 2> /dev/null) && [ "$(echo "$f" | wc -l)" = 1 ] && echo "$f" || { echo "not one log: $1" >&2; return 1; }; }
heads() { for f in "$@"; do echo "$(md5sum < "$f" | cut -c1-8) $(head -1 "$f" | grep -o 'md5=[0-9a-f]*') $f"; done; }
socket() { # socket bytes a slot per tier, p50/p99 MB
  awk '/=== slot/ {s=$0; sub(/.*=== slot /,"",s); sub(/ .*/,"",s)}
    /wire \[[a-z]+ [0-9]+\] per node p50\/p99: socket/ {
      match($0,/wire \[[a-z]+/); t=substr($0,RSTART+6,RLENGTH-6); match($0,/socket [0-9]+\/[0-9]+/)
      split(substr($0,RSTART+7,RLENGTH-7),a,"/"); printf "%s %s %.1f/%.1f MB\n", s, t, a[1]/1e6, a[2]/1e6 }' "$1" |
    awk '{k=$2; v[k]=v[k]" | "$1" "$3} END {for (k in v) print k v[k]}' | sort
}
expired() { grep -o 'expired, slot [0-9]: refused on arrival [0-9]* frames ([0-9]* data bytes)' "$1" | sed 's/^/  /' || true; }

# Table 7a and §§2.2-2.3, 2.5: paced disciplined gossipsub (gx) and EIP-8529 beside it (skgx), each with the 12 s drop
# (the report's cells) and without it (A6), seeds 1024, 2048 and 3072.
GX=() NX=() SK=() SN=()
for seed in 1024 2048 3072; do
  if [ $seed = 2048 ]; then GX+=("$(one "rgx/s1/run-gx/logs/sm_gx_*seed2048.log")"); else GX+=("$(one "rgx/s2/run/logs/sm_gx_*seed$seed.log")"); fi
  NX+=("$(one "rgx/noexp/run-$seed/logs/sm_gx_*seed$seed.log")")
  SK+=("$(one "rarms/run-skgx[ab]/logs/sm_gx_*woofsk4_bgpqspec_expvotes12000-ptc12000_seed$seed.log")")
  SN+=("$(one "rgx/noexp/run-skgx-$seed/logs/sm_gx_*seed$seed.log")")
done
{
  heads "${GX[@]}" "${NX[@]}" "${SK[@]}" "${SN[@]}"
  echo "== s41table, each cell the range over seeds 1024, 2048 and 3072"
  python3 -I "$R/s41table.py" --arm "gx, 12 s drop" "${GX[@]}" --arm "gx, no drop" "${NX[@]}" \
    --arm "skgx, 12 s drop" "${SK[@]}" --arm "skgx, no drop" "${SN[@]}"
  for i in 0 1 2; do
    echo "== slotshares p99, $(echo "${NX[$i]}" | grep -o 'seed[0-9]*'): gx 12 s drop, gx no drop, skgx 12 s drop, skgx no drop"
    python3 -I "$R/slotshares.py" --tiers pools,vps,upper,mid,home --p99 "${GX[$i]}" "${NX[$i]}" "${SK[$i]}" "${SN[$i]}" |
      grep -v '^  \['
  done
  for f in "${GX[@]}" "${NX[@]}" "${SK[@]}" "${SN[@]}"; do
    echo "== $f"
    echo "  socket bytes a slot, p50/p99 MB"; socket "$f" | sed 's/^/  /'
    echo "  expired"; expired "$f"
  done
} > t7a.out

# Table 16a: PQ-Gasper at the worst-case payloads without the drop (Q9), lanes A-F, three seeds each.
{
  for lane in a:"gx, 1.68 MB" b:"gx, home publisher, 1.68 MB" c:"gx, 5.6 MB" d:"skgx, 1.68 MB" \
              e:"skgx, 5.6 MB" f:"skgx, home publisher, 1.68 MB"; do
    l=${lane%%:*} name=${lane#*:}
    L=()
    for seed in 1024 2048 3072; do L+=("$(one "rgx/noexp/stress/run-$l/logs/sm_*seed$seed.log")"); done
    echo "#### lane ${l^^}: $name"
    heads "${L[@]}"
    echo "== s41table, each cell the range over seeds 1024, 2048 and 3072"
    python3 -I "$R/s41table.py" --arm "$name" "${L[@]}"
    for f in "${L[@]}"; do
      echo "== $(echo "$f" | grep -o 'seed[0-9]*'): the payload at all members, slots 1-4"
      grep 'kind payload, all members' "$f" | grep -o 'by the cutoff.*' | sed 's/^/  /'
      echo "  expired"; expired "$f"
    done
  done
} > t16a.out

# Table 17a: pq-orbit's steady slot at v7's sizes: gs and sp2 21+0 (v7sizes), gx with the drop and sp2 21+21
# (orbit-acdc G, S, A, B) and gx without the drop (orbit-acdc X, seed 1024 only).
V7="$(ls pqorbit/runs/v7sizes/v[12]/logs/*.log)"
AC="$(ls pqorbit/runs/orbit-acdc/[gsabx]/logs/*.log)"
{
  # shellcheck disable=SC2086
  heads $V7 $AC
  for f in $V7 $AC; do
    echo "#### $f"
    python3 -I "$HERE/read/readiness.py" "$f" | tail -n +2
    echo "  socket bytes a slot, p50/p99 MB"; socket "$f" | sed 's/^/    /'
    echo "  expired"; expired "$f"
  done
} > t17a.out

# Table 17b: pq-orbit's stress slots at Izar's sizes, 27 cells: three points x gs, gx (with the drop), sp2 21+21 x
# three seeds.
{
  for f in pqorbit/runs/stress-izar/*/logs/*.log; do
    echo "#### $f"
    heads "$f"
    python3 -I "$HERE/read/readiness.py" "$f" | tail -n +2
    echo "  the payload at all members, slots 1-4"
    grep 'kind payload, all members' "$f" | grep -o 'by the cutoff.*' | sed 's/^/    /'
  done
} > t17b.out

# Table 16: PQ-Gasper at the worst-case payloads with the drop for paced disciplined gossipsub, every arm, three seeds
# (844). r844-sec210.py reads the logs beside it, in run-844a/ and run-844b/, so it runs from a copy in rarms/.
cp "$HERE/read/r844-sec210.py" rarms/
(cd rarms && python3 -I r844-sec210.py) > t16.out

# Table 17: pq-orbit's earlier slot (D1's sizes) at 1,677,293 B from a staking operator and from a home builder, at
# 5,584,284 B, and for SEACAST and seacast-go also at 6,632,860 B and 10,485,756 B; three seeds each.
# Gossipsub-Plus with the drop (gx843), gossipsub and SEACAST at 21+0 (step4a at seed 1024, stress841 at 2048 and
# 3072, and stress841's pqoh rerun of step4a's SEACAST 1.68 MB cell at 1024 on its binary): readiness.py.
# seacast-go in Wavetank (wavetank/pqorbit/box/po5, po9a, po9b): read-po.py's delivery rows, then readiness.py's
# p50/p99 from release (Wavetank's logs have no readiness lines).
{
  for f in pqorbit/runs/gx843/k*/logs/*_pqop*.log pqorbit/runs/step4a/*/*.log pqorbit/runs/stress841/*/logs/*.log; do
    echo "#### $f"
    heads "$f"
    python3 -I "$HERE/read/readiness.py" "$f" | tail -n +2
  done
  for f in wavetank/pqorbit/box/*/sm/*/test.log; do
    echo "#### $f"
    heads "$f"
    python3 -I "$HERE/read/read-po.py" "$f" | tail -n +2
    python3 -I "$HERE/read/readiness.py" "$f" | tail -n +2
  done
} > t17.out

OUTS="t7a.out t16.out t16a.out t17.out t17a.out t17b.out"
if [ "${1:-}" = --write ]; then mkdir -p "$HERE/out"; for f in $OUTS; do cp "$f" "$HERE/out/"; done; fi
st=0
for f in $OUTS; do
  if cmp -s "$f" "$HERE/out/$f"; then echo "$f: same"; else echo "$f: differs"; diff "$HERE/out/$f" "$f" || true; st=1; fi
done
exit $st
