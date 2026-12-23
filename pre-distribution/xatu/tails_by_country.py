"""Per-collector tails of the missed public bytes, grouped by the country Xatu records for each collector.

usage: python3 -I tails_by_country.py out/<hour>/public_per_block.json out/<hour>/seen_per_sentry_block.json.gz \
           out/<hour>/sentry_geo.json

For each collector (sentry name and implementation, as analyse.py keys them) it takes the bytes of a block's public
transactions that the collector had not seen before the slot, over the blocks with public transactions, and prints
the 99th percentile and the largest miss. The percentile is analyse.py's q(), linear interpolation between ranks.
It then gives each country's range of those values, and the collectors whose in-hour event count in sentry_geo.json
is zero (an outage of the whole hour); theory.md section 2.2 cites both.
"""
import gzip
import json
import sys


def load(path):
    opener = gzip.open if path.endswith(".gz") else open
    text = opener(path, "rt").read()
    data = json.loads(text[: text.rfind("}") + 1])
    return [dict(zip(data["columns"], row)) for row in data["rows"]]


def q(values, p):
    values = sorted(values)
    if not values:
        return float("nan")
    k = (len(values) - 1) * p
    lo = int(k)
    hi = min(lo + 1, len(values) - 1)
    return values[lo] + (values[hi] - values[lo]) * (k - lo)


def main():
    blocks = {int(r["slot"]): r for r in load(sys.argv[1])}
    seen = load(sys.argv[2])
    geo = load(sys.argv[3])
    country = {(g["sentry"].split("/")[-1], g["impl"]): g["country"] for g in geo}
    events = {(g["sentry"].split("/")[-1], g["impl"]): int(g["events"]) for g in geo}

    per_sentry = {}
    for r in seen:
        key = (r["sentry"].split("/")[-1], r["impl"])
        per_sentry.setdefault(key, {})[int(r["slot"])] = int(r["bytes_seen"])

    by_country = {}
    print(f"{'sentry':60} {'impl':8} {'cc':3} {'p99 B':>8} {'max B':>7} {'events':>8}")
    for key in sorted(per_sentry):
        miss = []
        for slot, b in blocks.items():
            if int(b["n_pub"]) == 0:
                continue
            miss.append(int(b["bytes_pub"]) - per_sentry[key].get(slot, 0))
        p99, mx = q(miss, 0.99), max(miss)
        cc = country.get(key, "?")
        by_country.setdefault(cc, []).append((p99, mx, key))
        print(f"{key[0][:60]:60} {key[1]:8} {cc:3} {p99:8.0f} {mx:7d} {events.get(key, 0):8d}")

    print()
    for cc in sorted(by_country, key=str):
        rows = by_country[cc]
        print(f"{cc}: {len(rows)} collectors, p99 {min(r[0] for r in rows):.0f}-{max(r[0] for r in rows):.0f} B, "
              f"max {min(r[1] for r in rows)}-{max(r[1] for r in rows)} B")
    silent = [k for k in per_sentry if events.get(k, 0) == 0]
    print(f"collectors with no in-hour events in sentry_geo.json: {len(silent)} {silent}")


if __name__ == "__main__":
    main()
