"""The full-slot report's Tables 5-10 at six arms (2026-12-10):
gossipsub, improved gossipsub, paced disciplined gossipsub, EIP-8529 at its recommended values, SEACAST and whole-message SEACAST.

Every number comes from pqspec/rctl/s2/read/sixarm.txt, which pqspec/rctl/read-sixarm.sh wrote from the cells' logs.
Known answer: the three published arms' p99s equal threearm_p99.csv's, value by value
(asserted below), and their s41table rows equal fourstep21.txt's (checked when sixarm.txt was written).

Peaks (Table 10) come from GNU time in each log; SEACAST's are the ledger-off reruns (rarms/run-t10); whole-message SEACAST's cells
(rarms/run-t6) ran with the ledger off.

`python3 sixarm_tables.py` writes sixarm_tables.md.
"""
import math
import os
import re
import statistics

import fullslot_figs as ff

HERE = os.path.dirname(os.path.abspath(__file__))
READ = os.path.join(ff.SM, 'pqspec', 'rctl', 's2', 'read', 'sixarm.txt')
ARMS = ['CG', 'CN', 'GX', 'SK', 'ALL', 'UB']
TEXT = {'CG': 'gossipsub', 'CN': 'improved gossipsub', 'GX': 'paced disciplined gossipsub', 'SK': 'EIP-8529',
        'ALL': 'SEACAST', 'UB': 'whole-message SEACAST'}
BY_NAME = {v: k for k, v in TEXT.items()}
OLD = {'cg': 'CG', 'cn': 'CN', 'all': 'ALL'}
KIND = {'block (by 3 s)': 'block (3 s)', 'payload (by 6 s)': 'payload (6 s)',
        'data columns (by 6 s)': 'data columns (6 s)', 'votes (by 5 s)': 'votes (5 s)',
        'votes in the aggregates (by 12 s)': 'votes in the aggregates (12 s)',
        'payload-timeliness votes (by 12 s)': 'payload-timeliness votes (12 s)'}


def intime(text):
    sec = text.split('== s41table', 1)[1].split('\n== ', 1)[0]
    rows, kind, tier = [], None, None
    for line in sec.splitlines():
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) != 7 or cells[2] not in BY_NAME:
            continue
        kind = KIND[cells[0]] if cells[0] else kind
        tier = cells[1] or tier
        for slot, v in enumerate(cells[3:], 1):
            lo, _, hi = v.removesuffix(' %').partition(' to ')
            rows.append({'kind': kind, 'tier': tier, 'arm': BY_NAME[cells[2]], 'slot': slot, 'least': float(lo),
                         'most': float(hi or lo)})
    return rows


def p99(text):
    rows = []
    for sec in text.split('== slotshares p99, seed ')[1:]:
        head = sec.split('\n', 1)[0]
        seed, arms = head[:4], head.split(': ', 1)[1].split()
        for line in sec.split('\n== ', 1)[0].splitlines():
            m = re.match(r'(?:kind (\w+), tier (\w+)|tier (\w+) \(votes\))\s+(s1 .*)$', line)
            if not m:
                continue
            kind, tier = (m.group(1), m.group(2)) if m.group(1) else ('votes', m.group(3))
            for s, vals in re.findall(r's(\d) (\S+)', m.group(4)):
                vals = vals.split('/')
                assert len(vals) == len(arms), line
                for arm, v in zip(arms, vals):
                    rows.append({'seed': seed, 'slot': int(s), 'kind': kind, 'tier': tier, 'arm': arm,
                                 'p99': math.inf if v == 'censored' else int(v.removesuffix('ms'))})
    return rows


def sockbytes(text):
    rows = []
    for block in text.split('== socket bytes', 1)[1].split('\n== ')[1:]:
        head, *lines = block.splitlines()
        arm, seed = head.split()
        for line in lines:
            parts = [p.strip() for p in line.split('|')]
            for p in parts[1:]:
                slot, v = p.split(': ')
                rows.append({'seed': seed.removeprefix('seed'), 'slot': int(slot.split('/')[0]), 'tier': parts[0],
                             'arm': arm, 'p50': float(v.split('/')[0])})
    return rows


def logs(text):
    out, arm = {}, None
    for line in text.split('== s41table', 1)[0].splitlines():
        if line.rstrip(':') in ARMS:
            arm = line.rstrip(':')
        elif line.startswith('  pqspec/'):
            out.setdefault(arm, []).append(line.strip())
    return out


def pct(v):
    return f'{v:g} %'


def main():
    text = open(READ).read()
    it, pp, bb, lg = intime(text), p99(text), sockbytes(text), logs(text)
    # Known answer: the published arms' p99s.
    pub = {(r['seed'], r['slot'], r['kind'], r['tier'], OLD[r['arm']]): (float(r['p99_ms']) if r['p99_ms'] else math.inf)
           for r in ff.read_csv('threearm_p99.csv') if r['arm'] in OLD}
    mine = {(r['seed'], str(r['slot']), r['kind'], r['tier'], r['arm']): float(r['p99']) for r in pp if r['arm'] in OLD.values()}
    assert len(pub) == len(mine) == 3 * 4 * 6 * 5 * 3 and all(mine[k] == pub[k] for k in pub), 'p99 known answer'
    n = {a: len(lg[a]) for a in ARMS}
    out = ['<!-- written by sixarm_tables.py from pqspec/rctl/s2/read/sixarm.txt -->', '']
    out += [f'Seeds a arm: ' + ', '.join(f'{TEXT[a]} {n[a]}' for a in ARMS), '']
    # Table 5.
    out += ['## Table 5: share in time, the least over the seeds × 4 slots', '',
            '| kind (deadline) | tier | ' + ' | '.join(TEXT[a] for a in ARMS) + ' |', '|---|---|' + '---|' * len(ARMS)]
    for kind in KIND.values():
        for tier in ('100/50', '50/25'):
            v = [[r['least'] for r in it if r['kind'] == kind and r['tier'] == tier and r['arm'] == a] for a in ARMS]
            if v[0]:
                out.append(f'| {kind} | {tier} | ' + ' | '.join(pct(min(x)) for x in v) + ' |')
    # Tables 6 and 7.
    for tier, t in (('100/50', 6), ('50/25', 7)):
        out += ['', f'## Table {t}: the {tier} tier, share in time by slot (least to most over the seeds)', '',
                '| kind (deadline) | arm | slot 1 | slot 2 | slot 3 | slot 4 |', '|---|---|---|---|---|---|']
        for kind in KIND.values():
            for a in ARMS:
                rs = sorted((r for r in it if r['kind'] == kind and r['tier'] == tier and r['arm'] == a),
                            key=lambda r: r['slot'])
                if rs:
                    cells = [pct(r['least']) if r['least'] == r['most'] else f"{r['least']:g}–{pct(r['most'])}" for r in rs]
                    out.append(f'| {kind if a == "CG" else ""} | {TEXT[a]} | ' + ' | '.join(cells) + ' |')
    # Table 8.
    out += ['', '## Table 8: p99 delay from release (ms) in slots 2–4, the median over the seeds × 3 slots', '',
            '| kind | arm | ' + ' | '.join(ff.TIER_TEXT[t] for t in ff.TIERS) + ' |', '|---|---|' + '---|' * 5]
    for kind in ff.KINDS:
        for a in ARMS:
            cells = []
            for tier in ff.TIERS:
                v = sorted(r['p99'] for r in pp if r['slot'] != 1 and r['kind'] == kind and r['tier'] == tier and r['arm'] == a)
                assert len(v) == 3 * n[a], (kind, tier, a, len(v))
                miss, med = sum(map(math.isinf, v)), statistics.median(v)
                if kind == 'votes' and tier == 'home':
                    cells.append('no members')
                elif math.isinf(med):
                    cells.append(f'missed ({miss} of {len(v)})')
                else:
                    cells.append(f'{med:,.0f}' + (f' ({miss} of {len(v)} missed)' if miss else ''))
            out.append(f'| {ff.KIND_TEXT[kind] if a == "CG" else ""} | {TEXT[a]} | ' + ' | '.join(cells) + ' |')
    # Table 9.
    out += ['', "## Table 9: bytes received a slot (MB, the tier's median node), least to most over the seeds × 4 slots", '',
            '| tier | ' + ' | '.join(TEXT[a] for a in ARMS) + ' |', '|---|' + '---|' * len(ARMS)]
    out[-2] = out[-2] + ' SEACAST: fewer than gossipsub | SEACAST: fewer than improved gossipsub |'
    out[-1] += '---|---|'
    key = {(r['seed'], r['slot'], r['tier'], r['arm']): r['p50'] for r in bb}
    for tier in ff.TIERS:
        cells = [ff.fmt_range([r['p50'] for r in bb if r['tier'] == tier and r['arm'] == a], '{:.1f}') for a in ARMS]
        for a in ('CG', 'CN'):
            cells.append(ff.fmt_range([100 * (1 - key[(sd, sl, t, 'ALL')] / key[(sd, sl, t, a)]) for (sd, sl, t, x) in key
                                       if t == tier and x == a], '{:.1f}') + ' %')
        out.append(f'| {ff.TIER_TEXT[tier]} | ' + ' | '.join(cells) + ' |')
    # Table 10 inputs: each log's peak.
    # Table 4's rows for the three added arms: binary, partitions, wall and peak, from each log.
    out += ['', "## Table 4's rows for the added arms (machine from the run's READ.md)", '',
            '| arm | seed | binary | partitions / processes | wall time | peak memory |', '|---|---|---|---|---|---|']
    peaks = {}
    for a in ARMS:
        for f in lg[a]:
            path = os.path.join(ff.SM, f)
            seed = re.search(r'seed(\d+)', f).group(1)
            peaks[(a, seed)] = ff.peak_gib(path)
            if a in ('GX', 'SK', 'UB'):  # Table 4's added rows
                head = open(path).readline()
                wall = [l.split()[-1] for l in open(path) if 'Elapsed (wall' in l][0].split('.')[0]
                procs, parts = re.search(r'_p(\d+)_k(\d+)_', f).groups()
                out.append(f'| {TEXT[a]} | {seed}{" (TL=50)" if "_tl50" in f else ""} | `{re.search("md5=([0-9a-f]{8})", head).group(1)}` '
                           f'| {parts} / {procs} | {wall} | {peaks[(a, seed)]:.2f} GiB |')
    # Table 10: SEACAST's column from the ledger-off reruns (rarms/run-t10), whole-message SEACAST's waits for sm-t6.
    t10 = {'1024': 117.21, '2048': 113.48, '3072': 119.18}
    out += ['', '## Table 10: peak memory of a run (GiB, GNU time)', '',
            '| seed | ' + ' | '.join(TEXT[a] for a in ARMS) + ' |', '|---|' + '---|' * len(ARMS)]
    for seed in ('1024', '2048', '3072'):
        cells = []
        for a in ARMS:
            if a == 'ALL':
                cells.append(f'{t10[seed]:.2f}')
            else:
                cells.append(f'{peaks[(a, seed)]:.2f}')
        out.append(f'| {seed} | ' + ' | '.join(cells) + ' |')
    with open(os.path.join(HERE, 'sixarm_tables.md'), 'w') as f:
        f.write('\n'.join(out) + '\n')
    print('sixarm_tables.md')


if __name__ == '__main__':
    os.chdir(HERE)
    main()
