"""Count the aggregates each slot sent under the hold-back rule, and the share of each aggregator position that sent.

An aggregator at position p (0 to 3) sends unless an aggregate it already holds covers every vote it collected (§1.2 of
the full-slot report). Each slot's log line "kind aggregates, aggregators: N sent of 64 ...; position p sent S skipped K"
gives the count; this prints N per slot and, over the slots of a log, S / (S + K) per position.

usage (from notes/small-messages): python3 -I pqspec/rarms/aggsent.py LOG...
"""
import re
import sys

PAT = re.compile(r'aggregators: (\d+) sent of (\d+).*?position 0 sent (\d+) skipped (\d+).*?position 1 sent (\d+) '
                 r'skipped (\d+).*?position 2 sent (\d+) skipped (\d+).*?position 3 sent (\d+) skipped (\d+)')


def read(path):
    with open(path, errors='replace') as f:
        return [tuple(map(int, m.groups())) for m in PAT.finditer(f.read())]


def main(paths):
    for p in paths:
        rows = read(p)
        if not rows:
            print(f'{p}: no aggregator lines')
            continue
        shares = []
        for i in range(4):
            sent = sum(r[2 + 2 * i] for r in rows)
            shares.append(100 * sent / sum(r[2 + 2 * i] + r[3 + 2 * i] for r in rows))
        print(f'{p}\n  sent a slot: {" ".join(str(r[0]) for r in rows)} (of {rows[0][1]}); '
              f'positions 0-3 sent: {" / ".join(f"{s:.0f}" for s in shares)} %')


if __name__ == '__main__':
    main(sys.argv[1:])
