"""Writeup v0.8.0's §4.1 table: gossipsub's shares in time at the 100/50 and 50/25 tiers on the spec's slot, the range
over the given g1 logs (one per seed), slot by slot, rounded half up from the counts. Also the smallest share at the
pools, the VPS and the 200/100 tier (the aggregates counted as the votes held through them, as the table does), and
the aggregators sent per slot. Known answer: from g1 at 1024 alone it prints v0.7.0's §7 table exactly.

With --arm, one table for several arms, each arm's rows under each kind and tier (v0.8.0's Table 4 since the
author's "Still, skipping it is not a good idea, because we want to compare", 11-29); without it, as before.

usage: python3 -I s41table.py LOG...
       python3 -I s41table.py --arm NAME LOG... --arm NAME LOG..."""
import importlib.util
import os
import sys
from decimal import Decimal, ROUND_HALF_UP

spec = importlib.util.spec_from_file_location('ss', os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                                'slotshares.py'))
ss = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ss)

ROWS = [('block (by 3 s)', 'kind block'), ('payload (by 6 s)', 'kind payload'),
        ('data columns (by 6 s)', 'kind columns'), ('votes (by 5 s)', None),
        ('votes in the aggregates (by 12 s)', 'kind aggregates, votes'),
        ('payload-timeliness votes (by 12 s)', 'kind ptc')]
TIERS = [('mid', '100/50'), ('home', '50/25')]


def pct(a, b):
    v = (Decimal(100 * a) / Decimal(b)).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)
    return '0' if v == 0 else ('100' if v == 100 else str(v))


def cell(vs):
    vs = sorted(vs, key=lambda v: v[2] / v[3])
    lo, hi = pct(*vs[0][2:]), pct(*vs[-1][2:])
    return '%s %%' % lo if lo == hi else '%s to %s %%' % (lo, hi)


if sys.argv[1:2] == ['--arm']:
    arms, i = [], 1
    while i < len(sys.argv):
        assert sys.argv[i] == '--arm' and i + 2 < len(sys.argv), sys.argv[i:]
        j = i + 2
        while j < len(sys.argv) and sys.argv[j] != '--arm':
            j += 1
        arms.append((sys.argv[i + 1], [ss.read(p) for p in sys.argv[i + 2:j]]))
        i = j
    slots = sorted(set.intersection(*[set(d) for _, ds in arms for d in ds]))
    print('| share in time | tier | arm | ' + ' | '.join('slot %d' % s for s in slots) + ' |')
    print('|---|---|---|' + '---|' * len(slots))
    for name, kind in ROWS:
        first = True
        for t, tn in TIERS:
            lab = ('%s, tier %s' % (kind, t)) if kind else 'tier %s (votes)' % t
            rows = [(an, [[d[s][lab] for d in ds] for s in slots]) for an, ds in arms]
            if any(v[3] == 0 for _, vals in rows for vs in vals for v in vs):
                continue  # no member of the kind's topic in the tier (the 50/25 tier has no voters)
            for k, (an, vals) in enumerate(rows):
                print('| %s| %s| %s | %s |' % (name + ' ' if first else '', tn + ' ' if k == 0 else '', an,
                                                ' | '.join(cell(vs) for vs in vals)))
                first = False
    for an, ds in arms:
        print('%s: aggregators sent:' % an, [[d[s]['sent'] for s in slots] for d in ds])
    sys.exit(0)

data = [ss.read(p) for p in sys.argv[1:]]
slots = sorted(set.intersection(*[set(d) for d in data]))
print('| with gossipsub, share in time | tier | ' + ' | '.join('slot %d' % s for s in slots) + ' |')
print('|---|---|' + '---|' * len(slots))
for name, kind in ROWS:
    first = True
    for t, tn in TIERS:
        lab = ('%s, tier %s' % (kind, t)) if kind else 'tier %s (votes)' % t
        vals = [[d[s][lab] for d in data] for s in slots]
        if any(v[3] == 0 for vs in vals for v in vs):
            continue  # no member of the kind's topic in the tier (the 50/25 tier has no voters)
        print('| %s| %s | %s |' % (name + ' ' if first else '', tn, ' | '.join(cell(vs) for vs in vals)))
        first = False
low = min(d[s][k][0] for d in data for s in slots for k in d[s]
          if k != 'sent' and not k.startswith('kind aggregates, tier') and any(k.endswith(x) for x in ('tier pools', 'tier vps', 'tier upper', 'pools (votes)',
                                                         'vps (votes)', 'upper (votes)')))
print('smallest share at the pools, the VPS and the 200/100 tier (the aggregates as votes held): %.4f' % low)
print('aggregators sent:', [[d[s]['sent'] for s in slots] for d in data])
