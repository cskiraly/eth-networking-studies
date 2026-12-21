"""The full-slot report's Figures 1 and 2 at six arms (2026-12-10): gossipsub, improved gossipsub, paced disciplined gossipsub, EIP-8529 at its recommended values, SEACAST
and whole-message SEACAST. threearm_figs.py draws the same two figures at the three published arms; this file follows it and reuses
its marks.

Every number comes from one committed file, pqspec/rctl/s2/read/sixarm.txt, which pqspec/rctl/read-sixarm.sh wrote
from the cells' logs, seeds 1024, 2048 and 3072 (sixarm_tables.py reads the same file for Tables 5-10):
- the p99 from release a tier, per seed and slot, from slotshares.py over the six arms;
- the bytes a node receives a slot (the "socket" bytes of the logs' wire lines), p50 and p99 over a tier's nodes.

Known answers, asserted by `data`: the three published arms' rows equal threearm_p99.csv's and threearm_bytes.csv's,
row by row, and the report's spot values at the 50/25 tier (block p99 medians, the bytes' ranges) hold.

`python3 sixarm_figs.py data` writes sixarm_p99.csv and sixarm_bytes.csv; `python3 sixarm_figs.py plot [dark]` draws
fig1_p99_six_arms and fig3_bytes_six_arms (PNG and SVG; `_dark` in the palette's dark steps).
"""
import math
import os
import re
import statistics
import sys

import fullslot_figs as ff
import threearm_figs as ta

SIXARM = os.path.join(ff.SM, 'pqspec', 'rctl', 's2', 'read', 'sixarm.txt')
# The data keys keep threearm_figs.py's names for the three published arms (cg, cn, all), so the known answer compares
# like with like; sixarm.txt names the arms in capitals.
KEY = {'CG': 'cg', 'CN': 'cn', 'GX': 'gx', 'SK': 'sk', 'ALL': 'all', 'UB': 'ub'}
DATA_ARMS = ['cg', 'cn', 'gx', 'sk', 'all', 'ub']  # every arm sixarm.txt carries, and the CSVs keep
# The arms the report shows (improved gossipsub, cn, left out from its v4 on, 2026-12-16): the order of the
# tables, the legend and the bars in each tier. cn stays in the data and the CSVs, and out of every figure.
ARMS = ['cg', 'gx', 'sk', 'all', 'ub']
ARM_TEXT = {'cg': 'Gossipsub', 'cn': 'Improved gossipsub', 'gx': 'Paced disciplined gossipsub', 'sk': 'EIP-8529',
            'all': 'SEACAST', 'ub': 'Whole-message SEACAST'}
# Colour follows the arm: gossipsub, improved gossipsub and SEACAST keep threearm_figs.py's colours (aqua, yellow,
# blue); the added arms take violet, magenta and green, the order that passes validate_palette.js's adjacent checks in
# both modes, for the six bars in a tier (cg cn gx sk all ub) and for the five savings (cg cn gx sk ub). No six-colour
# set passes --pairs all (references/palette.md), so the markers differ too and the report's tables carry the numbers.
# The orange of "SEACAST on three kinds" stays unused here: that is a different arm.
LIGHT = {'cg': '#00b894', 'cn': '#f2a600', 'gx': '#6a4ce2', 'sk': '#ee7fac', 'all': '#257de0', 'ub': '#008a17'}
DARK = {'cg': '#00a888', 'cn': '#d28e05', 'gx': '#9887ef', 'sk': '#e24d8b', 'all': '#338ced', 'ub': '#0aac23'}
ARM_MARKER = {'cg': 'o', 'cn': 's', 'gx': 'v', 'sk': 'P', 'all': 'D', 'ub': 'X'}
DX = {a: (j - (len(ARMS) - 1) / 2) * 0.14 for j, a in enumerate(ARMS)}  # the bars of a tier, 0.14 apart
OTHERS = [a for a in ARMS if a != 'all']  # the arms SEACAST's saving is measured against


def setup(dark):
    """Points threearm_figs.py's marks at the six arms' colours, markers and names."""
    if dark:
        ff.dark_theme()
    ta.ARM_COLOR.update(DARK if dark else LIGHT)
    ta.ARM_MARKER.update(ARM_MARKER)
    ta.ARM_TEXT.update(ARM_TEXT)


def p99_rows(text):
    """(seed, slot, kind, tier, arm, p99 ms or '' when censored) for the six arms."""
    rows = []
    for sec in text.split('== slotshares p99, seed ')[1:]:
        head = sec.split('\n', 1)[0]
        seed, arms = head[:4], [KEY[a] for a in head.split(': ', 1)[1].split()]
        assert sorted(arms) == sorted(DATA_ARMS), head
        for line in sec.split('\n== ', 1)[0].splitlines():
            m = re.match(r'(?:kind (\w+), tier (\w+)|tier (\w+) \(votes\))\s+(s1 .*)$', line)
            if not m:
                continue  # also skips "kind aggregates, votes, tier ...", which repeats the aggregates' line
            kind, tier = (m.group(1), m.group(2)) if m.group(1) else ('votes', m.group(3))
            for s, vals in re.findall(r's(\d) (\S+)', m.group(4)):
                vals = vals.split('/')
                assert len(vals) == len(arms), line
                for arm, v in zip(arms, vals):
                    rows.append({'seed': seed, 'slot': int(s), 'kind': kind, 'tier': tier, 'arm': arm,
                                 'p99_ms': '' if v == 'censored' else int(v.removesuffix('ms'))})
    return rows


def bytes_rows(text):
    """(seed, slot, tier, arm, p50 MB, p99 MB) of the socket bytes a node receives a slot."""
    rows = []
    for block in text.split('== socket bytes', 1)[1].split('\n== ')[1:]:
        head, *lines = block.splitlines()
        arm, seed = head.split()
        for line in lines:
            parts = [p.strip() for p in line.split('|')]
            for p in parts[1:]:
                slot, v = p.split(': ')
                p50, p99 = v.split('/')
                rows.append({'seed': seed.removeprefix('seed'), 'slot': int(slot.split('/')[0]), 'tier': parts[0],
                             'arm': KEY[arm], 'p50_mb': float(p50), 'p99_mb': float(p99)})
    return rows


def as_text(rows):
    return [{k: str(v) for k, v in r.items()} for r in rows]


def known_answers(p99, sock):
    # The three published arms, row by row, against threearm_figs.py's CSVs.
    for new, old in ((p99, 'threearm_p99.csv'), (sock, 'threearm_bytes.csv')):
        pub = [r for r in ff.read_csv(old) if r['arm'] in ('cg', 'cn', 'all')]
        mine = [r for r in as_text(new) if r['arm'] in ('cg', 'cn', 'all')]
        assert len(pub) == len(mine) and pub == mine, f'known answer: {old}'
    # The report's block p99 at 50/25, the median over 3 seeds × slots 2-4, ms.
    for arm, want in (('cg', 6311), ('gx', 1033), ('sk', 4575), ('all', 326), ('ub', 832)):
        v = [r['p99_ms'] for r in p99 if r['kind'] == 'block' and r['tier'] == 'home' and r['arm'] == arm
             and r['slot'] != 1]
        assert len(v) == 9 and '' not in v and statistics.median(v) == want, (arm, sorted(v), want)
    # The report's bytes at 50/25, MB, the least to the most over 3 seeds × 4 slots.
    for arm, want in (('gx', (41.8, 48.4)), ('sk', (66.8, 75.0)), ('ub', (29.0, 36.6)), ('all', (18.6, 21.2))):
        v = [r['p50_mb'] for r in sock if r['tier'] == 'home' and r['arm'] == arm]
        assert len(v) == 12 and (min(v), max(v)) == want, (arm, min(v), max(v), want)


def data():
    text = open(ff.committed(SIXARM)).read()
    p99, sock = p99_rows(text), bytes_rows(text)
    assert len(p99) == 3 * 4 * 6 * 5 * 6, len(p99)  # seeds × slots × kinds × tiers × arms
    assert len(sock) == 3 * 4 * 5 * 6, len(sock)
    known_answers(p99, sock)
    print('known answers: hold')
    ff.write_csv('sixarm_p99.csv', p99)
    ff.write_csv('sixarm_bytes.csv', sock)


def legend(fig, plt, arms, y):
    handles = [plt.Line2D([], [], color=ta.ARM_COLOR[a], marker=ta.ARM_MARKER[a], linewidth=4, alpha=0.7,
                          markeredgecolor=ff.SURFACE, label=ARM_TEXT[a]) for a in arms]
    fig.legend(handles=handles, loc='upper center', ncol=len(arms), bbox_to_anchor=(0.5, y), columnspacing=1.6,
               handlelength=1.8)


def fig1_p99(plt):
    """The p99 from release a tier, slots 2-4 at the three seeds, one panel a kind, on a log scale."""
    rows = [r for r in ff.read_csv('sixarm_p99.csv') if r['slot'] != '1']
    LOW, TOP, BAND = ta.LOW, ta.TOP, ta.BAND
    fig, axes = plt.subplots(2, 3, figsize=(12, 6.8), sharex=True, sharey=True)
    for ax, kind in zip(axes.flat, ff.KINDS):
        ff.style(ax)
        ax.set_yscale('log')
        ax.axhspan(TOP * 1.12, BAND * 1.25, color=ff.GRID, alpha=0.6, linewidth=0, zorder=1)
        for i, tier in enumerate(ff.TIERS):
            if kind == 'votes' and tier == 'home':
                ax.text(i, 140, 'no\nmembers', ha='center', va='bottom', color=ff.INK2, fontsize=7.5)
                continue
            for arm in ARMS:
                v = [float(r['p99_ms']) if r['p99_ms'] else math.inf for r in rows
                     if r['kind'] == kind and r['tier'] == tier and r['arm'] == arm]
                assert len(v) == 9, (kind, tier, arm, len(v))
                assert min(v) >= LOW, (kind, tier, arm, min(v))
                assert max(x for x in v + [0] if not math.isinf(x)) < TOP * 1.12, (kind, tier, arm, max(v))
                ta.mark(ax, i + DX[arm], v, arm, top=BAND)
        ax.set_title(ff.KIND_TEXT[kind], loc='left')
        ax.set_ylim(LOW, BAND * 1.25)
        ticks = [100, 200, 500, 1000, 2000, 5000, 10000]
        ax.set_yticks(ticks + [BAND], ['0.1 s', '0.2 s', '0.5 s', '1 s', '2 s', '5 s', '10 s', 'over 1 %\nmissed'])
        ax.minorticks_off()
        ax.set_xticks(range(len(ff.TIERS)), [ff.TIER_TICK[t] for t in ff.TIERS])
        ax.set_xlim(-0.55, len(ff.TIERS) - 0.45)
        for i in range(1, len(ff.TIERS)):  # a hairline between tiers, so each tier's six bars read as a group
            ax.axvline(i - 0.5, color=ff.GRID, linewidth=0.8, zorder=0)
        if kind in ('block', 'ptc'):
            ax.set_ylabel('p99 delay from release')
    legend(fig, plt, ARMS, 1.0)
    fig.text(0.5, 0.005, 'Tier (downlink/uplink in Mbps for the home tiers). Bar: least to most over 3 seeds × slots '
             '2-4; marker: median. Grey band: over 1 % of the pairs undelivered at the slot\'s end.', ha='center',
             color=ff.INK2, fontsize=8)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    ff.save(fig, 'fig1_p99_six_arms')
    plt.close(fig)


def fig3_bytes(plt):
    """The bytes a node receives a slot, p50 over a tier's nodes, and SEACAST's saving against each other arm."""
    rows = ff.read_csv('sixarm_bytes.csv')
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(12, 4.6))
    ff.style(ax)
    cap = {'mid': 150.0, 'home': 75.0}  # the downlink's capacity over a 12-s slot: 100 and 50 Mbps × 12 s ÷ 8
    for i, tier in enumerate(ff.TIERS):
        if tier in cap:
            ax.hlines(cap[tier], i - 0.45, i + 0.45, colors=ff.INK2, linewidth=1, linestyles=(0, (3, 2)), zorder=2)
            ax.text(i, cap[tier] + 4, 'link full', ha='center', va='bottom', color=ff.INK2, fontsize=7.5)
        for arm in ARMS:
            v = [float(r['p50_mb']) for r in rows if r['tier'] == tier and r['arm'] == arm]
            assert len(v) == 12, (tier, arm)
            ta.mark(ax, i + DX[arm], v, arm)
    ax.set_xticks(range(len(ff.TIERS)), [ff.TIER_TICK[t] for t in ff.TIERS])
    ax.set_xlim(-0.55, len(ff.TIERS) - 0.45)
    ax.set_ylim(0, 200)
    ax.set_ylabel('MB received a slot, median node')
    ax.set_title('Bytes received a slot', loc='left')
    # SEACAST's saving: 1 - SEACAST / the other arm, at the same seed and slot, in %. Negative: SEACAST received more.
    ff.style(ax2)
    key = {(r['seed'], r['slot'], r['tier'], r['arm']): float(r['p50_mb']) for r in rows}
    dx2 = {a: (j - (len(OTHERS) - 1) / 2) * 0.16 for j, a in enumerate(OTHERS)}
    lows = []
    for i, tier in enumerate(ff.TIERS):
        for arm in OTHERS:
            v = [100 * (1 - key[(s, sl, tier, 'all')] / key[(s, sl, tier, arm)])
                 for (s, sl, t, a) in key if t == tier and a == arm]
            assert len(v) == 12, (tier, arm)
            lows.append(min(v))
            ta.mark(ax2, i + dx2[arm], v, arm)
    floor = min(0, 10 * math.floor(min(lows) / 10))
    ax2.axhline(0, color=ff.AXIS, linewidth=0.8, zorder=2)
    ax2.set_xticks(range(len(ff.TIERS)), [ff.TIER_TICK[t] for t in ff.TIERS])
    ax2.set_xlim(-0.55, len(ff.TIERS) - 0.45)
    ax2.set_ylim(floor, 100)
    ax2.set_ylabel('% fewer bytes received with SEACAST')
    ax2.set_title("SEACAST's saving against each other arm", loc='left')
    for a in (ax, ax2):
        for i in range(1, len(ff.TIERS)):
            a.axvline(i - 0.5, color=ff.GRID, linewidth=0.8, zorder=0)
    legend(fig, plt, ARMS, 1.0)
    fig.text(0.5, 0.005, 'Bar: least to most over 3 seeds × 4 slots; marker: median. The saving pairs each seed and '
             'slot; its marker has the colour of the arm it is measured against, and below 0 SEACAST received more.\n'
             '"link full": the downlink\'s whole capacity over a 12-s slot.', ha='center', color=ff.INK2,
             fontsize=7.5)
    fig.tight_layout(rect=(0, 0.06, 1, 0.92))
    ff.save(fig, 'fig3_bytes_six_arms')
    plt.close(fig)


def plot():
    setup(sys.argv[2:] == ['dark'])
    plt = ff.mpl()
    fig1_p99(plt)
    fig3_bytes(plt)


if __name__ == '__main__':
    os.chdir(ff.HERE)
    {'data': data, 'plot': plot}[sys.argv[1]]()
