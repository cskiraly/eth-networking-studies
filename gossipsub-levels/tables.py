#!/usr/bin/env python3
"""Computes the tables of "Gossipsub-Plus and Gossipsub-PushPull in simulation" from the logs of the runs.

usage: python3 tables.py LOGS                 prints every table
       python3 tables.py LOGS DOCUMENT.md     compares them with the tables in the document, and says which differ
       python3 tables.py LOGS TEXT.md --write writes them into a text, between the lines "<!-- table NAME -->" and "<!-- end NAME -->"

LOGS holds twenty-two folders of Wavetank logs: orbit (PQ-Orbit's slot), pushes (one, two and four pushes), pushesall (the same with push-pull for every message), pusheshome (two and four
pushes with a home proposer), loads (the two other loads), adoption (networks
where only some nodes follow Gossipsub-Plus), home (a home node proposes), every (the two other loads with push-pull for every message),
idontwant (the same at today's sizes, with IDONTWANT for small messages too), window (two request windows with silent peers at today's sizes), ownwait
(Gossipsub-Plus without the publisher's wait, and plain gossipsub with it; the runs to compare them with are in orbit), twelveslots (PQ-Orbit's slot, twelve slots a run:
three orders of requests, and the measured window), measured (the measured window in the two other loads; the runs to compare them with are in loads, every and window), wants
(PQ-Orbit's slot where nodes say whether they want pushes, and where only the publisher pushes; three situations, twelve seeds each), pullwindow (two request windows with push-pull
for every message at today's sizes), flag (PQ-Orbit's slot where only some nodes have push-pull and say that they take announcements; the others run plain gossipsub or Gossipsub-Plus),
whosays (the same beside Gossipsub-Plus, with three choices of who says it), cases (one of these choices with a home proposer and with silent peers), sizes (payloads of
2.03 and 4.05 MB with two request windows, and plain gossipsub at 1 MiB; the other runs at 1 MiB to compare them with are in whosays), sizesmore (4.05 MB at two latencies, with
and without silent peers), sizesagain (three of these runs on another version of the simulator) and links (PQ-Orbit's slot with one queue on each link, with nodes that wait before
they pass on a block or a payload, and with both; the runs to compare them with are in orbit). Tables whose name starts with "text" hold figures
that the document gives in its text only: they are printed, and not compared. What a log ran is read from the settings in its first line, not from its name.

A difference between two variants is the mean of the differences seed by seed, with its 95 % interval (Student's t). Times are in seconds, bytes in MB
(10^6 bytes). Python 3.9 or later, no other packages.
"""
import math
import os
import re
import sys

T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 10: 2.228, 11: 2.201}  # Student's t, two-sided 95 %, by degrees of freedom
CLASSES = {"pools": 100, "vps": 600, "upper": 100, "mid": 100, "home": 100}  # nodes in each link class; "pools" are the operators
COLUMNS = {"pools": 128, "vps": 16, "upper": 8, "mid": 8, "home": 8}  # the columns a node subscribes to
KINDS = {"votes": "Votes", "block": "Block", "payload": "Payload", "columns": "Columns", "ptc": "Payload votes"}
VOTES, PAYLOAD_VOTES, SLOT = 256, 32, 12.0
HOME = ("other", "home")  # the home nodes that aren't cut off


def stop(text):
    sys.exit("STOP: " + text)


# ---------------------------------------------------------------- one log

FLAGS = 10  # a run counts if at most so many of its 100,000 connections lack the flag at each slot's end, and no other check failed
LACKS = re.compile(r"node \d+: knows of a peer that it has the push-pull extension false, the peer has it true$")
CHECKS = re.compile(r"messages of \d+ B sent and \d+ arrivals, want|left at another time than|^SMSG_SG_KINDS: |^SMSG_ORDER_DUMP: |^SMSG_EXPIRE: |^SEGMENT_XC_DUMP: |^K1: \d+ \(node, topic\) pairs|^message \d+: "
                    r"|messages published by the slot's end|deliveries of messages outside the workload|packets between partitions due within a window, \d+ delivered late \(want"
                    r"|: the (?:subnets'|tiers'|tiers' vote) pairs \d+ \(by the cutoff|no pair delivered|dropped at a full subscription buffer|its router is wrong in|uses the push-pull extension"
                    r"|knows of a peer that it has the push-pull extension|still holds the push-pull extension|peer IDs known, want|the kinds have \d+ requests, the class|a topic of no kind|^timeline: "
                    r"|TIMEOUT: message|RPCs over 512 KiB were written whole|streamed reads checked \d+ RPCs, \d+ differ|written in place after they were shared")  # what the simulator's checks say when they fail a run and let it go on


def lacking(path, text):
    """For a run that the simulator failed: at each slot's end, the connections on which a node didn't know that its peer takes announcements. It stops if anything else failed."""
    lines = text.split("\n")
    body = [re.sub(r"^\s*\w+\.go:\d+:\s*", "", x).strip() for x in lines]
    slots, n = [], 0
    for x in body:
        n += bool(LACKS.match(x))
        if m := re.match(r"push-pull extension: (\d+) of (\d+) nodes have it and know it of (\d+) of their (\d+) connections; (\d+) errors$", x):
            if m[1] != m[2] or m[3] != m[4] or int(m[5]) != n:
                stop(f"{path}: {n} connections without the flag, and the report says {x}")
            slots.append(n)
            n = 0
    ends = [x for x in lines if x.startswith("--- FAIL")]
    if (any(CHECKS.search(x) and not LACKS.match(x) for x in body) or any(x.startswith("panic") for x in lines) or not re.search(r"^cell\.sh: exit=1 ", text, re.M)
            or len(ends) != 1 or not ends[0].startswith("--- FAIL: TestSmallMessages (") or len(slots) != 4 or n or not 0 < max(slots) <= FLAGS):
        stop(f"{path}: the simulation failed")
    return slots


class Log:
    def __init__(self, path, flags=False):
        self.path = path
        text = open(path, errors="replace").read()
        self.lacking = [0, 0, 0, 0]
        if "cell.sh: exit=0 " not in text or not re.search(r"^--- PASS", text, re.M):
            if not flags:
                stop(f"{path}: the simulation failed")
            self.lacking = lacking(path, text)
        first = text.split("\n", 1)[0].split(" env: ", 1)[1]
        self.env = dict(re.findall(r"([A-Z][A-Z0-9_]*)=(.*?)(?= [A-Z][A-Z0-9_]*=|$)", first))
        self.seed = int(self.env["SEGMENT_SEED"])
        self.kinds = {k.split()[0]: k for k in self.env["SMSG_BG"].split(";")}
        parts = re.split(r"=== slot (\d+)/\d+:", text)[1:]
        self.slots = {int(parts[i]): re.sub(r"^\s*\w+\.go:\d+:\s*", "", parts[i + 1], flags=re.M) for i in range(0, len(parts), 2)}

    def release(self, kind):
        """When the slot's messages of this kind leave, if they don't wait for anything."""
        return int(re.search(r" at=(\d+)", self.kinds[kind])[1]) / 1000

    @property
    def variant(self):
        e = self.env
        if "SEGMENT_IWANT_DISCIPLINE_MS" not in e:
            return "Plain"
        if "SEGMENT_REQUEST_RULES" not in e:
            return "Anton's rules"
        window = {"all": "measured", "all,topics": "by topic"}.get(e["SEGMENT_REQUEST_RULES"], e["SEGMENT_IWANT_DISCIPLINE_MS"])
        if "SMSG_PP_KINDS" not in e:
            return "Plus " + window
        every = "votes" in e["SMSG_PP_KINDS"]
        usual = "512" if every else "10"
        return ("PP-all " if every else "PP ") + window + ("" if e["SMSG_PP_LIMIT"] == usual else ", limit " + e["SMSG_PP_LIMIT"])

    @property
    def situation(self):
        e = self.env
        if e["SMSG_BYTES"] == "2048":
            return "anton"
        marks = {"silent": "SMSG_SILENT_PCT" in e, "longer": "SEGMENT_LATENCY_SCALE" in e, "missed": "slots=1,5" in e["SMSG_BG"], "home": "proposer:home" in self.kinds["block"]}
        got = [k for k, v in marks.items() if v]
        if got == ["silent", "longer"]:
            return "silent and longer"
        if len(got) > 1:
            stop(f"{self.path}: more than one of {got}")
        return got[0] if got else "typical" if "SMSG_CUTOFF_PCT" in e else "nobody"


def one(pattern, text, what):
    m = re.findall(pattern, text, re.M)
    if len(m) != 1:
        stop(f"{what}: {len(m)} lines, want 1")
    return m[0]


def seconds(token):
    """None if more than 1 % of the nodes never got the message in the slot."""
    return None if token == "censored" else float(token[:-2]) / 1000


# ---------------------------------------------------------------- PQ-Orbit's slot

def median(xs):
    xs = sorted(xs)
    return (xs[(len(xs) - 1) // 2] + xs[len(xs) // 2]) / 2


def p99(xs):
    return sorted(xs)[math.ceil(0.99 * len(xs)) - 1]


def arrivals(log, slot, who, kind):
    """(the release, the arrival at each node of the group): None if it never came, the release at the message's own publisher."""
    text = log.slots[slot]
    rel, row = one(rf"^nodes \[(?:{'cut-off' if who[0] == 'cut' else 'other|all'}) {who[1]}\] {kind}, (released at \d+ ms|not released), [^\n]*?: ([^:\n]*)$", text, f"{log.path}, slot {slot}, {who}, {kind}")
    rel = log.release(kind) if rel == "not released" else int(rel.split()[2]) / 1000
    return rel, [None if x == "x" else rel if x == "p" else int(x) / 1000 for x in row.split()], row.split().count("p")


def in_time(log, slot, who, kind):
    """(node, message) pairs in time, and all of them. The report leaves a node's own messages out; they count here as delivered when they are sent."""
    text, w = log.slots[slot], f"{log.path}, slot {slot}, {who}, {kind}"
    cut = "SMSG_CUTOFF_PCT" in log.env
    nodes = CLASSES[who[1]] // 10 if who[0] == "cut" else CLASSES[who[1]] * (9 if cut else 10) // 10
    name = {"cut": "cut-off", "other": "other|all"}[who[0]]
    if kind == "votes":
        got, block, late, older = map(int, one(rf"^votes from the slot's start, (?:{name}) {who[1]}: \d+ pairs; for the slot's block (\d+) of (\d+) by 5s, for an older one (\d+) of (\d+)", text, w))
        own = nodes * int(one(r"^vote rules: (\d+) votes left on the block's arrival", text, w)) - block  # the group's own votes for the slot's block
        return got + own, nodes * VOTES
    each = {"block": 1, "payload": 1, "columns": COLUMNS[who[1]], "ptc": PAYLOAD_VOTES}[kind]
    line = rf"^(?:cut-off|other) {who[1]}, kind {kind}: [^\n]*?by the cutoff (\d+)/(\d+) " if cut else rf"^kind {kind}, tier {who[1]}: [^\n]*?by the cutoff \(\d+s after the slot's start\) (\d+)/(\d+) "
    if cut:
        line = line.replace("cut-off|other", name.split("|")[0])
    found = re.findall(line, text, re.M)
    got, pairs = map(int, found[0]) if found else (0, 0)
    sent = f"kind {kind} not sent: its publisher didn't have the block" not in text
    if sent and kind in ("payload", "columns"):
        released, _, _ = arrivals(log, slot, HOME, "payload")  # the columns leave with the payload
        sent = released < 6
    return got + (nodes * each - pairs) * sent, nodes * each


def orbit(log):
    """The figures of one run. A run's 99 % time is over the nodes of all slots that are read; its bytes are the mean over the slots."""
    read = [5] if log.situation == "missed" else [2, 3, 4]
    groups = [("cut", c) for c in CLASSES] if "SMSG_CUTOFF_PCT" in log.env else []
    m = {}
    row = lambda s, name, what: one(rf"^nodes \[(?:other|all) home\] {what}([^\n]*)$", log.slots[s], f"{log.path}, slot {s}, {name}")
    m["MB"] = sum(median([int(x) for x in row(s, "link", "link bytes:").split()]) for s in read) / len(read) / 1e6
    for k in KINDS:
        m["MB " + k] = sum(int(row(s, k, rf"{k} bytes received, mean of \d+: ")) / 1e6 for s in read) / len(read)
    for name, who in (("", HOME), ("cutvps ", ("cut", "vps"))) if groups else (("", HOME),):
        for k in ("block", "payload"):
            times, never = [], 0
            for s in read:
                rel, xs, _ = arrivals(log, s, who, k)
                never += xs.count(None)
                times += [(SLOT if x is None else x) - (rel if k == "payload" else 0) for x in xs]
            m[f"{name}{k} p99"], m[f"{name}{k} never"] = p99(times), never
    for name, whos in (("home", [HOME]), ("cut", groups)):
        for k in KINDS if whos else ():
            pairs = [in_time(log, s, w, k) for s in read for w in whos]
            m[f"{name} {k} %"] = 100.0 * sum(a for a, _ in pairs) / sum(b for _, b in pairs)
    return m


def interval(xs):
    n, mean = len(xs), sum(xs) / len(xs)
    h = T975[n - 1] * math.sqrt(sum((x - mean) ** 2 for x in xs) / (n - 1) / n)
    return mean, mean - h, mean + h


# ---------------------------------------------------------------- the tables

minus = lambda text: text.replace("-", "−")
SITS = {"nobody": "Nobody cut off", "typical": "Typical", "silent": "Silent peers", "longer": "Longer latencies", "home": "Home proposer", "missed": "Missed slots"}
NAMES = {"Plain": "Plain gossipsub", "Plus 800": "Gossipsub-Plus", "PP 800": "PushPull for block and payload", "PP-all 800": "PushPull for every message",
         "PP-all 800, limit 10": "PushPull for every message, limit 10"}
MAIN = [("MB", "Received, MB"), ("block p99", "Block p99, s"), ("payload p99", "Payload p99, s")]
CUT = [("cutvps block p99", "Block p99 at cut-off VPS nodes, s"), ("cutvps payload p99", "Payload p99 there, s")]
FOUR = ("Plain", "Plus 800", "PP 800", "PP-all 800")
SEEDS = [1024 * i for i in range(1, 7)]
LOAD_SEEDS = [13312 + 1024 * i for i in range(6)]


def table(head, rows, line="|" + "---|"):
    if any(len(x) != len(head) for x in rows):
        stop(f"a row of {head[0]} has another length")
    rule = "|" + "---|" * len(head) if line == "|---|" else "| " + " | ".join(["---"] * len(head)) + " |"
    return "\n".join(["| " + " | ".join(head) + " |", rule] + ["| " + " | ".join(x) + " |" for x in rows])


class Runs:
    """Figures by (situation, variant, seed)."""

    def __init__(self, figures, seeds):
        self.f, self.seeds = figures, seeds

    def get(self, sit, v):
        try:
            return [self.f[sit, v, s] for s in self.seeds]
        except KeyError as e:
            stop(f"no run of {e}")

    def mean(self, sit, v, name):
        ms = self.get(sit, v)
        mean = f"{sum(x[name] for x in ms) / len(ms):.{2 if name.endswith('p99') else 1}f}"
        never = sum(x[name.replace("p99", "never")] for x in ms) if name.endswith("p99") else 0
        return f"at least {mean} ({never} never)" if never else mean

    def each(self, sit, a, b, name):
        return [x[name] - y[name] for x, y in zip(self.get(sit, a), self.get(sit, b))]

    def diff(self, sit, a, b, name):
        d = 2 if name.endswith("p99") else 1
        return minus("{:+.{d}f} [{:+.{d}f}, {:+.{d}f}]".format(*interval(self.each(sit, a, b, name)), d=d))


SPEEDS = {"pools": "operators (10 Gbps)", "vps": "VPS nodes (500 Mbps)", "upper": "200/100 Mbps nodes", "mid": "100/50 Mbps nodes", "home": "home nodes (50/25 Mbps)"}


def slot_p99(log, classes, kind, start=False):
    """The 99 % time over the nodes of these classes that receive pushes, slots 2 to 4 together. The payload counts from its release, or from the slot's start."""
    times = []
    for s in (2, 3, 4):
        for c in classes:
            rel, xs, _ = arrivals(log, s, ("other", c), kind)
            times += [(SLOT if x is None else x) - (rel if kind == "payload" and not start else 0) for x in xs]
    return p99(times)


def faster_tables(logs):
    """Every class of nodes that receives pushes, in the typical situation."""
    three = ("Plus 800", "PP 800", "PP-all 800")
    f = {(x.variant, x.seed): {(k, c): slot_p99(x, [c], k) for k in ("block", "payload") for c in CLASSES} for x in logs if x.situation == "typical" and x.variant in three}
    if set(f) != {(v, s) for v in three for s in SEEDS}:
        stop("not the 18 runs of the typical situation")
    rows = [[f"{KINDS[k]}, {SPEEDS[c]}"] + [f"{sum(f[v, s][k, c] for s in SEEDS) / 6:.2f}" for v in three] + [signed([f["PP-all 800", s][k, c] - f["Plus 800", s][k, c] for s in SEEDS], 2)]
            for k in ("block", "payload") for c in CLASSES]
    return {"fasternodes": table(["Typical, nodes that receive pushes, p99, s"] + [NAMES[v] for v in three] + ["PushPull for every message less Gossipsub-Plus"], rows)}


MESSAGE = {"block": 587029, "payload": 1048576}  # bytes of PQ-Orbit's block and payload


def arrival_tables(logs):
    """The typical situation: how many copies of the block and the payload a home node receives, and when half, 90 % and 99 % of the nodes have them."""
    runs = {(x.variant, x.seed): x for x in logs if x.situation == "typical" and x.variant in FOUR}
    if set(runs) != {(v, s) for v in FOUR for s in SEEDS}:
        stop("not the 24 runs of the typical situation")
    copies, rows = [], []
    for name, group in (("receive pushes", "other"), ("are cut off", "cut-off")):
        for k, size in MESSAGE.items():
            mean = lambda v: sum(int(one(rf"^nodes \[{group} home\] {k} bytes received, mean of \d+: (\d+)", runs[v, s].slots[n], f"{runs[v, s].path}, slot {n}, {group}, {k}"))
                                 for s in SEEDS for n in (2, 3, 4)) / 18
            copies.append([f"{KINDS[k]}, home nodes that {name}"] + [f"{mean(v) / size:.1f}" for v in FOUR])
    for k in MESSAGE:
        for c, name in (("home", "home nodes"), ("pools", "operators")):
            for share, head in ((0.5, "half"), (0.9, "90 %"), (0.99, "99 %")):
                cells = []
                for v in FOUR:
                    ends = []
                    for s in SEEDS:
                        times = []
                        for n in (2, 3, 4):
                            rel, xs, _ = arrivals(runs[v, s], n, ("other", c), k)
                            times += [(SLOT if x is None else x) - (rel if k == "payload" else 0) for x in xs]
                        ends.append(sorted(times)[math.ceil(share * len(times)) - 1])
                    cells.append(f"{sum(ends) / 6:.2f}")
                rows.append([f"{KINDS[k]}, {head} of the {name} have it after, s"] + cells)
    return {"copies": table(["Typical, copies received per message"] + [NAMES[v] for v in FOUR], copies),
            "quantiles": table(["Typical, nodes that receive pushes"] + [NAMES[v] for v in FOUR], rows)}


def request_tables(logs):
    """The typical situation: how many nodes request the block and the payload, how many requests are repeated, and what the median operator sends."""
    three = ("Plus 800", "PP 800", "PP-all 800")
    runs = {(x.variant, x.seed): x for x in logs if x.situation == "typical" and x.variant in three}
    if set(runs) != {(v, s) for v in three for s in SEEDS}:
        stop("not the 18 runs of the typical situation")

    def count(v, group, who, kind):
        """(first requests, repeated ones) per 100 nodes and message."""
        every = again = 0
        for s in SEEDS:
            for n in (2, 3, 4):
                line = one(rf"^requests by kind \[{group} {who}\] in the slot: ([^\n]*)$", runs[v, s].slots[n], f"{runs[v, s].path}, slot {n}, {group} {who}, requests")
                a, b = map(int, one(rf"\b{kind} (\d+) requests, (\d+) asked again", line, f"{runs[v, s].path}, slot {n}, {group} {who}, {kind}"))
                every, again = every + a, again + b
        nodes = 18 * CLASSES[who] * (1 if group == "cut-off" else 9) / 10
        return 100 * (every - again) / nodes, 100 * again / nodes

    rows = []
    for group, who, name in (("other", "pools", "Operators"), ("other", "home", "Home nodes"), ("cut-off", "home", "Cut-off home nodes")):
        for k in MESSAGE:
            got = [count(v, group, who, k) for v in three]
            rows.append([f"{name}: request the {k}, of 100"] + [f"{x:.0f}" for x, _ in got])
            rows.append([f"{name}: repeated requests for the {k}, per 100"] + [f"{y:.0f}" for _, y in got])
    sent = lambda v: sum(int(one(r"^upload \[pools 100\] median KB: all (\d+) =", runs[v, s].slots[n], f"{runs[v, s].path}, slot {n}, upload")) for s in SEEDS for n in (2, 3, 4)) / 18e3
    rows.append(["Sent by the median operator in a slot, MB"] + [f"{sent(v):.1f}" for v in three])
    return {"requests": table(["Typical"] + [NAMES[v] for v in three], rows)}


def orbit_tables(logs, recommended):
    runs = Runs({(x.situation, x.variant, x.seed): orbit(x) for x in logs if x.situation != "anton"}, SEEDS)

    def against(a, b, sits, extra=()):
        return table(["Situation", "Home nodes", NAMES[b], NAMES[a], "Difference"],
                     [[SITS[s], h, runs.mean(s, b, n), runs.mean(s, a, n), runs.diff(s, a, b, n)] for s in sits for n, h in [*MAIN, *extra]])

    out, both = {}, ("nobody", "typical")
    out["summary"] = table(["Home nodes"] + [f"{SITS[s]}: {h[0].lower() + h[1:]}" for s in both for _, h in MAIN],
                           [[NAMES[v]] + [runs.mean(s, v, n) for s in both for n, _ in MAIN] for v in ("Plain", "Plus 800", recommended)])
    out["plus"] = against("Plus 800", "Plain", both)
    out["delivery"] = table(["Arrived in time, %"] + [f"{w}: {k.lower()}" for w in ("home", "cut off") for k in KINDS.values()],
                            [[NAMES[v]] + [runs.mean("typical", v, f"{w} {k} %") for w in ("home", "cut") for k in KINDS] for v in FOUR])
    out["window"] = table(["Situation", "Window"] + [h for _, h in MAIN + CUT], [[SITS[s], label] + [runs.mean(s, v, n) for n, _ in MAIN + CUT] for s in ("typical", "silent", "longer")
                                                                                for v, label in (("Plus 200", "200 ms"), ("Plus 800", "800 ms"), ("Plus measured", "measured"))])
    out["pushpull"] = against("PP 800", "Plus 800", both)
    out["recommended"] = against(recommended, "Plus 800", both)
    out["kinds"] = table(["Typical, MB a home node receives in a slot"] + [NAMES[v] for v in FOUR],
                         [[h] + [runs.mean("typical", v, "MB " + k) for v in FOUR] for k, h in KINDS.items()] + [["Whole link, median node"] + [runs.mean("typical", v, "MB") for v in FOUR]])
    out["coverage"] = against("PP-all 800", "PP 800", ("typical", "silent"), [("home votes %", "Votes by 5 s, %"), ("cut votes %", "Votes by 5 s at cut-off nodes, %")])
    heads = [("MB votes", "Votes, MB"), ("MB columns", "Columns, MB"), ("MB", "Whole link, MB"), ("home votes %", "Votes by 5 s, %")]
    out["limit"] = table(["Typical, home nodes", "Limit"] + [h for _, h in heads],
                         [[NAMES[a], lim] + [runs.mean("typical", v, n) for n, _ in heads] for a, lim, v in (
                             ("PP 800", "10", "PP 800"), ("PP 800", "512", "PP 800, limit 512"), ("PP-all 800", "10", "PP-all 800, limit 10"), ("PP-all 800", "512", "PP-all 800"))])
    out["prices"] = table(["Situation", "Protocol"] + [h for _, h in MAIN + CUT],
                          [[SITS[s], NAMES[v]] + ["–" if s == "nobody" and n.startswith("cut") else runs.mean(s, v, n) for n, _ in MAIN + CUT]
                           for s in ("nobody", "typical", "silent", "home", "missed") for v in FOUR if (s, v) != ("silent", "Plain")])
    rows = []

    def six(sit, a, b, what):
        for n, h in what:
            rows.append([SITS[sit], f"{NAMES[a]} less {'plain gossipsub' if b == 'Plain' else NAMES[b]}", h, minus(" ".join(f"{x:+.{2 if n.endswith('p99') else 1}f}" for x in runs.each(sit, a, b, n)))])

    shares = [(f"{w} {k} %", f"{h} in time, {'home' if w == 'home' else 'cut-off'} nodes, points") for w in ("home", "cut") for k, h in (("block", "Block"), ("payload", "Payload"), ("columns", "Columns"), ("votes", "Votes"), ("ptc", "Payload votes"))]
    for a, b in (("Plus 800", "Plain"), ("PP 800", "Plus 800")):
        for s in both:
            six(s, a, b, MAIN)
    for s in ("typical", "silent"):
        six(s, "PP-all 800", "PP 800", MAIN + shares)
    six("typical", "PP-all 800", "PP-all 800, limit 10", MAIN[:1] + [x for x in shares if x[0] == "home votes %"])
    for s in both if recommended != "PP 800" else ():
        six(s, recommended, "Plus 800", MAIN)
    x, y = ([m["MB votes"] for m in runs.get("typical", v)] for v in ("PP-all 800", "PP-all 800, limit 10"))
    rows.append([SITS["typical"], "PushPull for every message less half of PushPull for every message, limit 10", "Votes, MB", minus(" ".join(f"{p - q / 2:+.2f}" for p, q in zip(x, y)))])
    out["seeds"] = table(["Situation", "Comparison", "Figure", "Six seeds"], rows)
    out["anton"] = anton([x for x in logs if x.situation == "anton"])
    out.update({**faster_tables(logs), **arrival_tables(logs), **request_tables(logs)})
    return out


def anton(logs):
    def spread(xs, d, unit):
        known = [x for x in xs if x is not None]
        if len(known) == len(xs):
            return f"{sum(xs) / len(xs):.{d}f} {unit} ({min(xs):.{d}f} to {max(xs):.{d}f})"
        return f"not in the slot in {len(xs) - len(known)} of {len(xs)} runs" + (f", otherwise {min(known):.{d}f} to {max(known):.{d}f} {unit}" if known else "")

    rows = [["Anton's simulator, one run", "24.2 MB", "3.54 s", "1.71 s"]]
    for v, what in (("Anton's rules", "Ours, Anton's request rules, three seeds"), ("Plus 800", "Ours, Gossipsub-Plus with 800 ms, three seeds")):
        mine = sorted((x for x in logs if x.variant == v), key=lambda x: x.seed)
        if [x.seed for x in mine] != SEEDS[:3]:
            stop(f"Anton's setup, {v}: seeds {[x.seed for x in mine]}")
        got = []
        for x in mine:
            link = [int(q) for q in one(r"^nodes \[(?:other|all) home\] link bytes:([^\n]*)$", x.slots[2], x.path + ", link").split()]
            got.append((sum(link) / len(link) / 1e6, *(seconds(one(rf"^kind {k}, tier home: [^\n]*?p99 (\S+) max ", x.slots[2], f"{x.path}, {k}")) for k in ("block", "payload"))))
        rows.append([what] + [spread([q[i] for q in got], d, u) for i, d, u in ((0, 1, "MB"), (1, 2, "s"), (2, 2, "s"))])
    return table(["Second slot, home nodes", "Received per slot, mean", "Block p99", "Payload chunk p99, from release"], rows)


def four_pushes(runs, seeds, rows):
    """Two and four pushes side by side; runs: figures by (pushes, seed)."""
    return table(["Push-pull for every message", "2 peers", "4 peers", "4 peers less 2"],
                 [[text] + [f"{sum(runs[r, s][k] for s in seeds) / len(seeds):.{d}f}" for r in (2, 4)] + [signed([runs[4, s][k] - runs[2, s][k] for s in seeds], d)] for k, text, d in rows])


def median_mb(log, who):
    return sum(median([int(x) for x in one(rf"^nodes \[other {who}\] link bytes:([^\n]*)$", log.slots[s], f"{log.path}, slot {s}, {who}, link").split()]) for s in (2, 3, 4)) / 3e6


def pushes_faster(logs):
    out = {}
    for c, name in (("vps", "VPS nodes"), ("pools", "operators")):
        f = {(int(x.env["SMSG_PP_R"]), x.seed): {**{k: slot_p99(x, [c], k) for k in ("block", "payload")}, "MB": median_mb(x, c)} for x in logs if x.situation == "typical"}
        out[f"text four pushes, {name}"] = four_pushes(f, SEEDS, [("block", f"Block p99, {name} that receive pushes, s", 2), ("payload", "Payload p99, the same nodes, s", 2), ("MB", "Received, the same nodes, MB", 1)])
    return out


def pusheshome_tables(logs):
    f = {(int(x.env["SMSG_PP_R"]), x.seed): {"block": slot_p99(x, ["pools"], "block"), "votes": orbit(x)["home votes %"], "MB": median_mb(x, "home")}
         for x in logs if x.variant == "PP-all 800" and x.situation == "home"}
    if set(f) != {(r, s) for r in (2, 4) for s in HOME_SEEDS}:
        stop("not the 24 runs with two and four pushes and a home proposer")
    return {"text four pushes, home proposer": four_pushes(f, HOME_SEEDS, [("block", "Block p99, operators that receive pushes, s", 2), ("votes", "Votes for the block that home nodes have by 5 s, %", 2), ("MB", "Received, home nodes, MB", 1)])}


def pushes_tables(logs, part="pushes"):
    if {len(x.env["SMSG_PP_KINDS"].split(",")) for x in logs} != {{"pushes": 2, "pushesall": 5}[part]}:
        stop(f"{part}: runs of the other kind of push-pull among them")
    runs = Runs({(x.situation, int(x.env["SMSG_PP_R"]), x.seed): orbit(x) for x in logs}, SEEDS)
    heads = MAIN + CUT
    peers = lambda r: f"{r} peer" + "s" * (r > 1)
    sits = ("typical", "silent")
    return {part: table(["Situation", "Pushed to"] + [h for _, h in heads], [[SITS[s], peers(r)] + [runs.mean(s, r, n) for n, _ in heads] for s in sits for r in (1, 2, 4)]),
            part + "diff": table(["Situation", "Comparison"] + [h for _, h in heads], [[SITS[s], f"{peers(r)} less 2"] + [runs.diff(s, r, 2, n) for n, _ in heads] for s in sits for r in (1, 4)])}


# ---------------------------------------------------------------- the two other loads

LOADS = {"2548": "Many large votes", "240": "Today's sizes"}
LOAD_NAMES = {"Plain": "Plain gossipsub", "Plus 200": "Gossipsub-Plus, 200 ms", "Plus 800": "Gossipsub-Plus", "PP 800": "PushPull for block and payload"}
LOAD_RUNS = {"2548": ("Plain", "Plus 800", "PP 800"), "240": ("Plain", "Plus 200", "Plus 800", "PP 800")}
LOAD_PAIRS = {"2548": [("Plus 800", "Plain"), ("PP 800", "Plus 800")], "240": [("Plus 200", "Plain"), ("Plus 800", "Plain"), ("Plus 800", "Plus 200"), ("PP 800", "Plus 800")]}
LATE = ("block", "payload", "cut block", "cut payload")  # the figures that are times
LOAD_HEADS = [("MB", "Received, all home nodes, MB"), ("block", "Block p99, all nodes not cut off, s"), ("payload", "Payload p99, the same nodes, s"), ("cut block", "Block p99, cut-off VPS nodes, s"), ("cut payload", "Payload p99, cut-off VPS nodes, s")]


def load(log):
    """The median home node's link, the slowest of the three slots for all nodes that aren't cut off, and the mean of the slots for the cut-off VPS nodes."""
    m, end = {}, {"block": 12.0, "payload": 11.0}  # a time beyond the slot's end counts as the slot's end
    slots = [(s, log.slots[s]) for s in (2, 3, 4)]
    m["MB"] = sum(int(one(r"^bytes \[home \d+\] per node p50/p99: [^\n]*?link (\d+)/", t, f"{log.path}, slot {s}, link")) / 1e6 for s, t in slots) / 3
    for k in end:
        get = lambda group: [seconds(one(rf"^{group}, kind {k}: \d+ pairs; from release p50 \S+ p90 \S+ p99 (\S+) ", t, f"{log.path}, slot {s}, {group}, {k}")) for s, t in slots]
        times, cut = get("other nodes"), get("cut-off vps")
        if None in cut:
            stop(f"{log.path}: more than 1 % of the cut-off VPS nodes never got the {k}")
        m[k], m[k + " late"], m["cut " + k] = max(end[k] if x is None else x for x in times), None in times, sum(cut) / 3
    return m


def loads_tables(logs):
    f = {(x.env["SMSG_BYTES"], x.variant, x.seed): load(x) for x in logs}

    def mean(l, v, n):
        ms = [f[l, v, s] for s in LOAD_SEEDS]
        return ("at least " if any(m.get(n + " late") for m in ms) else "") + f"{sum(m[n] for m in ms) / 6:.{1 if n == 'MB' else 2}f}"

    def diff(l, a, b, n):
        return minus("{:+.{d}f} [{:+.{d}f}, {:+.{d}f}]".format(*interval([f[l, a, s][n] - f[l, b, s][n] for s in LOAD_SEEDS]), d=1 if n == "MB" else 2))

    return {"loads": table(["Load", "Protocol"] + [h for _, h in LOAD_HEADS], [[LOADS[l], LOAD_NAMES[v]] + [mean(l, v, n) for n, _ in LOAD_HEADS] for l in LOADS for v in LOAD_RUNS[l]], ""),
            "loadsdiff": table(["Load", "Comparison"] + [h for _, h in LOAD_HEADS[:3]],
                               [[LOADS[l], f"{LOAD_NAMES[a]} less {'plain gossipsub' if b == 'Plain' else LOAD_NAMES[b]}"] + [diff(l, a, b, n) for n, _ in LOAD_HEADS[:3]] for l in LOADS for a, b in LOAD_PAIRS[l]], "")}


# ---------------------------------------------------------------- what push-pull for every message costs, and the other loads with it

HOME_SEEDS = [31744 + 1024 * i for i in range(12)]
EVERY_SEEDS = LOAD_SEEDS


def signed(xs, d):
    return minus("{:+.{d}f} [{:+.{d}f}, {:+.{d}f}]".format(*interval(xs), d=d))


def home_tables(logs):
    """A home proposer, twelve seeds. Beside the figures of the PQ-Orbit tables: the time by which 90 % of the 100 cut-off nodes have the block, over three slots."""
    f = {}
    for x in logs:
        m = orbit(x)
        if x.situation != "home" or (x.variant, x.seed) in f or m["block never"] or m["payload never"]:
            stop(f"{x.path}: not a home proposer, twice, or a home node without the block or the payload")
        times = [SLOT if v is None else v for s in (2, 3, 4) for c in CLASSES for v in arrivals(x, s, ("cut", c), "block")[1]]
        f[x.variant, x.seed] = {**m, "cut block p90": sorted(times)[math.ceil(0.9 * len(times)) - 1], "payload start": slot_p99(x, ["home"], "payload", start=True)}
    three = ("Plus 800", "PP 800", "PP-all 800")
    if set(f) != {(v, s) for v in three for s in HOME_SEEDS}:
        stop("not the 36 runs with a home proposer")
    rows = [("home votes %", "Of the slot's 256 votes, those for its block that home nodes have by 5 s, %", 1), ("cut block p90", "Block p90 over all cut-off nodes, s", 2), ("MB", "Received, MB", 1),
            ("block p99", "Block p99, s", 2), ("payload p99", "Payload p99, s", 2), ("payload start", "Payload p99 from the slot's start, s", 2)]
    by3 = lambda v, c: 100 * sum(y is not None and y <= 3 for x in logs if x.variant == v for s in (2, 3, 4) for y in arrivals(x, s, ("other", c), "block")[1]) / (12 * 3 * CLASSES[c] * 9 // 10)
    cast = lambda v: sum(wait_figures(x)["cast"] for x in logs if x.variant == v) / 12
    three_s = [[f"Block by 3 s at {n} that receive pushes, %"] + [f"{by3(v, c):.1f}" for v in three] for c, n in (("home", "home nodes"), ("pools", "operators"))]
    three_s.append(["Votes for an older block, % of the slot's 256 votes"] + [f"{100 - cast(v):.1f}" for v in three])
    return {"homeby3s": table(["Home proposer"] + [NAMES[v] for v in three], three_s, ""),
            "homecost": table(["Home proposer"] + [NAMES[v] for v in three] + [f"{NAMES[v]} less Gossipsub-Plus" for v in three[1:]],
                              [[text] + [f"{sum(f[v, s][n] for s in HOME_SEEDS) / 12:.{d}f}" for v in three]
                               + [signed([f[v, s][n] - f["Plus 800", s][n] for s in HOME_SEEDS], d) for v in three[1:]] for n, text, d in rows], "")}


def pair_table(f, loads, old, new, names):
    rows = []
    for l, text in loads:
        for n, head in LOAD_HEADS:
            d = 1 if n == "MB" else 2
            both = {v: [f[l, v, s] for s in EVERY_SEEDS] for v in (old, new)}
            mean = lambda v: ("at least " if any(m.get(n + " late") for m in both[v]) else "") + f"{sum(m[n] for m in both[v]) / 6:.{d}f}"
            rows.append([text, head, mean(old), mean(new), signed([a[n] - b[n] for a, b in zip(both[new], both[old])], d)])
    return table(["Load", "Figure", *names, "Difference"], rows, "")


BOTH = ["PushPull for block and payload", "PushPull for every message"]


def every_tables(logs):
    f = {(x.env["SMSG_BYTES"], x.variant, x.seed): load(x) for x in logs}
    if len(f) != 24:
        stop("not 24 different runs")
    if any("SEGMENT_IDONTWANT_THRESHOLD" in x.env for x in logs):
        stop("a run with another size for IDONTWANT among them")
    return {"every": pair_table(f, [("2548", LOADS["2548"]), ("240", "Today's sizes, no `IDONTWANT` below 1 KiB")], "PP 800", "PP-all 800", BOTH)}


def idontwant_tables(logs):
    f = {(x.env["SMSG_BYTES"], x.variant, x.seed): load(x) for x in logs}
    if len(f) != 12 or {(x.variant, x.env.get("SEGMENT_IDONTWANT_THRESHOLD")) for x in logs} != {("PP 800", None), ("PP-all 800", "100")}:
        stop("not 12 different runs, or another size for IDONTWANT")
    return {"idontwant": pair_table(f, [("240", LOADS["240"])], "PP 800", "PP-all 800", BOTH)}


def window_tables(logs):
    f = {(x.env["SMSG_BYTES"], x.variant, x.seed): load(x) for x in logs if x.env.get("SMSG_SILENT_PCT") == "10"}
    if len(f) != 12:
        stop("not 12 different runs with silent peers")
    return {"silentwindow": pair_table(f, [("240", "Today's sizes, silent peers")], "Plus 200", "Plus 800", ["Gossipsub-Plus, 200 ms", "Gossipsub-Plus, 800 ms"])}


# ---------------------------------------------------------------- the measured window in the other loads

def held_votes(log):
    """Of the votes in the aggregates that were sent, the share that the home nodes that aren't cut off hold by the slot's end, in %: the mean of the three slots."""
    got = [one(r"^other home, votes in kind aggregates: [^\n]*?; by the cutoff (\d+)/(\d+) ", log.slots[s], f"{log.path}, slot {s}, votes in aggregates") for s in (2, 3, 4)]
    return sum(100 * int(a) / int(b) for a, b in got) / 3


MEASURED = [("2548", False, "Plus", ("800",)), ("2548", False, "PP-all", ("800",)), ("240", False, "Plus", ("200", "800")), ("240", False, "PP-all", ("800",)), ("240", True, "Plus", ("200", "800"))]
MEASURED_NAMES = {"Plus": "Gossipsub-Plus", "PP-all": "PushPull for every message"}


def measured_tables(logs, before):
    """The measured window less a constant one, on the same seeds. The constants' runs are those of the groups loads, every and window."""
    key = lambda x: (x.env["SMSG_BYTES"], "SMSG_SILENT_PCT" in x.env, x.variant, x.seed)
    figures = lambda x: {**load(x), **({"votes": held_votes(x)} if x.env["SMSG_BYTES"] == "2548" else {})}
    f, g = {key(x): figures(x) for x in logs}, {}
    if set(f) != {(l, silent, v + " measured", s) for l, silent, v, _ in MEASURED for s in LOAD_SEEDS}:
        stop("not the 30 runs with the measured window")
    for x in before:
        if "SEGMENT_IDONTWANT_THRESHOLD" not in x.env and x.variant in {f"{v} {w}" for _, _, v, ws in MEASURED for w in ws}:
            if key(x) in g:
                stop(f"{x.path}: a second run with these settings")
            g[key(x)] = figures(x)
    rows = {"measuredloads": [], "textmeasured": []}
    for l, silent, v, windows in MEASURED:
        for w in windows:
            for n, head in LOAD_HEADS + ([("votes", "Votes in aggregates that home nodes not cut off have by 12 s, %")] if l == "2548" else []):
                d = 2 if n in LATE else 1
                a, b = ([h[l, silent, f"{v} {x}", s] for s in LOAD_SEEDS] for h, x in ((f, "measured"), (g, w)))
                if any(m.get(n + " late") for m in a + b):
                    stop(f"{l}, {v}: a p99 time beyond the slot's end")
                mean = lambda ms: f"{sum(m[n] for m in ms) / 6:.{d}f}"
                name = [MEASURED_NAMES[v]] if l == "2548" else [LOADS[l] + (", silent peers" if silent else ""), MEASURED_NAMES[v], w + " ms"]
                rows["measuredloads" if l == "2548" else "textmeasured"].append(name + [head, mean(b), mean(a), signed([x[n] - y[n] for x, y in zip(a, b)], d)])
    return {"measuredloads": table(["Many large votes", "Figure", "800 ms", "Measured", "Difference"], rows["measuredloads"], ""),
            "textmeasured": table(["Load", "Protocol", "Constant", "Figure", "With it", "Measured", "Difference"], rows["textmeasured"], "")}


# ---------------------------------------------------------------- the publisher's wait

def wait_figures(log):
    """Times over all nodes that receive pushes, the votes for the slot's block, and what its proposer wrote as answers to requests."""
    cast, answers = 0, 0
    for s in (2, 3, 4):
        text, w = log.slots[s], f"{log.path}, slot {s}"
        cast += int(one(r"^vote rules: (\d+) votes left on the block's arrival", text, w))
        who = re.findall(r"^proposer node \d+ \((\w+)\): pushed \d+ B in \d+ frames, answered (\d+) B", text, re.M)
        if not who or who[0][0] != ("home" if log.situation == "home" else "pools"):
            stop(f"{w}: the block's proposer")
        answers += int(who[0][1])
    return {"block": slot_p99(log, CLASSES, "block"), "payload": slot_p99(log, CLASSES, "payload", start=log.situation == "home"), "cast": 100 * cast / 3 / VOTES,
            "home votes": orbit(log)["home votes %"], "answers": answers / 3e6}


def ownwait_tables(logs, before):
    """Gossipsub-Plus without the wait, beside the runs with it. Then the votes with plain gossipsub, with and without the wait."""
    has = lambda x: "SEGMENT_GOSSIP_OWN_WAIT" in x.env
    kinds = sorted((x.variant, has(x), x.situation, x.seed) for x in logs)
    if kinds != sorted([("Plus 800", False, sit, s) for sit in ("home", "typical") for s in SEEDS] + [("Plain", True, "home", s) for s in SEEDS]):
        stop("not the 18 runs on the publisher's wait")
    f = {(has(x), x.situation, x.seed): wait_figures(x) for x in logs + before if x.variant == "Plus 800" and x.situation in ("home", "typical")}
    rows = []
    for sit, name, figures in (("home", "50/25 Mbps", [("block", "Block p99, s", 2), ("payload", "Payload p99 from the slot's start, s", 2), ("cast", "Votes cast for the block, %", 1),
                                                       ("home votes", "Votes by 5 s at home nodes, %", 1), ("answers", "The proposer's answers, MB", 1)]),
                               ("typical", "10 Gbps", [("block", "Block p99, s", 2), ("payload", "Payload p99 from its release at 1 s, s", 2), ("answers", "The proposer's answers, MB", 1)])):
        for k, text, d in figures:
            less = [f[True, sit, s][k] - f[False, sit, s][k] for s in SEEDS]
            shares = f"{sum(less) / 6:+.{d}f} ({min(less):.{d}f} to {max(less):.{d}f} over the six networks)"  # a share near 0 or 100 % has no useful t interval
            rows.append([name, text] + [f"{sum(f[w, sit, s][k] for s in SEEDS) / 6:.{d}f}" for w in (False, True)] + [shares if "otes" in text else signed(less, d)])
    plain = {(has(x), x.seed): wait_figures(x) for x in logs + before if x.variant == "Plain" and x.situation == "home"}
    cast = lambda w, k: [plain[w, s][k] for s in SEEDS]
    more = [[text] + [f"{sum(cast(w, k)) / 6:.1f} ({min(cast(w, k)):.0f} to {max(cast(w, k)):.0f})" for w in (False, True)] + [signed([a - b for a, b in zip(cast(True, k), cast(False, k))], 0)]
            for k, text in (("cast", "Votes cast for the block, %"), ("home votes", "Votes by 5 s at home nodes, %"))]
    return {"ownwait": table(["Proposer", "Figure", "Without the wait", "With it", "Difference"], rows),
            "plainwait": table(["Plain gossipsub, home proposer", "Without the wait", "With it", "Difference"], more)}


# ---------------------------------------------------------------- twelve slots: whom to ask next, and the measured window after the first slots

ORDERS = {"random": "Any peer", "last": "Not one that just failed", "soonest": "Soonest expected answer"}


def by_slot(log):
    """For each of the twelve slots: both p99 times over all 1,000 nodes, and what the median home node that receives pushes receives."""
    if sorted(log.slots) != list(range(1, 13)) or log.situation != "typical":
        stop(f"{log.path}: not twelve slots of the typical situation")
    m = {}
    for s in log.slots:
        for k in ("block", "payload"):
            times = []
            for who in ((g, c) for g in ("other", "cut") for c in CLASSES):
                rel, xs, _ = arrivals(log, s, who, k)
                times += [(SLOT if x is None else x) - (rel if k == "payload" else 0) for x in xs]
            if len(times) != 1000:
                stop(f"{log.path}, slot {s}, {k}: {len(times)} nodes")
            m[k, s] = p99(times)
        m["MB", s] = median([int(x) for x in one(r"^nodes \[other home\] link bytes:([^\n]*)$", log.slots[s], f"{log.path}, slot {s}, link").split()]) / 1e6
    return m


def twelveslots_tables(logs):
    f = {(x.variant, x.env["SEGMENT_ASK_ORDER"], x.env.get("SMSG_FAILING", ""), x.seed): by_slot(x) for x in logs}
    twelve, late, last = [1024 * i for i in range(1, 13)], range(5, 13), range(9, 13)
    want = {("PP-all 800", o, x, s) for o in ORDERS for x in ("", "20:50") for s in twelve} | {(v, "last", "", s) for v in ("PP-all measured", "PP-all by topic", "Plus 800", "Plus measured", "Plus by topic") for s in SEEDS}
    if set(f) != want:
        stop("not the 102 runs of twelve slots")
    mean = lambda key, n, slots: sum(f[key][n, s] for s in slots) / len(slots)
    rows, figures = [], (("payload", "Payload p99, all nodes, s", 2), ("block", "Block p99, all nodes, s", 2), ("MB", "Received, home nodes, MB", 1))
    for x, sit in (("20:50", "One node in five leaves half of the requests unanswered"), ("", "Every peer answers")):
        for n, head, d in figures:
            v = {o: [mean(("PP-all 800", o, x, s), n, late) for s in twelve] for o in ORDERS}
            less = lambda o: signed([a - b for a, b in zip(v["soonest"], v[o])], d)
            rows.append([sit, head] + [f"{sum(v[o]) / 12:.{d}f}" for o in ORDERS] + [less("random"), less("last")])
    out = {"asknext": table(["Situation", "Slots 5 to 12", *ORDERS.values(), "Soonest less any peer", "Soonest less the second"], rows)}

    def extra(window):
        rows, times = [], []
        for p, name in (("Plus", "Gossipsub-Plus"), ("PP-all", "PushPull for every message")):
            less = lambda n, slots: [mean((f"{p} {window}", "last", "", s), n, slots) - mean((f"{p} 800", "last", "", s), n, slots) for s in SEEDS]
            rows.append([name] + [minus(f"{sum(less('MB', x)) / 6:+.1f}") for x in ([1], [2], [3], [4], range(5, 9))] + [signed(less(n, last), d) for n, d in (("MB", 1), ("block", 2), ("payload", 2))])
        return table([f"{'Measured' if window == 'measured' else 'Measured by topic'} less 800 ms", "Slot 1, MB", "Slot 2", "Slot 3", "Slot 4", "Slots 5 to 8", "Slots 9 to 12, MB", "Block p99, all nodes, slots 9 to 12, s", "Payload p99, the same, s"], rows)

    out["windowslots"], out["text measured by topic"] = extra("measured"), extra("by topic")
    return out


# ---------------------------------------------------------------- networks where only some nodes follow Gossipsub-Plus

def adoption(log):
    """For the two groups of a network: whole messages received by the median node of each class, and the mean delays with the messages that never came."""
    m = {}
    for s in (2, 3, 4):
        t = log.slots[s]
        if one(r"^adopting nodes: (\d+) of (\d+) routers read, (\d+) of them not as picked", t, f"{log.path}, slot {s}, routers") != ("1000", "1000", "0"):
            stop(f"{log.path}, slot {s}: not every router runs what was picked for it")
        for who in ("adopting", "unchanged"):
            for c in CLASSES:
                m.setdefault((who, "MB", c), []).append(int(one(rf"^{who} {c}, bytes a node over \d+ nodes: data received p50/p99 (\d+)/", t, f"{log.path}, slot {s}, {who} {c}, bytes")) / 1e6)
            for g in ("home", "cut-off"):
                for k in ("block", "payload"):
                    pairs, got, ms = one(rf"^{who} {g}, kind {k}: (\d+) pairs; [^\n]*mean of the (\d+) delivered (none|[\d.]+ms)", t, f"{log.path}, slot {s}, {who} {g}, {k}")
                    m.setdefault((who, g, k), []).append(0.0 if ms == "none" else float(ms[:-2]))
                    m[g, k, "missing"] = m.get((g, k, "missing"), 0) + int(pairs) - int(got)
    return {k: sum(v) / 3 if isinstance(v, list) else v for k, v in m.items()}


def adoption_tables(logs):
    f = {(x.env["SMSG_BYTES"], "SMSG_SILENT_PCT" in x.env, x.seed): adoption(x) for x in logs}
    head = ["Slot", "Situation", "Whole messages received, others, MB", "Followers less others, MB", "%", "Block, mean delay, ms", "Payload, mean delay, ms", "Without pushes: block, ms", "Without pushes: payload, ms"]
    rows = []
    for size, name, seeds in (("2408", "PQ-Orbit", SEEDS), ("240", "Today's sizes", LOAD_SEEDS)):
        for silent in (False, True):
            ms = [f[size, silent, s] for s in seeds]
            others, less = sum(m["unchanged", "MB", "home"] for m in ms) / 6, [m["adopting", "MB", "home"] - m["unchanged", "MB", "home"] for m in ms]
            row = [name, "Silent peers" if silent else "Typical", f"{others:.1f}", "{:+.1f} [{:+.1f}, {:+.1f}]".format(*interval(less)), f"{100 * sum(less) / 6 / others:+.0f}"]
            for g in ("home", "cut-off"):
                for k in ("block", "payload"):  # a mean delay leaves out what never came, so a seed in which a message is missing doesn't count
                    d = [m["adopting", g, k] - m["unchanged", g, k] for m in ms if not m[g, k, "missing"]]
                    row.append(f"not compared: only {len(d)} seeds without a missing message" if len(d) < 4 else "{:+.0f} [{:+.0f}, {:+.0f}]".format(*interval(d)) + (f" ({len(d)} seeds)" if len(d) < 6 else ""))
            rows.append(row[:3] + [minus(x) for x in row[3:]])
    cases = [(size, silent, seeds, f"{name}, {'silent peers' if silent else 'typical'}") for size, name, seeds in (("2408", "PQ-Orbit", SEEDS), ("240", "Today's sizes", LOAD_SEEDS)) for silent in (False, True)]
    links = {"home": "50/25 Mbps, home nodes", "mid": "100/50 Mbps", "upper": "200/100 Mbps", "vps": "500/500 Mbps", "pools": "10/10 Gbps"}
    each = [[links[c]] + [signed([f[size, silent, s]["adopting", "MB", c] - f[size, silent, s]["unchanged", "MB", c] for s in seeds], 1) for size, silent, seeds, _ in cases] for c in links]
    return {"adoption": table(head, rows, ""), "classes": table(["Followers less others, MB"] + [x[3] for x in cases], each, "")}


# ---------------------------------------------------------------- nodes that say whether they want pushes

ASKING = {"Plus": "Gossipsub-Plus", "PP": "PushPull for every message", "every": "All push to those who ask", "fast": "Fast nodes push to those who ask", "besides": "The same on top of two pushes",
          "publisher": "Only the publisher pushes"}
ASKED = ("every", "fast", "besides")


def asking(log):
    """Which of the six variants a log ran, from its settings."""
    e = log.env
    if log.variant == "Plus 800":
        return "Plus"
    said, fast = (e.get("SMSG_PP_WANT", ""), e.get("SMSG_PP_WANT_ALL", ""), e.get("SMSG_PP_OTHERS", ""), e["SMSG_PP_R"]), "pools,vps"
    known = {("", "", "", "2"): "PP", ("", "", "", "0"): "publisher", (fast, "", "", "2"): "every", (fast, fast, "", "2"): "fast", (fast, fast, "share", "2"): "besides"}
    if log.variant != "PP-all 800" or said not in known:
        stop(f"{log.path}: {log.variant}, {said}")
    return known[said]


def asking_figures(log):
    m = {}
    for c in CLASSES:
        m["MB", c] = median_mb(log, c)
        m["sent", c] = sum(int(one(rf"^upload \[{c} \d+\] median KB: all (\d+) =", log.slots[s], f"{log.path}, slot {s}, upload of {c}")) for s in (2, 3, 4)) / 3e3
        for k in ("block", "payload"):
            m[k, c] = slot_p99(log, [c], k)
    x = orbit(log)
    if x["block never"] + x["payload never"] + x["cutvps block never"] + x["cutvps payload never"]:
        stop(f"{log.path}: a node never got the block or the payload")
    m["block", "cut"], m["payload", "cut"] = x["cutvps block p99"], x["cutvps payload p99"]
    if log.situation == "home":
        times = [SLOT if v is None else v for s in (2, 3, 4) for c in CLASSES for v in arrivals(log, s, ("cut", c), "block")[1]]
        m["cut block p90"], m["votes"], m["older"] = sorted(times)[math.ceil(0.9 * len(times)) - 1], x["home votes %"], 100 - wait_figures(log)["cast"]
    return m


def wants_tables(logs):
    f, runs = {}, {}
    for x in logs:
        key = x.situation, asking(x), x.seed
        if key in f:
            stop(f"{x.path}: a second run of {key}")
        f[key], runs[key] = asking_figures(x), x
    twelve = {"typical": [1024 * i for i in range(1, 13)], "home": HOME_SEEDS, "silent": [1024 * i for i in range(1, 13)]}
    if set(f) != {(sit, v, s) for sit in twelve for v in ASKING if (sit, v) != ("home", "publisher") for s in twelve[sit]}:
        stop("not the 204 runs of nodes that say whether they want pushes")
    mean = lambda sit, v, k, d: f"{sum(f[sit, v, s][k] for s in twelve[sit]) / 12:.{d}f}"
    less = lambda sit, a, b, k, d: signed([f[sit, a, s][k] - f[sit, b, s][k] for s in twelve[sit]], d)
    home = [(("MB", "home"), "Received, MB", 1), (("block", "home"), "Block p99, s", 2), (("payload", "home"), "Payload p99, s", 2)]
    fast = [(("block", "pools"), "Block p99 at operators, s", 2), (("payload", "pools"), "Payload p99 there, s", 2), (("block", "vps"), "Block p99 at VPS nodes, s", 2), (("payload", "vps"), "Payload p99 there, s", 2)]
    cut = [(("block", "cut"), "Block p99 at cut-off VPS nodes, s", 2), (("payload", "cut"), "Payload p99 there, s", 2)]
    traffic = [((k, c), f"{head} by the median {who}", 1) for c, who in (("pools", "operator"), ("vps", "VPS node"), ("home", "home node")) for k, head in (("MB", "Received"), ("sent", "Sent"))]
    between = [((k, c), f"{head} at {SPEEDS[c]}{unit}", d) for c in ("upper", "mid") for k, head, unit, d in (("block", "Block p99", ", s", 2), ("payload", "Payload p99", ", s", 2), ("MB", "Received", ", MB", 1))]
    votes = [("votes", "Of the slot's 256 votes, those for its block that home nodes have by 5 s, %", 1), ("older", "Votes for an older block, % of the slot's 256 votes", 1), ("cut block p90", "Block p90 over all cut-off nodes, s", 2)]
    rows = lambda sit, heads, vs, b=None: table([f"Less {ASKING[b]}" if b else SITS[sit]] + [h for _, h, _ in heads], [[ASKING[v]] + [less(sit, v, b, k, d) if b else mean(sit, v, k, d) for k, _, d in heads] for v in vs])
    five = [v for v in ASKING if v != "publisher"]
    out = {"wants": rows("typical", home + fast, ASKING), "wantsdiff": rows("typical", home + fast, [*ASKED, "publisher"], "PP"), "wantstraffic": rows("typical", traffic, ASKING),
           "wantshome": table(["Home proposer"] + [ASKING[v] for v in five], [[h] + [mean("home", v, k, d) for v in five] for k, h, d in votes + home + fast[:1]]),
           "wantssilent": rows("silent", home + fast + cut, ASKING)}
    # the same runs in the measures of the note's Figures 2 to 4: PQ-Orbit's six seeds, and the twelve with a home proposer
    three = ("Plus", "PP", "fast")
    six = {(v, s): {**orbit(runs["typical", v, s]), **f["typical", v, s]} for v in three for s in SEEDS}
    of_six = lambda k, d: [f"{sum(six[v, s][k] for s in SEEDS) / len(SEEDS):.{d}f}" for v in three]
    out["wantsfigures"] = table(["Typical, the six networks of the other tables"] + [ASKING[v] for v in three],
                                [[f"{h}, MB a home node receives in a slot"] + of_six("MB " + k, 1) for k, h in KINDS.items()] + [["Whole link, median home node, MB"] + of_six("MB", 1)]
                                + [[f"{h}, 99 % of the {who} have it after, s"] + of_six((k, c), 2) for k, h in (("block", "Block"), ("payload", "Payload")) for c, who in (("home", "home nodes"), ("pools", "operators"))])
    by3 = lambda v, c: 100 * sum(y is not None and y <= 3 for s in HOME_SEEDS for slot in (2, 3, 4) for y in arrivals(runs["home", v, s], slot, ("other", c), "block")[1]) / (12 * 3 * CLASSES[c] * 9 // 10)
    out["wantsby3s"] = table(["Home proposer"] + [ASKING[v] for v in three], [[f"Block by 3 s at {n} that receive pushes, %"] + [f"{by3(v, c):.1f}" for v in three] for c, n in (("home", "home nodes"), ("pools", "operators"))]
                             + [["Votes for an older block, % of the slot's 256 votes"] + [mean("home", v, "older", 1) for v in three]])
    out["text asking, less Gossipsub-Plus"] = rows("typical", fast, ASKED, "Plus")
    out["text asking, cut-off VPS nodes"], out["text asking, cut-off VPS nodes less push-pull"] = rows("typical", cut, ASKING), rows("typical", cut, [*ASKED, "publisher"], "PP")
    out["text asking, the classes between"], out["text asking, the classes between less push-pull"] = rows("typical", between, ASKING), rows("typical", between, [*ASKED, "publisher"], "PP")
    out["text asking, slow nodes push less"] = table(["Fast nodes push to those who ask, less all push"] + [SITS[x] for x in twelve],
                                                     [[f"{h.replace(' there', ' at VPS nodes' if k[1] == 'vps' else ' at operators')}"] + [less(x, "fast", "every", k, d) for x in twelve] for k, h, d in home + fast + traffic[-1:]])
    for b in ("PP", "Plus"):
        out[f"text asking, home proposer less {'push-pull' if b == 'PP' else 'Gossipsub-Plus'}"] = table([f"Home proposer, less {ASKING[b]}"] + [ASKING[v] for v in ASKED], [[h] + [less("home", v, b, k, d) for v in ASKED] for k, h, d in votes + home + fast[:1]])
        out[f"text asking, silent peers less {'push-pull' if b == 'PP' else 'Gossipsub-Plus'}"] = rows("silent", home + fast + cut, [*ASKED, "publisher"] if b == "PP" else ASKED, b)
    out["text asking, silent peers, the classes between less push-pull"] = rows("silent", between, [*ASKED, "publisher"], "PP")
    return out


# ---------------------------------------------------------------- push-pull that comes in step by step

def pullwindow_tables(logs):
    """Push-pull for every message at today's sizes, 200 against 800 ms: the figures of the other loads, and each class's 99 % time, the mean of the three slots."""
    f = {("SMSG_SILENT_PCT" in x.env, x.env["SMSG_BYTES"], x.variant, x.seed): x for x in logs}
    if set(f) != {(silent, "240", v, s) for silent in (False, True) for v in ("PP-all 200", "PP-all 800") for s in LOAD_SEEDS}:
        stop("not the 24 runs of push-pull with two request windows at today's sizes")
    names, rows, each = ["Push-pull, 200 ms", "Push-pull, 800 ms"], [], []
    for silent, text in ((False, "Today's sizes"), (True, "Today's sizes, silent peers")):
        part = pair_table({(l, v, s): load(x) for (q, l, v, s), x in f.items() if q == silent}, [("240", text)], "PP-all 200", "PP-all 800", names).split("\n")
        rows += part if not rows else part[2:]
        for who, c in [("other", c) for c in CLASSES] + [("cut", "vps")]:
            for k in MESSAGE:
                t = {v: [sum(seconds(one(rf"^{'cut-off' if who == 'cut' else 'other'} {c}, kind {k}: \d+ pairs; from release p50 \S+ p90 \S+ p99 (\S+) ", f[silent, "240", v, s].slots[n], f"{who} {c}, {k}")) for n in (2, 3, 4)) / 3 for s in LOAD_SEEDS]
                     for v in ("PP-all 200", "PP-all 800")}
                each.append([text, f"{KINDS[k]} p99 at {'cut-off ' if who == 'cut' else ''}{SPEEDS[c]}, s"] + [f"{sum(v) / 6:.2f}" for v in t.values()] + [signed([a - b for a, b in zip(t["PP-all 800"], t["PP-all 200"])], 2)])
    return {"pullwindow": "\n".join(rows), "text push-pull, two windows, by class": table(["Load", "Figure", *names, "Difference"], each, "")}


SAY = {"own": "the nodes with push-pull", "limits": "the nodes with push-pull, and the others have its limits", "all": "every node", "slower": "the nodes below 500 Mbps", "unknown": "no node", "counted": "the nodes with push-pull, and pushes to the others count"}
FAST, STEP_SEEDS = ("vps", "pools"), {"first": [1024 * i for i in range(1, 13)], "who": [1024 * i for i in range(13, 25)], "home": HOME_SEEDS, "silent": [44032 + 1024 * i for i in range(12)]}


def step(log, window="800"):
    """(what the nodes without push-pull follow, who says the flag, the percentage of nodes with push-pull), from the settings of a run with this request window."""
    e, slower = log.env, "home,mid,upper"
    if log.variant in ("Plain", "Plus " + window):
        return log.variant.split()[0].lower(), "", 0
    said = {("1", None, None): "own", ("count", None, None): "counted", ("1", "all", None): "all", ("count", slower, None): "slower", (None, None, "control"): "unknown"}.get((e.get("SMSG_PP_EXTENSION"), e.get("SMSG_PP_SAY"), e.get("SMSG_PP_LIMIT_COUNTS")))
    rest, share = {None: "plain", "plus": "plus", "plus-limits": "plus"}[e.get("SMSG_ADOPT_OTHERS")], int(e.get("SMSG_ADOPT", "100"))
    if not said or not log.variant.startswith("PP-all " + window):
        stop(f"{log.path}: {log.variant}, and an unknown way to say who takes announcements")
    return rest if share < 100 else "", "limits" if e.get("SMSG_ADOPT_OTHERS") == "plus-limits" else said, share


class Steps:
    """The runs of one group of networks, by (what the others follow, who says the flag, percentage) and seed. A part of the nodes is compared with the same nodes in the
    network where nobody has push-pull: of a class, those that have it at a percentage, or the others."""

    def __init__(self, logs, seeds, arms, what, window="800"):
        self.runs, self.seeds, self.memo, self.picked = {(step(x, window), x.seed): x for x in logs}, seeds, {}, {}
        if set(self.runs) != {(a, s) for a in arms for s in seeds} or len(logs) != len(self.runs):
            stop(f"not the {len(arms) * len(seeds)} runs of {what}")
        for ((_, _, share), seed), x in self.runs.items():
            head = open(x.path, errors="replace").read().split("=== slot ", 1)[0]
            rows = {("cut" if w == "cut-off" else "other", c): row for w, c, row in re.findall(r"adopting nodes in the order of nodes \[(cut-off|other) (\w+)\]: ([01]+)\n", head)}
            if len(rows) != (10 if 0 < share < 100 else 0) or self.picked.setdefault((seed, share), rows) != rows:
                stop(f"{x.path}: the nodes with push-pull aren't those of the seed's other runs")
            told = [re.findall(r"push-pull extension: (\d+) of 1000 nodes have it and know it of \d+ of their \d+ connections; (\d+) errors", t) for t in x.slots.values()]
            says = step(x, window)[1]
            if any(t != ([] if says in ("", "unknown") else [(str({"all": 1000, "slower": 300}.get(says, 10 * share)), str(n))]) for t, n in zip(told, x.lacking + [0] * (len(told) - 4))):
                stop(f"{x.path}: other nodes than the settings name have said the flag: {told}")

    def nodes(self, arm, seed, who):
        """For slots 2 to 4, each node of the group in the log's order: (its link's bytes, when it had the block, and the payload after its release)."""
        if (arm, seed, who) not in self.memo:
            x, out = self.runs[arm, seed], []
            for s in (2, 3, 4):
                link = one(rf"^nodes \[{'cut-off' if who[0] == 'cut' else 'other'} {who[1]}\] link bytes:([^\n]*)$", x.slots[s], f"{x.path}, slot {s}, {who}, link").split()
                times = [[(SLOT if y is None else y) - (rel if k == "payload" else 0) for y in ys] for k in MESSAGE for rel, ys, _ in [arrivals(x, s, who, k)]]
                if len({len(link), *map(len, times)}) != 1:
                    stop(f"{x.path}, slot {s}: rows of different length for {who}")
                out.append(list(zip(map(int, link), *times)))
            self.memo[arm, seed, who] = out
        return self.memo[arm, seed, who]

    def part(self, arm, seed, who, side, share):
        row = self.picked[seed, share][who] if side else None
        return [[n for i, n in enumerate(slot) if side is None or (row[i] == "1") == (side == "with")] for slot in self.nodes(arm, seed, who)]

    def mb(self, arm, c="home", side=None, share=0):
        return [sum(median([n[0] for n in slot]) for slot in self.part(arm, s, ("other", c), side, share)) / 3e6 for s in self.seeds]

    def delay(self, arm, classes, side=None, share=0, kinds=(1, 2)):
        """The mean delay in ms, each class and message counting the same."""
        return [1000 * sum(sum(n[k] for slot in p for n in slot) / sum(map(len, p)) for c in classes for p in [self.part(arm, s, ("other", c), side, share)] for k in kinds) / len(classes) / len(kinds) for s in self.seeds]

    def p99(self, arm, c, kind, who="other"):
        return [p99([n[1 + (kind == "payload")] for slot in self.nodes(arm, s, (who, c)) for n in slot]) for s in self.seeds]

    def sent(self, arm, c="home"):
        """What the median node of a class sends, over all its nodes, the cut-off ones too."""
        return [sum(int(one(rf"bytes \[{c} \d+\] per node p50/p99: .*?written (\d+)/", x.slots[s], f"{x.path}, slot {s}, {c}, written")) for s in (2, 3, 4)) / 3e6 for x in [self.runs[arm, s] for s in self.seeds]]

    def votes(self, arm):
        return [orbit(self.runs[arm, s])["home votes %"] for s in self.seeds]

    def slow(self, arm):
        """The slots with a slow start, as (seed, slot): no node of a faster class than home has the block by SLOW_START."""
        faster = [(w, c) for w in ("other", "cut") for c in ("pools", "vps", "upper", "mid")]
        return [(s, n) for s in self.seeds for n, slot in enumerate(zip(*[self.nodes(arm, s, w) for w in faster]), 2) if min(v[1] for group in slot for v in group) > SLOW_START]


def over(xs, d=2):
    return f"{sum(xs) / len(xs):.{d}f}"


def lesser(xs, ys, d):
    return signed([a - b for a, b in zip(xs, ys)], d)


STEP_HEAD = ["Which nodes", "Received at home, MB", "The same nodes in a network without push-pull, MB", "Later at home, ms", "Later at 500 Mbps and more, ms", "Later at 200/100 Mbps, ms", "Later at 100/50 Mbps, ms"]


def step_rows(R, arms):
    """For each network, the nodes with push-pull and the others: what they receive, and their delay less that of the same nodes in the network where nobody has push-pull."""
    rows = []
    for names, base, arm in arms:
        for side, who in (("with", "with push-pull"), ("without", "the others")):
            a = side, arm[2]
            rows.append([*names, f"{arm[2]} %", who, over(R.mb(arm, "home", *a), 1), over(R.mb(base, "home", *a), 1)] + [lesser(R.delay(arm, cs, *a), R.delay(base, cs, *a), 0) for cs in (("home",), FAST, ("upper",), ("mid",))])
    return rows


PLUS, PLAIN, SLOWER, OWN = ("plus", "", 0), ("plain", "", 0), ("", "slower", 100), ("", "own", 100)


def flag_tables(logs):
    """Only the nodes with push-pull say the flag, beside plain gossipsub and beside Gossipsub-Plus."""
    arms = [PLUS, PLAIN, OWN] + [(rest, "own", p) for rest in ("plus", "plain") for p in (10, 50, 90)] + [(rest, how, 50) for rest in ("plus", "plain") for how in ("unknown", "counted")]
    R, base = Steps(logs, STEP_SEEDS["first"], arms, "networks where the nodes with push-pull say the flag"), {"plus": PLUS, "plain": PLAIN}
    name = {"plain": "plain gossipsub", "plus": "Gossipsub-Plus"}
    out = {"flagfirst": table(["The others run", "Nodes with push-pull", *STEP_HEAD], step_rows(R, [([name[rest]], base[rest], (rest, "own", p)) for rest in ("plain", "plus") for p in (10, 50, 90)]))}
    out["text flag, at 50 %, how the nodes with push-pull treat the others"] = table(["The others run", "Who says the flag", "Nodes with push-pull", *STEP_HEAD], step_rows(R, [([name[rest], SAY[how]], base[rest], (rest, how, 50)) for rest in ("plain", "plus") for how in ("own", "unknown", "counted")]))
    out["text flag, bytes at home, less the same nodes without push-pull"] = table(["The others run", "Nodes with push-pull", "Who says the flag", "Home nodes with push-pull, MB", "The others' home nodes, MB"],
        [[name[rest], f"{p} %", SAY[how]] + [lesser(R.mb((rest, how, p), "home", side, p), R.mb(base[rest], "home", side, p), 1) for side in ("with", "without")] for rest in ("plain", "plus") for p, how in ((10, "own"), (50, "own"), (90, "own"), (50, "unknown"), (50, "counted"))])
    out["text flag, the payload at the others' home nodes"] = table(["The others run", "Nodes with push-pull", "Payload, mean delay, ms", "Block, mean delay, ms"],
        [[name[rest], f"{p} %"] + [lesser(*(R.delay(a, ("home",), "without", p, (k,)) for a in ((rest, "own", p), base[rest])), 0) for k in (2, 1)] for rest in ("plain", "plus") for p in (10, 50, 90)])
    return out


SLOW_START = 2.5  # s
P99S = [("home", "block"), ("home", "payload"), ("pools", "block"), ("pools", "payload"), ("vps", "block"), ("vps", "payload")]
AT = {"home": "home nodes", "pools": "operators", "vps": "VPS nodes", "upper": "200/100 Mbps nodes", "mid": "100/50 Mbps nodes"}


def whosays_tables(logs):
    """Beside Gossipsub-Plus, three choices of who says the flag."""
    arms = [PLUS, OWN, SLOWER, ("plus", "limits", 50)] + [("plus", w, p) for w, ps in (("own", (50, 90)), ("all", (10, 50, 90)), ("slower", (10, 50, 90))) for p in ps]
    R, steps = Steps(logs, STEP_SEEDS["who"], arms, "networks where different nodes say the flag"), [PLUS] + [("plus", "slower", p) for p in (10, 50, 90)] + [SLOWER]
    shares = ["none", "10 %", "50 %", "90 %", "all"]
    rows = [["Received by the median home node, MB"] + [over(R.mb(a), 1) for a in steps]] + [[f"{KINDS[k]} p99 at {AT[c]}, s"] + [over(R.p99(a, c, k)) for a in steps] for c, k in P99S + [(c, k) for c in ("upper", "mid") for k in MESSAGE]]
    rows += [[f"Received by the median node with {SPEEDS[c].split(' (')[-1].rstrip(')')}, MB" if c in FAST else f"Received by the median of the {AT[c]}, MB"] + [over(R.mb(a, c), 1) for a in steps] for c in ("pools", "vps", "upper", "mid")]
    rows.append(["Sent by the median home node, MB"] + [over(R.sent(a), 1) for a in steps])
    everybody = [["Received by the median home node, MB"] + [over(R.mb(a), 1) for a in (PLUS, OWN, SLOWER)] + [lesser(R.mb(SLOWER), R.mb(PLUS), 1)]]
    everybody += [[f"{KINDS[k]} p99 at {AT[c]}, s"] + [over(R.p99(a, c, k)) for a in (PLUS, OWN, SLOWER)] + [lesser(R.p99(SLOWER, c, k), R.p99(PLUS, c, k), 2)] for c, k in P99S]
    three = [("own", (50, 90)), ("all", (10, 50, 90)), ("slower", (10, 50, 90))]
    out = {"whosaysshares": table(["Nodes with push-pull"] + shares, rows),
           "whosays": table(["Who says the flag", "Nodes with push-pull", *STEP_HEAD], step_rows(R, [([SAY[w]], PLUS, ("plus", w, p)) for w, ps in three for p in ps])),
           "whosayseverybody": table(["Every node has push-pull", "Gossipsub-Plus, for comparison", "Every node says the flag", "The nodes below 500 Mbps say it", "The last less Gossipsub-Plus"], everybody)}
    out["text who says it, the others with the limits only"] = table(["Who says the flag", "Nodes with push-pull", *STEP_HEAD], step_rows(R, [([SAY["limits"]], PLUS, ("plus", "limits", 50))]))
    out["text who says it, bytes of the two middle classes, less the same nodes without push-pull, MB"] = table(["Who says the flag", "Nodes with push-pull", "Which nodes", "200/100 Mbps nodes", "100/50 Mbps nodes"],
        [[SAY[w], f"{p} %", who] + [lesser(R.mb(("plus", w, p), c, side, p), R.mb(PLUS, c, side, p), 1) for c in ("upper", "mid")] for w, ps in three for p in ps for side, who in (("with", "with push-pull"), ("without", "the others"))])
    out["text who says it, the nodes below 500 Mbps: p99 of the two middle classes less Gossipsub-Plus, s"] = table(["Nodes with push-pull"] + shares[1:],
        [[f"{KINDS[k]} at {AT[c]}"] + [lesser(R.p99(a, c, k), R.p99(PLUS, c, k), 2) for a in steps[1:]] for c in ("upper", "mid") for k in MESSAGE])
    out["text who says it, the payload at home nodes"] = table(["Who says the flag", "Nodes with push-pull", "The others' payload, mean delay, ms", "Their block, ms"],
        [[SAY[w], f"{p} %"] + [lesser(*(R.delay(a, ("home",), "without", p, (k,)) for a in (("plus", w, p), PLUS)), 0) for k in (2, 1)] for w, ps in three for p in ps])
    out["text who says it, all seeds: the payload p99 at VPS nodes, every node with push-pull, less Gossipsub-Plus"] = " ".join(f"{a - b:+.2f}" for a, b in zip(R.p99(SLOWER, "vps", "payload"), R.p99(PLUS, "vps", "payload")))
    return out


def cases_tables(logs):
    """The nodes below 500 Mbps say the flag, with a home proposer and with silent peers. The runs in which every node has push-pull and says the flag are checked and not shown:
    RESULTS.md says why, in the same section."""
    slower, out = [("plus", "slower", 50), ("plus", "slower", 90), SLOWER], {}
    own90, rows = ("plus", "own", 90), []
    R = {sit: Steps([x for x in logs if x.situation == sit], STEP_SEEDS[sit], [PLUS, *slower] + ([OWN, own90] if sit == "home" else []), "networks with " + ("a home proposer" if sit == "home" else "silent peers")) for sit in ("home", "silent")}
    if sum(len(r.runs) for r in R.values()) != len(logs):
        stop("a run of another situation among those with a home proposer or silent peers")
    for sit, r in R.items():
        arms, names = [PLUS, *slower] + ([own90] if sit == "home" else []), ["none", "50 %", "90 %", "all"] + (["90 %, and only they say the flag"] if sit == "home" else [])
        lines = [["Of the slot's 256 votes, those for its block that home nodes have by 5 s, %"] + [over(r.votes(a), 1) for a in arms], ["Received by the median home node, MB"] + [over(r.mb(a), 1) for a in arms]]
        between = P99S + [(c, k) for c in ("upper", "mid") for k in MESSAGE]
        lines += [[f"{KINDS[k]} p99 at {AT[c]}, s"] + [over(r.p99(a, c, k)) for a in arms] for c, k in between] + ([[f"{KINDS[k]} p99 at cut-off VPS nodes, s"] + [over(r.p99(a, "vps", k, "cut")) for a in arms] for k in MESSAGE] if sit == "silent" else [])
        out["cases" + sit] = table([("Home proposer" if sit == "home" else "One node in ten silent") + ", nodes with push-pull"] + names, lines)
        less = [["Votes by 5 s at home nodes, points"] + [lesser(r.votes(a), r.votes(PLUS), 1) for a in arms[1:]]]
        less += [[f"{KINDS[k]} p99 at {AT[c]}, s"] + [lesser(r.p99(a, c, k), r.p99(PLUS, c, k), 2) for a in arms[1:]] for c, k in between] + [[f"{KINDS[k]} p99 at cut-off VPS nodes, s"] + [lesser(r.p99(a, "vps", k, "cut"), r.p99(PLUS, "vps", k, "cut"), 2) for a in arms[1:]] for k in MESSAGE]
        if sit == "home":
            slow = {a: r.slow(a) for a in arms + [OWN]}
            lines.append([f"Slots of {3 * len(r.seeds)} in which no node faster than a home node had the block by {SLOW_START} s"] + [str(len(slow[a])) for a in arms])
            out["caseshome"] = table(["Home proposer, nodes with push-pull"] + names, lines)
            keep = [i for i, s in enumerate(r.seeds) if s not in {s for a in arms[:4] for s, _ in slow[a]}]
            some = lambda xs: [xs[i] for i in keep]
            out["text cases, the slow starts"] = "\n".join([f"{a}: {v}" for a, v in slow.items()] + [f"without those of the first four, {len(keep)} networks: votes " + "; ".join([over(some(r.votes(a)), 1) for a in arms]) + "; less Gossipsub-Plus "
                                                              + "; ".join(lesser(some(r.votes(a)), some(r.votes(PLUS)), 1) for a in arms[1:])])
        out[f"text cases, {sit}, less Gossipsub-Plus alone"] = table([("Home proposer" if sit == "home" else "One node in ten silent") + ", less Gossipsub-Plus alone"] + names[1:], less)
        rows += step_rows(r, [(["home proposer" if sit == "home" else "silent peers"], PLUS, a) for a in slower[:2]])
    out["casesstep"] = table(["Situation", "Nodes with push-pull", *STEP_HEAD], rows)
    return out


# ---------------------------------------------------------------- larger payloads

SIZES = {1048576: ("800",), 2030000: ("800", "1600"), 4050000: ("800", "3200")}  # bytes of the payload, and the request windows in ms
SIZED = {PLAIN: "Plain gossipsub", PLUS: "Gossipsub-Plus", OWN: "PushPull for every message", SLOWER: "The same, fast nodes keep their pushes"}


class Whole:
    """The figures over every node of a class, the cut-off ones too, in slots 2 to 4 of each network: of the home nodes, 100. R holds the Steps of each group of runs."""

    def __init__(self, R, seeds):
        self.R, self.seeds = R, seeds

    def slots(self, g, a, kind):
        """The home nodes' (node, message) pairs in time, and all pairs, for each slot of each network."""
        return [tuple(map(sum, zip(*(in_time(self.R[g].runs[a, s], n, (w, "home"), kind) for w in ("other", "cut"))))) for s in self.seeds for n in (2, 3, 4)]

    def share(self, g, a, kind):
        got = self.slots(g, a, kind)
        return f"{100 * sum(x for x, _ in got) / sum(y for _, y in got):.1f}"

    def nodes(self, g, a, c, s):
        """The nodes of a class, slot by slot: (its link's bytes, when it had the block, and the payload after its release)."""
        return [[v for g in slot for v in g] for slot in zip(*(self.R[g].nodes(a, s, (w, c)) for w in ("other", "cut")))]

    def late(self, g, a, c, k):
        """The p99 time of a run, over the nodes of the three slots, as the mean of the three networks. A node that never has the message counts with the end of the slot."""
        return over([p99([v[k] for slot in self.nodes(g, a, c, s) for v in slot]) for s in self.seeds])

    def bytes_in(self, g, a, c):
        return over([sum(median([v[0] for v in slot]) for slot in self.nodes(g, a, c, s)) / 3e6 for s in self.seeds], 1)

    def home(self, g, a):
        """The home nodes with the payload in time, their payload's 99 % time, the shares that have the block and the votes in time, and the bytes."""
        n = [x for x, _ in self.slots(g, a, "payload")]
        return [f"{sum(n) / 9:.1f} ({min(n)} to {max(n)})", self.late(g, a, "home", 2), self.share(g, a, "block"), self.share(g, a, "votes"), self.bytes_in(g, a, "home")]

    def classes(self, g, a):
        return [[h] + [f(c) for c in CLASSES] for h, f in (("Received, MB", lambda c: self.bytes_in(g, a, c)), ("Block p99, s", lambda c: self.late(g, a, c, 1)), ("Payload p99, s", lambda c: self.late(g, a, c, 2)))]


HOMES = ["Home nodes with the payload in time, of 100: mean (lowest to highest slot)", "Their payload p99, s", "They have the block by 3 s, %", "Votes by 5 s, %", "Received, MB"]
UP = [AT[c][0].upper() + AT[c][1:] for c in CLASSES]


def payload_of(x):
    """The payload's bytes, the same in the settings and in the report."""
    size = int(re.search(r" bytes=(\d+) ", x.kinds["payload"])[1])
    if re.findall(r"background kind payload: 1 topics, 1 messages a topic a slot of (\d+) B", open(x.path, errors="replace").read()) != [str(size)]:
        stop(f"{x.path}: a payload of another size than in the settings")
    return size


def sizes_tables(logs, whosays):
    """Payloads of three sizes. All figures here are over every node of a class, the cut-off ones too: of the home nodes, 100. Slots 2 to 4 of three networks."""
    seeds, groups = STEP_SEEDS["who"][:3], {}
    for x in logs + [x for x in whosays if x.seed in STEP_SEEDS["who"][:3] and step(x) in (PLUS, OWN, SLOWER)]:
        if x.situation != "typical":
            stop(f"{x.path}: another situation")
        groups.setdefault((payload_of(x), "800" if x.variant == "Plain" else x.variant.split()[1]), []).append(x)
    if set(groups) != {(b, w) for b, ws in SIZES.items() for w in ws}:
        stop(f"payloads and windows {sorted(groups)}")
    R = {(b, w): Steps(xs, seeds, [PLUS, OWN, SLOWER] + [PLAIN] * (w == "800"), f"payloads of {b} B with a window of {w} ms", w) for (b, w), xs in groups.items()}
    rows = [(b, a, w) for b, ws in SIZES.items() for a in SIZED for w in (ws[:1] if a == PLAIN else ws)]
    mb = lambda b: f"{b / 1e6:.2f} MB"
    ms = lambda a, w: "–" if a == PLAIN else f"{int(w):,} ms"
    W = Whole(R, seeds)
    count = {(b, a, w): [x for x, _ in W.slots((b, w), a, "payload")] for b, a, w in rows}
    out = {"sizes": table(["Payload", "Protocol", "Window", *HOMES], [[mb(b), SIZED[a], ms(a, w)] + W.home((b, w), a) for b, a, w in rows])}
    out["sizesclasses"] = table(["Payload p99 after its release, s", "Protocol", *UP], [[mb(b), SIZED[a]] + [W.late((b, w), a, c, 2) for c in CLASSES] for b, a, w in rows if w == "800"])
    out["text sizes, home nodes with the payload in time, slots 2/3/4 of each network"] = "\n".join(f"{mb(b)}, {SIZED[a]}, {ms(a, w)}: " + ", ".join("/".join(map(str, count[b, a, w][i:i + 3])) for i in (0, 3, 6)) for b, a, w in rows)
    out["text sizes, every class"] = table(["Payload", "Protocol", "Window", "Figure", *UP], [[mb(b), SIZED[a], ms(a, w), *x] for b, a, w in rows for x in W.classes((b, w), a)])
    lines = []
    for b, a, w in [r for r in rows if r[0] != 1048576 and r[1] in (OWN, SLOWER)]:
        again, slow, large, asked = [], 0, 0, 0
        for s in seeds:
            x = R[b, w].runs[a, s]
            for n in (1, 2, 3, 4):
                got = [one(rf"^requests by kind \[{g} home\] in the slot: ([^\n]*)$", x.slots[n], f"{x.path}, slot {n}, {g} home, requests") for g in ("cut-off", "other")]
                every = {k: [sum(int(v) for v in q) for q in zip(*(one(rf"\b{k} (\d+) requests, (\d+) asked again", line, f"{x.path}, slot {n}, {k}") for line in got))] for k in MESSAGE}
                asked += sum(v for v, _ in every.values())
                again += [every["payload"][1]] * (n > 1)
            bins = re.findall(r"(<=\d+|above):(\d+)", one(r"^answer times \[home\] \(cell so far\), ms: [^\n]*?; larger ([^\n]*)$", x.slots[4], f"{x.path}, answers"))
            large, slow = large + sum(int(v) for _, v in bins), slow + sum(int(v) for k, v in bins if k == "above")
        missed = [100 - v for v in count[b, a, w]]
        mx, my = sum(missed) / 9, sum(again) / 9
        spread = math.sqrt(sum((v - mx) ** 2 for v in missed) * sum((v - my) ** 2 for v in again))
        lines.append([mb(b), SIZED[a], ms(a, w), f"{mx:.1f}", f"{my:.1f}", f"{sum((p - mx) * (q - my) for p, q in zip(missed, again)) / spread:.2f}" if spread else "–", f"{large:,} of {asked:,}", str(slow)])
    out["text sizes, late home nodes and repeated requests"] = table(["Payload", "Protocol", "Window", "Late home nodes a slot, of 100", "Repeated requests for the payload a slot", "Correlation over the nine slots", "Answers above 500 KB, of the requests for block and payload, all slots", "Answers that took more than 3 s"], lines)
    return out


MORE = {"typical": ("Usual", "all answer"), "silent": ("Usual", "one in ten silent"), "longer": ("Longer", "all answer"), "silent and longer": ("Longer", "one in ten silent")}


def draws(log):
    """The digests that say which network, links, senders and times a run has."""
    return one(r"pairing digests \([^)]*\): ([^\n]*)$", open(log.path, errors="replace").read(), f"{log.path}, its draws")


def sizesmore_tables(logs, before):
    """A payload of 4.05 MB with a window of 800 ms, at two latencies, with and without silent peers. The figures are those of the table of sizes."""
    seeds, first, groups = STEP_SEEDS["who"][:3], [x for x in before if payload_of(x) == 4050000 and x.variant in ("Plus 800", "PP-all 800") and step(x) in (PLUS, OWN)], {}
    for x in logs:
        if payload_of(x) != 4050000 or x.situation not in MORE:
            stop(f"{x.path}: another payload or situation")
        groups.setdefault(x.situation, []).append(x)
    W = Whole({k: Steps(xs, seeds, [PLUS, OWN], f"a payload of 4.05 MB, {k}") for k, xs in [*((k, groups.get(k, [])) for k in MORE), ("first", first)]}, seeds)
    for s in seeds:
        of = {k: {draws(R.runs[a, s]) for a in (PLUS, OWN)} for k, R in W.R.items()}
        if any(len(v) != 1 for v in of.values()) or not of["first"] == of["typical"] == of["silent"] or of["longer"] != of["silent and longer"]:
            stop(f"seed {s}: the runs with a payload of 4.05 MB have other draws")
    rows = [(k, a) for k in MORE for a in (PLUS, OWN)]
    out = {"sizesmore": table(["Latencies", "Peers", "Protocol", *HOMES], [[*MORE[k], SIZED[a]] + W.home(k, a) for k, a in rows])}
    out["text sizesmore, home nodes with the payload in time, slots 2/3/4 of each network"] = "\n".join(
        f"{', '.join(MORE[k])}, {SIZED[a]}: " + ", ".join("/".join(str(x) for x, _ in W.slots(k, a, "payload")[i:i + 3]) for i in (0, 3, 6)) for k, a in rows)
    out["text sizesmore, every class"] = table(["Latencies", "Peers", "Protocol", "Figure", *UP], [[*MORE[k], SIZED[a], *x] for k, a in rows for x in W.classes(k, a)])
    out["text sizesmore, connections without the flag at the end of slots 1/2/3/4, of 100,000"] = "\n".join(
        f"{', '.join(MORE[k])}, seed {s}: " + "/".join(map(str, W.R[k].runs[OWN, s].lacking)) for k in MORE for s in seeds)
    return out


def sizesagain_tables(logs, before):
    """Three runs of sizesmore, push-pull at the longer latencies with peers that all answer, on another version of the simulator."""
    seeds, first = STEP_SEEDS["who"][:3], [x for x in before if x.situation == "longer" and step(x) == OWN]
    if any(x.situation != "longer" or payload_of(x) != 4050000 for x in logs):
        stop("other runs than three of sizesmore")
    W = Whole({k: Steps(xs, seeds, [OWN], f"push-pull at 4.05 MB with longer latencies, {k}") for k, xs in (("first", first), ("again", logs))}, seeds)
    if any(draws(W.R["first"].runs[OWN, s]) != draws(W.R["again"].runs[OWN, s]) or W.R["first"].runs[OWN, s].env != W.R["again"].runs[OWN, s].env for s in seeds):
        stop("the repeated runs have other settings or draws")
    return {"text sizesagain, three runs on two versions": table(["Longer latencies, all answer, PushPull for every message", *HOMES], [[h] + W.home(k, OWN) for k, h in (("first", "The version that ran"), ("again", "Wavetank v0.9.0"))]),
            "text sizesagain, home nodes with the payload in time, slots 2/3/4 of each network": "\n".join(f"{h}: " + ", ".join("/".join(str(x) for x, _ in W.slots(k, OWN, "payload")[i:i + 3]) for i in (0, 3, 6)) for k, h in (("first", "The version that ran"), ("again", "Wavetank v0.9.0")))}


LINKS = [((False, None), "As in all other runs"), ((True, None), "One queue"), ((True, "short"), "One queue, short waits"), ((False, "long"), "Fair queues, long waits"), ((True, "long"), "One queue, long waits")]
WAITS = {None: None, "block+payload:0,11,22,36,51,69,92,120,161,230,500": "short", "block+payload:387,387,387,387,387,387,387,449,812,1383,7468": "long"}  # the quantiles from 0 to 100 %, in ms
THREE = ("Plain", "Plus 800", "PP-all 800")


def links_tables(logs, before):
    """The typical situation with one queue on each link, with nodes that wait before they pass on a block or a payload, and with both. The runs with neither are in orbit; links repeats nine of them."""
    seeds, runs, again = SEEDS[:3], {}, {}
    for x in [x for x in before if x.situation == "typical" and x.variant in THREE and x.seed in seeds] + logs:
        one_queue, wait = x.env.get("SEGMENT_FLOW_BUCKETS"), x.env.get("SMSG_HOLD_MS")
        if x.situation != "typical" or x.variant not in THREE or one_queue not in (None, "1") or wait not in WAITS:
            stop(f"{x.path}: another setting")
        k = (one_queue == "1", WAITS[wait]), x.variant, x.seed
        into = again if x in logs and k[0] == (False, None) else runs
        if k in into:
            stop(f"{k} twice")
        into[k] = x
    want = {(l, v, s) for l, _ in LINKS for v in THREE for s in seeds}
    if set(runs) != want or set(again) != {k for k in want if k[0] == (False, None)}:
        stop("not the 45 runs with the 9 to compare them with")
    for s in seeds:
        if len({draws(x) for k, x in [*runs.items(), *again.items()] if k[2] == s}) != 1:
            stop(f"seed {s}: other draws")
    f, g = {k: orbit(x) for k, x in runs.items()}, {k: orbit(x) for k, x in again.items()}
    at = {(k, kind): [[None if v is None else v - (rel if kind == "payload" else 0) for v in xs] for rel, xs, _ in (arrivals(x, n, HOME, kind) for n in (2, 3, 4))] for k, x in runs.items() for kind in MESSAGE}
    rel = {k: [arrivals(x, n, HOME, "payload")[0] for n in (2, 3, 4)] for k, x in runs.items()}

    def share(l, v, kind, by, slots=(0, 1, 2)):
        got = [t is not None and t + (rel[l, v, s][i] if kind == "payload" else 0) <= by for s in seeds for i in slots for t in at[(l, v, s), kind][i]]
        x = 100 * sum(got) / len(got)
        return f"{x:.0f}" if x in (0, 100) else f"{x:.1f}"

    def later(l, a, b, kind):
        ds = []
        for s in seeds:
            both = [p - q for m, n in zip(at[(l, a, s), kind], at[(l, b, s), kind]) for p, q in zip(m, n) if p is not None and q is not None]
            ds.append(sum(both) / len(both))
        return minus(f"{sum(ds) / 3:+.2f} ({', '.join(f'{d:+.2f}' for d in ds)})")

    mean = lambda l, v, n: sum(f[l, v, s][n] for s in seeds) / 3
    names = ("plain", "Plus", "push-pull")
    heads = lambda what: [f"{what}: plain", "Plus", "push-pull"]
    out = {"links": table(["Links and nodes", *heads("Received, MB"), *heads("Block by 3 s, %"), *heads("Payload by 6 s, %")],
                          [[h] + [f"{mean(l, v, 'MB'):.1f}" for v in THREE] + [share(l, v, k, by) for k, by in (("block", 3), ("payload", 6)) for v in THREE] for l, h in LINKS], "|---|"),
           "links-time": table(["Links and nodes", "Block: Plus less plain", "Block: push-pull less Plus", "Payload: Plus less plain", "Payload: push-pull less Plus"],
                               [[h] + [later(l, a, b, k) for k in MESSAGE for a, b in ((THREE[1], THREE[0]), (THREE[2], THREE[1]))] for l, h in LINKS], "|---|")}
    saved = lambda l, a, b: f"{100 * sum(1 - f[l, a, s]['MB'] / f[l, b, s]['MB'] for s in seeds) / 3:.1f}"
    out["text links, traffic saved, the mean of three networks, %"] = table(["Links and nodes", "Plus against plain", "push-pull against plain", "push-pull against Plus"],
                                                                            [[h, saved(l, THREE[1], THREE[0]), saved(l, THREE[2], THREE[0]), saved(l, THREE[2], THREE[1])] for l, h in LINKS])
    out["text links, the slot's votes that home nodes have by 5 s, %"] = table(["Links and nodes", *names], [[h] + [f"{mean(l, v, 'home votes %'):.1f}" for v in THREE] for l, h in LINKS])
    out["text links, home nodes with the block by 3 s in slots 2/3/4, %"] = table(["Links and nodes", *names], [[h] + ["/".join(share(l, v, "block", 3, (i,)) for i in range(3)) for v in THREE] for l, h in LINKS])
    out["text links, blocks and payloads that never came, of 810 each"] = table(["Links and nodes", *names], [[h] + [f"{sum(f[l, v, s]['block never'] for s in seeds)} and {sum(f[l, v, s]['payload never'] for s in seeds)}" for v in THREE] for l, h in LINKS])
    rows = [(v, n, [g[(False, None), v, s][n] - f[(False, None), v, s][n] for s in seeds]) for v in THREE for n, _ in MAIN]
    out["text links, the runs with neither repeated, less the first ones"] = table(["Protocol", *(h for _, h in MAIN)], [[names[i]] + [signed(ds, 2) for v, _, ds in rows if v == THREE[i]] for i in range(3)])
    return out


# ----------------------------------------------------------------

PARTS = {"orbit": (204, None), "pushes": (36, pushes_tables), "pushesall": (36, lambda logs: {**pushes_tables(logs, "pushesall"), **pushes_faster(logs)}), "pusheshome": (24, pusheshome_tables), "loads": (42, loads_tables), "adoption": (24, adoption_tables),
         "home": (36, home_tables), "every": (24, every_tables), "idontwant": (12, idontwant_tables), "window": (12, window_tables), "ownwait": (18, ownwait_tables), "twelveslots": (102, twelveslots_tables), "measured": (30, measured_tables), "wants": (204, wants_tables),
         "pullwindow": (24, pullwindow_tables), "flag": (156, flag_tables), "whosays": (144, whosays_tables), "cases": (120, cases_tables), "sizes": (45, sizes_tables), "sizesmore": (24, sizesmore_tables), "sizesagain": (3, sizesagain_tables),
         "links": (45, links_tables)}
BEFORE = {"ownwait": ("orbit",), "measured": ("loads", "every", "window"), "sizes": ("whosays",), "sizesmore": ("sizes",), "sizesagain": ("sizesmore",), "links": ("orbit",)}  # groups whose tables need the runs of others


def main(args):
    write = "--write" in args
    args = [x for x in args if x != "--write"]
    if len(args) not in (1, 2) or write and len(args) != 2:
        sys.exit(__doc__)
    text = open(args[1]).read() if len(args) == 2 else ""
    recommended = "PP-all 800"  # push-pull for every message: what the document recommends for this slot
    out, read = {}, {}
    for part, (n, make) in PARTS.items():
        folder = os.path.join(args[0], part)
        if not os.path.isdir(folder):
            print(f"no folder {folder}: its tables are left out")
            continue
        logs = [Log(os.path.join(folder, x), part in ("sizesmore", "sizesagain")) for x in sorted(os.listdir(folder)) if x.endswith(".log")]
        if len(logs) != n:
            stop(f"{len(logs)} logs in {folder}, want {n}")
        read[part] = logs
        if part == "orbit":
            out.update(orbit_tables(logs, recommended))
        elif part in BEFORE:
            if all(x in read for x in BEFORE[part]):
                out.update(make(logs, [y for x in BEFORE[part] for y in read[x]]))
            else:
                print(f"not all of the folders {', '.join(BEFORE[part])}: the tables of {part} are left out")
        else:
            out.update(make(logs))
    differ = 0
    for name, new in out.items():
        if text and name.startswith("text"):
            continue
        marks = re.compile(rf"(<!-- table {name} -->\n)(.*?)\n?(<!-- end {name} -->)", re.S)
        if not text:
            print(f"\n{name}\n\n{new}")
        elif len(marks.findall(text)) != 1:
            stop(f"no single place for the table {name} in {args[1]}")
        elif write:
            text = marks.sub(lambda m: m[1] + new + "\n" + m[3], text)
        else:
            same = marks.search(text)[2] == new
            differ += not same
            print(f"{name}: {'the same' if same else 'DIFFERS'}")
    if write:
        open(args[1], "w").write(text)
        print(f"wrote {len(out)} tables")
    sys.exit(bool(differ))


if __name__ == "__main__":
    main(sys.argv[1:])
