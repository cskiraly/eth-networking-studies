#!/usr/bin/env python3
"""read-po.py LOG [LOG2]: the delivery rows of a pq-orbit cell's log (Wavetank's test.log or D1's cell log), one per
(slot, kind, set): the votes' aggregators, all nodes and five tiers, and each background kind's all members and five
tiers (po-known.txt, prediction 9: 31 rows a slot). For each row: pairs P, delivered by the cutoff P', undelivered at
the slot's end U, p99 from release (None when the log says "p99 censored"). With one log it prints the rows and checks
predictions 4 and 6's form (every pair by the cutoff, U = 0; the votes' p99 at most 1,000 ms). With two logs it pairs
the rows (prediction 9): rows missing on a side or with another P, the largest share differences, and the p99 ratios
LOG / LOG2 of the rows where neither is censored. Run with python3 -I:
  python3 -I notes/wavetank/pqorbit/read-po.py notes/wavetank/pqorbit/box/po1/sm/po-sg-1024-po-1/test.log
"""
import re
import statistics
import sys

SLOT = re.compile(r"=== slot (\d+)/(\d+):")
ROW = re.compile(
    r"^\s*(?:\S+\.go:\d+:)?\s*(?P<label>aggregators \(\d+\)|all nodes \(\d+\)|tier \w+ \(\d+\)|kind \w+, (?:all members|tier \w+)):"
    r".*?(?P<P>\d+) pairs; from release (?P<pct>.*?); by the cutoff \((?P<cut>\d+)s after the slot's start\) "
    r"(?P<Pp>\d+)/(?P=P) \([0-9.]+\); undelivered at the slot's end (?P<U>\d+)")


def rows(path):
    out, slot = {}, None
    for line in open(path, errors="replace"):
        m = SLOT.search(line)
        if m:
            slot = int(m.group(1))
            continue
        m = ROW.match(line)
        if not m or slot is None:
            continue
        lab = re.sub(r" \(\d+\)$", "", m.group("label"))
        if not lab.startswith("kind "):
            lab = "votes, " + lab
        # Only "p99 censored" censors the p99: a line may say "p99 10135ms max censored", where one pair is
        # undelivered and only the max is unknown (read-po.py took any "censored" for the p99's until 12 December).
        p99 = re.search(r"p99 (\d+)ms", m.group("pct"))
        cens = re.search(r"\bp99 censored\b", m.group("pct")) is not None
        if cens == (p99 is not None):
            sys.exit(f"read-po.py: {path}: slot {slot} {lab}: no p99 or two: {m.group('pct')!r}")
        key = (slot, lab)
        if key in out:
            sys.exit(f"read-po.py: {path}: row {key} twice")
        out[key] = dict(P=int(m.group("P")), Pp=int(m.group("Pp")), U=int(m.group("U")), cut=int(m.group("cut")),
                        p99=None if cens or not p99 else int(p99.group(1)))
    return out


def main():
    a = rows(sys.argv[1])
    slots = sorted({s for s, _ in a})
    print(f"{sys.argv[1]}: {len(a)} rows over slots {slots}")
    if len(sys.argv) == 2:
        bad = 0
        for (s, lab), r in sorted(a.items()):
            ok = r["Pp"] == r["P"] and r["U"] == 0
            if lab.startswith("votes") and (r["p99"] is None or r["p99"] > 1000):
                ok = False
            bad += not ok
            print(f"  slot {s} {lab:28s} P {r['P']:6d} P' {r['Pp']:6d} U {r['U']:5d} p99 {r['p99']} ms{'' if ok else '  <-- MISS'}")
        print(f"rows failing predictions 4/6's form: {bad}")
        return
    b = rows(sys.argv[2])
    print(f"{sys.argv[2]}: {len(b)} rows")
    keys = sorted(set(a) | set(b))
    miss = [k for k in keys if k not in a or k not in b or a[k]["P"] != b[k]["P"]]
    for k in miss:
        print(f"  UNPAIRED {k}: {a.get(k)} / {b.get(k)}")
    # A row of 0 pairs (a recovery cell's missed slot) has no share and no p99: paired, then left out.
    empty = [k for k in keys if k not in miss and a[k]["P"] == 0]
    pk = [k for k in keys if k not in miss and k not in empty]
    dc = max(((abs(a[k]["Pp"] / a[k]["P"] - b[k]["Pp"] / b[k]["P"]), k) for k in pk), default=(0, None))
    d12 = max(((abs((a[k]["P"] - a[k]["U"]) / a[k]["P"] - (b[k]["P"] - b[k]["U"]) / b[k]["P"]), k) for k in pk),
              default=(0, None))
    print(f"paired rows {len(pk)} (and {len(empty)} of 0 pairs on both sides); largest share difference by the cutoff "
          f"{dc[0]:.4f} at {dc[1]}; by 12 s {d12[0]:.4f} at {d12[1]}")
    ev, one, both, ratios = 0, [], [], []
    for k in pk:
        x, y = a[k]["p99"], b[k]["p99"]
        if x is None and y is None:
            both.append(k)
        elif x is None or y is None:
            one.append(k)
        else:
            ev += 1
            ratios.append((x / y if y else float("inf"), k, x, y))
    print(f"p99: evaluable rows {ev}, censored on one side {len(one)}, on both {len(both)}")
    for k in one:
        print(f"  CENSORED ON ONE SIDE {k}: {a[k]['p99']} / {b[k]['p99']}")
    ratios.sort()
    for r, k, x, y in ratios[:3] + ratios[-3:]:
        print(f"  ratio {r:.2f} at {k}: {x} / {y} ms")
    # The bands of prediction 9b: 0.5 to 2 on seacast-go, 0.67 to 1.5 on gossipsub; and the ratios by kind.
    for lo, hi in ((0.5, 2), (0.67, 1.5)):
        out = [(r, k) for r, k, _, _ in ratios if not lo <= r <= hi]
        print(f"  within {lo} to {hi}: {len(ratios) - len(out)} of {len(ratios)}; outside: "
              + ", ".join(f"{k} {r:.2f}" for r, k in out[:8]) + (" ..." if len(out) > 8 else ""))
    for kind in ("votes", "kind block", "kind payload", "kind columns", "kind ptc"):
        rr = sorted(r for r, k, _, _ in ratios if k[1].startswith(kind))
        if rr:
            print(f"  {kind:12s} n {len(rr):3d} median {statistics.median(rr):.2f} min {rr[0]:.2f} max {rr[-1]:.2f}")


if __name__ == "__main__":
    main()
