#!/usr/bin/env python3
"""Draws live.png, the copies of a block that home nodes with 25/10 Mbps received on the devnet, from the data in ../live and ../live-pushpull.

    uv run --no-project --with matplotlib==3.11.2 python3 live_figure.py
"""
import importlib.util
import os
import statistics as st
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))


def load(name, *path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, *path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


figures, live, pushpull = load("figures", "figures.py"), load("live", "..", "live", "live.py"), load("pushpull", "..", "live-pushpull", "pushpull.py")
INK, INK2, GRID, AXIS, SURFACE = figures.INK, figures.INK2, figures.GRID, figures.AXIS, figures.SURFACE
PLAIN, PLUS, PULL = (figures.COLOUR[k] for k in ("Plain", "Plus 800", "PP-all 800"))


def light(colour):
    """the colour mixed with white, so that the grid doesn't shine through"""
    return "#" + "".join(f"{round(0.45 * int(colour[i:i + 2], 16) + 0.55 * 255):02x}" for i in (1, 3, 5))


def alone(hours):
    """copies pushed and copies requested, for the plain node and the one with Gossipsub-Plus, as in ../live/live.py"""
    both = [v for p in live.pairs("block", "25/10", hours) for v in p if v[0]["copies"] and v[1]["copies"]]
    return [tuple(st.mean(v[i][k] for v in both) for k in ("pushed copies", "answers")) for i in (0, 1)]


def announced(hours):
    """the same for the home node whose neighbours push and the one whose neighbours announce"""
    out = []
    for neighbours in ("push", "announce"):
        r = pushpull.rows("block", hours, neighbours)
        out.append((pushpull.mean(r, "pushed"), pushpull.mean(r, "copies") - pushpull.mean(r, "pushed")))
    return out


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "text.color": INK, "axes.labelcolor": INK2, "axes.edgecolor": AXIS, "xtick.color": INK2, "ytick.color": INK2,
                         "axes.spines.top": False, "axes.spines.right": False, "axes.spines.bottom": False, "axes.linewidth": 0.8, "xtick.major.size": 0, "ytick.major.size": 0,
                         "axes.titlesize": 9.5, "axes.titleweight": "bold", "axes.titlelocation": "left", "figure.facecolor": SURFACE, "axes.facecolor": SURFACE})
    left, right = 20.5, 7.5  # copies that the two axes hold; the panels are as wide as that, so a copy has the same length in both
    fig, axes = plt.subplots(1, 2, figsize=(7.8, 3.15), gridspec_kw={"width_ratios": [left, right]})
    fig.subplots_adjust(left=0.085, right=0.985, top=0.73, bottom=0.145, wspace=0.36)
    panels = [("One node follows Gossipsub-Plus", ("Plain", "Plus"), (PLAIN, PLUS), [("one queue", alone(["1", "2"])), ("fair queues", alone(["3"]))], left, [0, 5, 10, 15]),
              ("Its four neighbours\nuse push-pull", ("Plus", "Push-pull"), (PLUS, PULL), [("over TCP", announced(["1", "2"])), ("over QUIC", announced(["3"]))], right, [0, 5])]
    for ax, (title, names, colours, groups, top, ticks) in zip(axes, panels):
        at, labels = [], []
        for g, (group, bars) in enumerate(groups):
            for i, (pushed, answers) in enumerate(bars):
                y = 2.6 * g + i
                ax.barh(y, pushed, height=0.62, color=colours[i], zorder=2)
                ax.barh(y, answers, left=pushed, height=0.62, color=light(colours[i]), edgecolor=SURFACE, linewidth=1.2, zorder=2)
                ax.annotate(f"{pushed + answers:.{1 if top == left else 2}f}", (pushed + answers, y), xytext=(5, 0), textcoords="offset points", va="center", fontsize=9, color=INK, zorder=4, bbox={"facecolor": SURFACE, "edgecolor": "none", "pad": 1})
                at.append(y)
                labels.append(names[i])
            ax.annotate(group, (0, 2.6 * g - 0.42), xytext=(0, 2), textcoords="offset points", fontsize=8, color=INK2, va="bottom")
        ax.set_yticks(at, labels)
        ax.tick_params(axis="y", labelcolor=INK)
        ax.set_ylim(4.1, -0.95)
        ax.set_xlim(0, top)
        ax.set_xticks(ticks)
        ax.grid(axis="x", color=GRID, linewidth=0.8, zorder=0)
        ax.set_axisbelow(True)
        ax.set_title(title, pad=6)
        ax.set_xlabel("Copies of a block")
    key = [plt.Rectangle((0, 0), 1, 1, color=INK2), plt.Rectangle((0, 0), 1, 1, color=light(INK2))]
    fig.legend(key, ["copies that neighbours pushed", "copies that the node asked for"], loc="upper left", bbox_to_anchor=(0.005, 1.0), ncol=2, frameon=False, fontsize=9, handlelength=0.9, handleheight=0.9)
    fig.savefig(os.path.join(HERE, "live.png"), dpi=200, metadata={"Software": None})
    for title, _, _, groups, _, _ in panels:
        print(title, {g: [tuple(round(x, 2) for x in b) for b in bars] for g, bars in groups})


if __name__ == "__main__":
    main()
