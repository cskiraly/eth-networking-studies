"""plot_traffic.py OUTDIR [--weave]: the report's three figures, from traffic.py's equations.

fig1_floor_by_type.png  a node's floor (8 columns) by type, one bar per variant, at mainnet scale
fig2_scaling.png        the same floor against the validator count (left) and the signature size (right), the
                        right panel shaded by the packets one PQ-Gasper vote needs on a 1,500-byte path
fig_worst_case.png      pq-orbit's floor with its largest block and the largest payload (left), and the share of home
                        nodes that got messages of growing size in time in published simulations (right; DELIVERED)

--weave adds an EIP-8453 bar with Weave's merged proofs to Figure 1 (the report's Figure 1 has none). EIP-8453's
curves are the scenario with no finality aggregates on a global topic; the report's caption says so.
Run: uv run --no-project --with matplotlib==3.11.2 python3 -I plot_traffic.py figures/
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import traffic as t  # noqa: E402

INK, INK2, GRID, SURFACE = "#191919", "#666666", "#e6e6e6", "#ffffff"
# categorical slots 1-7 of the reference palette, in fixed order (validated: adjacent CVD ΔE >= 11.8)
SLOTS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2"]
GROUPS = ["block and payload", "columns", "votes", "aggregates", "PTC votes", "head votes and their aggregate",
          "other", "votes' signatures in the block"]
# each group's fill: its slot, and pq-orbit's second copy of the vote signatures in the votes' colour, hatched
FILL = {g: (SLOTS[k], None) for k, g in enumerate(GROUPS[:7])}
FILL["votes' signatures in the block"] = (SLOTS[2], "////")
GROUP_OF = {"block": "block and payload", "payload": "block and payload", "block access list": "block and payload",
            "columns": "columns", "votes": "votes",
            "aggregates": "aggregates", "PTC votes": "PTC votes", "head votes": "head votes and their aggregate",
            "head vote aggregates": "head votes and their aggregate", "bids, preferences": "other",
            "sync contributions": "other", "vote signatures in the block": "votes' signatures in the block"}
VARIANT_COLOR = {"today": SLOTS[0], "pqg": SLOTS[1], "pqdc": SLOTS[2], "orbit": SLOTS[3]}
MB = 1e6


def style(ax):
    ax.set_facecolor(SURFACE)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=9)
    ax.grid(color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def grouped(d):
    g = dict.fromkeys(GROUPS, 0.0)
    for k, v in d.items():
        g[GROUP_OF[k]] += v
    return g


def fig1(outdir, weave):
    bars = [("Today (Fulu, BLS)", "today", {}), ("PQ-Gasper", "pqg", {}),
            ("EIP-8453, no finality\naggregates reach the node", "pqdc", {"dc_aggs": "none"})]
    if weave:
        bars.append(("EIP-8453, Weave's\nmerged proofs", "pqdc", {"dc_aggs": "weave"}))
    bars.append(("pq-orbit", "orbit", {}))
    fig, ax = plt.subplots(figsize=(9, 1.0 + 0.62 * len(bars)), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    style(ax)
    ax.grid(axis="y", visible=False)
    for i, (label, v, over) in enumerate(bars):
        g = grouped(t.floors(v, dict(t.DEFAULTS, **over))["node"])
        left = 0.0
        y = len(bars) - 1 - i
        for k, name in enumerate(GROUPS):
            w = g[name] / MB
            if w <= 0:
                continue
            color, hatch = FILL[name]
            ax.barh(y, w, left=left, height=0.5, color=color, edgecolor=SURFACE, linewidth=2)
            if hatch:                                    # the hatch in the surface colour, over the fill
                ax.barh(y, w, left=left, height=0.5, color="none", edgecolor=SURFACE, linewidth=0, hatch=hatch)
            if w >= 2.2:
                ax.text(left + 0.4, y, f"{w:.1f}", va="center", ha="left", fontsize=8.5,
                        color=SURFACE if name in ("block and payload", "votes", "head votes and their aggregate",
                                                  "other") else INK)
            left += w
        ax.text(left + 0.5, y, f"{left:.1f} MB", va="center", ha="left", fontsize=9.5, color=INK, weight="bold")
    ax.set_yticks(range(len(bars)))
    ax.set_yticklabels([b[0] for b in reversed(bars)], fontsize=9.5, color=INK)
    ax.set_xlabel("MB a slot, one copy of each message (SSZ bytes)", fontsize=9, color=INK2)
    ax.set_xlim(0, max(20, ax.get_xlim()[1] + 1.5))
    handles = [plt.Rectangle((0, 0), 1, 1, facecolor=FILL[g][0], edgecolor=SURFACE, hatch=FILL[g][1]) for g in GROUPS]
    ax.legend(handles, GROUPS, ncol=4, frameon=False, fontsize=8.5, loc="lower center",
              bbox_to_anchor=(0.45, 1.0), labelcolor=INK)
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, "fig1_floor_by_type.png"), facecolor=SURFACE)


def fig2(outdir):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.6), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    ns = list(range(32_768, 2_000_001, 32_768))
    labels = {"today": "Today", "pqg": "PQ-Gasper", "pqdc": "EIP-8453", "orbit": "pq-orbit"}
    style(a1)
    for v in ("today", "pqg", "pqdc", "orbit"):
        ys = [t.total(t.floors(v, dict(t.DEFAULTS, n=n))["node"]) / MB for n in ns]
        a1.plot([n / 1e6 for n in ns], ys, color=VARIANT_COLOR[v], linewidth=2)
        nudge = {"today": -1.1, "orbit": 1.1}.get(v, 0)    # today's and pq-orbit's ends nearly meet at 2 million
        a1.text(ns[-1] / 1e6 + 0.04, ys[-1] + nudge, labels[v], color=INK, fontsize=9, va="center")
    a1.set_ylim(0, None)
    for x, name in ((65_536, "pq-devnet-2"), (736_480, "mainnet today")):
        a1.axvline(x / 1e6, color=INK2, linewidth=1, linestyle=(0, (3, 3)))
        a1.text(x / 1e6 + 0.03, a1.get_ylim()[1] * 0.97, name, color=INK2, fontsize=8, va="top")
    a1.set_xlim(0, 2.45)
    a1.set_xlabel("active validators (millions), σ 2,264 B", fontsize=9, color=INK2)
    a1.set_ylabel("MB a slot, a node with 8 columns", fontsize=9, color=INK2)
    style(a2)
    sig = list(range(800, 3001, 100))
    # Packets a PQ-Gasper vote needs when it travels alone: the tightest 1,500-byte path (TCP over IPv6), worst
    # framing, a 64-byte margin, gossipsub with IDONTWANT, vote and control bytes packed together (a packet budget
    # of one vote, 7 December 2026): one packet up to 1,071 B of signature, two up to 2,499. EIP-8453's FG vote:
    # 1,117 and 2,545.
    for lo, hi, name, at in ((800, 1071, "1 packet", 935), (1071, 2499, "2 packets a vote", 1980),
                             (2499, 3350, "3 packets", 2925)):
        if name != "2 packets a vote":
            a2.axvspan(lo, hi, color=GRID, alpha=0.45, linewidth=0)
        a2.text(at, 6.0, name, color=INK2, fontsize=7.5, ha="center", va="center")   # between two curves
    for v in ("pqg", "pqdc", "orbit"):
        ys = [t.total(t.floors(v, dict(t.DEFAULTS, sigma=s))["node"]) / MB for s in sig]
        a2.plot(sig, ys, color=VARIANT_COLOR[v], linewidth=2)
        a2.text(sig[-1] + 40, ys[-1], labels[v], color=INK, fontsize=9, va="center")
    a2.set_ylim(0, None)
    for x, name in ((1894, "1,894"), (2264, "2,264 B")):
        a2.axvline(x, color=INK2, linewidth=1, linestyle=(0, (3, 3)))
        a2.text(x + 30, a2.get_ylim()[1] * 0.97, name, color=INK2, fontsize=8, va="top")
    a2.set_xlim(800, 3350)
    a2.set_xlabel("XMSS signature size (B), at 736,480 validators", fontsize=9, color=INK2)
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, "fig2_scaling.png"), facecolor=SURFACE)


# Home nodes (50/25 Mbps, 100 of 1,000 nodes) that had the message by its cutoff: the lowest and highest count over
# slots 2 to 4 and three seeds, in PQ-Orbit's slot with a 587,029 B block and a staking operator publishing. Copied
# from Tables 17a (first two columns) and 17b (the rest) of "Gossipsub and SEACAST over a full post-quantum slot",
# notes.ethereum.org/@cskiraly/pq-slot-over-seacast, as updated on 23 December 2026. Gossipsub-Plus is with the 12 s
# drop. SEACAST delivered every node.
ARMS = [("gossipsub", INK2, "s"), ("Gossipsub-Plus", SLOTS[3], "D"), ("SEACAST", SLOTS[5], "o")]
DELIVERED = [("block\n0.59 MB\nby 3 s", [(7, 26), (100, 100), (100, 100)]),
             ("payload\n1.05 MB\nby 6 s", [(0, 5), (100, 100), (100, 100)]),
             ("payload\n1.68 MB\nby 6 s", [(0, 1), (91, 98), (100, 100)]),
             ("payload\n5.58 MB\nby 6 s", [(0, 0), (0, 0), (100, 100)])]


def fig_worst(outdir):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.1), dpi=150, gridspec_kw={"width_ratios": [1.25, 1]})
    fig.patch.set_facecolor(SURFACE)
    style(a1)
    a1.grid(axis="y", visible=False)
    segs = [("transactions", SLOTS[0], None), ("block access list", SLOTS[0], "////"),
            ("votes' signatures in the block", SLOTS[2], "////"), ("votes", SLOTS[2], None),
            ("columns", SLOTS[1], None), ("other", SLOTS[6], None)]
    names = {"a usual slot": "Usual slot", "the largest block": "Largest block\n(after missed slots)",
             "the largest payload": "Largest payload\n(200M gas)", "both": "Both"}
    for i, (name, big, sigs) in enumerate(t.WORST_CASES):
        f = t.floors("orbit", dict(t.worst_params(t.DEFAULTS) if big else t.DEFAULTS, block_sigs=sigs))["node"]
        parts = {"transactions": f["payload"], "block access list": f["block access list"],
                 "votes' signatures in the block": f["vote signatures in the block"], "votes": f["votes"],
                 "columns": f["columns"]}
        parts["other"] = t.total(f) - sum(parts.values())
        left, y = 0.0, len(t.WORST_CASES) - 1 - i
        for seg, color, hatch in segs:
            w = parts[seg] / MB
            a1.barh(y, w, left=left, height=0.55, color=color, edgecolor=SURFACE, linewidth=1.5)
            if hatch:
                a1.barh(y, w, left=left, height=0.55, color="none", edgecolor=SURFACE, linewidth=0, hatch=hatch)
            left += w
        a1.text(left + 0.12, y, f"{left:.1f} MB", va="center", fontsize=9.5, color=INK, weight="bold", zorder=4,
                bbox=dict(facecolor=SURFACE, edgecolor="none", pad=1.5))
    ref = t.total(t.floors("pqg", t.DEFAULTS)["node"]) / MB
    a1.axvline(ref, color=INK2, linewidth=1, linestyle=(0, (3, 3)))
    a1.text(ref - 0.1, 3.42, f"PQ-Gasper's usual slot, {ref:.1f} MB", color=INK2, fontsize=8, ha="right", va="center")
    a1.set_yticks(range(len(t.WORST_CASES)))
    a1.set_yticklabels([names[c[0]] for c in reversed(t.WORST_CASES)], fontsize=9, color=INK)
    a1.set_ylim(-0.5, 3.6)
    a1.set_xlim(0, 10.3)
    a1.set_xlabel("MB a slot, one copy of each message, a node with 8 columns", fontsize=9, color=INK2)
    handles = [plt.Rectangle((0, 0), 1, 1, facecolor=c, edgecolor=SURFACE, hatch=h) for _, c, h in segs]
    a1.legend(handles, [s[0] for s in segs], ncol=3, frameon=False, fontsize=8, loc="lower center",
              bbox_to_anchor=(0.42, 1.0), labelcolor=INK)
    style(a2)
    a2.grid(axis="x", visible=False)
    for k, (arm, color, marker) in enumerate(ARMS):
        for x, (_, got) in enumerate(DELIVERED):
            lo, hi = got[k]
            at = x + (k - 1) * 0.22
            a2.plot([at, at], [lo, hi], color=color, linewidth=3, solid_capstyle="butt", clip_on=False)
            a2.plot([at, at], [lo, hi], color=color, linestyle="none", marker=marker, markersize=7,
                    markeredgecolor=SURFACE, markeredgewidth=1, clip_on=False, zorder=3)
        a2.plot([], [], color=color, linestyle="none", marker=marker, markersize=7, label=arm)
    a2.set_xticks(range(len(DELIVERED)))
    a2.set_xticklabels([d[0] for d in DELIVERED], fontsize=8.5, color=INK)
    a2.set_xlim(-0.5, len(DELIVERED) - 0.5)
    a2.set_ylim(0, 100)
    a2.set_ylabel("50/25 Mbps home nodes in time, of 100", fontsize=9, color=INK2)
    a2.legend(ncol=3, frameon=False, fontsize=8.5, loc="lower center", bbox_to_anchor=(0.48, 1.02), labelcolor=INK,
              handletextpad=0.2)
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, "fig_worst_case.png"), facecolor=SURFACE)


def main():
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    fig1(outdir, "--weave" in sys.argv)
    fig2(outdir)
    fig_worst(outdir)


if __name__ == "__main__":
    main()
