#!/usr/bin/env bash
# rebuild.sh: rebuild every reading in out/ from the compressed logs in logs/, and compare each with the committed file.
# Needs bash, xz and Python 3 (no packages). Run from anywhere: bash rebuild.sh. It decompresses the logs into a
# temporary directory, keeping their paths, writes each reading there, and prints "same" or the differences for each.
# With --write it first copies the readings into out/.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
T="$(mktemp -d)"
trap 'rm -r -- "$T"' EXIT
cd "$HERE/logs"
find . -name '*.log.xz' | while read -r f; do mkdir -p "$T/$(dirname "$f")"; xz -dc "$f" > "$T/${f%.xz}"; done
cd "$T"
R="$HERE/read"
pre=sm_gs_pq_a1953_b2548_n1000_sl4_sp0_dl5000_deg100_agtierpools_v32_thpoff_intern_early_stread_chunk_gcl262144_
gxp=sm_gx_pq_a1953_b2548_n1000_sl4_sp0_dl5000_deg100_agtierpools_v32_thpoff_intern_early_stread_chunk_gcl262144_
mem=sub2_mpoolsall-vpsboth75-uppereach6-mideach6_rel3000

# The aggregates alone, as the spec has it (three seeds) and with all 64 sent (seed 1024): the twelve cells of the
# companion measurement, in this order.
GS1024="rarms/run-ctl/logs/${pre}p8_k8_${mem}_bgpqspec_seed1024.log"
GS2048="rctl/s2/tlink/logs/${pre}p96_k96_${mem}_bgpqspec_tl50_seed2048.log"
GS3072="rarms/run-p1sk/logs/${pre}p60_k96_${mem}_bgpqspec_seed3072.log"
SK1024="rarms/run-skp96/logs/${pre}p88_k96_${mem}_woofsk4_bgpqspec_seed1024.log"
SK2048="rarms/run-sktl/logs/${pre}p88_k96_${mem}_woofsk4_tl50_bgpqspec_seed2048.log"
SK3072="rarms/run-p1sk/logs/${pre}p60_k96_${mem}_woofsk4_bgpqspec_seed3072.log"
SG1024="rarms/run-sgr/logs/${pre}p88_k96_${mem}_sgrowsp2_bgpqspec_seed1024.log"
SG2048="rarms/run-sgr/logs/${pre}p88_k96_${mem}_sgrowsp2_tl50_bgpqspec_seed2048.log"
SG3072="rarms/run-p1sg/logs/${pre}p60_k96_${mem}_sgrowsp2_bgpqspec_seed3072.log"
GS64="rnoskip/gs/logs/${pre}p16_k16_${mem}_bgpqspec_noskip_nosubset_seed1024.log"
SK64="rarms/run-p1sk/logs/${pre}p60_k96_${mem}_woofsk4_bgpqspec_noskip_nosubset_seed1024.log"
SG64="rarms/run-p1sg/logs/${pre}p60_k96_${mem}_sgrowsp2_bgpqspec_noskip_nosubset_seed1024.log"
# SEACAST with all 64 sent and without pq-silver's hold (seed 1024).
SG64OFF="rarms/run-p1ro/logs/${pre}p60_k96_${mem}_sgrowsp2_aggruleoff_bgpqspec_noskip_nosubset_seed1024.log"
# The full-slot report's EIP-8529 + gossipsub cell at seed 2048 (no time line): the second draw of that seed.
SK2048B="rarms/run-t6/logs/${pre}p30_k96_${mem}_woofsk4_bgpqspec_seed2048.log"
# EIP-8529 beside paced disciplined gossipsub, three seeds, and its control on the same build (EIP-8529 + gossipsub,
# seed 2048). The fifth log, paced disciplined gossipsub with all 64 sent, is the build's other control.
SKGX="rarms/run-skgxa/logs/${gxp}p60_k96_${mem}_woofsk4_bgpqspec_expvotes12000-ptc12000_seed1024.log
rarms/run-skgxb/logs/${gxp}p60_k96_${mem}_woofsk4_bgpqspec_expvotes12000-ptc12000_seed2048.log
rarms/run-skgxa/logs/${gxp}p60_k96_${mem}_woofsk4_bgpqspec_expvotes12000-ptc12000_seed3072.log"
SKC="rarms/run-skgxb/logs/${pre}p60_k96_${mem}_woofsk4_bgpqspec_seed2048.log"

python3 -I "$R/agg_only.py" \
  gossipsub 1024 "$GS1024" gossipsub 2048 "$GS2048" gossipsub 3072 "$GS3072" \
  EIP-8529 1024 "$SK1024" EIP-8529 2048 "$SK2048" EIP-8529 3072 "$SK3072" \
  SEACAST 1024 "$SG1024" SEACAST 2048 "$SG2048" SEACAST 3072 "$SG3072" \
  "gossipsub, all 64" 1024 "$GS64" "EIP-8529, all 64" 1024 "$SK64" "SEACAST, all 64" 1024 "$SG64" > part1.out

python3 -I "$R/agg_only.py" \
  "EIP-8529, the report's cell" 2048 "$SK2048B" "SEACAST, all 64, without the hold" 1024 "$SG64OFF" > extra.out

python3 -I "$R/aggsent.py" "$SK1024" "$SK2048" "$SK2048B" "$SK3072" "$SG1024" "$SG2048" "$SG3072" "$GS2048" \
  > aggsent.out

python3 -I "$R/agg_bytes.py" "gossipsub 1024" "$GS1024" "gossipsub 3072" "$GS3072" \
  "EIP-8529 1024" "$SK1024" "EIP-8529 3072" "$SK3072" "SEACAST 1024" "$SG1024" "SEACAST 3072" "$SG3072" \
  "SEACAST all 64 1024" "$SG64" "SEACAST all 64 without the hold 1024" "$SG64OFF" "EIP-8529 all 64 1024" "$SK64" \
  > agg_bytes.out

{
  echo "== shares in time, each cell the range over seeds 1024, 2048, 3072: EIP-8529 + paced disciplined gossipsub"
  # shellcheck disable=SC2086
  python3 -I "$R/s41table.py" --arm "EIP-8529 + paced disciplined gossipsub" $SKGX
  echo "== the build check: EIP-8529 + gossipsub at seed 2048 on the report's build and on this arm's"
  python3 -I "$R/s41table.py" --arm "EIP-8529 + gossipsub, the report's build" "$SK2048B" \
    --arm "EIP-8529 + gossipsub, this arm's build" "$SKC"
  for f in $SKGX; do
    echo "== p99 from release, $(echo "$f" | grep -o 'seed[0-9]*')"
    python3 -I "$R/slotshares.py" --tiers pools,vps,upper,mid,home --p99 "$f" | grep -v '^  \['
  done
  for f in $SKGX; do
    echo "== socket bytes a slot, p50/p99 MB, $(echo "$f" | grep -o 'seed[0-9]*')"
    awk '/=== slot/ {s=$0; sub(/.*=== slot /,"",s); sub(/ .*/,"",s)}
      /wire \[[a-z]+ [0-9]+\] per node p50\/p99: socket/ {
        match($0,/wire \[[a-z]+/); t=substr($0,RSTART+6,RLENGTH-6); match($0,/socket [0-9]+\/[0-9]+/)
        split(substr($0,RSTART+7,RLENGTH-7),a,"/"); printf "%s %s %.1f/%.1f MB\n", s, t, a[1]/1e6, a[2]/1e6 }' "$f" |
      awk '{k=$2; v[k]=v[k]" | "$1" "$3} END {for (k in v) print k v[k]}' | sort
  done
} > skgx.out

if [ "${1:-}" = --write ]; then cp part1.out extra.out aggsent.out agg_bytes.out skgx.out "$HERE/out/"; fi
st=0
for f in part1.out extra.out aggsent.out agg_bytes.out skgx.out; do
  if cmp -s "$f" "$HERE/out/$f"; then echo "$f: same"; else echo "$f: differs"; diff "$HERE/out/$f" "$f" || true; st=1; fi
done
exit $st
