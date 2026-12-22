#!/usr/bin/env python3
"""Read D1's cells: the nodes ready by each kind's cutoff, by tier and slot, and the run's pairing line.

usage: readiness.py LOG [LOG ...]

For each log it prints the pairing digests, the mesh at each slot's start, and for each kind a row per tier with the
nodes ready by the cutoff in slots 1-4 (ready/members). "nodes ready" means every message of the kind the node is a
member of, as the harness's smallNodeReady counts it. Equal pairing digests show the same planned network, workload and
draws, not the same live edges (DESIGN.md section 4); the mesh line is the live mesh beside them.
"""
import re
import sys

READY = re.compile(r"=== slot (\d+)/\d+:|nodes ready, kind (\w+) \(cutoff ([^ ]+) [^)]*\): (.*)")
TIER = re.compile(r"(\w+) (\d+)/(\d+) by the cutoff, (\d+)/(\d+) by the slot's end")
# The votes' lines read "all nodes (1000): ..." and "tier home (100): ..."; every other kind's "kind block, tier home: ...".
LAT = re.compile(r"(?:kind (\w+), (?:tier (\w+)|(all members))|(all nodes) \(\d+\)|tier (\w+) \(\d+\)): \d+ pairs; "
                 r"from release p50 (\d+)ms p90 \d+ms p99 (\d+)ms")
MESH = re.compile(r"mesh at the slot's start min (\d+), median (\d+), max (\d+) over \d+ nodes \(sum (\d+)\)")


def read(path):
    slot, ready, mesh, pairing, lat = 0, {}, [], "", {}
    for line in open(path, errors="replace"):
        if "pairing digests" in line and not pairing:
            pairing = line.split("workload): ", 1)[-1].strip()
        m = LAT.search(line)
        if m and slot and "aggregators" not in line:
            kind = m.group(1) or "votes"
            tier = m.group(2) or m.group(5) or "all"
            lat.setdefault(kind, {}).setdefault(tier, {})[slot] = (int(m.group(6)), int(m.group(7)))
        m = MESH.search(line)
        if m and "=== slot" in line:
            mesh.append("/".join(m.groups()[:3]) + " sum " + m.group(4))
        m = READY.search(line)
        if not m:
            continue
        if m.group(1):
            slot = int(m.group(1))
            continue
        kind, cutoff = m.group(2), m.group(3)
        for t in TIER.finditer(m.group(4)):
            ready.setdefault((kind, cutoff), {}).setdefault(t.group(1), {})[slot] = (int(t.group(2)), int(t.group(3)),
                                                                                    int(t.group(4)))
    return pairing, mesh, ready, lat


def main():
    for path in sys.argv[1:]:
        pairing, mesh, ready, lat = read(path)
        print("==", path.rsplit("/", 1)[-1])
        print("  pairing:", pairing)
        print("  mesh at slot start (min/median/max):", "; ".join(mesh))
        for (kind, cutoff), tiers in ready.items():
            print(f"  {kind} by {cutoff}:")
            for tier, slots in tiers.items():
                cells = []
                for s in sorted(slots):
                    r, n, end = slots[s]
                    cells.append(f"{r}/{n}" + ("" if end == n else f" (end {end})"))
                print(f"    {tier:6} " + " | ".join(cells))
        print("  delivered pairs from release, p50/p99 ms, slots 1-4 (pairs undelivered by the slot's end are left out):")
        for kind, tiers in lat.items():
            for tier in ("all", "home"):
                if tier in tiers:
                    s = tiers[tier]
                    print(f"    {kind:8} {tier:5} " + " | ".join(f"{s[k][0]}/{s[k][1]}" for k in sorted(s)))


if __name__ == "__main__":
    main()
