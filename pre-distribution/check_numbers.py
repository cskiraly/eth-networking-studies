"""Recompute the mempool numbers that the pre-distribution note and its post quote.

Run from the repository's top directory:
    python3 -I pre-distribution/check_numbers.py pre-distribution/xatu/out

For each hour it prints the payload count, the seen shares by count and by bytes (summed over types), the type-3
(blob transaction) seen share, and the median per payload of (bytes_pub - 8 * n_pub) / bytes_all over all payloads,
the median avoidable share after 8-byte references that the texts quote; the
same median with 32-byte references (full hashes or SSZ roots), and the share of the bytes any sentry ever reported
(`bytes_ever`: from the lookback's start to a minute after the hour), which bounds how much of the unseen bytes arrived
late.
"""
import json
import statistics
import sys

HOURS = ["2026-12-03_16-00-00", "2026-12-06_22-00-00", "2026-12-08_10-00-00"]


def rows(path):
    d = json.load(open(path))
    cols = d["columns"]
    return [dict(zip(cols, r)) for r in d["rows"]]


def main(base):
    for h in HOURS:
        u = rows(f"{base}/{h}/coverage_union_by_type.json")
        n_all = sum(int(r["n_all"]) for r in u)
        n_seen = sum(int(r["n_before_slot"]) for r in u)
        b_all = sum(int(r["bytes_all"]) for r in u)
        b_seen = sum(int(r["bytes_before_slot"]) for r in u)
        t3 = [r for r in u if r["type"] == "3"]
        p = rows(f"{base}/{h}/public_per_block.json")
        # Over every payload, as the note's Appendix A computes it: a payload without public transactions counts as 0.
        # (Over the payloads with public transactions only, the medians are 29.4, 26.8 and 30.3 %.)
        def median_saving(id_bytes):
            return statistics.median((int(r["bytes_pub"]) - id_bytes * int(r["n_pub"])) / int(r["bytes_all"])
                                     for r in p if int(r["bytes_all"]) > 0)
        n_payloads = sum(1 for r in p if int(r["bytes_all"]) > 0)
        b_ever = sum(int(r["bytes_ever"]) for r in u)
        print(f"{h}: payloads {len(p)}; count {n_seen}/{n_all} = {n_seen / n_all:.4f}; "
              f"bytes {b_seen}/{b_all} = {b_seen / b_all:.4f}; "
              f"type 3 {t3[0]['n_before_slot']}/{t3[0]['n_all']} = "
              f"{int(t3[0]['n_before_slot']) / int(t3[0]['n_all']):.4f}; "
              f"median avoidable after ids {median_saving(8):.4f} over {n_payloads} payloads, "
              f"{median_saving(32):.4f} with 32-byte ids; bytes ever reported {b_ever / b_all:.4f}")


if __name__ == "__main__":
    main(sys.argv[1])
