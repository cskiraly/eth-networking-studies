"""Figures 1-3 of *Rebuilding Ethereum blocks and payloads from data the network already holds*
(notes.ethereum.org) and of its ethresear.ch post.

usage: python3 -I pd_figs.py check           # recomputes the text's mempool numbers from ../xatu/out and asserts them
       python3 pd_figs.py plot [dark]         # draws fig1-recipe, fig2-mempool, fig3-epbs (PNG and SVG; `_dark`)

Figure 1 and Figure 3 are schematic: no arrow length or bar length is a measured time or volume. Figure 2 is drawn from
the Xatu query outputs in `pre-distribution/xatu/out/<hour>/`, the same files the note's Appendix B describes:
- panel (a): for each sampled hour, the share of the included transactions that some sentry reported before the slot,
  by count and by bytes (coverage_union_by_type.json summed over the transaction types);
- panels (b) and (c): for each collector (sentry name and implementation) in the 2026-12-08 10:00 UTC hour, over the
  payloads with at least one fleet-seen transaction, the share of payloads in which the collector missed at least one
  of those transactions, and the median, 99th percentile and largest of the fleet-seen bytes the collector had not
  seen (public_per_block.json against seen_per_sentry_block.json.gz; a missing collector-slot row counts as nothing
  seen). The percentile interpolates between ranks, as tails_by_country.py and analyse.py do.
`check` also recomputes, over all three hours, the ranges the text quotes for the collectors in Europe, the US and India
(average deficit 48 to 761 B, at least one miss in 10-66 % of payloads, 99th percentile 647 to 11,192 B) and fails if
they differ. Run through render.sh beside this file.
"""
import gzip
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', 'xatu', 'out'))
HOURS = ['2026-12-03_16-00-00', '2026-12-06_22-00-00', '2026-12-08_10-00-00']
HOUR_LABEL = {'2026-12-03_16-00-00': 'Dec 3, 16:00', '2026-12-06_22-00-00': 'Dec 6, 22:00',
              '2026-12-08_10-00-00': 'Dec 8, 10:00'}
PANEL_HOUR = '2026-12-08_10-00-00'
EU_US_IN = {'FI', 'DE', 'NL', 'US', 'IN'}

# The figure palette (as in the full-slot report's figures): ink, secondary ink, grid, axis, surface.
LIGHT = dict(INK='#191919', INK2='#666666', GRID='#e7e7e7', AXIS='#c2c2c2', SURFACE='#ffffff',
             BLUE='#257de0', ORANGE='#f47230', GREEN='#00b894', AMBER='#f2a600', PINK='#ee7fac', VIOLET='#7e57c2', SUFFIX='')
DARK = dict(INK='#efefef', INK2='#9c9c9c', GRID='#2e2e2e', AXIS='#4a4a4a', SURFACE='#191919',
            BLUE='#338ced', ORANGE='#e76624', GREEN='#00a888', AMBER='#d28e05', PINK='#e24d8b', VIOLET='#9d7fe0', SUFFIX='_dark')
T = dict(LIGHT)


def load(path):
    opener = gzip.open if path.endswith('.gz') else open
    text = opener(path, 'rt').read()
    data = json.loads(text[: text.rfind('}') + 1])
    return [dict(zip(data['columns'], row)) for row in data['rows']]


def q(values, p):
    values = sorted(values)
    k = (len(values) - 1) * p
    lo = int(k)
    hi = min(lo + 1, len(values) - 1)
    return values[lo] + (values[hi] - values[lo]) * (k - lo)


def hour_shares(hour):
    rows = load(os.path.join(OUT, hour, 'coverage_union_by_type.json'))
    s = lambda key: sum(int(r[key]) for r in rows)
    return s('n_before_slot') / s('n_all'), s('bytes_before_slot') / s('bytes_all')


def collectors(hour):
    """Per collector: country, share of payloads with a miss, mean, median, p99 and max of missed fleet-seen bytes."""
    blocks = {int(r['slot']): r for r in load(os.path.join(OUT, hour, 'public_per_block.json'))}
    geo = load(os.path.join(OUT, hour, 'sentry_geo.json'))
    country = {(g['sentry'].split('/')[-1], g['impl']): g['country'] for g in geo}
    seen = {}
    for r in load(os.path.join(OUT, hour, 'seen_per_sentry_block.json.gz')):
        seen.setdefault((r['sentry'].split('/')[-1], r['impl']), {})[int(r['slot'])] = (int(r['n_seen']),
                                                                                         int(r['bytes_seen']))
    out = []
    for key in sorted(seen):
        n_miss, b_miss = [], []
        for slot, b in blocks.items():
            if int(b['n_pub']) == 0:
                continue
            ns, bs = seen[key].get(slot, (0, 0))
            n_miss.append(int(b['n_pub']) - ns)
            b_miss.append(int(b['bytes_pub']) - bs)
        out.append(dict(key=key, cc=country.get(key, '?'), share=sum(1 for n in n_miss if n > 0) / len(n_miss),
                        mean=sum(b_miss) / len(b_miss), median=q(b_miss, 0.5), p99=q(b_miss, 0.99),
                        max=max(b_miss), payloads=len(n_miss)))
    return out


def check():
    expected = {'2026-12-03_16-00-00': (58.8, 34.7), '2026-12-06_22-00-00': (49.7, 30.2),
                '2026-12-08_10-00-00': (45.8, 33.2)}
    for hour in HOURS:
        n, b = hour_shares(hour)
        print(f'{hour}: seen by count {100 * n:.1f} %, by bytes {100 * b:.1f} %')
        assert (round(100 * n, 1), round(100 * b, 1)) == expected[hour], (hour, n, b)
    ok = [c for h in HOURS for c in collectors(h) if c['cc'] in EU_US_IN]
    mean = (min(c['mean'] for c in ok), max(c['mean'] for c in ok))
    share = (min(c['share'] for c in ok), max(c['share'] for c in ok))
    p99 = (min(c['p99'] for c in ok), max(c['p99'] for c in ok))
    print(f'Europe, US, India over the three hours: {len(ok)} collector-hours; average deficit {mean[0]:.0f}-'
          f'{mean[1]:.0f} B; a miss in {100 * share[0]:.0f}-{100 * share[1]:.0f} % of payloads; '
          f'p99 {p99[0]:.0f}-{p99[1]:.0f} B')
    assert (round(mean[0]), round(mean[1])) == (48, 761), mean
    assert (round(100 * share[0]), round(100 * share[1])) == (10, 66), share
    assert (round(p99[0]), round(p99[1])) == (647, 11192), p99
    panel = collectors(PANEL_HOUR)
    print(f'{PANEL_HOUR}: {len(panel)} collectors, {panel[0]["payloads"]} payloads with fleet-seen transactions')
    print('check passed')


def mpl():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        'font.family': 'DejaVu Sans', 'font.size': 9, 'text.color': T['INK'], 'axes.labelcolor': T['INK2'],
        'axes.edgecolor': T['AXIS'], 'axes.linewidth': 0.8, 'xtick.color': T['INK2'], 'ytick.color': T['INK2'],
        'xtick.labelcolor': T['INK'], 'ytick.labelcolor': T['INK'], 'axes.titlesize': 9.5,
        'axes.titleweight': 'bold', 'axes.titlecolor': T['INK'], 'legend.frameon': False, 'legend.fontsize': 8.5,
        'svg.hashsalt': 'pre-distribution-writeup', 'svg.fonttype': 'none', 'figure.facecolor': T['SURFACE'],
        'axes.facecolor': T['SURFACE']})
    return plt


def style(ax, grid='y'):
    ax.spines[['top', 'right']].set_visible(False)
    ax.grid(axis=grid, color=T['GRID'], linewidth=0.8)
    ax.set_axisbelow(True)


def save(fig, name):
    for ext in ('png', 'svg'):
        fig.savefig(os.path.join(HERE, f'{name}{T["SUFFIX"]}.{ext}'), dpi=200, bbox_inches='tight',
                    metadata={'Date': None} if ext == 'svg' else None)


# ---------------------------------------------------------------------------------------------------------- Figure 1

ITEMS = 6  # the container's items, 1-6; item 6 reached no peer before release


def item_colors():
    # Item 6 gets a hue of its own: grey would read as the legend's neutral, as if every node held the item.
    return [T['BLUE'], T['ORANGE'], T['GREEN'], T['AMBER'], T['PINK'], T['VIOLET']]


def draw_node(ax, x, y, label, held, w=1.5, h=0.62, producer=False):
    from matplotlib.patches import FancyBboxPatch, Rectangle
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle='round,pad=0.02,rounding_size=0.1',
                                facecolor=T['SURFACE'], edgecolor=T['INK'] if producer else T['AXIS'],
                                linewidth=1.4 if producer else 1.0, zorder=3))
    ax.text(x, y + h / 2 - 0.15, label, ha='center', va='center', fontsize=8, color=T['INK'], zorder=4,
            fontweight='bold' if producer else 'normal')
    cols = item_colors()
    s = 0.19
    x0 = x - (ITEMS * s + (ITEMS - 1) * 0.04) / 2
    for i in range(ITEMS):
        filled = (i + 1) in held
        ax.add_patch(Rectangle((x0 + i * (s + 0.04), y - h / 2 + 0.1), s, s, zorder=4,
                               facecolor=cols[i] if filled else T['SURFACE'],
                               edgecolor=cols[i] if filled else T['AXIS'], linewidth=0.8))


NODE_W, NODE_H = 1.5, 0.62


def edge_point(c, u, gap=0.07):
    """The point where a ray from a node's centre c in direction u leaves the node's box, plus a gap."""
    hw, hh = NODE_W / 2 + gap, NODE_H / 2 + gap
    t = min(hw / abs(u[0]) if u[0] else 1e9, hh / abs(u[1]) if u[1] else 1e9)
    return c[0] + u[0] * t, c[1] + u[1] * t


def arrow(ax, a, b, color, lw=1.2, style='-', label=None, offset=0.0, lpos=0.5, loff=(0.0, 0.0)):
    """An arrow from node box a to node box b, shifted sideways by offset; the label sits at lpos along it."""
    from matplotlib.patches import FancyArrowPatch
    import math
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    u = ((b[0] - a[0]) / d, (b[1] - a[1]) / d)
    n = (-u[1], u[0])
    a2 = (a[0] + n[0] * offset, a[1] + n[1] * offset)
    b2 = (b[0] + n[0] * offset, b[1] + n[1] * offset)
    p1 = edge_point(a2, u)
    p2 = edge_point(b2, (-u[0], -u[1]))
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle='-|>', mutation_scale=10, color=color, linewidth=lw,
                                 linestyle=style, shrinkA=0, shrinkB=0, zorder=2))
    if label:
        mx, my = p1[0] + (p2[0] - p1[0]) * lpos + loff[0], p1[1] + (p2[1] - p1[1]) * lpos + loff[1]
        ax.text(mx, my, label, ha='center', va='center', fontsize=7.4, color=color, zorder=5,
                bbox=dict(boxstyle='round,pad=0.1', facecolor=T['SURFACE'], edgecolor='none'))


def fig1():
    plt = mpl()
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 3.25))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.9, bottom=0.2, wspace=0.06)
    # The same producer and peers, with the same inventories before release, in both panels.
    pos = {'P': (0.85, 1.55), 'A': (3.55, 2.75), 'B': (3.55, 0.35), 'C': (6.25, 2.75), 'D': (6.25, 0.35)}
    held = {'P': {1, 2, 3, 4, 5, 6}, 'A': {1, 2, 3, 4, 5}, 'B': {1, 2, 4, 5}, 'C': {1, 3, 4, 5}, 'D': set()}
    names = {'P': 'producer', 'A': 'node A', 'B': 'node B', 'C': 'node C', 'D': 'node D'}
    for ax, title in zip(axes, ['(a) Full transmission', '(b) Recipe, local fills and repairs']):
        ax.set_xlim(0.0, 7.1)
        ax.set_ylim(-0.05, 3.15)
        ax.set_aspect('equal')
        ax.axis('off')
        ax.set_title(title, loc='left')
        for k, (x, y) in pos.items():
            draw_node(ax, x, y, names[k], held[k], producer=(k == 'P'))
    # (a): the whole container crosses the producer's uplink, then each hop forwards the whole container.
    ax = axes[0]
    for a, b, lab, lo in [('P', 'A', 'items 1-6', (-0.32, 0.12)), ('P', 'B', 'items 1-6', (-0.32, -0.12)),
                          ('A', 'C', 'items 1-6', (0, 0.15)), ('B', 'D', 'items 1-6', (0, -0.15))]:
        arrow(ax, pos[a], pos[b], T['INK'], lw=2.2, label=lab, loff=lo)
    ax.text(4.9, 1.55, 'every hop carries every item,\nheld before or not', ha='center', va='center',
            fontsize=7.6, color=T['INK2'])
    # (b): a short recipe spreads; nodes fill the items their pools hold; a neighbour supplies item 3 to B; the
    # producer pushes item 6, which no peer held; the empty node D gets every item, from two holders.
    ax = axes[1]
    rc, rp, dash = T['BLUE'], T['ORANGE'], (0, (3, 2))
    arrow(ax, pos['P'], pos['A'], rc, lw=1.1, style=dash, label='recipe + item 6', lpos=0.35, loff=(-0.5, 0.2))
    arrow(ax, pos['P'], pos['B'], rc, lw=1.1, style=dash, label='recipe + item 6', lpos=0.35, loff=(-0.5, -0.2))
    arrow(ax, pos['A'], pos['C'], rc, lw=1.1, style=dash, label='recipe', offset=0.12, loff=(0, 0.13))
    arrow(ax, pos['A'], pos['C'], rp, lw=1.7, label='items 2, 6', offset=-0.12, loff=(0, -0.14))
    arrow(ax, pos['B'], pos['D'], rc, lw=1.1, style=dash, label='recipe', loff=(0, -0.13))
    arrow(ax, pos['A'], pos['B'], rp, lw=1.7, label='item 3', loff=(0, 0))
    arrow(ax, pos['A'], pos['D'], rp, lw=1.7, label='items 1-3, 6', lpos=0.42, loff=(0, 0))
    arrow(ax, pos['C'], pos['D'], rp, lw=1.7, label='items 4, 5', loff=(0, 0))
    from matplotlib.lines import Line2D
    from matplotlib.patches import Rectangle
    from matplotlib.legend_handler import HandlerTuple
    held_swatch = tuple(Rectangle((0, 0), 1, 1, facecolor=c, edgecolor=c) for c in item_colors()[:3])
    handles = [Line2D([], [], color=T['INK'], lw=2.2), Line2D([], [], color=rc, lw=1.1, ls=dash),
               Line2D([], [], color=rp, lw=1.7), held_swatch,
               Rectangle((0, 0), 1, 1, facecolor=T['SURFACE'], edgecolor=T['AXIS'])]
    labels = ['whole container', 'recipe (skeleton and references)', 'repair from a holder',
              "item in the node's pool before release (one colour per item)", 'item not held']
    fig.legend(handles, labels, loc='lower center', ncol=5, bbox_to_anchor=(0.5, 0.06), fontsize=7.8,
               handlelength=2.2, columnspacing=1.4, handler_map={tuple: HandlerTuple(ndivide=None, pad=0.15)})
    fig.text(0.5, 0.015, 'Schematic. Arrow lengths are neither times nor volumes. The producer holds items 1-6; '
             'item 6 reached no peer before release.', ha='center', fontsize=7.5, color=T['INK2'])
    save(fig, 'fig1-recipe')
    plt.close(fig)


# ---------------------------------------------------------------------------------------------------------- Figure 2

def short_name(key):
    name, impl = key
    for cut in ('utility-mainnet-', 'sigma-mainnet-', 'berlin-mainnet-', 'xatu-sentry-'):
        name = name.replace(cut, '')
    return name if impl == 'Xatu' else f'{name} ({impl})'


def fig2():
    plt = mpl()
    import matplotlib.gridspec as gridspec
    panel = collectors(PANEL_HOUR)
    order = {'FI': 0, 'DE': 1, 'NL': 2, 'US': 3, 'IN': 4, 'AU': 5}
    panel.sort(key=lambda c: (order.get(c['cc'], 9), c['share']))
    fig = plt.figure(figsize=(9.6, 8.4))
    gs = gridspec.GridSpec(2, 2, height_ratios=[1, 3.3], width_ratios=[1, 1.15], hspace=0.32, wspace=0.08)
    # (a)
    ax = fig.add_subplot(gs[0, :])
    style(ax)
    xs = range(len(HOURS))
    n_b = [hour_shares(h) for h in HOURS]
    w = 0.36
    ax.bar([x - w / 2 for x in xs], [100 * n for n, _ in n_b], w, color=T['BLUE'], label='by count')
    ax.bar([x + w / 2 for x in xs], [100 * b for _, b in n_b], w, color=T['ORANGE'], label='by bytes')
    for x, (n, b) in zip(xs, n_b):
        ax.text(x - w / 2, 100 * n + 1.5, f'{100 * n:.1f}%', ha='center', fontsize=7.8, color=T['INK'])
        ax.text(x + w / 2, 100 * b + 1.5, f'{100 * b:.1f}%', ha='center', fontsize=7.8, color=T['INK'])
    ax.set_xticks(list(xs), [HOUR_LABEL[h] + ' UTC' for h in HOURS])
    ax.set_ylim(0, 75)
    ax.set_ylabel('seen before the slot (%)')
    ax.set_title('(a) Included transactions that some sentry saw before the slot, per sampled hour', loc='left')
    ax.legend(loc='upper right', ncol=2)
    # (b) and (c)
    labels = [f'{c["cc"]}  {short_name(c["key"])}' for c in panel]
    ys = list(range(len(panel)))[::-1]
    ax1 = fig.add_subplot(gs[1, 0])
    style(ax1, grid='x')
    ax1.barh(ys, [100 * c['share'] for c in panel], color=[T['PINK'] if c['cc'] == 'AU' else T['BLUE']
                                                          for c in panel], height=0.66)
    ax1.set_yticks(ys, labels, fontsize=6.9)
    ax1.set_xlim(0, 100)
    ax1.set_xlabel('payloads with a missed transaction (%)')
    ax2 = fig.add_subplot(gs[1, 1], sharey=ax1)
    style(ax2, grid='x')
    # Linear from 0 to 100 B and logarithmic above, so that a median of 0 B sits at 0.
    ax2.set_xscale('symlog', linthresh=100, linscale=0.6)
    for c, y in zip(panel, ys):
        ax2.hlines(y, c['median'], c['max'], color=T['AXIS'], linewidth=1.6, zorder=1)
    ax2.scatter([c['median'] for c in panel], ys, s=16, color=T['INK2'], label='median', zorder=3)
    ax2.scatter([c['p99'] for c in panel], ys, s=20, color=T['ORANGE'], label='99th percentile', zorder=3)
    ax2.scatter([c['max'] for c in panel], ys, s=16, marker='D', color=T['INK'], label='largest', zorder=3)
    ax2.tick_params(axis='y', left=False, labelleft=False)
    ax2.set_xlim(-8, 2e5)
    ax2.set_xticks([0, 100, 1e3, 1e4, 1e5], ['0', '100', '1,000', '10,000', '100,000'])
    ax2.set_xlabel('missed bytes per payload (B; linear to 100, logarithmic above)')
    ax2.legend(loc='lower right', bbox_to_anchor=(1.0, 1.035), ncol=3, fontsize=7.6, handletextpad=0.2,
               columnspacing=0.9, borderaxespad=0)
    ax2.set_title('(c) Missed bytes', loc='left', pad=18)
    ax1.set_title(f'(b) Per collector, {HOUR_LABEL[PANEL_HOUR]} UTC', loc='left', pad=18)
    fig.text(0.5, 0.02, 'Blue: collectors in Finland, Germany, the Netherlands, the US and India; pink: Australia.\n'
             f'{panel[0]["payloads"]} payloads with at least one fleet-seen transaction; a collector missed a '
             'transaction when it had not seen one of them.', ha='center', fontsize=7.5, color=T['INK2'])
    save(fig, 'fig2-mempool')
    plt.close(fig)


# ---------------------------------------------------------------------------------------------------------- Figure 3

def fig3():
    plt = mpl()
    from matplotlib.patches import Rectangle
    fig, ax = plt.subplots(figsize=(9.6, 3.5))
    fig.subplots_adjust(left=0.17, right=0.98, top=0.86, bottom=0.2)
    ax.set_xlim(-0.1, 12.3)
    ax.set_ylim(-0.75, 2.95)
    ax.axis('off')
    # The x axis is seconds into a 12 s slot. The PTC's two times are the specification's; the reveal and every
    # bar are placed by hand and measure nothing.
    reveal, due, vote = 3.5, 6.0, 9.0
    lanes = ['Whole encrypted envelope\n(EIP-8513)', 'Plaintext recipe\nat the reveal', 'Encrypted recipe,\npre-seeded']
    ys = [2.3, 1.35, 0.4]
    h = 0.36
    for y, name in zip(ys, lanes):
        ax.text(-0.3, y, name, ha='right', va='center', fontsize=8, color=T['INK'], clip_on=False)
        ax.hlines(y, 0, 12, color=T['GRID'], linewidth=0.8, zorder=0)
    colours = {'ct': T['BLUE'], 'key': T['INK'], 'rec': T['ORANGE'], 'dec': T['GREEN'], 'rep': T['AMBER']}

    def bar(x0, x1, y, kind, text=''):
        ax.add_patch(Rectangle((x0, y - h / 2), x1 - x0, h, facecolor=colours[kind], edgecolor='none', zorder=2))
        if text:
            ax.text((x0 + x1) / 2, y, text, ha='center', va='center', fontsize=7.3, color='#ffffff', zorder=3)

    # Lane 1: ciphertext chunks travel and are repaired before the reveal; the key comes at the reveal.
    bar(0.2, reveal - 0.06, ys[0], 'ct', 'ciphertext chunks, repaired early')
    bar(reveal, reveal + 0.3, ys[0], 'key')
    bar(reveal + 0.36, 4.5, ys[0], 'dec')
    # Lane 2: nothing before the reveal; the recipe and the bytes no pool holds, then lookup and item repair.
    bar(reveal, 4.85, ys[1], 'rec')
    bar(4.91, 5.75, ys[1], 'rep')
    # Lane 3: the encrypted recipe and unseen transactions early; after the key, the referenced transactions
    # that a node lacks.
    bar(0.2, reveal - 0.06, ys[2], 'ct', 'encrypted recipe + unseen transactions')
    bar(reveal, reveal + 0.3, ys[2], 'key')
    bar(reveal + 0.36, 4.1, ys[2], 'dec')
    bar(4.16, 5.25, ys[2], 'rep')
    # The clock.
    for x, label in [(0.0, 'block with the\nselected bid'), (reveal, "builder's reveal"),
                     (due, 'PTC: envelope seen before\n(PAYLOAD_DUE_BPS)'), (vote, 'PTC votes at the latest\n(PAYLOAD_ATTESTATION_DUE_BPS)')]:
        ax.vlines(x, -0.1, 2.72, color=T['INK'] if x == reveal else T['INK2'], linewidth=1.0,
                  linestyles=(0, (3, 2)) if x == reveal else '-', zorder=1)
        ax.text(x, 2.78, label, ha='center', va='bottom', fontsize=7.5, color=T['INK'])
    ax.annotate('', xy=(reveal + 1.1, -0.1), xytext=(reveal - 1.1, -0.1),
                arrowprops=dict(arrowstyle='<->', color=T['INK2'], linewidth=0.9))
    ax.text(reveal - 1.2, -0.1, 'the reveal can move', ha='right', va='center', fontsize=7.2, color=T['INK2'])
    ax.hlines(-0.45, 0, 12, color=T['AXIS'], linewidth=0.9)
    for s in range(0, 13, 3):
        ax.vlines(s, -0.5, -0.45, color=T['AXIS'], linewidth=0.9)
        ax.text(s, -0.6, f'{s} s', ha='center', va='top', fontsize=7.4, color=T['INK2'])
    from matplotlib.patches import Patch
    handles = [Patch(color=colours['ct'], label='ciphertext before the reveal'), Patch(color=colours['key'], label='key'),
               Patch(color=colours['rec'], label='recipe and bytes no pool holds'),
               Patch(color=colours['dec'], label='decrypt and check'),
               Patch(color=colours['rep'], label='lookup and repair of missing items')]
    fig.legend(handles=handles, loc='lower center', ncol=5, bbox_to_anchor=(0.5, 0.045), fontsize=7.6,
               handlelength=1.4, columnspacing=1.4)
    fig.text(0.5, 0.0, 'Schematic, in seconds of a 12 s slot. The selected bid commits to the payload in all three forms; '
             'the reveal and the bars are not measured times.', ha='center', fontsize=7.5, color=T['INK2'])
    save(fig, 'fig3-epbs')
    plt.close(fig)


def main():
    if sys.argv[1:2] == ['check']:
        check()
        return
    if sys.argv[1:2] == ['plot']:
        if sys.argv[2:] == ['dark']:
            T.update(DARK)
        fig1()
        fig2()
        fig3()
        return
    sys.exit(__doc__)


if __name__ == '__main__':
    main()
