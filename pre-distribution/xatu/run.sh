#!/bin/sh
# Rerun the Xatu coverage queries for one hour of mainnet blocks and summarise them.
# usage: pre-distribution/xatu/run.sh "2026-12-08 10:00:00" "2026-12-08 11:00:00"
# Needs the ethpandaops `panda` CLI (read-only ClickHouse access). Writes the query outputs to
# out/<start>/ beside this script (the per-sentry file gzipped) and prints the summaries.
set -e
T0="$1"; T1="$2"; LOOKBACK="${3:-2 HOUR}"
D="$(cd "$(dirname "$0")" && pwd)"
O="$D/out/$(echo "$T0" | tr ' :' '_-')"
mkdir -p "$O"
for f in coverage_union_by_type public_per_block seen_per_sentry_block sentry_geo; do
  Q=$(sed -e "s/{T0}/$T0/g; s/{T1}/$T1/g; s/{LOOKBACK}/$LOOKBACK/g" "$D/$f.sql" | grep -v '^--')
  panda clickhouse query-raw clickhouse-raw "$Q" 2>&1 | grep -v "Update available" > "$O/$f.json"
done
gzip -f "$O/seen_per_sentry_block.json"
python3 -I "$D/union_by_type.py" "$O/coverage_union_by_type.json"
python3 -I "$D/analyse.py" "$O/public_per_block.json" "$O/seen_per_sentry_block.json.gz"
python3 -I "$D/tails_by_country.py" "$O/public_per_block.json" "$O/seen_per_sentry_block.json.gz" "$O/sentry_geo.json"
