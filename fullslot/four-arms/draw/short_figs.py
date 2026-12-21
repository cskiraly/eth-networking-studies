"""Two figures for the short note on the full-slot report (../short/pq-slot-four-arms.md), at its four arms:
gossipsub, paced disciplined gossipsub (the note's "disciplined gossipsub"), EIP-8529 and SEACAST. They are drawn the
way share_figs.py and sixarm_figs.py draw the report's Figures 1-3, with their colours, markers and names.

- fig_short_share: the rows of the note's table "The slowest tiers, the least share in time", slot by slot;
- fig_short_slowest: the 50/25 tier's p99 delay in slots 2-4 by kind, and the bytes its median node receives a slot.

Every number comes from CSVs already committed beside this file, which no run was needed for:
- share_by_slot.csv, which `share_figs.py data` writes from the 18 logs that pqspec/rctl/s2/read/sixarm.txt names
  (and checks against the report's Tables 6 and 7);
- sixarm_p99.csv and sixarm_bytes.csv, which `sixarm_figs.py data` writes from sixarm.txt (and checks against the
  report's Table 8 and Table 9).

Known answers, asserted by `check` and again before each plot:
- each cell of the note's table, read from the note itself: the least over 3 seeds x 4 slots of delivered/pairs,
  rounded half up to the digits the note shows, and a "100 %" or "0 %" exact;
- the note's block p99 at 50/25 (the median over 3 seeds x slots 2-4): 0.33, 1.0, 4.6 and 6.3 s;
- the note's bytes at 50/25 (the least to the most over 3 seeds x 4 slots, MB): 18.6-21.2, 41.8-48.4, 66.8-75.0 and
  67.2-75.0, and the 7.2 MB a 50/25 node subscribes to (the report's 7,183,360 B).
`check` also prints SEACAST's bytes at 50/25 as a share of each other arm's at the same seed and slot.

`python3 short_figs.py check`; `python3 short_figs.py plot [dark]` draws both figures (PNG and SVG; `_dark` in the
palette's dark steps). Four of the report's six colours, in this order, pass validate_palette.js's adjacent checks in
both modes; in light mode the aqua and the pink sit below 3:1 against the surface, so the markers differ too and the
note's table and text carry the numbers.
"""
import math
import os
import re
import statistics
import sys
from decimal import Decimal, ROUND_HALF_UP

import fullslot_figs as ff
import sixarm_figs as sx
import threearm_figs as ta

NOTE = os.path.join(ff.HERE, '..', 'short', 'pq-slot-four-arms.md')
ARMS = ['cg', 'gx', 'sk', 'all']  # the note's column order
ARM_TEXT = {'cg': 'Gossipsub', 'gx': 'Disciplined gossipsub (the report\'s "paced")', 'sk': 'EIP-8529 + gossipsub',
            'all': 'SEACAST'}
DX = {a: (j - 1.5) * 0.17 for j, a in enumerate(ARMS)}
SLOTS = [1, 2, 3, 4]
TIER = {'100/50': 'mid', '50/25': 'home'}
KIND = {'block (3 s)': 'block', 'payload (6 s)': 'payload', 'data columns (6 s)': 'columns', 'votes (5 s)': 'votes',
        'votes in the aggregates (12 s)': 'aggregates', 'payload-timeliness votes (12 s)': 'ptc'}
TITLE = {'block': 'Block (by 3 s)', 'payload': 'Payload (by 6 s)', 'columns': 'Data columns (by 6 s)',
         'votes': 'Votes (by 5 s)', 'aggregates': 'Votes in the aggregates (by 12 s)',
         'ptc': 'Payload-timeliness votes (by 12 s)'}
P99_KINDS = ['block', 'payload', 'columns', 'ptc']  # the aggregates' p99 counts messages, not votes (report §2.2)
# The note's sentences these figures stand beside, and what each asserts.
BLOCK_P99 = {'all': '0.33 s', 'gx': '1.0 s', 'sk': '4.6 s', 'cg': '6.3 s'}
BYTES = {'all': (18.6, 21.2), 'gx': (41.8, 48.4), 'sk': (66.8, 75.0), 'cg': (67.2, 75.0)}
SUBSCRIBED_B = 274_432 + 1_048_576 + 8 * 43_008 + 16 * 266_240 + 512 * 2_454  # the report's §2.3
LINK_FULL_MB = 50e6 * 12 / 8 / 1e6  # 50 Mbps for 12 s


def note_table():
    """The note's table: (kind, tier, arm) -> the cell as printed, e.g. '77.4 %'."""
    text = open(NOTE).read()
    sec = text.split('**The slowest tiers, the least share in time', 1)[1]
    lines = [l for l in sec.split('\n\n', 2)[1].splitlines() if l.startswith('| ') and not l.startswith('| kind')]
    cells = {}
    for line in lines:
        c = [x.strip() for x in line.strip('|').split('|')]
        assert len(c) == 2 + len(ARMS), line
        for arm, v in zip(ARMS, c[2:]):
            cells[(KIND[c[0]], TIER[c[1]], arm)] = v
    assert len(cells) == 7 * len(ARMS), len(cells)
    return cells, text


def shares(rows, kind, tier, arm):
    """Each seed and slot's share in time, exact, as delivered/pairs."""
    v = [Decimal(r['delivered']) / Decimal(r['pairs']) * 100 for r in rows
         if (r['kind'], r['tier'], r['arm']) == (kind, tier, arm)]
    assert len(v) == 12, (kind, tier, arm, len(v))
    return v


def check():
    rows = ff.read_csv('share_by_slot.csv')
    cells, text = note_table()
    for (kind, tier, arm), printed in cells.items():
        least = min(shares(rows, kind, tier, arm))
        num = printed.removesuffix(' %')
        if num in ('100', '0'):
            assert least == Decimal(num), (kind, tier, arm, printed, least)
        else:
            q = Decimal(1).scaleb(-len(num.split('.')[1])) if '.' in num else Decimal(1)
            assert least.quantize(q, ROUND_HALF_UP) == Decimal(num), (kind, tier, arm, printed, least)
    p99 = ff.read_csv('sixarm_p99.csv')
    for arm, printed in BLOCK_P99.items():
        v = [int(r['p99_ms']) for r in p99 if (r['kind'], r['tier'], r['arm']) == ('block', 'home', arm)
             and r['slot'] != '1']
        assert len(v) == 9, (arm, v)
        s = Decimal(statistics.median(v)) / 1000
        digits = len(printed.split()[0].split('.')[1])
        assert f'{s.quantize(Decimal(1).scaleb(-digits), ROUND_HALF_UP)} s' == printed, (arm, s, printed)
        assert printed in text, printed
    sock = ff.read_csv('sixarm_bytes.csv')
    for arm, want in BYTES.items():
        v = [float(r['p50_mb']) for r in sock if (r['tier'], r['arm']) == ('home', arm)]
        assert len(v) == 12 and (min(v), max(v)) == want, (arm, min(v), max(v), want)
        assert f'{want[0]}–{want[1]} MB' in text or f'{want[0]}–{want[1]}' in text, (arm, want)
    assert SUBSCRIBED_B == 7_183_360 and '7.2 MB' in text
    print('known answers: hold (the note\'s table, its block p99s and its bytes at 50/25)')
    key = {(r['seed'], r['slot'], r['arm']): float(r['p50_mb']) for r in sock if r['tier'] == 'home'}
    for arm in ('cg', 'gx', 'sk'):
        ratio = [key[(s, sl, 'all')] / key[(s, sl, arm)] for (s, sl, a) in key if a == arm]
        print(f'SEACAST\'s bytes at 50/25 as a share of {sx.ARM_TEXT[arm]}\'s, same seed and slot: '
              f'{100 * min(ratio):.1f}-{100 * max(ratio):.1f} %')


def setup(dark):
    sx.setup(dark)
    ta.ARM_TEXT.update(ARM_TEXT)


def legend(fig, plt, y):
    handles = [plt.Line2D([], [], color=ta.ARM_COLOR[a], marker=ta.ARM_MARKER[a], linewidth=4, alpha=0.7,
                          markeredgecolor=ff.SURFACE, label=ARM_TEXT[a]) for a in ARMS]
    fig.legend(handles=handles, loc='upper center', ncol=len(ARMS), bbox_to_anchor=(0.5, y), columnspacing=1.6,
               handlelength=1.8)


def fig_share(plt):
    """The note's seven rows, slot by slot: the least to the most over three seeds, and their median."""
    rows = ff.read_csv('share_by_slot.csv')
    cells, _ = note_table()
    panels = list(dict.fromkeys((k, t) for (k, t, _a) in cells))  # the note's row order
    fig, axes = plt.subplots(2, 4, figsize=(13, 6.4), sharex=True, sharey=True)
    for ax, (kind, tier) in zip(axes.flat, panels):
        ff.style(ax)
        ax.set_title(f'{ff.TIER_TEXT[tier]}: {TITLE[kind]}', loc='left')
        for arm in ARMS:
            med = []
            for slot in SLOTS:
                v = [float(Decimal(r['delivered']) / Decimal(r['pairs']) * 100) for r in rows
                     if (r['tier'], r['kind'], r['arm'], r['slot']) == (tier, kind, arm, str(slot))]
                assert len(v) == 3, (tier, kind, arm, slot)
                ta.mark(ax, slot + DX[arm], v, arm)
                med.append(statistics.median(v))
            # As in the report's Figure 1: a line joins two slots' medians unless both are 100 %.
            for s in range(len(SLOTS) - 1):
                if med[s] < 100 or med[s + 1] < 100:
                    ax.plot([SLOTS[s] + DX[arm], SLOTS[s + 1] + DX[arm]], med[s:s + 2], color=ta.ARM_COLOR[arm],
                            linewidth=1.1, alpha=0.75, zorder=2)
        ax.set_ylim(-5, 105)
        ax.set_yticks([0, 25, 50, 75, 100], ['0 %', '25 %', '50 %', '75 %', '100 %'])
        ax.set_xticks(SLOTS, [f'slot {s}' for s in SLOTS])
        ax.set_xlim(0.5, 4.5)
        for s in SLOTS[1:]:
            ax.axvline(s - 0.5, color=ff.GRID, linewidth=0.8, zorder=0)
    for ax in axes[:, 0]:
        ax.set_ylabel('share in time')
    last = axes.flat[len(panels)]
    last.axis('off')
    last.text(0.02, 0.5, 'The 50/25 tier joins no vote\nsubnet, so its votes have no\npanel. The 100/50 tier\'s\n'
              'votes rest on its twelve\nvote-subnet members.', va='center', color=ff.INK2, fontsize=8.5)
    legend(fig, plt, 1.0)
    fig.text(0.5, 0.004, 'Each panel is a row of the table. Bar: least to most over 3 seeds; marker: median; '
             'a line joins an arm\'s medians unless both are 100 %.\nThe least of an arm\'s 12 values (the lowest end '
             'of its four bars) is the table\'s cell.', ha='center', color=ff.INK2, fontsize=8)
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    ff.save(fig, 'fig_short_share')
    plt.close(fig)


def fig_slowest(plt):
    """The 50/25 tier: the p99 delay of each kind in slots 2-4 (left), and the bytes received a slot (right)."""
    p99 = [r for r in ff.read_csv('sixarm_p99.csv') if r['slot'] != '1' and r['tier'] == 'home']
    sock = [r for r in ff.read_csv('sixarm_bytes.csv') if r['tier'] == 'home']
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(12, 4.8), gridspec_kw={'width_ratios': [1, 1]})
    LOW, TOP, BAND = ta.LOW, ta.TOP, ta.BAND
    ff.style(ax)
    ax.set_yscale('log')
    ax.axhspan(TOP * 1.12, BAND * 1.25, color=ff.GRID, alpha=0.6, linewidth=0, zorder=1)
    for i, kind in enumerate(P99_KINDS):
        for arm in ARMS:
            v = [float(r['p99_ms']) if r['p99_ms'] else math.inf for r in p99 if (r['kind'], r['arm']) == (kind, arm)]
            assert len(v) == 9, (kind, arm, len(v))
            assert min(v) >= LOW and max(x for x in v + [0] if not math.isinf(x)) < TOP * 1.12, (kind, arm)
            ta.mark(ax, i + DX[arm], v, arm, top=BAND)
    ax.set_ylim(LOW, BAND * 1.25)
    ticks = [100, 200, 500, 1000, 2000, 5000, 10000]
    ax.set_yticks(ticks + [BAND], ['0.1 s', '0.2 s', '0.5 s', '1 s', '2 s', '5 s', '10 s', 'over 1 %\nmissed'])
    ax.minorticks_off()
    ax.set_xticks(range(len(P99_KINDS)), [ff.KIND_TEXT[k].replace('Payload-timeliness', 'Payload-\ntimeliness')
                                          for k in P99_KINDS])
    ax.set_xlim(-0.55, len(P99_KINDS) - 0.45)
    for i in range(1, len(P99_KINDS)):
        ax.axvline(i - 0.5, color=ff.GRID, linewidth=0.8, zorder=0)
    ax.set_ylabel('p99 delay from release')
    ax.set_title('50/25: p99 delay, slots 2-4', loc='left')
    ff.style(ax2)
    ax2.axhline(LINK_FULL_MB, color=ff.INK2, linewidth=1, linestyle=(0, (3, 2)), zorder=2)
    ax2.text(4.45, LINK_FULL_MB + 1.5, 'link full (75 MB)', ha='right', va='bottom', color=ff.INK2, fontsize=7.5)
    ax2.axhline(SUBSCRIBED_B / 1e6, color=ff.INK2, linewidth=1, linestyle=(0, (1, 2)), zorder=2)
    ax2.text(4.45, SUBSCRIBED_B / 1e6 + 1.5, 'the messages it subscribes to (7.2 MB)', ha='right', va='bottom',
             color=ff.INK2, fontsize=7.5)
    for slot in SLOTS:
        for arm in ARMS:
            v = [float(r['p50_mb']) for r in sock if (r['arm'], r['slot']) == (arm, str(slot))]
            assert len(v) == 3, (arm, slot)
            ta.mark(ax2, slot + DX[arm], v, arm)
    ax2.set_xticks(SLOTS, [f'slot {s}' for s in SLOTS])
    ax2.set_xlim(0.5, 4.5)
    for s in SLOTS[1:]:
        ax2.axvline(s - 0.5, color=ff.GRID, linewidth=0.8, zorder=0)
    ax2.set_ylim(0, 85)
    ax2.set_ylabel('MB received a slot, median node')
    ax2.set_title('50/25: bytes received a slot', loc='left')
    legend(fig, plt, 1.0)
    fig.text(0.5, 0.005, 'Left: bar from least to most over 3 seeds × slots 2-4; marker: median; grey band: over 1 % '
             'of the pairs undelivered at the slot\'s end. Right: bar over 3 seeds; marker: median.\nBytes are what '
             'the downlink handed the node\'s socket, repeats and earlier slots\' messages included.', ha='center',
             color=ff.INK2, fontsize=7.5)
    fig.tight_layout(rect=(0, 0.06, 1, 0.92))
    ff.save(fig, 'fig_short_slowest')
    plt.close(fig)


def plot():
    check()
    setup(sys.argv[2:] == ['dark'])
    plt = ff.mpl()
    fig_share(plt)
    fig_slowest(plt)


if __name__ == '__main__':
    os.chdir(ff.HERE)
    {'check': check, 'plot': plot}[sys.argv[1]]()
