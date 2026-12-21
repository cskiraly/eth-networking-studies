"""Print the aggregates' bytes received per node (p50, MB) at the mid (100/50) and home (50/25) tiers, slot by slot.

Usage, from the lab's top directory: python3 -I notes/eip8529-techniques/read/agg_bytes.py LABEL LOG [LABEL LOG ...]

It reads each slot's "bytes by kind [tier] per node p50/p99: ... aggregates received P50/P99" line, the first one
after the slot's "=== slot N/" marker, as run-skp96/slotn.py splits slots. Received counts every rpc.Publish's data,
duplicates included (the log line's own definition).
"""
import re
import sys

SLOT = re.compile(r'=== slot (\d+)/')
LINE = re.compile(r'bytes by kind \[(mid|home)\] per node p50/p99: .*?aggregates received (\d+)/(\d+)')


def read(path):
    out = {}
    slot = 0
    for line in open(path, errors='replace'):
        m = SLOT.search(line)
        if m:
            slot = int(m.group(1))
            continue
        m = LINE.search(line)
        if m:
            out.setdefault((slot, m.group(1)), int(m.group(2)) / 1e6)
    return out


args = sys.argv[1:]
print('| cell | tier | slots 1 / 2 / 3 / 4 (MB) |')
print('|---|---|---|')
for label, path in zip(args[0::2], args[1::2]):
    d = read(path)
    for tier in ('mid', 'home'):
        row = ' / '.join(f'{d[(s, tier)]:.1f}' if (s, tier) in d else '–' for s in (1, 2, 3, 4))
        print(f'| {label} | {tier} | {row} |')
