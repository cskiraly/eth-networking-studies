# Gossipsub and SEACAST over a full post-quantum slot, update 9: logs and readers

The data that update 9 of the report
[*Gossipsub and SEACAST over a full post-quantum slot*](https://notes.ethereum.org/@cskiraly/pq-slot-over-seacast)
adds to its earlier tags, which hold its figures; the figures don't change. The update names paced disciplined
gossipsub "Gossipsub-Plus", as the ethresear.ch post *Efficient networking for a post-quantum slot* does. It adds four
tables: the arm without the 12 s drop (Table 7a), the worst-case payloads without the drop (Table 16a), and pq-orbit's
steady slot (Table 17a) and stress slots (Table 17b). It also corrects one count in Table 17, and this directory
holds the logs of the two tables of worst-case payloads it compares, Tables 16 and 17. Every cell is the
report's full-slot simulation: 1,000 nodes in five tiers, four 12-second slots and every kind of message.

## The logs

`logs/` holds 133 cell logs, compressed with `xz -9`, under the paths the readers were run on. The paths under
`pqorbit/runs/` are relative to the lab's study directory, those under `wavetank/` to Wavetank's study directory, and
the others to the lab study's `pqspec/`. The readers also
use the post's logs in [`../four-arms/logs/`](../four-arms/logs/), which this directory doesn't copy: A6's six cells
without the drop (`rgx/noexp/`), EIP-8529 beside paced disciplined gossipsub with the drop (`rarms/run-skgxa/`,
`rarms/run-skgxb/`), pq-orbit's G, S and X cells and its gossipsub cell at seed 1024. In each log, the first line names
the test binary by its md5 and gives the cell's environment.

- **The report's paced disciplined gossipsub cells, with the 12 s drop** (`rgx/s2/run/`, seeds 1024 and 3072;
  `rgx/s1/run-gx/`, seed 2048): the cells that A6 (`../four-arms/logs/rgx/noexp/`) repeats without the drop.
- **The worst-case payloads without the drop** (`rgx/noexp/stress/run-a/` to `run-f/`), seeds 1024, 2048 and 3072,
  18 cells:
  - A: paced disciplined gossipsub, a 1,677,293 B payload from a staking operator;
  - B: the same from a 50/25 home node;
  - C: paced disciplined gossipsub, a 5,584,284 B payload from a staking operator;
  - D, E and F: EIP-8529 beside paced disciplined gossipsub, at A's, C's and B's payloads.

  Lanes A-C's cells with the drop are Table 16's, below.
- **Table 16: the worst-case payloads in PQ-Gasper's slot** (`rarms/run-844a/`, `run-844b/`): gossipsub, EIP-8529 +
  gossipsub and SEACAST at 21+21, at a 1,677,293 B payload from a staking operator (`_pay1677293`), the same from a
  home builder (`_paypubhome`) and a 5,584,284 B payload (`_pay5584284`), three seeds each: 27 cells. The table's
  paced disciplined gossipsub cells, with the drop, are in `../four-arms/logs/` under the same folders.
- **Table 17: the worst-case payloads in pq-orbit's earlier slot** (D1's sizes), 49 cells, each at seeds 1024, 2048
  and 3072:
  - Gossipsub-Plus with the drop (`pqorbit/runs/gx843/k1/`, `k2/`): 1,677,293 B from a staking operator
    (`_pqop1677293`) and from a home builder (`_paypubhome`), and 5,584,284 B (`_pqop5584284`), 9 cells. Update 9
    corrects this column's home builder count to 0, 1 or 19 of 99 in slot 4, since the builder is itself one of the
    tier's 100 nodes.
  - gossipsub and SEACAST at 21+0 on step 4a's binary (`pqorbit/runs/step4a/`, seed 1024) and on one whose
    subscription buffer holds 4,096 deliveries in place of 1,024 (`pqorbit/runs/stress841/`, seeds 2048 and 3072,
    SEACAST's 6,632,860 B and 10,485,756 B cells and the home builder at every seed): 25 cells. Lane `pqoh` also reran
    step4a's SEACAST cell at 1,677,293 B and seed 1024 on the new binary, as a control.
  - seacast-go, SEACAST's implementation in Wavetank, on the same draws (`wavetank/pqorbit/box/po5/`, `po9a/`, `po9b/`):
    15 cells. These logs come from Wavetank's own test, not the fork's.
- **pq-orbit's steady slot at v7's sizes** (`pqorbit/runs/`): gossipsub (`v7sizes/v2/`, seeds 2048 and 3072; 1024 is in
  `../four-arms/`), SEACAST with the columns at 21+0 (`v7sizes/v1/`, three seeds), and paced disciplined gossipsub with
  the drop and SEACAST at 21+21 at seeds 2048 (`orbit-acdc/a/`) and 3072 (`orbit-acdc/b/`).
- **pq-orbit's stress slots at Izar's sizes** (`pqorbit/runs/stress-izar/`), 27 cells:
  - three stress points: a 1,677,293 B payload from a staking operator, the same from a home node, and a 5,584,284 B
    payload from a staking operator;
  - three arms: gossipsub, paced disciplined gossipsub with the drop, and SEACAST at 21+21;
  - three seeds: 1024, 2048 and 3072.

  Each lane folder (`p`, `q`, `r`, `s`, `2a`, `2b`, `c`, `1`, `nr`, `5b`, `5c1`, `5c2`) holds the cells that ran
  together.

The cells ran on shared servers. In the published logs, `/home/simulator/` and `/home/devops/` in the binaries' paths
are shortened to `~/` (118 lines in all, one a log; Wavetank's logs had none); nothing else is changed. `MD5SUMS.logs` gives the md5 of each
decompressed log as published.

## The readers

`read/` holds three readers, each copied unchanged from the lab where it was written:
- `readiness.py`: for each log, the nodes ready by each kind's cutoff, by tier and slot, and the p50 and p99 from
  release of the delivered pairs;
- `r844-sec210.py`: Table 16's numbers from the 36 cells of `rarms/run-844a/` and `run-844b/`;
- `read-po.py`: the delivery rows of a Wavetank log (pairs, pairs by the cutoff, undelivered at the slot's end, p99).
 `rebuild.sh` also uses
`../four-arms/read/s41table.py` and `slotshares.py`, the shares in time and p99 delays of every kind per tier and slot.

`bash rebuild.sh` decompresses the logs of both directories into a temporary directory, runs the readers and compares
each reading with the committed one in `out/`. It needs bash, xz and Python 3, with no packages, and takes about two
seconds. Every reading but `t16.out` gives each log's md5 as published and its binary's md5 before its rows.
- `t7a.out` (Table 7a and §§2.2-2.3, 2.5): paced disciplined gossipsub and EIP-8529 beside it, each with and without
  the drop, at the three seeds. It gives the shares in time (`s41table.py`), the p99 delays per seed (`slotshares.py`),
  and for each log the bytes a node receives a slot at the socket (p50/p99 MB per tier) and the frames refused on
  arrival.
- `t16.out` (Table 16): `r844-sec210.py`'s output.
- `t16a.out` (Table 16a): each of lanes A-F. It gives the shares in time over the three seeds, and for each log the
  payload at all of its members by the cutoff in each slot and the frames refused on arrival.
- `t17.out` (Table 17): `readiness.py` for each of the fork's 34 cells, and `read-po.py` and `readiness.py` for each
  of seacast-go's 15.
- `t17a.out` (Table 17a): `readiness.py` for each of pq-orbit's steady cells, with the bytes at the socket and the
  frames refused on arrival.
- `t17b.out` (Table 17b): `readiness.py` for each of the 27 stress cells, with the payload at all members by the
  cutoff.

The tag pins no new code. The submodules stay as at `fullslot-pq-slot-7`.
