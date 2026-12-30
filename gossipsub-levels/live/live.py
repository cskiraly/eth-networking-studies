"""Prints the tables of "On a live devnet" from the data in this folder.

    python3 live.py                       prints everything
    python3 live.py ../RESULTS.md         compares the tables of that section with the data; --write writes them

Two nodes on one machine, one with plain gossipsub and one with Gossipsub-Plus, compared block by block in the periods of periods.csv. A request is
one IWANT for the block to one peer. An answer is a copy from a peer that the node had asked before, a pushed copy one from any other peer.
Rule for a difference, fixed before the first hour: all four periods of a link have the same sign, and the difference is at least 10 % and 0.1
(0.05 MB for the bytes, 50 ms for the first copy). For the first two hours together, seven of the eight periods. The third hour had fair queues on
the limited links in place of one queue, so it stands alone.
"""
import collections, csv, lzma, os, statistics as st, sys

here = os.path.dirname(os.path.abspath(__file__))


def table(name):
    path = os.path.join(here, name)
    with (lzma.open(path + ".xz", "rt") if os.path.exists(path + ".xz") else open(path)) as f:
        return list(csv.DictReader(f))


MEASURES = {  # name: (smallest share, smallest difference)
    "requests": (0.1, 0.1), "copies": (0.1, 0.1), "answers": (0.1, 0.1), "pushed copies": (0.1, 0.1), "MB": (0.1, 0.05), "first copy, s": (0, 0.05)}
messages, periods = table("messages.csv"), table("periods.csv")
seen = collections.defaultdict(list)
for e in table("events.csv"):
    seen[e["message"], e["machine"], e["node"]].append((e["event"], int(e["ms_after_slot_start"]) / 1000, e["peer"]))
earliest = {}
for (m, _, _), ev in seen.items():
    earliest[m] = min([earliest.get(m, 1e9)] + [t for w, t, _ in ev if w == "arrival"])


def course(m, machine, node):
    """what one node saw of one message; the first copy is None if it got none"""
    asked, copies, answers, first, pushed, requests, announced, before = set(), 0, 0, None, None, 0, 0, set()
    for what, t, peer in seen[m["message"], machine, node]:
        if what == "request":
            asked.add(peer)
            requests += 1
        elif what == "arrival":
            if first is None:
                first, pushed = t, peer not in asked
            copies, answers = copies + 1, answers + (peer in asked)
        else:
            announced += 1
            if first is None:
                before.add(peer)
    return {"requests": requests, "copies": copies, "answers": answers, "pushed copies": copies - answers, "MB": copies * int(m["bytes"]) / 1e6,
            "first copy, s": first, "first copy pushed": pushed, "announcements": announced, "peers that announced it before the first copy": len(before)}


def pairs(kind, link, hours):
    """for each period of the link, the (plain, plus) courses of its messages"""
    out = []
    for h in hours:
        for machine in "12":
            two = [p for p in periods if (p["hour"], p["machine"], p["link_down_up"]) == (h, machine, link)]
            for a, b in zip(two[::2], two[1::2]):
                plain, plus = (a, b) if a["rules"] == "plain" else (b, a)
                out.append([(course(m, machine, plain["node"]), course(m, machine, plus["node"])) for m in messages
                            if m["hour"] == h and m["kind"] == kind and int(a["first_slot"]) <= int(m["slot"]) <= int(a["last_slot"])])
    return out


def verdict(name, ds, x, y):
    share, least = MEASURES[name]
    if len(ds) < 4:
        return ""
    if abs(y - x) < max(share * x, least) or sum(d * (y - x) > 0 for d in ds) < 7 / 8 * len(ds):
        return "no difference shown"
    return "lower with Plus" if y < x else "higher with Plus"


hours = sorted({p["hour"] for p in periods})


def main():
    for kind in ("block", "payload"):
        for link in ("none", "50/25", "25/10"):
            for hs in [[h] for h in hours] + ([["1", "2"]] if {"1", "2"} <= set(hours) else []):
                ps = pairs(kind, link, hs)
                every = [v for p in ps for v in p]
                both = [[v for v in p if v[0]["copies"] and v[1]["copies"]] for p in ps]
                print(f"\n{kind}s, {'no limit' if link == 'none' else link + ' Mbps'}, hour {' and '.join(hs)}: {len(every)} in {len(ps)} periods; "
                      f"without a copy: plain {sum(not a['copies'] for a, _ in every)}, Plus {sum(not b['copies'] for _, b in every)}")
                for name in list(MEASURES) + ["announcements", "peers that announced it before the first copy"]:
                    rows = ps if name == "requests" else both
                    flat = [v for p in rows for v in p]
                    x, y = (st.mean(v[i][name] for v in flat) for i in (0, 1))
                    if name not in MEASURES and not all(any(n["announcements"] for v in p for n in v) for p in rows):
                        continue  # announcements were logged from the second hour on
                    ds = [st.mean(b[name] - a[name] for a, b in p) for p in rows]
                    print(f"  {name:44} plain {x:6.2f}  Plus {y:6.2f}  difference by period {' '.join(f'{d:+.2f}' for d in ds)}"
                          + (f"  {verdict(name, ds, x, y)}" if name in MEASURES else ""))
                for i, name in enumerate(("plain", "Plus")):
                    v = sorted(b[i]["first copy, s"] for p in both for b in p)
                    print(f"  first copy, {name:5}: median {st.median(v):.2f} s, 90 % by {st.quantiles(v, n=10)[-1]:.2f} s, after 3 s: {sum(t > 3 for t in v)} of {len(v)}, "
                          f"pushed: {sum(b[i]['first copy pushed'] for p in both for b in p)} of {len(v)}")
    print("\nall messages, votes included: means over the periods")
    for link in ("none", "50/25", "25/10"):
        for h in hours:
            for rules in ("plain", "plus"):
                p = [p for p in periods if (p["link_down_up"], p["hour"], p["rules"]) == (link, h, rules)]
                print(f"  {link:5}  hour {h}  {rules:5}  " + "  ".join(f"{k} {st.mean(float(q[k]) for q in p):.2f}" for k in (
                    "down_mbps", "up_mbps", "received_mb_a_minute", "requested_ids_a_minute", "cpu_cores")))


def markdown():
    """the two tables on the devnet in RESULTS.md"""
    out = {"live": ["| Link, Mbps | Hour | Node | Blocks | Requests | Copies | Of these, answers | MB | First copy, mean, s | 90 % by, s | After 3 s |", "|" + "---|" * 11],
           "live-periods": ["| Gossipsub-Plus less plain gossipsub, a block | Link, Mbps | " + " | ".join(f"Hour {h}, by period" for h in hours) + " |", "|---|---|" + "---|" * len(hours)]}
    for link in ("50/25", "25/10", "none"):
        for h in hours:
            for i, name in enumerate(("plain", "Gossipsub-Plus")):
                every = [v[i] for p in pairs("block", link, [h]) for v in p]
                both = [v[i] for p in pairs("block", link, [h]) for v in p if v[0]["copies"] and v[1]["copies"]]
                mean = lambda k: f"{st.mean(x[k] for x in both):.2f}"
                first = [x["first copy, s"] for x in both]
                out["live"].append(f"| {link} | {h} | {name} | {len(both)} | {st.mean(x['requests'] for x in every):.2f} | {mean('copies')} | {mean('answers')} | {mean('MB')} | "
                                   f"{mean('first copy, s')} | {st.quantiles(first, n=10)[-1]:.2f} | {sum(t > 3 for t in first)} |")
    for name in ("requests", "answers", "pushed copies", "first copy, s"):
        for link in ("50/25", "25/10"):
            cells = []
            for h in hours:
                ps = pairs("block", link, [h])
                ps = ps if name == "requests" else [[v for v in p if v[0]["copies"] and v[1]["copies"]] for p in ps]
                cells.append(", ".join(f"{st.mean(b[name] - a[name] for a, b in p):+.2f}".replace("-", "−") for p in ps))
            out["live-periods"].append(f"| {name[0].upper() + name[1:]} | {link} | " + " | ".join(cells) + " |")
    return out


def compare(path, tables):
    """compares the tables with those between <!-- live NAME --> and <!-- end NAME --> in a text; "--write" writes them there"""
    text = open(path).read()
    for name, rows in tables.items():
        a, b = f"<!-- {name} -->\n", f"<!-- end {name} -->"
        i = text.index(a) + len(a)
        j = text.index(b, i)
        same = text[i:j] == "\n".join(rows) + "\n"
        if "--write" in sys.argv:
            text = text[:i] + "\n".join(rows) + "\n" + text[j:]
            open(path, "w").write(text)
        print(f"table {name}: " + ("the same" if same else "written" if "--write" in sys.argv else "differs"))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        compare(sys.argv[1], markdown())
    else:
        main()
