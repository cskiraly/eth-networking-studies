"""List the TCP data segments the publisher sent after each vote, from capture.sh's output.

For each `publish <size> at <time>` line in run.txt, print the publisher's data segments (TCP payload lengths, with
their delay after the publish call in milliseconds) seen in cap.txt within 300 ms. Then count, per size, how often
each sequence of segment lengths occurred.

Usage: python3 -I segments.py <capture dir>
"""

import collections
import re
import sys

d = sys.argv[1]
run = open(f"{d}/run.txt").read()
cap = open(f"{d}/cap.txt").read().splitlines()
pubs = [(int(n), float(t)) for n, t in re.findall(r"^publish (\d+) at ([\d.]+)$", run, re.M)]
h1port = re.search(r"^h1 \S+ \[/ip[46]/[^/]+/tcp/(\d+)\]", run, re.M).group(1)
seg_re = re.compile(r"^([\d.]+) IP6? (\S+)\.(\d+) > (\S+)\.(\d+): Flags \[([^\]]*)\].*length (\d+)")
segs = []
for line in cap:
    m = seg_re.match(line)
    if m:
        segs.append((float(m.group(1)), m.group(3), int(m.group(7))))
patterns = collections.defaultdict(collections.Counter)
gaps = []  # microseconds from an IDONTWANT-sized first segment (57 B) to the next segment
for n, t in pubs:
    out = [(round((ts - t) * 1e3, 3), ln) for ts, port, ln in segs if port == h1port and ln > 0 and t - 0.001 <= ts < t + 0.3]
    print(n, out)
    patterns[n][tuple(ln for _, ln in out)] += 1
    if len(out) >= 2 and out[0][1] == 57:
        gaps.append(round((out[1][0] - out[0][0]) * 1e3))
print()
for n, c in patterns.items():
    print(n, "; ".join(f"{list(p)} x{k}" for p, k in c.most_common()))
if gaps:
    print(f"IDONTWANT first in {len(gaps)} votes; gap to the next segment {min(gaps)} to {max(gaps)} us")
