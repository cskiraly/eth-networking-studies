"""720 part 1: the aggregates-only arms (gossipsub, EIP-8529 at its recommended values in sukunrt's package, SEACAST on
the aggregates) per slot, tier and seed. Each row: the share of the aggregates, and of the votes they carry, that the
mid (100/50) and home (50/25) tiers hold by the aggregates' cutoff, with slotn.py's patterns. Usage: agg_only.py
ARM SEED LOG [ARM SEED LOG ...] (paths relative to pqspec/)."""
import re, sys
KIND = re.compile(r'kind aggregates(, votes)?, tier (mid|home): .*?by the cutoff (?:\([^)]*\) )?(\d+)/(\d+)')
def read(path):
    out = {}; slot = 0
    for line in open(path, errors='replace'):
        m = re.search(r'=== slot (\d+)/', line)
        if m: slot = int(m.group(1)); continue
        m = KIND.search(line)
        if m and int(m.group(4)):
            out.setdefault((slot, m.group(2), 'votes' if m.group(1) else 'aggs'), int(m.group(3)) / int(m.group(4)))
    return out
a = sys.argv[1:]
runs = [(a[i], a[i+1], read(a[i+2])) for i in range(0, len(a), 3)]
for tier in ('home', 'mid'):
    for what in ('aggs', 'votes'):
        print(f'\n{tier}, {"aggregates" if what == "aggs" else "votes in the aggregates"} by the cutoff, slots 1-4')
        print('| arm | seed | 1 | 2 | 3 | 4 |'); print('|---|---|---|---|---|---|')
        for arm, seed, d in runs:
            print(f'| {arm} | {seed} | ' + ' | '.join(f'{d[(s, tier, what)]*100:.1f} %' if (s, tier, what) in d else '–' for s in (1, 2, 3, 4)) + ' |')
