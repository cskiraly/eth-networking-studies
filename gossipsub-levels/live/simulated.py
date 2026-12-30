"""Prints the course of a block on the devnet beside the same measures in the simulation.

    tar xf sim.tar.xz && python3 simulated.py          reads events.csv.xz and sim/runs/
    python3 simulated.py ../RESULTS.md                 compares its tables there with the data; --write writes them

Means over the blocks. The clock starts at the earliest copy of the block at any of our nodes: four on the devnet, two in the simulation.
"""
import collections, glob, os, re, statistics as st, sys

import live

ORDER = ["fair queues, no delay", "one queue, no delay", "fair queues, fitted delays", "one queue, fitted delays"]
HOURS = {"1": "hour 1", "2": "hour 2", "3": "hour 3, fair queues"}
FREE = "1000/1000"  # the simulation's link where the devnet's nodes had no limit


def measures(ev, zero):
    """ev: [(what, seconds, peer)] in the order of the events"""
    first = min(t for w, t, _ in ev if w == "arrival")
    asked, pushed, answers = set(), [], 0
    for w, t, p in ev:
        if w == "request":
            asked.add(p)
        elif w == "arrival" and p in asked:
            answers += 1
        elif w == "arrival":
            pushed.append(t - zero)
    return {"requests": sum(w == "request" for w, *_ in ev), "copies": answers + len(pushed), "announcing peers before the first copy": len({p for w, t, p in ev if w == "announcement" and t < first}),
            "announcements": sum(w == "announcement" for w, *_ in ev), "first copy, s": first - zero, "pushed copies": len(pushed), "answers": answers,
            "pushed within 1 s of the first copy": sum(0 < t - (first - zero) <= 1 for t in pushed), "": first_announcements(ev, zero)}


def first_announcements(ev, zero):
    """when each peer first announced the message"""
    out = {}
    for w, t, p in ev:
        if w == "announcement":
            out[p] = min(t - zero, out.get(p, 1e9))
    return list(out.values())


def devnet(hour):
    out = collections.defaultdict(list)
    for m in live.messages:
        if m["hour"] != hour or m["kind"] != "block":
            continue
        for p in live.periods:
            if p["hour"] == hour and int(p["first_slot"]) <= int(m["slot"]) <= int(p["last_slot"]):
                ev = live.seen[m["message"], p["machine"], p["node"]]
                if any(w == "arrival" for w, *_ in ev):
                    out[p["link_down_up"], p["rules"]].append(measures(ev, live.earliest[m["message"]]))
    return out


def simulation(folder):
    """{(setting, link, rules): [measures of a block]}; a file is named DOWN-UP-SEED-SETTING.txt"""
    names = {"spread0": ORDER[0], "fifo": ORDER[1], "delays": ORDER[2], "delays+fifo": ORDER[3]}
    for ms in (250, 500, 1000, 2000):
        names[f"spread{ms}"] = f"fair queues, exponential delays with a mean of {ms} ms"
    what = {"A": "arrival", "R": "request", "I": "announcement"}
    blocks = collections.defaultdict(lambda: collections.defaultdict(list))
    for f in sorted(glob.glob(os.path.join(folder, "*.txt"))):
        down, up, seed, name = re.fullmatch(r"(\d+)-(\d+)-(\d+)-(.+)\.txt", os.path.basename(f)).groups()
        if name not in names:
            continue
        for line in open(f):
            if line.startswith("EV "):
                _, rules, _, slot, w, ms, peer = line.split()
                blocks[names[name], "none" if f"{down}/{up}" == FREE else f"{down}/{up}", seed, slot][rules].append((what[w], int(ms) / 1000, peer))
    out = collections.defaultdict(list)
    for (name, link, *_), arms in blocks.items():
        zero = min(t for ev in arms.values() for w, t, _ in ev if w == "arrival")
        for rules, ev in arms.items():
            if any(w == "arrival" for w, *_ in ev):
                out[name, link, rules].append(measures(ev, zero))
    return out


def markdown(real, sim, settings):
    """the two tables on the simulation in RESULTS.md"""
    out = ["| Link, Mbps | What | Plain: requests | Plain: peers that announced the block before the first copy | Plain: first copy, s | Plus: requests | Plus: peers before the first copy | Plus: first copy, s |",
           "|" + "---|" * 8]
    keys = ("requests", "announcing peers before the first copy", "first copy, s")
    for link in ("25/10", "50/25"):
        for name, get in [(f"Devnet, {HOURS[h]}", lambda r, h=h: real[h].get((link, r))) for h in live.hours] + [
                (f"Simulation: {s}", lambda r, s=s: sim.get((s, link, r))) for s in settings]:
            if get("plain") and get("plus"):
                cells = ["not logged" if k.startswith("announc") and name == "Devnet, hour 1" else f"{st.mean(x[k] for x in get(r)):.{2 if k.startswith('first') else 1}f}"
                         for r in ("plain", "plus") for k in keys]
                out.append(f"| {link} | {name} | " + " | ".join(cells) + " |")
    free = ["| No limit on the link | Plain: requests | Plain: copies | Plus: requests | Plus: copies |", "|" + "---|" * 5]
    for name, get in [(f"Devnet, {HOURS[h].split(',')[0]}", lambda r, h=h: real[h].get(("none", r))) for h in live.hours] + [(f"Simulation: {s}", lambda r, s=s: sim.get((s, "none", r))) for s in settings]:
        if get("plain") and get("plus"):
            free.append(f"| {name} | " + " | ".join(f"{st.mean(x[k] for x in get(r)):.1f}" for r in ("plain", "plus") for k in ("requests", "copies")) + " |")
    return {"live-sim": out, "live-sim-free": free}


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    real, sim = {h: devnet(h) for h in live.hours}, simulation(os.path.join(here, "sim", "runs"))
    settings = ORDER + sorted({k[0] for k in sim} - set(ORDER), key=lambda s: int(re.search(r"\d+", s)[0]))
    if len(sys.argv) > 1:
        live.compare(sys.argv[1], markdown(real, sim, ORDER))
        sys.exit()
    for link in ("25/10", "50/25", "none"):
        for rules in ("plain", "plus"):
            columns = [(f"devnet, {HOURS[h]}", real[h].get((link, rules))) for h in live.hours] + [(f"simulation, {s}", sim.get((s, link, rules))) for s in settings]
            print(f"\n{'no limit' if link == 'none' else link + ' Mbps'}, {'plain gossipsub' if rules == 'plain' else 'Gossipsub-Plus'}")
            for name, v in columns:
                if v:
                    print(f"  {name:50} {len(v):4} blocks  " + "  ".join(
                        f"{k} {st.mean(x[k] for x in v):.2f}" for k in v[0] if k and not (k.startswith("announc") and name.endswith("hour 1"))))
    print("\nno limit: when a peer first announced a block, s after the earliest copy at any of our nodes; both nodes together")
    for name, get in [(f"devnet, {HOURS[h].split(',')[0]}", lambda r, h=h: real[h].get(("none", r))) for h in live.hours] + [(f"simulation, {s}", lambda r, s=s: sim.get((s, "none", r))) for s in settings]:
        v = sorted(t for r in ("plain", "plus") for x in get(r) or [] for t in x[""])
        if v:
            q = st.quantiles(v, n=10, method="inclusive")
            print(f"  {name:50} {len(v)} announcements, 10 % by {q[0]:.2f}, half by {q[4]:.2f}, 90 % by {q[8]:.2f}")
