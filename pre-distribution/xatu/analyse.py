#!/usr/bin/env python3
"""Summarise the per-block public share and each sentry's misses from the Xatu query outputs.

usage: analyse.py <public_per_block.json> <seen_per_sentry_block.json>

The inputs are the JSON outputs of `panda clickhouse query-raw` for public_per_block.sql and
seen_per_sentry_block.sql over the same window (run.sh writes them). "Public" means seen by any
Xatu mempool sentry before the block's slot started. A sentry's miss in a block is the number of
the block's public transactions it had not seen before the slot started. Blocks in which a
sentry saw no public transaction at all are counted as a miss of every public transaction,
unless the sentry saw nothing in the whole window (then it is left out).
"""
import gzip
import json
import statistics
import sys


def load(path):
    opener = gzip.open if path.endswith(".gz") else open
    text = opener(path, "rt").read()
    data = json.loads(text[: text.rfind("}") + 1])
    cols = data["columns"]
    return [dict(zip(cols, row)) for row in data["rows"]]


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

    n_all = sum(int(b["n_all"]) for b in blocks.values())
    bytes_all = sum(int(b["bytes_all"]) for b in blocks.values())
    n_pub = sum(int(b["n_pub"]) for b in blocks.values())
    bytes_pub = sum(int(b["bytes_pub"]) for b in blocks.values())
    print(f"blocks {len(blocks)}, transactions {n_all}, bytes {bytes_all}")
    print(f"public before the slot: {n_pub} transactions ({n_pub / n_all:.1%}), {bytes_pub} bytes ({bytes_pub / bytes_all:.1%})")
    print(f"per block: transactions p50 {q([int(b['n_all']) for b in blocks.values()], 0.5):.0f}, "
          f"bytes p50 {q([int(b['bytes_all']) for b in blocks.values()], 0.5):.0f}, "
          f"public transactions p50 {q([int(b['n_pub']) for b in blocks.values()], 0.5):.0f}")

    shares = [int(b["bytes_pub"]) / int(b["bytes_all"]) for b in blocks.values() if int(b["bytes_all"]) > 0]
    print("public share of a block's bytes, quantiles over blocks:",
          ", ".join(f"p{int(p * 100)} {q(shares, p):.1%}" for p in (0.1, 0.25, 0.5, 0.75, 0.9)))
    nshares = [int(b["n_pub"]) / int(b["n_all"]) for b in blocks.values() if int(b["n_all"]) > 0]
    print("public share of a block's transactions, quantiles over blocks:",
          ", ".join(f"p{int(p * 100)} {q(nshares, p):.1%}" for p in (0.1, 0.25, 0.5, 0.75, 0.9)))

    per_sentry = {}
    for r in seen:
        key = (r["sentry"].split("/")[-1], r["impl"])
        per_sentry.setdefault(key, {})[int(r["slot"])] = (int(r["n_seen"]), int(r["bytes_seen"]))

    print()
    print("per sentry: misses of public transactions per block (count; bytes), over the blocks with public transactions")
    print(f"{'sentry':52} {'impl':8} {'blocks 0 miss':>13} {'p50':>5} {'p90':>5} {'max':>5} {'mean':>6} {'mean B':>8} {'miss share':>10}")
    rows = []
    for key, by_slot in per_sentry.items():
        misses, miss_bytes = [], []
        for slot, b in blocks.items():
            npub, bpub = int(b["n_pub"]), int(b["bytes_pub"])
            if npub == 0:
                continue
            ns, bs = by_slot.get(slot, (0, 0))
            misses.append(npub - ns)
            miss_bytes.append(bpub - bs)
        zero = sum(1 for m in misses if m == 0) / len(misses)
        share = sum(misses) / n_pub
        rows.append((key, zero, q(misses, 0.5), q(misses, 0.9), max(misses), statistics.mean(misses),
                     statistics.mean(miss_bytes), share))
    for key, zero, p50, p90, mx, mean, meanb, share in sorted(rows, key=lambda r: r[-1]):
        print(f"{key[0][:52]:52} {key[1]:8} {zero:13.1%} {p50:5.0f} {p90:5.0f} {mx:5d} {mean:6.2f} {meanb:8.0f} {share:10.2%}")


if __name__ == "__main__":
    main()
