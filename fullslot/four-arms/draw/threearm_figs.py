"""The full-slot report's figures with its three main arms: gossipsub, gossipsub with SEACAST's node rules, and
every kind on SEACAST.

Every number comes from one committed file, pqspec/rctl/s2/read/fourstep21.txt, which pqspec/rctl/read-fourstep.sh
(COLS=21) wrote from the cells' logs, seeds 1024, 2048 and 3072, with SEACAST's columns at 21+21 (2026-12-06;
fourstep.txt holds the earlier 3+3 read):
- the p99 from release a tier, per seed and slot, from slotshares.py over the four arms (cg, cn, a1, all);
- the bytes a node receives a slot (the "socket" bytes of the logs' wire lines), p50 and p99 over a tier's nodes.
The gossipsub arms' seeds 2048 and 3072 ran on the stage-2 binary (0ad4ada1), the rest on a4fad386; the report says so.

A p99 is "censored" when more than 1 % of the tier's (message, receiver) pairs were still undelivered when the slot's
reading was taken (smallmsg_test.go's smallQuantiles ranks them last). The figures draw it above the axis, in a band
of its own. The 50/25 tier holds no vote-subnet members, so it has no votes.

`python3 threearm_figs.py data` writes the CSVs (all four arms); `python3 threearm_figs.py plot [dark]` draws the
three-arm PNGs and SVGs from them. fullslot_figs.py keeps the report's first figures; this file reuses its style.
"""
import csv
import glob
import math
import os
import re
import statistics
import sys

import fullslot_figs as ff

FOURSTEP = os.path.join(ff.SM, 'pqspec', 'rctl', 's2', 'read', 'fourstep21.txt')
ARMS4 = ['cg', 'cn', 'a1', 'all']  # the order of fourstep.txt's values
BYTES_ARM = {'CG': 'cg', 'CN': 'cn', 'A1': 'a1', 'ALL': 'all'}
MAIN = ['cg', 'cn', 'all']
ARM_TEXT = {'cg': 'Gossipsub', 'cn': "Gossipsub with SEACAST's node rules", 'a1': 'SEACAST on three kinds',
            'all': 'SEACAST'}
# Colour follows the arm: SEACAST and the three-kind arm keep the slots they had in the report's first figures (1 and
# 2), the two gossipsub arms take slots 3 and 4. validate_palette.js --pairs all on the three main arms passes in both
# modes; in light, gossipsub's and the improved arm's contrast is below 3:1, so the markers differ too and the report's
# tables carry the numbers.
ARM_COLOR = {'cg': '#00b894', 'cn': '#f2a600', 'a1': '#f47230', 'all': '#257de0'}
ARM_MARKER = {'cg': 'o', 'cn': 's', 'a1': '^', 'all': 'D'}
LOW, TOP, BAND = 100, 12000, 17000  # the p99 axis in ms (log), and where the censored band sits


def dark_theme():
    ff.dark_theme()
    ARM_COLOR.update({'cg': '#00a888', 'cn': '#d28e05', 'a1': '#e76624', 'all': '#338ced'})


def read_fourstep():
    return open(ff.committed(FOURSTEP)).read()


def p99_rows(text):
    """(seed, slot, kind, tier, arm, p99 ms or '' when censored) for the four arms."""
    rows = []
    for sec in text.split('== slotshares p99, seed seed')[1:]:
        seed = sec[:4]
        for line in sec.split('\n== ', 1)[0].splitlines():
            m = re.match(r'(?:kind (\w+), tier (\w+)|tier (\w+) \(votes\))\s+(s1 .*)$', line)
            if not m:
                continue  # also skips "kind aggregates, votes, tier ...", which repeats the aggregates' line
            kind, tier = (m.group(1), m.group(2)) if m.group(1) else ('votes', m.group(3))
            for s, vals in re.findall(r's(\d) (\S+)', m.group(4)):
                vals = vals.split('/')
                assert len(vals) == 4, line
                for arm, v in zip(ARMS4, vals):
                    rows.append({'seed': seed, 'slot': int(s), 'kind': kind, 'tier': tier, 'arm': arm,
                                 'p99_ms': '' if v == 'censored' else int(v.removesuffix('ms'))})
    return rows


def bytes_rows(text):
    """(seed, slot, tier, arm, p50 MB, p99 MB) of the socket bytes a node receives a slot."""
    rows = []
    sec = text.split('== socket bytes', 1)[1]
    for block in sec.split('\n== ')[1:]:
        head, *lines = block.splitlines()
        arm, seed = head.split()
        for line in lines:
            parts = [p.strip() for p in line.split('|')]
            for p in parts[1:]:
                slot, v = p.split(': ')
                p50, p99 = v.split('/')
                rows.append({'seed': seed.removeprefix('seed'), 'slot': int(slot.split('/')[0]), 'tier': parts[0],
                             'arm': BYTES_ARM[arm], 'p50_mb': float(p50), 'p99_mb': float(p99)})
    return rows


def data():
    text = read_fourstep()
    p99, sock = p99_rows(text), bytes_rows(text)
    assert len(p99) == 3 * 4 * 6 * 5 * 4, len(p99)  # seeds × slots × kinds × tiers × arms
    assert len(sock) == 3 * 4 * 5 * 4, len(sock)
    ff.write_csv('threearm_p99.csv', p99)
    ff.write_csv('threearm_bytes.csv', sock)


def mark(ax, x, values, arm, top=None):
    """A bar from the least to the most value and a marker at the median; a censored value (inf) sits at `top`."""
    vals = sorted(values)
    lo, hi, med = vals[0], vals[-1], statistics.median(vals)
    hi, med = (top if math.isinf(v) else v for v in (hi, med))
    lo = top if math.isinf(lo) else lo
    ax.vlines(x, lo, hi, colors=ARM_COLOR[arm], linewidth=5, capstyle='butt', zorder=3, alpha=0.45)
    ax.scatter([x], [med], s=30, marker=ARM_MARKER[arm], color=ARM_COLOR[arm], edgecolors=ff.SURFACE,
               linewidths=1.1, zorder=4)


def legend(fig, plt, arms, y=1.0):
    handles = [plt.Line2D([], [], color=ARM_COLOR[a], marker=ARM_MARKER[a], linewidth=5, alpha=0.7,
                          label=ARM_TEXT[a]) for a in arms]
    fig.legend(handles=handles, loc='upper center', ncol=len(arms), bbox_to_anchor=(0.5, y))


def fig1_p99(plt):
    """The p99 from release a tier, slots 2-4 at the three seeds, one panel a kind, on a log scale."""
    rows = [r for r in ff.read_csv('threearm_p99.csv') if r['slot'] != '1' and r['arm'] in MAIN]
    fig, axes = plt.subplots(2, 3, figsize=(10, 6.0), sharex=True, sharey=True)
    dx = {'cg': -0.25, 'cn': 0.0, 'all': 0.25}
    for ax, kind in zip(axes.flat, ff.KINDS):
        ff.style(ax)
        ax.set_yscale('log')
        ax.axhspan(TOP * 1.12, BAND * 1.25, color=ff.GRID, alpha=0.6, linewidth=0, zorder=1)
        for i, tier in enumerate(ff.TIERS):
            if kind == 'votes' and tier == 'home':
                ax.text(i, 140, 'no\nmembers', ha='center', va='bottom', color=ff.INK2, fontsize=7.5)
                continue
            for arm in MAIN:
                v = [float(r['p99_ms']) if r['p99_ms'] else math.inf for r in rows
                     if r['kind'] == kind and r['tier'] == tier and r['arm'] == arm]
                assert len(v) == 9, (kind, tier, arm, len(v))
                assert min(v) >= LOW, (kind, tier, arm, min(v))
                mark(ax, i + dx[arm], v, arm, top=BAND)
        ax.set_title(ff.KIND_TEXT[kind], loc='left')
        ax.set_ylim(LOW, BAND * 1.25)
        ticks = [100, 200, 500, 1000, 2000, 5000, 10000]
        ax.set_yticks(ticks + [BAND], ['0.1 s', '0.2 s', '0.5 s', '1 s', '2 s', '5 s', '10 s', 'over 1 %\nmissed'])
        ax.minorticks_off()
        ax.set_xticks(range(len(ff.TIERS)), [ff.TIER_TICK[t] for t in ff.TIERS])
        if kind in ('block', 'ptc'):
            ax.set_ylabel('p99 delay from release')
    legend(fig, plt, MAIN)
    fig.text(0.5, 0.005, 'Tier (downlink/uplink in Mbps for the home tiers). Bar: least to most over 3 seeds × slots '
             '2-4; marker: median. Grey band: over 1 % of the pairs undelivered at the slot\'s end.', ha='center',
             color=ff.INK2, fontsize=8)
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    ff.save(fig, 'fig1_p99_three_arms')
    plt.close(fig)


def fig3_bytes(plt):
    """The bytes a node receives a slot, p50 over a tier's nodes, and SEACAST's saving against each gossipsub arm."""
    rows = ff.read_csv('threearm_bytes.csv')
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(10, 4.2), gridspec_kw={'width_ratios': [1.25, 1]})
    ff.style(ax)
    dx = {'cg': -0.25, 'cn': 0.0, 'all': 0.25}
    cap = {'mid': 150.0, 'home': 75.0}  # the downlink's capacity over a 12-s slot: 100 and 50 Mbps × 12 s ÷ 8
    for i, tier in enumerate(ff.TIERS):
        if tier in cap:
            ax.hlines(cap[tier], i - 0.42, i + 0.42, colors=ff.INK2, linewidth=1, linestyles=(0, (3, 2)), zorder=2)
            ax.text(i, cap[tier] + 4, 'link full', ha='center', va='bottom', color=ff.INK2, fontsize=7.5)
        for arm in MAIN:
            v = [float(r['p50_mb']) for r in rows if r['tier'] == tier and r['arm'] == arm]
            assert len(v) == 12, (tier, arm)
            mark(ax, i + dx[arm], v, arm)
    ax.set_xticks(range(len(ff.TIERS)), [ff.TIER_TICK[t] for t in ff.TIERS])
    ax.set_ylim(0, 200)
    ax.set_ylabel('MB received a slot, median node')
    ax.set_title('Bytes received a slot', loc='left')
    # SEACAST's saving: 1 - SEACAST / the gossipsub arm, at the same seed and slot, in %.
    ff.style(ax2)
    key = {(r['seed'], r['slot'], r['tier'], r['arm']): float(r['p50_mb']) for r in rows}
    for i, tier in enumerate(ff.TIERS):
        for arm, d in (('cg', -0.15), ('cn', 0.15)):
            v = [100 * (1 - key[(s, sl, tier, 'all')] / key[(s, sl, tier, arm)])
                 for (s, sl, t, a) in key if t == tier and a == arm]
            assert len(v) == 12, (tier, arm)
            mark(ax2, i + d, v, arm)
            ax2.text(i + d + (0.07 if arm == 'cn' else -0.07), statistics.median(v) + (6 if arm == 'cg' else -6),
                     f'{min(v):.0f}-{max(v):.0f}', ha='left' if arm == 'cn' else 'right', va='center', color=ff.INK,
                     fontsize=7)
    ax2.set_xticks(range(len(ff.TIERS)), [ff.TIER_TICK[t] for t in ff.TIERS])
    ax2.set_xlim(-0.6, len(ff.TIERS) - 0.4)
    ax2.set_ylim(0, 100)
    ax2.set_ylabel('% fewer bytes received with SEACAST')
    ax2.set_title("SEACAST's saving against each gossipsub arm", loc='left')
    legend(fig, plt, MAIN)
    fig.text(0.5, 0.005, 'Bar: least to most over 3 seeds × 4 slots; marker: median. The saving pairs each seed and '
             'slot; its marker has the colour of the arm it is measured against. "link full": the downlink\'s whole '
             'capacity over a 12-s slot.', ha='center', color=ff.INK2, fontsize=7.5, wrap=True)
    fig.tight_layout(rect=(0, 0.05, 1, 0.92))
    ff.save(fig, 'fig3_bytes_three_arms')
    plt.close(fig)


def plot():
    if sys.argv[2:] == ['dark']:
        dark_theme()
    plt = ff.mpl()
    fig1_p99(plt)
    fig3_bytes(plt)


INTIME_ARM = {'gossipsub': 'cg', 'node rules only': 'cn', 'SEACAST (506 arm 1)': 'a1', 'every kind on SEACAST': 'all'}
INTIME_KIND = {'block (by 3 s)': 'block (3 s)', 'payload (by 6 s)': 'payload (6 s)',
               'data columns (by 6 s)': 'data columns (6 s)', 'votes (by 5 s)': 'votes (5 s)',
               'votes in the aggregates (by 12 s)': 'votes in the aggregates (12 s)',
               'payload-timeliness votes (by 12 s)': 'payload-timeliness votes (12 s)'}


def intime_rows(text):
    """s41table.py's table in fourstep.txt: (kind, tier, arm, slot, least %, most %) over the three seeds."""
    sec = text.split('== s41table', 1)[1].split('\n== ', 1)[0]
    rows, kind, tier = [], None, None
    for line in sec.splitlines():
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) != 7 or cells[2] not in INTIME_ARM:
            continue
        kind = INTIME_KIND[cells[0]] if cells[0] else kind
        tier = cells[1] or tier
        for slot, v in enumerate(cells[3:], 1):
            lo, _, hi = v.removesuffix(' %').partition(' to ')
            rows.append({'kind': kind, 'tier': tier, 'arm': INTIME_ARM[cells[2]], 'slot': slot, 'least': float(lo),
                         'most': float(hi or lo)})
    return rows


def memory_rows(text):
    """The peak of each arm's three logs (GNU time), in the order fourstep.txt lists them (seeds 1024, 2048, 3072)."""
    rows, arm = [], None
    for line in text.split('== s41table', 1)[0].splitlines():
        if line.rstrip(':') in BYTES_ARM:
            arm, seeds = BYTES_ARM[line.rstrip(':')], iter(['1024', '2048', '3072'])
        elif line.startswith('  pqspec/'):
            seed = next(seeds)
            assert f'seed{seed}' in line, line
            rows.append({'arm': arm, 'seed': seed, 'peak_gib': round(ff.peak_gib(os.path.join(ff.SM, line.strip())), 2)})
    assert len(rows) == 12, rows
    return rows


def pct(v):
    return f'{v:g} %'


def tables():
    """threearm_tables.md: the report's tables for the three main arms (and the three-kind arm where it says so)."""
    text = read_fourstep()
    out = []
    # Share in time: the least over 3 seeds × 4 slots.
    it = intime_rows(text)
    out += ['## Table: share in time, the least over 3 seeds × 4 slots', '',
            '| kind (deadline) | tier | ' + ' | '.join(ARM_TEXT[a] for a in MAIN + ['a1']) + ' |',
            '|---|---|' + '---|' * 4]
    for kind in INTIME_KIND.values():
        for tier in ('100/50', '50/25'):
            v = [[r['least'] for r in it if r['kind'] == kind and r['tier'] == tier and r['arm'] == a]
                 for a in MAIN + ['a1']]
            if v[0]:
                out.append(f'| {kind} | {tier} | ' + ' | '.join(pct(min(x)) for x in v) + ' |')
    # By slot, for the three main arms at both slow tiers (SEACAST too, though it is 100 % in every cell).
    for tier in ('100/50', '50/25'):
        out += ['', f'## Table: share in time by slot at {tier} (least to most over 3 seeds)', '',
                '| kind (deadline) | arm | slot 1 | slot 2 | slot 3 | slot 4 |', '|---|---|---|---|---|---|']
        for kind in INTIME_KIND.values():
            for a in MAIN:
                rs = sorted((r for r in it if r['kind'] == kind and r['tier'] == tier and r['arm'] == a),
                            key=lambda r: r['slot'])
                if rs:
                    cells = [pct(r['least']) if r['least'] == r['most'] else f"{r['least']:g}–{pct(r['most'])}"
                             for r in rs]
                    out.append(f'| {kind} | {ARM_TEXT[a]} | ' + ' | '.join(cells) + ' |')
    # The p99 a tier, slots 2-4: the median over 3 seeds × 3 slots, and how many of the 9 were censored.
    p99 = [r for r in ff.read_csv('threearm_p99.csv') if r['slot'] != '1']
    out += ['', '## Table: p99 delay from release (ms), slots 2-4, the median over 3 seeds × 3 slots', '',
            '| kind | arm | ' + ' | '.join(ff.TIER_TEXT[t] for t in ff.TIERS) + ' |', '|---|---|' + '---|' * 5]
    for kind in ff.KINDS:
        for a in MAIN:
            cells = []
            for tier in ff.TIERS:
                v = sorted(float(r['p99_ms']) if r['p99_ms'] else math.inf for r in p99
                           if r['kind'] == kind and r['tier'] == tier and r['arm'] == a)
                assert len(v) == 9
                miss = sum(map(math.isinf, v))
                med = statistics.median(v)
                if kind == 'votes' and tier == 'home':
                    cells.append('no members')
                elif math.isinf(med):
                    cells.append(f'missed ({miss} of 9)')
                else:
                    cells.append(f'{med:,.0f}' + (f' ({miss} of 9 missed)' if miss else ''))
            out.append(f'| {ff.KIND_TEXT[kind] if a == "cg" else ""} | {ARM_TEXT[a]} | ' + ' | '.join(cells) + ' |')
    worst = max(float(r['p99_ms']) for r in p99 if r['arm'] == 'all' and r['p99_ms'])
    out += ['', f"SEACAST's largest p99 in slots 2-4: {worst:,.0f} ms"]
    # Bytes: the median node's MB a slot, least to most over 3 seeds × 4 slots, and SEACAST's saving.
    b = ff.read_csv('threearm_bytes.csv')
    key = {(r['seed'], r['slot'], r['tier'], r['arm']): float(r['p50_mb']) for r in b}
    out += ['', "## Table: bytes received a slot (MB, the tier's median node), least to most over 3 seeds × 4 slots, "
            "and SEACAST's saving at the same seed and slot", '',
            '| tier | ' + ' | '.join(ARM_TEXT[a] for a in MAIN) + ' | fewer than gossipsub | fewer than with the '
            'node rules |', '|---|---|---|---|---|---|']
    for tier in ff.TIERS:
        cells = [ff.fmt_range([float(r['p50_mb']) for r in b if r['tier'] == tier and r['arm'] == a], '{:.1f}')
                 for a in MAIN]
        for a in ('cg', 'cn'):
            s = [100 * (1 - key[(sd, sl, t, 'all')] / key[(sd, sl, t, a)]) for (sd, sl, t, x) in key
                 if t == tier and x == a]
            cells.append(ff.fmt_range(s, '{:.1f}') + ' %')
        out.append(f'| {ff.TIER_TEXT[tier]} | ' + ' | '.join(cells) + ' |')
    # Slots 2-4 only, for the gossipsub arms' full links.
    for a in ('cg', 'cn'):
        for tier in ('mid', 'home'):
            v = [float(r['p50_mb']) for r in b if r['tier'] == tier and r['arm'] == a and r['slot'] != '1']
            out.append(f'{ARM_TEXT[a]}, {ff.TIER_TEXT[tier]}, slots 2-4: {ff.fmt_range(v, "{:.1f}")} MB')
    # Memory.
    mem = memory_rows(text)
    out += ['', '## Table: peak memory of a run (GiB, GNU time)', '',
            '| seed | ' + ' | '.join(ARM_TEXT[a] for a in MAIN + ['a1']) + ' |', '|---|---|---|---|---|']
    for seed in ('1024', '2048', '3072'):
        out.append(f'| {seed} | ' + ' | '.join(f"{r['peak_gib']:.2f}" for a in MAIN + ['a1'] for r in mem
                                              if r['arm'] == a and r['seed'] == seed) + ' |')
    # Control messages a node received a slot at 100/50 and 50/25, seed 2048: the timeline's rx_ctl bins summed over a
    # slot and divided by the tier's nodes (the mean node), in MB, from the four runs of the traffic-over-time figure.
    out += ['', '## Control messages received a slot (MB, the mean node of 100/50 and 50/25), seed 2048, slots 1-4']
    # SEACAST's run: the seed-2048 rerun with the columns at 21+21, not tl2's at 3+3.
    for arm, d in (('cg', 'rctl/s2/tl4'), ('cn', 'rctl/s2/tl1'), ('a1', 'rctl/s2/tl3'), ('all', 'r637/s2/run-02-b/tlink')):
        log, = [f for f in glob.glob(os.path.join(ff.SM, 'pqspec', *d.split('/'), 'logs', '*seed2048.log'))
                if '_vr' not in f and '_kkcolumns21p0_' not in f]
        sums, nodes = {}, {}
        with open(ff.committed(log.removesuffix('.log') + '.timeline.csv')) as f:
            for r in csv.DictReader(line for line in f if not line.startswith('#')):
                if r['series'] == 'rx_ctl' and r['tier'] in ('mid', 'home'):
                    k = (r['tier'], int(r['slot']))
                    sums[k] = sums.get(k, 0) + int(r['value'])
                    nodes[r['tier']] = int(r['nodes'])
        v = [s / nodes[t] / 1e6 for (t, _), s in sums.items()]
        assert len(v) == 8, (arm, len(v))
        out.append(f'{ARM_TEXT[arm]} ({d}): {min(v):.2f}-{max(v):.2f} MB')
    with open(os.path.join(ff.HERE, 'threearm_tables.md'), 'w') as f:
        f.write('\n'.join(out) + '\n')
    print('threearm_tables.md')


if __name__ == '__main__':
    os.chdir(ff.HERE)
    {'data': data, 'plot': plot, 'tables': tables}[sys.argv[1]]()
