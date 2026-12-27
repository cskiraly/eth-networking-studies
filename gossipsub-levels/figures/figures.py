#!/usr/bin/env python3
"""Draws the figures of "Gossipsub-Plus and Gossipsub-PushPull in simulation" from the logs of the runs.

usage: python3 figures.py data LOGS TABLES.txt   reads the logs with ../tables.py, checks every number against the tables that
                                                 ../tables.py printed (TABLES.txt), and writes figures.json beside this script
       python3 figures.py plot                   draws the figures from figures.json (needs matplotlib)

render.sh beside this script runs both. The first step needs Python 3.9 or later and no other packages.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.dont_write_bytecode = True

SIZE = {"block": 587029, "payload": 1048576}  # bytes of one message
ONE_COPY = 587029 + 1048576 + 8 * 44072 + 256 * 2408 + 32 * 2314  # one copy of everything that a home node needs in a slot
LINK = 50e6 / 8 * 12  # what a home node's downlink carries in a slot
FOUR = ["Plain", "Plus 800", "PP 800", "PP-all 800"]
FAST = "PP-all 800, fast nodes ask for pushes"  # in Figures 2 to 4, from the newer runs in wants, on the same networks
FIVE = FOUR + [FAST]
STEP = 0.02  # seconds between two points of an arrival curve


def data(logs, tables):
    import tables as t

    printed = {}
    for block in re.split(r"\n\n(?=\S[^\n]*\n\n\|)", "\n\n" + open(tables).read().strip()):
        name, _, rows = block.strip().partition("\n\n")
        printed[name] = [[c.strip() for c in r.strip("|").split("|")] for r in rows.splitlines() if r.startswith("|")]
    minus = lambda text: text.replace("−", "-")
    checked = []

    def check(table, first, column, value, digits):
        """The value must be the one that the printed table has in the row with these first cells."""
        rows = [r for r in printed[table] if r[:len(first)] == first]
        if len(rows) != 1:
            t.stop(f"{table}: {len(rows)} rows start with {first}")
        cell = minus(rows[0][column]).split(" [")[0].replace("at least ", "").split(" (")[0]
        if abs(float(cell) - round(value, digits)) > 1.01 * 10 ** -digits / 2 + 1e-9:
            t.stop(f"{table}, {first}, column {column}: the table has {cell}, the figure {value}")
        checked.append((table, first, column))
        return value

    def read(part):
        folder = os.path.join(logs, part)
        got = [t.Log(os.path.join(folder, x)) for x in sorted(os.listdir(folder)) if x.endswith(".log")]
        if len(got) != t.PARTS[part][0]:
            t.stop(f"{len(got)} logs in {folder}, want {t.PARTS[part][0]}")
        return got

    mean = lambda xs: sum(xs) / len(xs)
    out = {"one copy": ONE_COPY / 1e6, "link": LINK / 1e6}

    # PQ-Orbit's slot, the typical situation: bytes by kind, copies, arrival curves
    typical = {(x.variant, x.seed): x for x in read("orbit") if x.situation == "typical" and x.variant in FOUR}
    if set(typical) != {(v, s) for v in FOUR for s in t.SEEDS}:
        t.stop("not the 24 runs of the typical situation")
    runs = {k: t.orbit(x) for k, x in typical.items()}
    out["kinds"], out["copies"], out["received"] = {}, {}, {}
    for i, v in enumerate(FOUR):
        out["kinds"][v] = {k: check("kinds", [head], 1 + i, mean([runs[v, s]["MB " + k] for s in t.SEEDS]), 1) for k, head in t.KINDS.items()}
        out["received"][v] = check("kinds", ["Whole link, median node"], 1 + i, mean([runs[v, s]["MB"] for s in t.SEEDS]), 1)
        out["copies"][v] = {k: check("copies", [f"{t.KINDS[k]}, home nodes that receive pushes"], 1 + i, out["kinds"][v][k] * 1e6 / SIZE[k], 1) for k in SIZE}
    asked = {(x.situation, x.seed): x for x in read("wants") if t.asking(x) == "fast"}
    fast = [asked["typical", s] for s in t.SEEDS]
    typical.update({(FAST, x.seed): x for x in fast})
    out["kinds"][FAST] = {k: check("wantsfigures", [f"{head}, MB a home node receives in a slot"], 3, mean([t.orbit(x)["MB " + k] for x in fast]), 1) for k, head in t.KINDS.items()}
    out["received"][FAST] = check("wantsfigures", ["Whole link, median home node, MB"], 3, mean([t.orbit(x)["MB"] for x in fast]), 1)
    grid = [round(i * STEP, 2) for i in range(int(12 / STEP) + 1)]
    out["curves"] = {"seconds": grid}
    for who in ("home", "pools"):
        for kind in SIZE:
            for v in FIVE:
                times = []  # every network has as many nodes, so the share over all of them is the mean of the networks' shares
                for s in t.SEEDS:
                    for slot in (2, 3, 4):
                        rel, xs, _ = t.arrivals(typical[v, s], slot, ("other", who), kind)
                        times += [99.0 if x is None else x - (rel if kind == "payload" else 0) for x in xs]
                times.sort()
                share, i = [], 0
                for g in grid:
                    while i < len(times) and times[i] <= g:
                        i += 1
                    share.append(round(100 * i / len(times), 2))
                out["curves"][f"{who} {kind} {v}"] = share
                if v == FAST:  # its shares in time are in no table, so this checks the runs by their p99
                    check("wantsfigures", [f"{kind.capitalize()}, 99 % of the {'home nodes' if who == 'home' else 'operators'} have it after, s"], 3, mean([t.slot_p99(x, [who], kind) for x in fast]), 2)
                elif who == "home":  # the shares in time are in a table: the block by 3 s, the payload by 6 s, so 5 s after its release
                    check("delivery", [t.NAMES[v]], {"block": 2, "payload": 3}[kind], share[grid.index({"block": 3.0, "payload": 5.0}[kind])], 1)

    # a home node proposes, twelve seeds: when the block is there, and the votes for it
    home = {(x.variant, x.seed): x for x in read("home")}
    out["home"] = {}
    for i, v in enumerate(FOUR[1:]):
        fig = [t.orbit(home[v, s]) for s in t.HOME_SEEDS]
        votes = check("homecost", ["Of the slot's 256 votes, those for its block that home nodes have by 5 s, %"], 1 + i, mean([m["home votes %"] for m in fig]), 1)
        block = check("homecost", ["Block p99, s"], 1 + i, mean([m["block p99"] for m in fig]), 2)
        by3 = {}
        for who in ("home", "pools"):
            xs = [x for s in t.HOME_SEEDS for slot in (2, 3, 4) for x in t.arrivals(home[v, s], slot, ("other", who), "block")[1]]
            by3[who] = check("homeby3s", [f"Block by 3 s at {'home nodes' if who == 'home' else 'operators'} that receive pushes, %"], 1 + i, 100 * sum(x is not None and x <= 3 for x in xs) / len(xs), 1)
        older = check("homeby3s", ["Votes for an older block, % of the slot's 256 votes"], 1 + i, 100 - mean([t.wait_figures(home[v, s])["cast"] for s in t.HOME_SEEDS]), 1)
        out["home"][v] = {"votes": votes, "block": block, "home by 3 s": by3["home"], "operators by 3 s": by3["pools"], "older": older}
    out["home"][FAST] = {}
    for who, name, key in (("home", "home nodes", "home by 3 s"), ("pools", "operators", "operators by 3 s")):
        xs = [x for s in t.HOME_SEEDS for slot in (2, 3, 4) for x in t.arrivals(asked["home", s], slot, ("other", who), "block")[1]]
        out["home"][FAST][key] = check("wantsby3s", [f"Block by 3 s at {name} that receive pushes, %"], 3, 100 * sum(x is not None and x <= 3 for x in xs) / len(xs), 1)
    out["home"][FAST]["older"] = check("wantsby3s", ["Votes for an older block, % of the slot's 256 votes"], 3, 100 - mean([t.wait_figures(asked["home", s])["cast"] for s in t.HOME_SEEDS]), 1)

    # the two other loads
    out["loads"] = {}
    rows = [("loads", "2548", "Plain", "PP 800"), ("every", "2548", "PP-all 800", None), ("loads", "240", "Plain", "PP 800"), ("idontwant", "240", "PP-all 800", None)]
    parts = {p: {} for p in ("loads", "every", "idontwant")}
    for p in parts:
        for x in read(p):
            parts[p][x.env["SMSG_BYTES"], x.variant, x.seed] = t.load(x)
    for size in ("2548", "240"):
        for v in FOUR:
            p = "loads" if v != "PP-all 800" else "every" if size == "2548" else "idontwant"
            ms = [parts[p][size, v, s] for s in t.LOAD_SEEDS]
            row = {n: mean([m[n] for m in ms]) for n in ("MB", "block", "payload")}
            for j, (n, d) in enumerate((("MB", 1), ("block", 2), ("payload", 2))):
                if p == "loads":
                    check("loads", [t.LOADS[size], t.LOAD_NAMES[v]], 2 + j, row[n], d)
                else:
                    head = {"MB": "Received, all home nodes, MB", "block": "Block p99, all nodes not cut off, s", "payload": "Payload p99, the same nodes, s"}[n]
                    check(p, [t.LOADS[size], head], 3, row[n], d)
            row["late"] = [n for n in ("block", "payload") if any(m[n + " late"] for m in ms)]
            out["loads"][f"{size} {v}"] = row
    json.dump(out, open(os.path.join(HERE, "figures.json"), "w"), indent=1)
    print(f"{len(checked)} numbers equal the tables; wrote figures.json")
    print(json.dumps({k: v for k, v in out.items() if k != "curves"}, indent=1))


# ---------------------------------------------------------------- the drawings

INK, INK2, GRID, AXIS, SURFACE = "#191919", "#5f5f5f", "#e7e7e7", "#c2c2c2", "#ffffff"
COLOUR = {"Plain": "#6b6b6b", "Plus 800": "#257de0", "PP 800": "#00b894", "PP-all 800": "#f47230", FAST: "#a3195b"}
NAME = {"Plain": "Plain gossipsub", "Plus 800": "Gossipsub-Plus", "PP 800": "PushPull, block and payload", "PP-all 800": "PushPull, every message", FAST: "PushPull, every message, fast nodes ask for pushes"}
ROW = {**NAME, "PP 800": "PushPull,\nblock and payload", "PP-all 800": "PushPull,\nevery message", FAST: "PushPull, fast nodes\nask for pushes"}  # in two lines, for the axis of the bars
KIND = {"payload": ("Payload", "#4a35b0"), "block": ("Block", "#9887ef"), "votes": ("Votes", "#d28e05"), "columns": ("Columns", "#f5c04a"), "ptc": ("Payload votes", "#c2c2c2")}


def plot():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, FancyArrowPatch

    d = json.load(open(os.path.join(HERE, "figures.json")))
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "text.color": INK, "axes.labelcolor": INK2, "axes.edgecolor": AXIS, "xtick.color": INK2, "ytick.color": INK2,
                         "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.8, "xtick.major.size": 0, "ytick.major.size": 0, "axes.titlesize": 9.5,
                         "axes.titleweight": "bold", "axes.titlelocation": "left", "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "svg.hashsalt": "gossipsub-levels"})

    def save(fig, name):
        fig.savefig(os.path.join(HERE, name + ".png"), dpi=200, metadata={"Software": None})
        plt.close(fig)
        print("drew", name)

    def bars(ax, rows, values, colours, labels, height=0.52, grid=True):
        """Horizontal bars from the top down, the value at the tip."""
        for i, (v, c, text) in enumerate(zip(values, colours, labels)):
            ax.barh(i, v, height=height, color=c, zorder=2)
            ax.annotate(text, (v, i), xytext=(5, 0), textcoords="offset points", va="center", fontsize=9, color=INK, zorder=4)
        ax.set_yticks(range(len(rows)), rows)
        ax.set_ylim(len(rows) - 0.45, -0.55)
        ax.tick_params(axis="y", labelcolor=INK, labelsize=9)
        ax.spines["bottom"].set_visible(False)
        if grid:
            ax.grid(axis="x", color=GRID, linewidth=0.8, zorder=0)
            ax.set_axisbelow(True)

    # Figure 1: how one block reaches a node
    import math
    from matplotlib.lines import Line2D
    PUSH, ANSWER = "#191919", "#8f6ff0"
    fig, axes = plt.subplots(1, 3, figsize=(7.8, 4.2))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.83, bottom=0.27, wspace=0.04)
    panels = [("Plain gossipsub", "Plain", 4, 4, "{:.0f}"), ("Gossipsub-Plus", "Plus 800", 4, 1, "{:.0f}"), ("Gossipsub-PushPull", "PP-all 800", 1, 1, "{:.1f}")]
    text = ["Neighbours push or announce.\nThe node asks every\nneighbour that announces.", "Neighbours push or announce.\nThe node asks one\nneighbour at a time.", "Fewer neighbours push, the others\nannounce at once. The node asks\none neighbour at a time."]
    for ax, (title, v, push, asked, digits), words in zip(axes, panels, text):
        ax.set_xlim(-1.32, 1.32)
        ax.set_ylim(-1.25, 1.25)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, loc="center", pad=2, fontsize=10.5)
        for i in range(8):
            x, y = math.cos(math.pi / 2 + math.pi / 4 * (i + 0.5)), math.sin(math.pi / 2 + math.pi / 4 * (i + 0.5))
            whole = i < push + asked  # a push, or the answer to a request: the whole block
            ax.add_patch(FancyArrowPatch((x * 0.9, y * 0.9), (x * 0.29, y * 0.29), arrowstyle="-|>", mutation_scale=12 if whole else 7, shrinkA=0, shrinkB=0, linewidth=2.4 if whole else 1,
                                         linestyle="-" if whole else (0, (2, 2)), color=PUSH if i < push else ANSWER if whole else INK2, zorder=2))
            ax.add_patch(Circle((x * 1.05, y * 1.05), 0.12, facecolor="#d6d6d6", edgecolor=SURFACE, linewidth=1.5, zorder=3))
        ax.add_patch(Circle((0, 0), 0.25, facecolor=COLOUR[v], edgecolor=SURFACE, linewidth=2, zorder=3))
        ax.text(0, -1.33, words, ha="center", va="top", fontsize=8, color=INK2, linespacing=1.35)
        copies = digits.format(d["copies"][v]["block"])
        ax.text(0, -2.02, copies + " copies", ha="center", va="top", fontsize=13, fontweight="bold")
    key = [Line2D([], [], color=PUSH, linewidth=2.4), Line2D([], [], color=ANSWER, linewidth=2.4), Line2D([], [], color=INK2, linewidth=1, linestyle=(0, (2, 2)))]
    fig.legend(key, ["the block, pushed", "the block, as the answer to a request", "an announcement"], loc="upper center", bbox_to_anchor=(0.5, 0.995), ncol=3, frameon=False, fontsize=9, handlelength=2, columnspacing=2)
    save(fig, "fig1")

    # Figure 2: what a home node receives
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.8, 3.1), gridspec_kw={"width_ratios": [1, 1.12]})
    fig.subplots_adjust(left=0.175, right=0.985, top=0.79, bottom=0.15, wspace=0.1)
    bars(a, [ROW[v] for v in FIVE], [d["received"][v] for v in FIVE], [COLOUR[v] for v in FIVE], [f"{d['received'][v]:.1f}" for v in FIVE])
    a.set_xlim(0, 92)
    a.set_xticks([0, 25, 50, 75])
    a.axvline(d["link"], color=INK2, linewidth=1.3, linestyle=(0, (6, 4)), zorder=1)
    a.axvline(d["one copy"], color=INK2, linewidth=1.3, linestyle=(0, (6, 4)), zorder=5)
    a.set_title("Received by the median home node", pad=22)
    a.annotate("needed: 2.7", (d["one copy"], 1), xycoords=("data", "axes fraction"), xytext=(0, 3), textcoords="offset points", fontsize=8, color=INK2, ha="left")
    a.annotate("the link carries 75", (d["link"], 1), xycoords=("data", "axes fraction"), xytext=(0, 3), textcoords="offset points", fontsize=8, color=INK2, ha="center")
    a.set_xlabel("MB per slot")
    for i, v in enumerate(FIVE):
        if v == "Plain":
            continue
        x = 0
        for k, (_, c) in KIND.items():
            w = d["kinds"][v][k]
            b.barh(i, w, left=x, height=0.52, color=c, edgecolor=SURFACE, linewidth=1.2, zorder=2)
            x += w
    b.text(0.2, 0, f"{sum(d['kinds']['Plain'].values()):.0f} MB, beyond this scale", va="center", fontsize=8, color=INK2)
    b.set_yticks([])
    b.set_ylim(4.55, -0.55)
    b.set_xlim(0, 26)
    b.set_xticks([0, 5, 10, 15, 20, 25])
    b.grid(axis="x", color=GRID, linewidth=0.8, zorder=0)
    b.spines["bottom"].set_visible(False)
    b.set_title("Which messages these are", pad=22)
    b.set_xlabel("MB per slot, whole messages, mean")
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for _, c in KIND.values()]
    b.legend(handles, [n for n, _ in KIND.values()], loc="lower left", bbox_to_anchor=(-0.02, 0.99), ncol=5, frameon=False, fontsize=7.6, handlelength=0.8, handleheight=0.8, columnspacing=0.75, handletextpad=0.35, borderpad=0)
    save(fig, "fig2")

    # Figure 3: when the block and the payload arrive
    fig, axes = plt.subplots(2, 2, figsize=(7.8, 5.25), sharey=True, sharex="col")
    fig.subplots_adjust(left=0.085, right=0.985, top=0.825, bottom=0.09, wspace=0.07, hspace=0.24)
    sec = d["curves"]["seconds"]
    for r, (who, name) in enumerate((("home", "Home nodes (50/25 Mbps)"), ("pools", "Operators (10 Gbps)"))):
        for c, kind in enumerate(("block", "payload")):
            ax = axes[r][c]
            for v in FIVE:
                ax.plot(sec, d["curves"][f"{who} {kind} {v}"], color=COLOUR[v], linewidth=2, linestyle=(0, (3.2, 1.3)) if v == FAST else "-", solid_capstyle="round", label=NAME[v], zorder=3)
            if kind == "block":
                ax.axvline(3, color=INK2, linewidth=1, linestyle=(0, (1, 2)), zorder=1)
                ax.annotate("3 s: voters\nstop waiting", (3, 60), xytext=(5, 0), textcoords="offset points", fontsize=8, color=INK2, va="center")
            ax.set_title(f"{name}: {kind}")
            ax.set_ylim(0, 101)
            ax.set_yticks([0, 25, 50, 75, 100], ["0", "25", "50", "75", "100 %"])
            ax.set_xlim(0, 7 if kind == "block" else 11)
            ax.set_xticks(range(0, 8) if kind == "block" else range(0, 12))
            ax.grid(color=GRID, linewidth=0.8)
            ax.set_axisbelow(True)
    axes[1][0].set_xlabel("Seconds from the start of the slot")
    axes[1][1].set_xlabel("Seconds from the payload's release")
    fig.supylabel("Nodes that have it", fontsize=9, color=INK2, x=0.006)
    lines, names = axes[0][0].get_legend_handles_labels()
    fig.legend(lines[:4], names[:4], loc="upper left", bbox_to_anchor=(0.075, 0.99), ncol=4, frameon=False, fontsize=9, handlelength=1.5, columnspacing=1.6)
    fig.legend(lines[4:], names[4:], loc="upper left", bbox_to_anchor=(0.075, 0.945), frameon=False, fontsize=9, handlelength=1.9)
    save(fig, "fig3")

    # Figure 4: a home node proposes
    rows = FIVE[1:]
    fig, axes = plt.subplots(1, 3, figsize=(7.8, 2.45), sharey=True)
    fig.subplots_adjust(left=0.175, right=0.985, top=0.78, bottom=0.1, wspace=0.13)
    for ax, (key, title, top, digits) in zip(axes, (("home by 3 s", "Home nodes with\nthe block by 3 s", 100, 0), ("operators by 3 s", "Operators with\nthe block by 3 s", 100, 0), ("older", "Votes for an\nolder block", 10, 1))):
        bars(ax, [ROW[v] for v in rows], [d["home"][v][key] for v in rows], [COLOUR[v] for v in rows], [f"{d['home'][v][key]:.{digits}f} %" for v in rows])
        ax.set_xlim(0, top * 1.27)
        ax.set_xticks([0, top / 2, top], ["0", f"{top // 2}", f"{top} %"])
        ax.set_title(title)
    save(fig, "fig4")

    # Figure 5: today's message sizes
    fig, axes = plt.subplots(1, 3, figsize=(7.8, 2.45), sharey=True)
    fig.subplots_adjust(left=0.165, right=0.985, top=0.77, bottom=0.17, wspace=0.13)
    for ax, (key, title, unit, top, ticks, digits) in zip(axes, (("MB", "Received by the\nmedian home node", "MB per slot", 20, [0, 5, 10, 15], 1), ("block", "99 % of the nodes\nhave the block after", "seconds from the slot's start", 0.56, [0, 0.2, 0.4], 2),
                                                               ("payload", "99 % of the nodes\nhave the payload after", "seconds from its release", 1.62, [0, 0.5, 1], 2))):
        bars(ax, [ROW[v] for v in FOUR], [d["loads"]["240 " + v][key] for v in FOUR], [COLOUR[v] for v in FOUR], [f"{d['loads']['240 ' + v][key]:.{digits}f}" for v in FOUR])
        ax.set_xlim(0, top)
        ax.set_xticks(ticks)
        ax.set_title(title)
        ax.set_xlabel(unit)
    save(fig, "fig5")


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "data":
        data(*sys.argv[2:])
    elif sys.argv[1:] == ["plot"]:
        plot()
    else:
        sys.exit(__doc__)
