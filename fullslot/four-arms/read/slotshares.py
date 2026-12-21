"""Per-slot shares by the cutoff and p99s from the cells' logs, over seeds: the writeup's §4 tables.

usage: python3 -I slotshares.py [--tiers mid,home] [--p99] LOG...

Each LOG is one cell's test log. A slot's block starts at `=== slot N/M`. For each slot it reads every line with
"by the cutoff (...) a/b (x)" and names it by its label: the votes' `tier <t> (n)`, `kind <k>, tier <t>`, and
`kind aggregates, votes, tier <t>` (the votes held through the aggregates). It prints, for each label and slot, the
share in each log (in the order given) and their range, and with --p99 the p99 from release instead. It also prints
the aggregators' `N sent of M` per slot and log. A label missing in a slot is printed as "-", and one with no pairs
(0/0: a kind slots= leaves out of the slot, pq-orbit's missed slots) as "not sent", never as a share of 0.
"""
import re
import sys

LAB = re.compile(r'^\s+\S+_test\.go:\d+:\s+(?P<label>(?:kind [a-z]+, (?:votes, )?)?(?:tier [a-z]+(?: \(\d+\))?))[: ]')
SHARE = re.compile(r'by the cutoff (?:\([^)]*\) )?(\d+)/(\d+) \(([0-9.]+)\)')
P99 = re.compile(r' p99 (\S+?)[ ;]')
SLOT = re.compile(r'=== slot (\d+)/(\d+)')
SENT = re.compile(r'kind aggregates, aggregators: (\d+) sent of (\d+)')


def read(path):
    slots, cur = {}, None
    for ln in open(path, errors='replace'):
        m = SLOT.search(ln)
        if m:
            cur = int(m.group(1))
            slots[cur] = {'sent': None}
            continue
        if cur is None:
            continue
        m = SENT.search(ln)
        if m:
            slots[cur]['sent'] = int(m.group(1))
            continue
        m, s = LAB.match(ln), SHARE.search(ln)
        if m and s:
            p = P99.search(ln)
            lab = re.sub(r' \(\d+\)$', ' (votes)', m.group('label'))
            slots[cur][lab] = (float(s.group(3)), p.group(1) if p else '?', int(s.group(1)), int(s.group(2)))
    return slots


def main(argv):
    tiers, want_p99, logs = None, False, []
    i = 0
    while i < len(argv):
        if argv[i] == '--tiers':
            tiers = set(argv[i + 1].split(','))
            i += 2
        elif argv[i] == '--p99':
            want_p99 = True
            i += 1
        else:
            logs.append(argv[i])
            i += 1
    data = [read(p) for p in logs]
    nslots = max(max(d) for d in data if d)
    labels = []
    for d in data:
        for s in d.values():
            for k in s:
                if k != 'sent' and k not in labels:
                    labels.append(k)
    print('logs:', *['[%d] %s' % (i, p.rsplit('/', 1)[-1][-40:]) for i, p in enumerate(logs)], sep='\n  ')
    for lab in labels:
        if tiers and lab.rsplit(' ', 1)[-1] not in tiers and not any(lab.endswith('tier %s (votes)' % t) for t in tiers):
            continue
        row = []
        for sl in range(1, nslots + 1):
            vals = [d.get(sl, {}).get(lab) for d in data]
            if want_p99:
                cell = '/'.join((v[1] if v[3] else 'not sent') if v else '-' for v in vals)
            else:
                xs = [v[0] for v in vals if v and v[3]]
                cell = '/'.join(('%.4f' % v[0] if v[3] else 'not sent') if v else '-' for v in vals)
                if len(xs) > 1:
                    cell += ' [%.1f-%.1f %%]' % (100 * min(xs), 100 * max(xs))
            row.append('s%d %s' % (sl, cell))
        print('%-38s %s' % (lab, ' | '.join(row)))
    print('%-38s %s' % ('aggregators sent', ' | '.join(
        's%d %s' % (sl, '/'.join(str(d.get(sl, {}).get('sent')) for d in data)) for sl in range(1, nslots + 1))))


if __name__ == '__main__':
    main(sys.argv[1:])
