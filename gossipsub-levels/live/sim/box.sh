#!/bin/bash
# box.sh LIST OUT: runs the lines "NAME KEY=VALUE ..." of LIST side by side, one simulation each, output in OUT/NAME.txt.
# Settings: WIDTH (pieces at once), LIMIT (s a piece), CPUS, FLOOR (GiB; below it the watchdog stops this script's own process group). Run it in tmux.
set -u
LIST=$1 OUT=$2 WIDTH=${WIDTH:-48} CPUS=${CPUS:-0-35,86-121} FLOOR=${FLOOR:-10}
[ "$(ps -o pgid= $$ | tr -d ' ')" = $$ ] || { echo "start it as the leader of its own process group"; exit 1; }
mkdir "$OUT" || exit 1
taskset -pc "$CPUS" $$ > /dev/null
echo "$(date +%T) start $LIST" | tee "$OUT/cells.log"
( while sleep 5; do
    a=$(awk '/MemAvailable/ {print int($2 / 1048576)}' /proc/meminfo)
    [ "$a" -ge "$FLOOR" ] || { echo "$(date +%T) $a GiB available: stopped" >> "$OUT/cells.log"; kill -TERM -- -$$; }
  done ) & W=$!
while read -r name set; do
  while [ "$(jobs -rp | wc -l)" -gt "$WIDTH" ]; do wait -n; done
  ( env $set EVENTS=1 GOMAXPROCS=2 choom -n 1000 -- /usr/bin/time -f 'TIME %e s %M KiB' timeout ${LIMIT:-600} ./slownode.test -test.v -test.run TestSlowNode > "$OUT/$name.txt" 2>&1
    rc=$?; echo "$(date +%T) $name rc $rc" >> "$OUT/cells.log" ) &
done < "$LIST"
for p in $(jobs -rp); do [ "$p" = $W ] || wait "$p"; done
kill $W
echo "$(date +%T) end" | tee -a "$OUT/cells.log"
