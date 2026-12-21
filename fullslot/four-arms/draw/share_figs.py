"""Two figures of the full-slot report's shares in time, drawn the way sixarm_figs.py draws Figures 1 and 2 and with
its colours, markers and names:

- fig_share_by_slot: Tables 6 and 7 slot by slot, for the report's five arms at the 100/50 and 50/25 tiers;
- fig_less_bandwidth: Table 12 (§2.6), gossipsub and SEACAST with the pools at 10 Gbps, at 500/500 and with the
  pools and the VPS at 200/100.

Improved gossipsub (cn), which the report's v4 dropped (2026-12-16), stays in both CSVs and out of both figures and of
the known answers on the report's tables.

Where the numbers come from:
- Figure A reads the 18 logs that pqspec/rctl/s2/read/sixarm.txt names (each arm's seeds 1024, 2048 and 3072, with the
  md5 it lists) with pqspec/slotshares.py's reader, the one s41table.py uses for that file's table. sixarm.txt itself
  holds only the range over the seeds, so the per-seed counts come from the logs.
- Figure B runs pqspec/rpool/sec27_by_slot.py, the reader of Table 12, over 27 logs: the 10 Gbps cells are sixarm.txt's gossipsub, improved gossipsub and SEACAST logs; the pools
  at 500/500 are rpool/gs, rpool/sc (seed 1024) and rpool/k96 (2048, 3072) for the gossipsub arms and r637's 21+21
  cells (s2/run-02-b/rpool at 1024, s2/run-03 at 2048 and 3072) for SEACAST; the pools and VPS at 200/100 are
  rpool/rv96 (1024) and rpool/rvs (2048, 3072), and the same r637 directories.

Known answers, asserted by `data`:
- A: each kind, tier, arm and slot's least and most over the seeds, rounded half up to 0.1 as s41table.py rounds,
  equal sixarm.txt's s41table cell (all six arms) and the report's Tables 6 and 7 (fullslot-notes.md, five arms) cell
  for cell.
- B: each kind, arm and condition's least over 3 seeds x 4 slots equals Table 12 to the digits the table shows; a
  "100 %" or "0 %" there must be exactly 1 or 0.

`python3 share_figs.py data` writes share_by_slot.csv and less_bandwidth.csv; `python3 share_figs.py plot [dark]`
draws fig_share_by_slot and fig_less_bandwidth (PNG and SVG; `_dark` in the palette's dark steps).
"""
import glob
import importlib.util
import os
import re
import statistics
import subprocess
import sys
from decimal import Decimal, ROUND_HALF_UP

import fullslot_figs as ff
import sixarm_figs as sx
import sixarm_tables as st
import threearm_figs as ta

PQ = os.path.join(ff.SM, 'pqspec')
SIXARM = os.path.join(PQ, 'rctl', 's2', 'read', 'sixarm.txt')
REPORT = os.path.join(ff.HERE, '..', 'notes', 'fullslot-notes.md')
SEC27 = os.path.join(PQ, 'rpool', 'sec27_by_slot.py')

_spec = importlib.util.spec_from_file_location('slotshares', os.path.join(PQ, 'slotshares.py'))
ss = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ss)

# Figure A: the two slow tiers and each kind's label in the logs (s41table.py's ROWS), with its deadline.
TIERS_A = {'mid': '100/50', 'home': '50/25'}
LABEL = {'block': 'kind block, tier {t}', 'payload': 'kind payload, tier {t}', 'columns': 'kind columns, tier {t}',
         'votes': 'tier {t} (votes)', 'aggregates': 'kind aggregates, votes, tier {t}', 'ptc': 'kind ptc, tier {t}'}
TITLE = {'block': 'Block (by 3 s)', 'payload': 'Payload (by 6 s)', 'columns': 'Data columns (by 6 s)',
         'votes': 'Votes (by 5 s)', 'aggregates': 'Votes in the aggregates (by 12 s)',
         'ptc': 'Payload-timeliness votes (by 12 s)'}
# The report's kind column in Tables 6 and 7.
REPORT_KIND = {'block (3 s)': 'block', 'payload (6 s)': 'payload', 'data columns (6 s)': 'columns',
               'votes (5 s)': 'votes', 'votes in the aggregates (12 s)': 'aggregates',
               'payload-timeliness votes (12 s)': 'ptc'}
SLOTS = [1, 2, 3, 4]
DXA = {a: (j - (len(sx.ARMS) - 1) / 2) * 0.12 for j, a in enumerate(sx.ARMS)}  # the arms of a slot, 0.12 apart

# Figure B: the three arms and conditions of §2.6, the 10 Gbps cells from sixarm.txt and the others by glob.
DATA_ARMS_B = ['cg', 'cn', 'all']  # the arms the CSV keeps
ARMS_B = ['cg', 'all']  # the arms the report's Table 12 and the figure show
CONDS = ['10g', '500', '200']
COND_TEXT = {'10g': 'Staking\noperators\nat 10 Gbps', '500': 'Staking\noperators\nat 500/500',
             '200': 'Staking\noperators and\nVPS at 200/100'}
SEEDS = ff.SEEDS
LOGS_B = {
    ('cg', '500'): ['rpool/gs/logs/sm_gs_*seed1024.log', 'rpool/k96/logs/sm_gs_*seed2048.log',
                    'rpool/k96/logs/sm_gs_*seed3072.log'],
    ('cn', '500'): ['rpool/sc/logs/sm_sc2_*seed1024.log', 'rpool/k96/logs/sm_sc2_*seed2048.log',
                    'rpool/k96/logs/sm_sc2_*seed3072.log'],
    ('all', '500'): ['r637/s2/run-02-b/rpool/logs/*_kkcolumns21_*pools500x500*seed1024.log',
                     'r637/s2/run-03/logs/*_kkcolumns21_*pools500x500*seed2048.log',
                     'r637/s2/run-03/logs/*_kkcolumns21_*pools500x500*seed3072.log'],
    ('cg', '200'): ['rpool/rv96/logs/sm_gs_*seed1024.log', 'rpool/rvs/logs/sm_gs_*seed2048.log',
                    'rpool/rvs/logs/sm_gs_*seed3072.log'],
    ('cn', '200'): ['rpool/rv96/logs/sm_sc2_*seed1024.log', 'rpool/rvs/logs/sm_sc2_*seed2048.log',
                    'rpool/rvs/logs/sm_sc2_*seed3072.log'],
    ('all', '200'): ['r637/s2/run-02-b/rpool/logs/*_kkcolumns21_*pv200x100*seed1024.log',
                     'r637/s2/run-03/logs/*_kkcolumns21_*pv200x100*seed2048.log',
                     'r637/s2/run-03/logs/*_kkcolumns21_*pv200x100*seed3072.log'],
}
SEC27_KIND = {'block': 'block', 'payload': 'payload', 'columns': 'columns', 'votes': 'votes',
              'aggregates': 'aggregates', 'ptc': 'ptc'}
# Table 12 as the report prints it (%), kind -> arm -> (10 Gbps, 500/500, 200/100): the known answer, not the data.
TABLE12 = {
    'block': {'cg': ('88.7', '89.2', '0.3'), 'all': ('100', '100', '99.9')},
    'payload': {'cg': ('80.8', '80.2', '0'), 'all': ('100', '100', '99.5')},
    'columns': {'cg': ('99.3', '99.3', '78.6'), 'all': ('100', '100', '99.99')},
    'votes': {'cg': ('96.8', '96.8', '3.3'), 'all': ('100', '100', '99.2')},
    'aggregates': {'cg': ('77.0', '76.7', '0.05'), 'all': ('100', '100', '96.9')},
    'ptc': {'cg': ('85.5', '85.8', '57.7'), 'all': ('100', '100', '99.2')},
}
TITLE_B = dict(TITLE, aggregates='Aggregates (by 12 s)')


def one(pattern):
    hits = [p for p in glob.glob(os.path.join(PQ, pattern)) if '_vr' not in os.path.basename(p)]
    assert len(hits) == 1, (pattern, hits)
    return ff.committed(hits[0])


def sixarm_logs(text):
    """{arm key: [(seed, log path)]} from sixarm.txt's head, each log's md5 checked against the one listed."""
    out, arm, last = {}, None, None
    for line in text.split('== s41table', 1)[0].splitlines():
        if line.rstrip(':') in st.ARMS:
            arm = sx.KEY[line.rstrip(':')]
        elif line.startswith('  pqspec/'):
            last = ff.committed(os.path.join(ff.SM, line.strip()))
            out.setdefault(arm, []).append((re.search(r'seed(\d+)\.log$', last).group(1), last))
        elif line.strip().startswith('md5='):
            with open(last, errors='replace') as f:
                assert line.strip() in f.readline(), (last, line)
    assert all([s for s, _ in v] == SEEDS for v in out.values()) and sorted(out) == sorted(sx.DATA_ARMS), out
    return out


def pct(n, d):
    """s41table.py's rounding: half up to 0.1, '0' and '100' without a decimal."""
    v = (Decimal(100 * n) / Decimal(d)).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)
    return '0' if v == 0 else ('100' if v == 100 else str(v))


def s41_cells(text):
    """sixarm.txt's s41table: {(kind, tier, arm, slot): 'lo to hi %' or 'v %'}."""
    kind_of = {k: v for k, v in zip(['block (by 3 s)', 'payload (by 6 s)', 'data columns (by 6 s)', 'votes (by 5 s)',
                                     'votes in the aggregates (by 12 s)', 'payload-timeliness votes (by 12 s)'],
                                    ['block', 'payload', 'columns', 'votes', 'aggregates', 'ptc'])}
    tier_of = {v: k for k, v in TIERS_A.items()}
    by_name = {v: sx.KEY[k] for k, v in st.TEXT.items()}
    out, kind, tier = {}, None, None
    for line in text.split('== s41table', 1)[1].split('\n== ', 1)[0].splitlines():
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) != 7 or cells[2] not in by_name:
            continue
        kind, tier = kind_of.get(cells[0], kind), tier_of.get(cells[1], tier)
        for slot, v in zip(SLOTS, cells[3:]):
            out[(kind, tier, by_name[cells[2]], slot)] = v
    return out


def report_cells():
    """The report's Tables 6 and 7: {(kind, tier, arm, slot): cell}."""
    text = open(REPORT).read()
    by_name = {v: sx.KEY[k] for k, v in st.TEXT.items()}
    out = {}
    for tier, n in (('mid', 6), ('home', 7)):
        sec = text.split(f'**Table {n}: the {TIERS_A[tier]} tier, share in time by slot', 1)[1].split('\n\n', 2)[1]
        kind = None
        for line in sec.splitlines()[2:]:
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            kind = REPORT_KIND.get(cells[0], kind) if cells[0] else kind
            for slot, v in zip(SLOTS, cells[2:]):
                out[(kind, tier, by_name[cells[1]], slot)] = v
    return out


def rows_a(text):
    rows = []
    for arm, logs in sixarm_logs(text).items():
        for seed, path in logs:
            d = ss.read(path)
            for tier in TIERS_A:
                for kind in ff.KINDS:
                    if kind == 'votes' and tier == 'home':
                        continue  # the 50/25 tier holds no vote-subnet members
                    for slot in SLOTS:
                        _, _, n, m = d[slot][LABEL[kind].format(t=tier)]
                        rows.append({'tier': tier, 'kind': kind, 'arm': arm, 'seed': seed, 'slot': slot,
                                     'delivered': n, 'pairs': m, 'share_pct': round(100 * n / m, 4)})
    return rows


def known_answers_a(rows, text):
    s41, rep = s41_cells(text), report_cells()
    checked = on_report = 0
    for (kind, tier, arm, slot), want in s41.items():
        v = sorted((r['delivered'] / r['pairs'], r['delivered'], r['pairs']) for r in rows
                   if (r['kind'], r['tier'], r['arm'], r['slot']) == (kind, tier, arm, slot))
        assert len(v) == 3, (kind, tier, arm, slot, len(v))
        lo, hi = pct(*v[0][1:]), pct(*v[-1][1:])
        assert want == (f'{lo} %' if lo == hi else f'{lo} to {hi} %'), (kind, tier, arm, slot, lo, hi, want)
        checked += 1
        if arm not in sx.ARMS:
            assert not any(k[2] == arm for k in rep), arm  # the dropped arm is in no row of the report's tables
            continue
        lo, hi = float(lo), float(hi)
        assert rep[(kind, tier, arm, slot)] == (f'{lo:g} %' if lo == hi else f'{lo:g}–{hi:g} %'), \
            (kind, tier, arm, slot, lo, hi, rep[(kind, tier, arm, slot)])
        on_report += 1
    assert checked == (6 + 5) * 6 * 4 and on_report == len(rep) == (6 + 5) * 5 * 4, (checked, on_report, len(rep))
    return on_report


def sec27(logs):
    """sec27_by_slot.py's output: {basename: {slot: {kind: share}}}."""
    out = subprocess.run(['python3', '-I', SEC27, *logs], capture_output=True, text=True, check=True).stdout
    res, cur = {}, None
    for line in out.splitlines():
        if line.startswith('== '):
            cur = res.setdefault(line[3:], {})
        else:
            m = re.match(r'\s+slot (\d+): (.*)$', line)
            cur[int(m.group(1))] = {k: float(v) for k, v in re.findall(r'(\w+) ([\d.]+)(?:;|$)', m.group(2))
                                    if k in SEC27_KIND}
    return res


def rows_b(text):
    six = sixarm_logs(text)
    logs = {(arm, '10g'): [p for _, p in six[arm]] for arm in DATA_ARMS_B}
    logs.update({k: [one(p) for p in v] for k, v in LOGS_B.items()})
    read = sec27([p for v in logs.values() for p in v])
    rows = []
    for (arm, cond), paths in logs.items():
        for seed, path in zip(SEEDS, paths):
            assert path.endswith(f'seed{seed}.log'), path
            d = read[os.path.basename(path)]
            assert sorted(d) == SLOTS, (path, sorted(d))
            for slot in SLOTS:
                for kind in ff.KINDS:
                    rows.append({'condition': cond, 'kind': kind, 'arm': arm, 'seed': seed, 'slot': slot,
                                 'share': d[slot][SEC27_KIND[kind]], 'log': os.path.relpath(path, ff.SM)})
    return rows


def known_answers_b(rows):
    checked = 0
    for kind, arms in TABLE12.items():
        for arm, wants in arms.items():
            for cond, want in zip(CONDS, wants):
                v = [r['share'] for r in rows if (r['kind'], r['arm'], r['condition']) == (kind, arm, cond)]
                assert len(v) == 12, (kind, arm, cond, len(v))
                least = 100 * min(v)
                if want in ('0', '100'):
                    assert least == float(want), (kind, arm, cond, least, want)
                else:
                    places = len(want.split('.')[1]) if '.' in want else 0
                    assert abs(least - float(want)) <= 0.5 * 10 ** -places + 1e-9, (kind, arm, cond, least, want)
                checked += 1
    assert checked == 6 * len(ARMS_B) * 3, checked
    return checked


def data():
    text = open(ff.committed(SIXARM)).read()
    a = rows_a(text)
    assert len(a) == 3 * 6 * 11 * 4, len(a)  # seeds x arms x (kind, tier) panels x slots
    print(f'known answers A: {known_answers_a(a, text)} cells equal sixarm.txt and Tables 6 and 7')
    b = rows_b(text)
    assert len(b) == 3 * 3 * 3 * 4 * 6, len(b)  # conditions x arms x seeds x slots x kinds
    print(f'known answers B: {known_answers_b(b)} cells equal Table 12')
    ff.write_csv('share_by_slot.csv', a)
    ff.write_csv('less_bandwidth.csv', b)


def fig_share_by_slot(plt):
    """Each kind's share in time at the 100/50 and 50/25 tiers, slot by slot, one line an arm."""
    rows = ff.read_csv('share_by_slot.csv')
    fig, axes = plt.subplots(4, 3, figsize=(12, 11.2), sharex=True, sharey=True)
    panels = [(t, k) for t in TIERS_A for k in ff.KINDS]
    for ax, (tier, kind) in zip(axes.flat, panels):
        ff.style(ax)
        ax.set_title(f'{TIERS_A[tier]}: {TITLE[kind]}', loc='left')
        if kind == 'votes' and tier == 'home':
            ax.text(2.5, 50, 'no members', ha='center', va='center', color=ff.INK2, fontsize=8)
        else:
            for arm in sx.ARMS:
                med = []
                for slot in SLOTS:
                    v = [float(r['share_pct']) for r in rows if (r['tier'], r['kind'], r['arm'], r['slot']) ==
                         (tier, kind, arm, str(slot))]
                    assert len(v) == 3, (tier, kind, arm, slot)
                    ta.mark(ax, slot + DXA[arm], v, arm)
                    med.append(statistics.median(v))
                # A line joins the medians of two slots unless both are 100 %: there the arms' lines would lie
                # on one another, and the last one drawn would hide the rest.
                for s in range(len(SLOTS) - 1):
                    if med[s] < 100 or med[s + 1] < 100:
                        ax.plot([SLOTS[s] + DXA[arm], SLOTS[s + 1] + DXA[arm]], med[s:s + 2],
                                color=ta.ARM_COLOR[arm], linewidth=1.1, alpha=0.75, zorder=2)
        ax.set_ylim(-5, 105)
        ax.set_yticks([0, 25, 50, 75, 100], ['0 %', '25 %', '50 %', '75 %', '100 %'])
        ax.set_xticks(SLOTS, [f'slot {s}' for s in SLOTS])
        ax.set_xlim(0.5, 4.5)
        for s in SLOTS[1:]:  # a hairline between slots, so each slot's arms read as a group
            ax.axvline(s - 0.5, color=ff.GRID, linewidth=0.8, zorder=0)
    for ax in axes[:, 0]:
        ax.set_ylabel('share in time')
    sx.legend(fig, plt, sx.ARMS, 1.0)
    fig.text(0.5, 0.004, 'Rows 1-2: the 100/50 tier; rows 3-4: the 50/25 tier, which has no vote members. Bar: least '
             'to most over 3 seeds; marker: median.\nThe arms sit side by side within a slot, in the legend\'s order; a '
             'line joins an arm\'s medians from slot to slot unless both are 100 %.', ha='center', color=ff.INK2, fontsize=8)
    fig.tight_layout(rect=(0, 0.03, 1, 0.965))
    ff.save(fig, 'fig_share_by_slot')
    plt.close(fig)


def fig_less_bandwidth(plt):
    """Each kind's share of all members in time, at the three conditions of §2.6, for gossipsub and SEACAST."""
    rows = ff.read_csv('less_bandwidth.csv')
    dx = {'cg': -0.15, 'all': 0.15}
    fig, axes = plt.subplots(2, 3, figsize=(12, 6.8), sharex=True, sharey=True)
    for ax, kind in zip(axes.flat, ff.KINDS):
        ff.style(ax)
        for i, cond in enumerate(CONDS):
            for arm in ARMS_B:
                v = [100 * float(r['share']) for r in rows if (r['kind'], r['arm'], r['condition']) ==
                     (kind, arm, cond)]
                assert len(v) == 12, (kind, arm, cond)
                ta.mark(ax, i + dx[arm], v, arm)
        ax.set_title(TITLE_B[kind], loc='left')
        ax.set_ylim(-5, 105)
        ax.set_yticks([0, 25, 50, 75, 100], ['0 %', '25 %', '50 %', '75 %', '100 %'])
        ax.set_xticks(range(len(CONDS)), [COND_TEXT[c] for c in CONDS])
        ax.set_xlim(-0.55, len(CONDS) - 0.45)
        for i in range(1, len(CONDS)):
            ax.axvline(i - 0.5, color=ff.GRID, linewidth=0.8, zorder=0)
        if kind in ('block', 'ptc'):
            ax.set_ylabel('share of all members in time')
    sx.legend(fig, plt, ARMS_B, 1.0)
    fig.text(0.5, 0.005, "Bar: least to most over 3 seeds × 4 slots; its lower end is Table 12's value. Marker: "
             'median. The home tiers keep their links (200/100, 100/50, 50/25) in all three.', ha='center',
             color=ff.INK2, fontsize=8)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    ff.save(fig, 'fig_less_bandwidth')
    plt.close(fig)


def plot():
    sx.setup(sys.argv[2:] == ['dark'])
    plt = ff.mpl()
    fig_share_by_slot(plt)
    fig_less_bandwidth(plt)


if __name__ == '__main__':
    os.chdir(ff.HERE)
    {'data': data, 'plot': plot}[sys.argv[1]]()
