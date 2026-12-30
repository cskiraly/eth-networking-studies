"""Prints the figures of the push-pull hours from the data in this folder.

    python3 pushpull.py                    prints everything
    python3 pushpull.py README.md          compares the table of that text with the data; --write writes it

Two home nodes with the same link, compared in the same slots. The neighbours of one push blocks and payloads to it, those of the other announce them, and the two
swap from period to period. A copy counts if it came through gossip. A message is there from its first copy, or from the moment when the client took it into its
chain, if it fetched the message directly from a peer.
Rule for the first two hours together, fixed before them: the node that takes announcements receives fewer copies of blocks in all eight periods, by at least 10 % on
average, and has at most four blocks fewer by 3 s into the slot.
"""
import collections, csv, lzma, os, statistics as st, sys

here = os.path.dirname(os.path.abspath(__file__))


def table(name):
    path = os.path.join(here, name)
    with (lzma.open(path + ".xz", "rt") if os.path.exists(path + ".xz") else open(path)) as f:
        return list(csv.DictReader(f))


messages, seen, arm, counts, transport = table("messages.csv"), collections.defaultdict(list), {}, {}, {}
for e in table("events.csv"):
    seen[e["message"], e["machine"]].append((e["event"], int(e["ms_after_slot_start"]) / 1000, e["peer"]))
for p in table("periods.csv"):
    arm[p["hour"], p["period"], p["neighbours"]] = p["machine"]
    counts[p["hour"], p["period"]] = p["counts"] == "yes"
    transport[p["hour"]] = p["transport"]


def course(m, neighbours):
    """what the home node with these neighbours saw of a message"""
    asked, copies, pushed, requests, first, chain = set(), 0, 0, 0, None, None
    for what, t, peer in seen[m["message"], arm[m["hour"], m["period"], neighbours]]:
        if what == "request":
            asked.add(peer)
            requests += 1
        elif what == "arrival":
            copies, pushed, first = copies + 1, pushed + (peer not in asked), t if first is None else first
        elif what == "in_chain":
            chain = t
    either = min((t for t in (first, chain) if t is not None), default=None)
    return {"copies": copies, "pushed": pushed, "requests": requests, "first": first, "either": either, "MB": copies * int(m["bytes"]) / 1e6}


def rows(kind, hours, neighbours, period=None):
    return [course(m, neighbours) for m in messages if m["kind"] == kind and m["hour"] in hours and counts[m["hour"], m["period"]] and period in (None, m["period"])]


mean = lambda rs, k: st.mean(r[k] for r in rs)
by = lambda rs, k, limit: sum(r[k] is not None and r[k] <= limit for r in rs)
GROUPS = [("two hours over TCP", ["1", "2"]), ("one hour over QUIC, three periods", ["3"])]


def saved(kind, hours):
    """the share of copies saved, by period"""
    out = []
    for h in hours:
        for p in "1234":
            if counts[h, p]:
                a, b = rows(kind, [h], "push", p), rows(kind, [h], "announce", p)
                out.append(1 - mean(b, "copies") / mean(a, "copies"))
    return out


def markdown():
    out = ["| | Copies through gossip | Of these, pushed | Requests | MB | There by 3 s, through gossip | There by 3 s, also counting direct fetches | There by 6 s, the same |", "|" + "---|" * 8]
    for title, hours in GROUPS:
        for kind in ("block", "payload"):
            for neighbours in ("push", "announce"):
                r = rows(kind, hours, neighbours)
                out.append(f"| {title[0].upper() + title[1:]}: {kind}s, neighbours {neighbours} | {mean(r, 'copies'):.2f} | {mean(r, 'pushed'):.2f} | {mean(r, 'requests'):.2f} | {mean(r, 'MB'):.2f} | "
                           f"{by(r, 'first', 3)} of {len(r)} | {by(r, 'either', 3)} | {by(r, 'either', 6)} |")
    return out


def main():
    print("\n".join(markdown()))
    for title, hours in GROUPS:
        for kind in ("block", "payload"):
            s = saved(kind, hours)
            print(f"\n{title}, {kind}s: copies saved by period {', '.join(f'{x:.0%}' for x in s)}; mean {st.mean(s):.0%}")
            for neighbours in ("push", "announce"):
                r = [x for x in rows(kind, hours, neighbours) if x["first"] is not None]
                n = len(rows(kind, hours, neighbours))
                print(f"  neighbours {neighbours:8}: first copy after the slot's start, mean {mean(r, 'first'):.2f} s, median {st.median(x['first'] for x in r):.2f} s; never through gossip {n - len(r)} of {n}")
    s = saved("block", ["1", "2"])
    push, announce = (by(rows("block", ["1", "2"], n), "first", 3) for n in ("push", "announce"))
    ok = len(s) == 8 and min(s) > 0 and st.mean(s) >= .1 and push - announce <= 4
    print(f"\nthe rule for the two hours over TCP: {'holds' if ok else 'does not hold'}")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        main()
    else:
        text, new = open(sys.argv[1]).read(), "\n".join(markdown()) + "\n"
        i, j = text.index("<!-- table -->\n") + 15, text.index("<!-- end table -->")
        print("table: " + ("the same" if text[i:j] == new else "written" if "--write" in sys.argv else "differs"))
        if "--write" in sys.argv:
            open(sys.argv[1], "w").write(text[:i] + new + text[j:])
