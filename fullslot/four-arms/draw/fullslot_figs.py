"""The figures and tables of the full-slot SEACAST report.

Every number comes from committed files:
- pqspec/rall/read/rr21-1024.out, rr21-2048.out and rr21-3072.out, which pqspec/rall/read-rr.sh (COLS=21) wrote from
  the cells' logs, with SEACAST's columns at 21+21 (2026-12-06; rr<seed>.out hold the earlier 3+3 read):
  the p99 a tier from slotshares.py (arm 1, then the arm with every kind on SEACAST), the share in time
  from s41table.py (gossipsub, the writeup's s1r, arm 1, every kind on SEACAST) and the bytes a node receives a
  slot (the "socket" bytes of the logs' wire lines: what the downlink handed the node's socket, smallwire_test.go);
- the peak memory, from the GNU time lines at the end of each cell's log.

`python3 fullslot_figs.py data` writes the CSVs; `python3 fullslot_figs.py plot` draws the PNGs and SVGs from them.
"""
import csv
import glob
import os
import re
import statistics
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SM = os.path.abspath(os.path.join(HERE, '..', '..'))  # the logs' root
SEEDS = ['1024', '2048', '3072']
CTRL_DIR = {'1024': 'r506a', '2048': 'r506c', '3072': 'r506d'}
# Every kind on SEACAST: the cells with the columns at 21+21, one directory a seed.
ALL_DIR = {'1024': 'r637/s2/run-01-a', '2048': 'r637/s1/run', '3072': 'r637/s2/run-01-a2'}
TIERS = ['pools', 'vps', 'upper', 'mid', 'home']
TIER_TEXT = {'pools': 'Staking operators', 'vps': 'VPS', 'upper': '200/100', 'mid': '100/50', 'home': '50/25'}
# The tier names on a figure's axis, where a name needs a break to fit beside the others.
TIER_TICK = {**TIER_TEXT, 'pools': 'Staking\noperators'}
KINDS = ['block', 'payload', 'columns', 'ptc', 'votes', 'aggregates']
KIND_TEXT = {'block': 'Block', 'payload': 'Payload', 'columns': 'Data columns', 'ptc': 'Payload-timeliness votes',
             'votes': 'Votes', 'aggregates': 'Aggregates'}
CTRL = 'control'  # arm 1: votes, aggregates and payload on SEACAST, the rest on gossipsub
ALL = 'all'       # every kind on SEACAST
# The visible name of arm 1 is "SEACAST on three kinds", never "control";
# the data keys (CTRL, control_ms, ...) keep their old names, so the CSVs stay as they were.
ARM_TEXT = {CTRL: 'SEACAST on three kinds: votes, aggregates and payload', ALL: 'SEACAST: every kind'}


def committed(path):
    """Fails unless the file is committed and unmodified in the working tree."""
    rel = os.path.relpath(path, SM)
    out = subprocess.run(['git', '-C', SM, 'ls-files', '--error-unmatch', rel], capture_output=True, text=True)
    assert out.returncode == 0, f'not committed: {rel}'
    dirty = subprocess.run(['git', '-C', SM, 'status', '--porcelain', '--', rel], capture_output=True, text=True).stdout
    assert not dirty.strip(), f'modified in the working tree: {rel}'
    return path


def read_out(seed):
    return open(committed(os.path.join(SM, 'pqspec', 'rall', 'read', f'rr21-{seed}.out'))).read()


def p99_rows(seed, text):
    """slotshares.py's lines: (seed, slot, kind, tier, control ms, all ms); a censored pair is left out."""
    sec = text.split('== slotshares', 1)[1].split('== socket bytes', 1)[0]
    rows = []
    for line in sec.splitlines():
        m = re.match(r'(?:kind (\w+), tier (\w+)|tier (\w+) \(votes\))\s+(s1 .*)$', line)
        if not m:
            continue  # this also skips "kind aggregates, votes, tier ...", which repeats the aggregates' line
        kind, tier = (m.group(1), m.group(2)) if m.group(1) else ('votes', m.group(3))
        for s, a, b in re.findall(r's(\d) (\w+?)(?:ms)?/(\w+?)(?:ms)?(?= |$)', m.group(4)):
            if 'censored' in (a, b):
                continue
            rows.append({'seed': seed, 'slot': int(s), 'kind': kind, 'tier': tier, 'control_ms': int(a),
                         'all_ms': int(b)})
    return rows


INTIME_KIND = {'block (by 3 s)': 'block', 'payload (by 6 s)': 'payload', 'data columns (by 6 s)': 'columns',
               'votes (by 5 s)': 'votes', 'votes in the aggregates (by 12 s)': 'aggregates',
               'payload-timeliness votes (by 12 s)': 'ptc'}
INTIME_ARM = {'gossipsub': 'gossipsub', 'SEACAST (writeup s1r)': 's1r', 'SEACAST (506 arm 1, a4fad386)': CTRL,
              'every kind on SEACAST': ALL}


def intime_rows(seed, text):
    """s41table.py's table: (seed, kind, tier, arm, slot, share in time %)."""
    sec = text.split('== BR3', 1)[1].split('== BR4', 1)[0]
    rows, kind, tier = [], None, None
    for line in sec.splitlines():
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) != 7 or cells[2] not in INTIME_ARM:
            continue
        kind = INTIME_KIND[cells[0]] if cells[0] else kind
        tier = cells[1] or tier
        for slot, v in enumerate(cells[3:], 1):
            rows.append({'seed': seed, 'kind': kind, 'tier': tier, 'arm': INTIME_ARM[cells[2]], 'slot': slot,
                         'share': float(v.rstrip(' %'))})
    return rows


def bytes_rows(seed, text):
    """The socket bytes a node a slot, p50 and p99 in MB: (seed, slot, tier, control p50, p99, all p50, p99)."""
    blocks = text.split('== socket bytes', 1)[1].split('\n== ')[1:]
    arms = []
    for block in blocks:
        d = {}
        for line in block.splitlines()[1:]:
            parts = [p.strip() for p in line.split('|')]
            if len(parts) >= 2:
                d[parts[0]] = [tuple(float(x) for x in p.split(': ')[1].split('/')) for p in parts[1:]]
        arms.append(d)
    assert len(arms) == 2, seed
    rows = []
    for tier in TIERS:
        for slot, (c, a) in enumerate(zip(arms[0][tier], arms[1][tier]), 1):
            rows.append({'seed': seed, 'slot': slot, 'tier': tier, 'control_p50': c[0], 'control_p99': c[1],
                         'all_p50': a[0], 'all_p99': a[1]})
    return rows


def peak_gib(log):
    m = re.search(r'Maximum resident set size \(kbytes\): (\d+)', open(committed(log)).read())
    return int(m.group(1)) / 1048576


def memory_rows():
    rows = []
    for seed in SEEDS:
        ctl = [f for f in glob.glob(os.path.join(SM, 'pqspec', 'r506', CTRL_DIR[seed], 'logs', f'*thpoff*seed{seed}.log'))
               if '_vr' not in f]
        new = glob.glob(os.path.join(SM, 'pqspec', *ALL_DIR[seed].split('/'), 'logs', f'*_kkcolumns21_*seed{seed}.log'))
        assert len(ctl) == 1 and len(new) == 1, seed
        rows.append({'seed': seed, 'control_gib': round(peak_gib(ctl[0]), 2), 'all_gib': round(peak_gib(new[0]), 2)})
    return rows


def write_csv(name, rows):
    with open(os.path.join(HERE, name), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f'{name}: {len(rows)} rows')


def read_csv(name):
    with open(os.path.join(HERE, name)) as f:
        return list(csv.DictReader(f))


def data():
    p99, intime, sock = [], [], []
    for seed in SEEDS:
        text = read_out(seed)
        p99 += p99_rows(seed, text)
        intime += intime_rows(seed, text)
        sock += bytes_rows(seed, text)
    write_csv('fullslot_p99.csv', p99)
    write_csv('fullslot_intime.csv', intime)
    write_csv('fullslot_bytes.csv', sock)
    write_csv('fullslot_memory.csv', memory_rows())


# The plot style follows the writeup's figures (writeup/figures/common.py) and the reference palette. `plot dark`
# draws the same figures in the palette's dark steps on its dark surface, as <stem>_dark.png and .svg, for the page.
INK, INK2, GRID, AXIS, SURFACE = '#191919', '#666666', '#e7e7e7', '#c2c2c2', '#ffffff'
ARM_COLOR = {CTRL: '#f47230', ALL: '#257de0'}  # categorical slots 2 and 1
TIER_COLOR = {'pools': '#257de0', 'vps': '#f47230', 'upper': '#00b894', 'mid': '#f2a600', 'home': '#ee7fac'}
TIER_MARKER = {'pools': 'o', 'vps': 's', 'upper': '^', 'mid': 'D', 'home': 'v'}
SUFFIX = ''


def dark_theme():
    global INK, INK2, GRID, AXIS, SURFACE, ARM_COLOR, TIER_COLOR, SUFFIX
    INK, INK2, GRID, AXIS, SURFACE = '#efefef', '#9c9c9c', '#2e2e2e', '#4a4a4a', '#191919'
    ARM_COLOR = {CTRL: '#e76624', ALL: '#338ced'}
    TIER_COLOR = {'pools': '#338ced', 'vps': '#e76624', 'upper': '#00a888', 'mid': '#d28e05', 'home': '#e24d8b'}
    SUFFIX = '_dark'


def mpl():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        'font.family': 'DejaVu Sans', 'font.size': 9, 'text.color': INK, 'axes.labelcolor': INK2,
        'axes.edgecolor': AXIS, 'axes.linewidth': 0.8, 'xtick.color': INK2, 'ytick.color': INK2,
        'xtick.labelcolor': INK, 'axes.titlesize': 9.5, 'axes.titleweight': 'bold', 'axes.titlecolor': INK,
        'legend.frameon': False, 'legend.fontsize': 8.5, 'svg.hashsalt': 'fullslot-report', 'svg.fonttype': 'none',
        'figure.facecolor': SURFACE, 'axes.facecolor': SURFACE})
    return plt


def style(ax, grid='y'):
    ax.spines[['top', 'right']].set_visible(False)
    ax.grid(axis=grid, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def save(fig, stem):
    stem += SUFFIX
    fig.savefig(os.path.join(HERE, stem + '.png'), dpi=200, metadata={'Software': None})
    fig.savefig(os.path.join(HERE, stem + '.svg'), metadata={'Date': None, 'Creator': None})
    print(f'{stem}: png, svg')


def range_mark(ax, x, values, color):
    """A bar from the least to the most value, and a dot at the median."""
    ax.vlines(x, min(values), max(values), colors=color, linewidth=6, capstyle='butt', zorder=3, alpha=0.45)
    ax.scatter([x], [statistics.median(values)], s=26, color=color, edgecolors=SURFACE, linewidths=1.2, zorder=4)


def fig1_p99(plt):
    """The p99 delay a tier, slots 2-4 at the three seeds: control against every kind on SEACAST, one panel a kind."""
    rows = [r for r in read_csv('fullslot_p99.csv') if r['slot'] != '1']
    fig, axes = plt.subplots(2, 3, figsize=(10, 5.8), sharex=True)
    for ax, kind in zip(axes.flat, KINDS):
        style(ax)
        for i, tier in enumerate(TIERS):
            for arm, dx in ((CTRL, -0.14), (ALL, 0.14)):
                v = [int(r[f'{arm}_ms']) for r in rows if r['kind'] == kind and r['tier'] == tier]
                if v:
                    range_mark(ax, i + dx, v, ARM_COLOR[arm])
        ax.set_title(KIND_TEXT[kind], loc='left')
        ax.set_ylim(bottom=0)
        ax.set_xticks(range(len(TIERS)), [TIER_TICK[t] for t in TIERS])
        ax.set_ylabel('p99 delay from release (ms)' if kind in ('block', 'ptc') else '')
        if kind == 'votes':
            ax.text(4, 40, 'no members', ha='center', va='bottom', color=INK2, fontsize=8)
    handles = [plt.Line2D([], [], color=ARM_COLOR[a], marker='o', linewidth=6, alpha=0.6, label=ARM_TEXT[a])
               for a in (CTRL, ALL)]
    fig.legend(handles=handles, loc='upper center', ncol=2, bbox_to_anchor=(0.5, 1.0))
    fig.text(0.5, 0.005, 'Tier (downlink/uplink in Mbps for the home tiers). Bar: least to most over 3 seeds × slots '
             '2-4; dot: median.', ha='center', color=INK2, fontsize=8)
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    save(fig, 'fig1_p99_by_tier')
    plt.close(fig)


def fig2_speedup(plt):
    """Control p99 ÷ all-SEACAST p99 for every seed, slot and tier, one column a kind, on a log scale."""
    rows = read_csv('fullslot_p99.csv')
    fig, ax = plt.subplots(figsize=(10, 4.6))
    style(ax)
    ax.set_yscale('log')
    ax.axhline(1, color=INK2, linewidth=1, zorder=2)
    for k, kind in enumerate(KINDS):
        for t, tier in enumerate(TIERS):
            pts = [r for r in rows if r['kind'] == kind and r['tier'] == tier]
            for j, r in enumerate(pts):
                x = k + (t - 2) * 0.13 + (j % 4 - 1.5) * 0.02
                ratio = int(r['control_ms']) / int(r['all_ms'])
                first = r['slot'] == '1'
                ax.scatter([x], [ratio], s=20, marker=TIER_MARKER[tier], zorder=3,
                           facecolors=SURFACE if first else TIER_COLOR[tier], edgecolors=TIER_COLOR[tier],
                           linewidths=1.0)
    ax.set_xticks(range(len(KINDS)), [KIND_TEXT[k].replace('Payload-timeliness', 'Payload-\ntimeliness')
                                      for k in KINDS])
    ticks = [0.6, 0.8, 1, 1.5, 2, 3, 4, 5]
    ax.set_yticks(ticks, [f'{t:g}×' for t in ticks])
    ax.minorticks_off()
    ax.set_ylim(0.55, 5.6)
    ax.set_ylabel('three-kind p99 ÷ SEACAST p99')
    ax.text(len(KINDS) - 0.6, 5.0, 'Above 1×: sooner with every kind on SEACAST.\nBelow 1×: later.', ha='right',
            va='top', color=INK2, fontsize=8)
    handles = [plt.Line2D([], [], linestyle='', marker=TIER_MARKER[t], color=TIER_COLOR[t], label=TIER_TEXT[t])
               for t in TIERS]
    handles.append(plt.Line2D([], [], linestyle='', marker='o', markerfacecolor=SURFACE, color=INK2,
                              label='hollow: slot 1'))
    ax.legend(handles=handles, loc='upper center', ncol=6, bbox_to_anchor=(0.5, 1.13))
    fig.text(0.5, 0.005, 'Each mark is one tier in one slot at one seed (3 seeds × 4 slots).', ha='center',
             color=INK2, fontsize=8)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    save(fig, 'fig2_speedup')
    plt.close(fig)


def fig3_bytes(plt):
    """The bytes a node receives a slot (its socket's BytesRcvd), p50 over a tier's nodes: control against every kind."""
    rows = read_csv('fullslot_bytes.csv')
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(10, 3.9), gridspec_kw={'width_ratios': [1.25, 1]})
    style(ax)
    for i, tier in enumerate(TIERS):
        for arm, dx in ((CTRL, -0.14), (ALL, 0.14)):
            v = [float(r[f'{arm}_p50']) for r in rows if r['tier'] == tier]
            range_mark(ax, i + dx, v, ARM_COLOR[arm])
    ax.set_xticks(range(len(TIERS)), [TIER_TICK[t] for t in TIERS])
    ax.set_ylim(bottom=0)
    ax.set_ylabel('MB received a slot, median node')
    ax.set_title('Bytes received a slot', loc='left')
    handles = [plt.Line2D([], [], color=ARM_COLOR[a], marker='o', linewidth=6, alpha=0.6, label=ARM_TEXT[a])
               for a in (CTRL, ALL)]
    ax.legend(handles=handles, loc='upper right')
    # The saving: 1 - all / control at the same seed and slot, in %.
    style(ax2)
    for i, tier in enumerate(TIERS):
        v = [100 * (1 - float(r['all_p50']) / float(r['control_p50'])) for r in rows if r['tier'] == tier]
        range_mark(ax2, i, v, ARM_COLOR[ALL])
        ax2.text(i + 0.18, statistics.median(v), f'{min(v):.0f}-{max(v):.0f} %', va='center', color=INK, fontsize=8)
    ax2.set_xticks(range(len(TIERS)), [TIER_TICK[t] for t in TIERS])
    ax2.set_xlim(-0.5, len(TIERS) - 0.2)
    ax2.set_ylim(0, 40)
    ax2.set_ylabel('% fewer bytes than SEACAST on three kinds')
    ax2.set_title('The saving with every kind on SEACAST', loc='left')
    fig.text(0.5, 0.005, 'Bar: least to most over 3 seeds × 4 slots; dot: median. The saving pairs each seed and slot '
             'with the three-kind arm at the same seed and slot.', ha='center', color=INK2, fontsize=8)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    save(fig, 'fig3_bytes')
    plt.close(fig)


def plot():
    if sys.argv[2:] == ['dark']:
        dark_theme()
    plt = mpl()
    fig1_p99(plt)
    fig2_speedup(plt)
    fig3_bytes(plt)


def fmt_range(v, f='{:,.0f}'):
    lo, hi = min(v), max(v)
    return f.format(lo) if lo == hi else f'{f.format(lo)}-{f.format(hi)}'


def tables():
    """fullslot_tables.md: the tables of the report, from the CSVs. The report copies them."""
    out = []
    # Table 1: the share in time, the least over 3 seeds × 4 slots, by arm.
    rows = read_csv('fullslot_intime.csv')
    arms = [('gossipsub', 'gossipsub'), ('s1r', 'SEACAST, writeup line'), (CTRL, 'three kinds'), (ALL, 'every kind')]
    out += ['## Table: share in time, the least over 3 seeds × 4 slots', '',
            '| kind (deadline) | tier | ' + ' | '.join(a[1] for a in arms) + ' |', '|---|---|' + '---|' * len(arms)]
    deadline = {'block': '3 s', 'payload': '6 s', 'columns': '6 s', 'votes': '5 s', 'aggregates': '12 s',
                'ptc': '12 s'}
    for kind in KINDS:
        for tier in ('100/50', '50/25'):
            vals = []
            for arm, _ in arms:
                v = [float(r['share']) for r in rows if r['kind'] == kind and r['tier'] == tier and r['arm'] == arm]
                vals.append(f'{min(v):g} %' if v else None)
            if all(x is None for x in vals):
                continue
            name = 'votes in the aggregates' if kind == 'aggregates' else KIND_TEXT[kind].lower()
            out.append(f'| {name} ({deadline[kind]}) | {tier} | ' + ' | '.join(vals) + ' |')
    # Table 2: the p99 a tier, slots 2-4: the median over 3 seeds × 3 slots, control → every kind, and the range.
    rows = read_csv('fullslot_p99.csv')
    out += ['', '## Table: p99 delay from release (ms), slots 2-4, median over 3 seeds × 3 slots: three kinds → every kind',
            '', '| kind | ' + ' | '.join(TIER_TEXT[t] for t in TIERS) + ' |', '|---|' + '---|' * len(TIERS)]
    for kind in KINDS:
        cells = []
        for tier in TIERS:
            c = [int(r['control_ms']) for r in rows if r['kind'] == kind and r['tier'] == tier and r['slot'] != '1']
            a = [int(r['all_ms']) for r in rows if r['kind'] == kind and r['tier'] == tier and r['slot'] != '1']
            cells.append(f'{statistics.median(c):,.0f} → {statistics.median(a):,.0f}' if c else 'no members')
        out.append(f'| {KIND_TEXT[kind]} | ' + ' | '.join(cells) + ' |')
    # Table 3: slot 1's block, control → every kind, by tier and seed.
    out += ['', "## Table: slot 1's block p99 (ms), three kinds → every kind", '',
            '| seed | ' + ' | '.join(TIER_TEXT[t] for t in TIERS) + ' |', '|---|' + '---|' * len(TIERS)]
    for seed in SEEDS:
        cells = []
        for tier in TIERS:
            r, = [r for r in rows if r['kind'] == 'block' and r['tier'] == tier and r['slot'] == '1'
                  and r['seed'] == seed]
            cells.append(f"{int(r['control_ms']):,} → {int(r['all_ms']):,}")
        out.append(f'| {seed} | ' + ' | '.join(cells) + ' |')
    # Table 4: the bytes a slot, p50, range over 3 seeds × 4 slots, and the saving.
    rows = read_csv('fullslot_bytes.csv')
    out += ['', "## Table: bytes received a slot (MB, the tier's median node), least to most over 3 seeds × 4 "
            'slots', '', '| tier | three kinds | every kind | fewer bytes |', '|---|---|---|---|']
    for tier in TIERS:
        c = [float(r['control_p50']) for r in rows if r['tier'] == tier]
        a = [float(r['all_p50']) for r in rows if r['tier'] == tier]
        s = [100 * (1 - float(r['all_p50']) / float(r['control_p50'])) for r in rows if r['tier'] == tier]
        out.append(f"| {TIER_TEXT[tier]} | {fmt_range(c, '{:.1f}')} | {fmt_range(a, '{:.1f}')} | "
                   f"{fmt_range(s, '{:.1f}')} % |")
    # Table 5: memory.
    out += ['', '## Table: peak memory of a cell (GiB, GNU time)', '', '| seed | three kinds | every kind |', '|---|---|---|']
    for r in read_csv('fullslot_memory.csv'):
        out.append(f"| {r['seed']} | {float(r['control_gib']):.2f} | {float(r['all_gib']):.2f} |")
    with open(os.path.join(HERE, 'fullslot_tables.md'), 'w') as f:
        f.write('\n'.join(out) + '\n')
    print('fullslot_tables.md')


if __name__ == '__main__':
    {'data': data, 'plot': plot, 'tables': tables}[sys.argv[1]]()
