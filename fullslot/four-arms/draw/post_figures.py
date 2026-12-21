"""Figures for the ethresear.ch post, separate from the full report.

Run python3 -B post_figures.py from this directory with pycairo and Lato.
Use --check to render in memory only, and pass plot names to render a subset.
Figures 2 and 3 use the post's main arms. The gx runs have no 12 s drop.
Figure 4 uses separate instrumented runs, including gx with and without that drop.
Source paths in the comments are relative to the logs' root (logs/ in eth-networking-studies'
fullslot/four-arms/, which draw.sh lays out as pqspec/ and pqorbit/).
"""
import argparse
import csv
import math
import re
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from statistics import median

import cairo

import share_figs as shares
import short_figs as short

HERE = Path(__file__).resolve().parent
SM = HERE.parents[1]
INK, MUTED, GRID, LIGHT = '#132639', '#46596b', '#d2dde5', '#f2f6f9'
PAPER, BLUE, PURPLE = '#ffffff', '#175fae', '#6840bf'
ARMS = {
    'cg': ('Gossipsub', '#007567', 'disc'),
    'gx': ('Gossipsub-Plus', PURPLE, 'triangle'),
    'sk': ('EIP-8529 + gossipsub', '#bc386b', 'plus'),
    'all': ('SEACAST', BLUE, 'diamond'),
}
SLOTS = range(1, 5)
SEEDS = {'1024', '2048', '3072'}
WIDTH = 720


class Chart:
    """Logical pixels at article width, drawn at three times that resolution."""
    def __init__(self, height, scale=3):
        self.height = height
        self.surface = cairo.ImageSurface(cairo.FORMAT_RGB24, WIDTH * scale, height * scale)
        self.ctx = cairo.Context(self.surface)
        self.ctx.scale(scale, scale)
        self.ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        self.ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        self.rect(0, 0, WIDTH, height, PAPER)

    def ink(self, hexcolor, alpha=1):
        rgb = (int(hexcolor[i:i + 2], 16) / 255 for i in (1, 3, 5))
        self.ctx.set_source_rgba(*rgb, alpha)

    def rect(self, x, y, w, h, color, alpha=1):
        self.ink(color, alpha)
        self.ctx.rectangle(x, y, w, h)
        self.ctx.fill()

    def path(self, points, color, width=1, dash=(), alpha=1, fill=False):
        c = self.ctx
        self.ink(color, alpha)
        c.move_to(*points[0])
        for p in points[1:]:
            c.line_to(*p)
        if fill:
            c.close_path()
            c.fill()
        else:
            c.set_line_width(width)
            c.set_dash(dash)
            c.stroke()

    def line(self, x, y, x1, y1, color=GRID, width=1, **kw):
        self.path([(x, y), (x1, y1)], color, width, **kw)

    def text(self, x, y, value, size=18, color=INK, bold=False, align='left', limit=WIDTH):
        c = self.ctx
        c.select_font_face('Lato', cairo.FONT_SLANT_NORMAL, int(bold))
        c.set_font_size(size)
        s = str(value)
        l, t, w, h, _, _ = c.text_extents(s)
        x -= {'left': 0, 'center': w / 2, 'right': w}[align]
        if w > limit or x < 0 or x + w > WIDTH or y < h / 2 or y + h / 2 > self.height:
            raise ValueError(f'Check label {s!r} ({w:.1f}px) at {x},{y}')
        self.ink(color)
        c.move_to(x - l, y - t - h / 2)
        c.show_text(s)

    def dot(self, x, y, color, r=5, shape='disc'):
        if shape == 'disc':
            self.ink(color)
            self.ctx.arc(x, y, r, 0, 2 * math.pi)
            self.ctx.fill()
        elif shape == 'plus':
            a = r * .38
            self.rect(x - r, y - a, 2 * r, 2 * a, color)
            self.rect(x - a, y - r, 2 * a, 2 * r, color)
        elif shape == 'triangle':
            self.path([(x - r, y - .78*r), (x + r, y - .78*r), (x, y + r)], color, fill=True)
        elif shape == 'diamond':
            self.path([(x, y-r), (x+r, y), (x, y+r), (x-r, y)], color, fill=True)
        else:
            raise ValueError(shape)

    def legend(self, y):
        for x, (name, color, shape) in zip((30, 177, 367, 598), ARMS.values()):
            self.dot(x, y, color, 7, shape)
            self.text(x + 14, y, name, 18, color, True)

    def point(self, arm, x, values, y, r=6):
        _, color, shape = ARMS[arm]
        self.line(x, y(min(values)), x, y(max(values)), color, r, alpha=.42)
        self.dot(x, y(median(values)), PAPER, r+1.4, shape)
        self.dot(x, y(median(values)), color, r, shape)


def slot_timeline(c):
    # Full report §1.2, Table 2, and the PQ-Orbit cells' sizes.
    # See also pqorbit/runs/orbit-acdc/x/logs/ for the simulated cutoffs.
    # Values are the simulated sizes before framing. Aggregate releases
    # are staggered by 600 ms. A later aggregator can skip its turn.
    c.dot(33, 25, INK, 5)
    c.text(48, 25, 'Release', 18, bold=True)
    c.line(185, 18, 185, 32, INK, 3)
    c.text(198, 25, 'Delivery cutoff', 18, bold=True)
    c.text(695, 25, 'Seconds from the start of the slot', 17, MUTED, align='right')
    x = lambda t: 231 + 24*t
    for i, (name, color) in enumerate([('PQ-Gasper', '#315377'), ('PQ-Orbit', '#9c4a0b')]):
        top = 72 + 324*i
        c.text(24, top, name, 23, color, True)
        for t in (0, 1, 3, 5, 6, 9, 12):
            c.text(x(t), top, str(t), 16, MUTED, align='center')
        c.text(x(7.2), top, '7.2', 16, MUTED, align='center')
        c.text(695, top, 'Messages × size', 18, MUTED, True, 'right')
        rows = [
            ('Block', [0], 3, ('274 KB', '587 KB')[i]),
            ('Payload', [1], 6, '1 MiB'),
            ('Data columns', [1], 6, ('128 × 43 KB', '128 × 44 KB')[i]),
            ('Votes', [3], 5, ('3,906 × 2,548 B', '256 × 2,408 B')[i]),
            ('Aggregates', [7.2, 7.8, 8.4, 9], 12, 'Up to 64 × 266 KB'),
            ('Payload-timeliness votes', [9], 12, ('512 × 2,454 B', '32 × 2,314 B')[i]),
        ]
        for j in range(len(rows)):
            if j % 2 == 0:
                c.rect(12, top+22+43*j, 696, 43, LIGHT)
        for t in (0, 1, 3, 5, 6, 7.2, 9, 12):
            c.line(x(t), top+20, x(t), top+279)
        for j, (kind, releases, deadline, label) in enumerate(rows):
            y = top + 43*(j+1)
            c.text(24, y, kind, 17, INK, True, limit=195)
            if i and kind == 'Aggregates':
                c.rect(222, y-18, 308, 36, LIGHT)
                c.text(375, y, 'No aggregates', 18, MUTED, align='center')
                continue
            c.text(695, y, label, 17, INK, align='right', limit=166)
            c.line(x(releases[0]), y, x(deadline), y, color, 6, alpha=.32)
            for t in releases:
                c.dot(x(t), y, color, 5.2)
            c.line(x(deadline), y-8, x(deadline), y+8, color, 3.2)
    c.line(20, 367, 700, 367)


def read_rows(name):
    with (HERE / name).open(newline='') as f:
        return list(csv.DictReader(f))


def base_rows(name):
    """Use the report's readers for A6 and keep its other arms unchanged.

    Take the three regular (non-instrumented) gx logs, never the stress or
    link-counter runs: pqspec/rgx/noexp/run-<seed>/.
    """
    rows = [r for r in read_rows(name) if r['arm'] != 'gx']
    for seed in sorted(SEEDS):
        directory = SM / 'pqspec/rgx/noexp' / f'run-{seed}' / 'logs'
        path, = directory.glob(f'sm_gx_*seed{seed}.log')
        log = path.read_text()
        assert '--- PASS' in log and 'md5=a4fad386' in log
        assert all(flag not in log for flag in (
            'SMSG_EXPIRE=', 'SMSG_TIMELINE_MS=', 'SMSG_NOSKIP=1', 'SMSG_NOSUBSET=1'))
        by_slot = shares.ss.read(path)
        assert sorted(by_slot) == list(SLOTS)
        for slot, section in enumerate(log.split('=== slot ')[1:], 1):
            assert section.startswith(f'{slot}/4')
            key = dict(arm='gx', seed=seed, slot=str(slot))
            if name == 'sixarm_bytes.csv':
                for tier, value in re.findall(
                        r'wire \[(home|mid) 100\] per node p50/p99: socket (\d+)/', section):
                    rows.append(dict(key, tier=tier, p50_mb=f'{int(value)/1e6:.1f}'))
                continue
            for tier in shares.TIERS_A:
                for kind, label in shares.LABEL.items():
                    if tier == 'home' and kind == 'votes':
                        continue
                    _, p99, n, pairs = by_slot[slot][label.format(t=tier)]
                    if name == 'share_by_slot.csv':
                        rows.append(dict(key, tier=tier, kind=kind, delivered=n, pairs=pairs))
                    elif name == 'sixarm_p99.csv' and kind in short.P99_KINDS:
                        ms = '' if p99 == 'censored' else p99.removesuffix('ms')
                        rows.append(dict(key, tier=tier, kind=kind, p99_ms=ms))
    return rows


def check_post():
    """Check all four table columns, plus the 50/25 numbers in the text."""
    rows = base_rows('share_by_slot.csv')
    cells, text = short.note_table()
    for (kind, tier, arm), value in cells.items():
        least = min(short.shares(rows, kind, tier, arm))
        number = Decimal(value.removesuffix(' %'))
        if number in {0, 100}:
            assert least == number, (kind, tier, arm, least, value)
        else:
            assert least.quantize(number, rounding=ROUND_HALF_UP) == number, (kind, tier, arm, least, value)
    delays = base_rows('sixarm_p99.csv')
    volumes = base_rows('sixarm_bytes.csv')
    for arm in ARMS:
        blocks = [int(r['p99_ms']) for r in delays if (r['arm'], r['kind'], r['tier']) ==
                  (arm, 'block', 'home') and r['slot'] != '1']
        volume = [float(r['p50_mb']) for r in volumes if (r['arm'], r['tier']) == (arm, 'home')]
        assert len(blocks) == 9 and len(volume) == 12
        block = '2.8 s' if arm == 'gx' else short.BLOCK_P99[arm]
        digits = len(block.split()[0].split('.')[1])
        delay = (Decimal(median(blocks))/1000).quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP)
        assert f'{delay} s' == block and block in text
        span = (41.6, 75.0) if arm == 'gx' else short.BYTES[arm]
        assert (min(volume), max(volume)) == span and f'{span[0]}–{span[1]} MB' in text
    assert short.SUBSCRIBED_B == 7_183_360 and '7.2 MB' in text
    print('Checked 28 table entries, block p99s, socket byte ranges and subscribed bytes.')

def samples(rows, slots):
    """Check that the range and median include each seed once per slot."""
    keys = [(r['seed'], r['slot']) for r in rows]
    assert sorted(keys) == sorted((seed, str(slot)) for seed in SEEDS for slot in slots)
    return rows


def percent_axis(c, left, right, top, height):
    for p in (0, 50, 100):
        y = top + (1 - p/100) * height
        c.line(left, y, right, y)
        c.text(left-9, y, f'{p}%', 15, MUTED, align='right')


def delivery(c):
    # Same panel values and exact pair weighting as short_figs.py.
    rows = base_rows('share_by_slot.csv')
    c.legend(26)
    panels = [
        ('block', 'home', 'Block', 3),
        ('payload', 'home', 'Payload', 6),
        ('columns', 'home', 'Data columns', 6),
        ('ptc', 'home', 'Payload-timeliness votes', 12),
        ('aggregates', 'home', 'Votes in the aggregates', 12),
        ('payload', 'mid', 'Payload', 6),
        ('votes', 'mid', 'Votes', 5),
    ]
    for i, (kind, tier, title, cutoff) in enumerate(panels):
        # The key occupies the sixth cell, separating the two home tiers.
        n = i + int(i >= 5)
        left = 18 + 354 * (n % 2)
        top = 70 + 194 * (n // 2)
        c.text(left, top, title, 19, INK, True, limit=228)
        label = '50/25' if tier == 'home' else '100/50'
        c.text(left + 327, top, f'{label} · {cutoff} s', 16, MUTED, True, 'right')
        y = lambda p: top + 139 - 1.06*p
        percent_axis(c, left+51, left+328, top+33, 106)
        for slot in SLOTS:
            x = left + 85 + (slot - 1) * 69
            c.text(x, top+160, f'Slot {slot}', 16, MUTED, align='center')
        # Draw the markers last so a line at 0% cannot cover another arm.
        markers = []
        for k, arm in enumerate(ARMS):
            points = []
            for slot in SLOTS:
                group = [r for r in rows if (r['kind'], r['tier'], r['arm'], r['slot']) ==
                         (kind, tier, arm, str(slot))]
                values = [100 * int(r['delivered']) / int(r['pairs']) for r in samples(group, [slot])]
                assert 0 <= min(values) <= max(values) <= 100
                x = left + 85 + (slot - 1) * 69 + (k - 1.5)*12
                points.append((x, values))
                markers.append((arm, x, values))
            for (a, v), (b, w) in zip(points, points[1:]):
                if min(median(v), median(w)) < 100:
                    c.line(a, y(median(v)), b, y(median(w)), ARMS[arm][1], 2, alpha=.8)
        for arm, x, v in markers:
            c.point(arm, x, v, y, 5)
    c.rect(367, 441, 336, 181, LIGHT)
    c.text(386, 467, 'Share delivered in time', 19, INK, True)
    c.line(402, 509, 402, 587, MUTED, 7, alpha=.5)
    c.dot(402, 548, PAPER, 8)
    c.dot(402, 548, INK, 6)
    for i, label in enumerate(['Highest share', 'Median across seeds', 'Lowest share']):
        yy = 509 + 39*i
        c.line(419, yy, 437, yy, MUTED)
        c.text(448, yy, label, 17, MUTED)


def time_bytes(c):
    latency = [r for r in base_rows('sixarm_p99.csv') if r['tier'] == 'home' and r['slot'] != '1']
    volume = [r for r in base_rows('sixarm_bytes.csv') if r['tier'] == 'home']
    c.legend(26)
    c.text(22, 75, '50/25 · Delay from release', 22, bold=True)
    c.line(333, 75, 365, 75, INK, 2, dash=(5, 5))
    c.text(376, 75, 'Delivery cutoff', 17, INK, True)
    c.text(694, 75, 'p99 in slots 2–4', 18, MUTED, align='right')
    c.rect(92, 102, 606, 35, '#e9eef2')
    c.text(80, 110, 'Not by', 16, MUTED, True, 'right')
    c.text(80, 128, 'slot end', 16, MUTED, True, 'right')
    y = lambda ms: 119 if math.isinf(ms) else 360 - 102*math.log10(ms/100)
    for ms in (100, 200, 500, 1000, 2000, 3000, 5000, 10000):
        c.line(92, y(ms), 698, y(ms))
        c.text(80, y(ms), f'{ms/1000:g} s', 16, MUTED, align='right')
    # Figure 1's cutoffs minus each kind's release time, in milliseconds.
    kinds = [('block', 'Block', 3000), ('payload', 'Payload', 5000),
             ('columns', 'Data columns', 5000), ('ptc', 'Payload-timeliness', 3000)]
    for j, (kind, title, cutoff) in enumerate(kinds):
        x = 168 + j*151
        c.line(x-60, y(cutoff), x+60, y(cutoff), INK, 2, dash=(5, 5))
        c.text(x, 386, title, 17, INK, True, 'center', 150)
        if kind == 'ptc':
            c.text(x, 405, 'votes', 17, INK, True, 'center')
        for k, arm in enumerate(ARMS):
            group = [r for r in latency if (r['kind'], r['arm']) == (kind, arm)]
            values = [int(r['p99_ms']) if r['p99_ms'] else math.inf
                      for r in samples(group, [2, 3, 4])]
            assert all(math.isinf(v) or 100 <= v < 14000 for v in values)
            c.point(arm, x + (k-1.5)*26, values, y, 8)
    c.line(22, 433, 698, 433)
    c.text(22, 471, '50/25 · Bytes received per slot', 22, bold=True)
    c.text(694, 471, 'Median node', 18, MUTED, align='right')
    y = lambda mb: 741 - 2.75*mb
    for v in (0, 20, 40, 60):
        c.text(80, y(v), f'{v} MB', 16, MUTED, align='right')
        c.line(92, y(v), 698, y(v))
    for v, label in [(short.LINK_FULL_MB, 'Full downlink · 75 MB'),
                     (short.SUBSCRIBED_B / 1e6, 'Subscribed messages · 7.2 MB')]:
        c.line(92, y(v), 698, y(v), MUTED, 1.4, dash=(4, 5))
        c.text(99, y(v)-15, label, 16, MUTED, True)
    for j in SLOTS:
        x = 168 + (j-1)*151
        c.text(x, 768, f'Slot {j}', 17, INK, True, 'center')
        for k, arm in enumerate(ARMS):
            group = [r for r in volume if (r['arm'], r['slot']) == (arm, str(j))]
            values = [float(r['p50_mb']) for r in samples(group, [j])]
            c.point(arm, x + (k-1.5)*26, values, y, 8)


# Instrumented reruns of the base case, as in the full report's Fig. 4,
# plus gx without the 12 s drop (pqspec/rgx/noexp/run-gxtln-2048). Keep the two
# expiry policies separate and check each in the log header.
TRACES = {
    'cg': 'rctl/s2/tlink/logs/sm_gs_*seed2048.timeline.csv',
    'gx': 'rgx/noexp/run-gxtln-2048/logs/sm_gx_*seed2048.timeline.csv',
    'sk': 'rarms/run-sktl/logs/sm_gs_*_woofsk4_*seed2048.timeline.csv',
    'all': 'r637/s2/run-02-b/tlink/logs/sm_sp2_*_kkcolumns21_*seed2048.timeline.csv',
    'gx_drop': 'rarms/run-gxtl/logs/sm_gx_*seed2048.timeline.csv',
}


def downlink(arm):
    """Mean over 100 home nodes. Ten trailing 50 ms bins as in timeline_updown.py."""
    pattern = TRACES[arm]
    paths = list((SM / 'pqspec').glob(pattern))
    if len(paths) != 1:
        raise ValueError(f'Expected one seed 2048 trace for {pattern}, found {len(paths)}')
    path, = paths
    log = path.with_name(path.name.replace('.timeline.csv', '.log')).read_text()
    assert '--- PASS' in log and 'SMSG_TIMELINE_MS=50' in log
    if arm in ('gx', 'gx_drop'):
        assert 'md5=5c9329e6' in log
    if arm == 'gx_drop':
        assert 'SMSG_EXPIRE=votes:12000,aggregates:12000,ptc:12000' in log
    else:
        assert 'SMSG_EXPIRE=' not in log
    assert 'SMSG_NOSKIP=1' not in log and 'SMSG_NOSUBSET=1' not in log
    with path.open() as f:
        assert 'bins of 50 ms, 240 a slot, 4 slots' in next(f)
        rows = csv.DictReader(line for line in f if not line.startswith('#'))
        counts = {}
        for r in rows:
            if (r['tier'], r['series'], r['what']) == ('home', 'rx_link', 'all'):
                assert r['nodes'] == '100'
                t = (int(r['slot'])-1)*12000 + int(r['t_ms'])
                assert t not in counts
                counts[t] = int(r['value'])
    # The simulator omits empty bins, particularly between SEACAST bursts.
    bins = range(50, 48001, 50)
    assert counts.keys() <= set(bins) and {1+(t-1)//12000 for t in counts} == set(SLOTS)
    rates = [counts.get(t, 0)*8/100/.05/1e6 for t in bins]
    return [sum(rates[max(0, i-10):i])/min(10, i) for i in range(1, len(rates)+1)]


def traffic(c):
    x = lambda s: 66 + s*13.15
    c.text(22, 27, '50/25 · Downlink traffic', 23, bold=True)
    c.text(696, 27, 'Mean per node, Mbps', 18, MUTED, align='right')
    for s in SLOTS:
        c.text(x(s*12-6), 71, f'Slot {s}', 18, INK, True, 'center')
    for i, arm in enumerate(TRACES):
        title, color, shape = ARMS[arm.removesuffix('_drop')]
        if arm in ('gx', 'gx_drop'):
            title += ' with the 12 s drop' if arm == 'gx_drop' else ' without the 12 s drop'
        rates = downlink(arm)
        assert len(rates) == 960 and 0 <= min(rates) and max(rates) < 50.1
        top = 120 + 135*i
        if arm == 'gx_drop':
            top += 16
            c.rect(8, top-44, 704, 145, LIGHT)
            c.text(696, top-22, 'Extra run', 17, MUTED, True, 'right')
        c.dot(74, top-22, color, 6, shape)
        c.text(89, top-22, title, 19, color, True)
        base = top + 88
        y = lambda rate: base - rate*1.76
        for v in (0, 25, 50):
            c.line(x(0), y(v), x(48), y(v), GRID)
            c.text(52, y(v), v, 16, MUTED, align='right')
        for s in range(0, 48, 12):
            # First release for a staggered kind. A home node is not
            # subscribed to the ordinary vote subnets.
            for event in (1, 3, 7.2, 9):
                c.line(x(s+event), top, x(s+event), base, GRID, 1, dash=(2, 4))
        for s in range(0, 49, 12):
            c.line(x(s), top-4, x(s), base+4, '#93a2b1', 1.4)
        curve = [(x((j+1)*.05), y(v)) for j, v in enumerate(rates)]
        c.path([(x(0), base)] + curve + [(x(48), base)], color, fill=True, alpha=.19)
        c.path(curve, color, 2.5)
    for s in range(0, 49, 12):
        c.text(x(s), 792, f'{s} s', 16, MUTED, align='center')
    c.text(360, 824, 'Time from the start of the first slot', 17, MUTED, align='center')


def expiry(c):
    # Full report §2.8, Tables 14 and 14a. In deadlines.csv gx "none"
    # expires all three kinds at 12 s. "dl12" and "dl24" are the same
    # runs at two observation times. Slot 4 has no fifth slot to observe.
    rows = [r for r in read_rows('deadlines.csv') if r['arm'] == 'gx']
    c.text(22, 27, 'Gossipsub-Plus · 50/25', 23, bold=True)
    c.text(695, 27, 'All 64 aggregates sent', 19, MUTED, align='right')
    cases = [('none', 'Drop aggregates at 12 s', PURPLE, (), 'disc'),
             ('dl12', 'Drop aggregates at 24 s', INK, (8, 6), 'diamond'),
             ('dl24', 'Drop aggregates at 24 s', '#9c4a0b', (1, 6), 'triangle')]
    panels = [('aggvotes', 'Votes held through the aggregates', 204),
              ('payload', 'Nodes with the payload by 6 s', 538)]
    for metric, title, top in panels:
        votes = metric == 'aggvotes'
        c.text(22, top - (130 if votes else 83), title, 21, bold=True)
        percent_axis(c, 71, 692, top, 180)
        y = lambda pct: top + 180*(1-pct/100)
        x = lambda slot: 98 + (slot-1)*188
        for s in SLOTS:
            c.text(x(s), top+207, f'Slot {s}', 17, MUTED, align='center')
        for j, (case, label, color, dash, shape) in enumerate(cases if votes else cases[:2]):
            lx = 72 if votes else 40 + 350*j
            ly = top-96+28*j if votes else top-42
            c.line(lx, ly, lx+45, ly, color, 3, dash=dash)
            c.dot(lx+22, ly, color, 6, shape)
            if votes:
                label += ' · measured at ' + ('24 s' if case == 'dl24' else '12 s')
            c.text(lx+62, ly, label, 18, color, True)
            if case == 'dl24':
                c.text(691, ly, 'Slots 1–3 only', 17, MUTED, align='right')
            points = []
            for slot in (SLOTS[:-1] if case == 'dl24' else SLOTS):
                group = [r for r in rows if (r['condition'], r['measure'], r['slot']) ==
                         (case, metric, str(slot))]
                values = [float(r['pct']) for r in samples(group, [slot])]
                assert 0 <= min(values) <= max(values) <= 100
                xpos = x(slot) + (j-1 if votes else j-.5)*15
                c.line(xpos, y(min(values)), xpos, y(max(values)), color, 8, alpha=.35)
                points.append((xpos, y(median(values))))
            c.path(points, color, 3, dash=dash)
            for a, b in points:
                c.dot(a, b, PAPER, 8, shape)
                c.dot(a, b, color, 6.3, shape)


def seacast(c):
    # Full report §1.2, Table 2, PQ-Gasper block. Show one chunk's path,
    # after "How a chunk travels" in eth-networking-studies at seacast-u3,
    # seacast/figures/seacast_diagram.png. Other fanout is omitted.
    def tile(x, y, n):
        color = BLUE if n == 3 else MUTED
        c.rect(x-17, y-17, 34, 34, color)
        if n > 17:
            c.rect(x-15, y-15, 30, 30, PAPER)
        c.text(x, y, str(n), 19, PAPER if n <= 17 else color, True, 'center')

    def arrow(a, b, y, title, control=False):
        color = MUTED if control else BLUE
        end = b - math.copysign(12, b-a)
        mid = (a+b)/2
        c.line(a, y, end, y, color, 2.8, dash=(6, 6) if control else ())
        c.path([(end, y-6), (b, y), (end, y+6)], color, fill=True)
        c.text(mid, y-18, title, 18, color, True, 'center')

    c.text(20, 26, 'How SEACAST forwards a chunk of the PQ-Gasper block', 24, bold=True)
    c.line(20, 53, 700, 53)
    c.text(103, 91, 'Publisher', 20, INK, True, 'center')
    c.text(341, 91, 'Forwarding node', 20, INK, True, 'center')
    c.text(654, 91, 'Peer A', 19, INK, True, 'center')
    c.text(654, 191, 'Peer B', 19, INK, True, 'center')
    for j in range(2):
        for k, n in enumerate((1, 2, 3, 17)):
            tile(33 + 38*k + 23*(k == 3), 143 + 43*j, n+17*j)
        c.text(140, 143+43*j, '…', 17, MUTED, True, 'center')
    arrow(202, 309, 143, 'Push')
    tile(341, 143, 3)
    arrow(373, 622, 143, 'Push at once')
    tile(654, 143, 3)
    c.line(341, 170, 341, 317, GRID, 2)
    c.line(654, 207, 654, 287, GRID, 2)
    arrow(350, 645, 217, 'Announce chunk 3', True)
    arrow(645, 350, 267, 'Ask for chunk 3', True)
    arrow(350, 622, 317, 'Send chunk 3')
    tile(654, 317, 3)
    c.text(103, 240, '17 data chunks', 18, MUTED, align='center')
    c.text(103, 265, '17 parity chunks', 18, MUTED, align='center')
    c.text(103, 304, 'Any 17 chunks', 18, INK, True, 'center')
    c.text(103, 328, 'rebuild the block', 18, INK, True, 'center')


PLOTS = {
    'slot': (slot_timeline, 695),
    'seacast': (seacast, 363),
    'delivery': (delivery, 843),
    'time_bytes': (time_bytes, 795),
    'traffic': (traffic, 848),
    'expiry': (expiry, 773),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='render in memory only')
    parser.add_argument('figures', nargs='*', help='default all (' + ', '.join(PLOTS) + ')')
    args = parser.parse_args()
    names = args.figures or PLOTS
    if set(names) - PLOTS.keys():
        parser.error('choose from ' + ', '.join(PLOTS))
    # The studies copy (eth-networking-studies, fullslot/four-arms/draw/) has no copy of the post's text, which
    # check_post compares with the logs' numbers; the check ran in the lab before the figures were committed.
    if {'delivery', 'time_bytes'}.intersection(names):
        if Path(short.NOTE).exists():
            check_post()
        else:
            print('post check skipped: no post text at', short.NOTE)
    for name in names:
        plot, height = PLOTS[name]
        c = Chart(height)
        plot(c)
        output = HERE / f'fig_post_{name}.png'
        if not args.check:
            c.surface.write_to_png(str(output))
        print('checked' if args.check else 'wrote', output.name)


if __name__ == '__main__':
    main()
