# Efficient networking for a post-quantum slot: logs and readers

The data of the ethresear.ch post *Efficient networking for a post-quantum slot*, for the numbers it does not take from the
full report, [*Gossipsub and SEACAST over a full post-quantum slot*](https://notes.ethereum.org/@cskiraly/pq-slot-over-seacast)
(its figures are at tag `fullslot-pq-slot-7`), and the post's six figures with the script that draws them. The cells
cover the aggregates alone, EIP-8529 beside paced disciplined gossipsub (Gossipsub-Plus in the post) with and without
the 12 s drop, paced disciplined gossipsub without the drop, its cells at the worst-case payload sizes, and PQ-Orbit's
slot. Every cell is the full-slot simulation of the report: 1,000 nodes in five tiers, four 12-second slots, every
kind of message.

## The logs

`logs/` holds 41 cell logs and 5 time-line CSVs, compressed with `xz -9`, under the paths the readers were run on. In
each log, the first line names the test binary by its md5 and gives the cell's environment.

- **The aggregates alone** (the companion measurement): every other kind on plain gossipsub, and only the aggregates'
  protocol changing. Gossipsub, EIP-8529 at its recommended values (sukunrt's go-waggle woof package) and SEACAST
  (seacast-go's binding, on the aggregates only, with pq-silver's hold), each at seeds 1024, 2048 and 3072 as the spec
  has the aggregators hold back, and each at seed 1024 with all 64 aggregates sent (`noskip_nosubset`): 12 logs.
  - `rarms/run-p1ro/`: SEACAST with all 64 sent and without pq-silver's hold (`aggruleoff`), seed 1024.
  - `rarms/run-t6/`: the full report's own EIP-8529 + gossipsub cell at seed 2048, on the same build as `run-sktl`'s
    without the time line. The package draws from a source the runtime seeds, so the two are two draws of one seed.
- **EIP-8529 beside paced disciplined gossipsub** (`rarms/run-skgxa/`, `rarms/run-skgxb/`): the aggregates on
  EIP-8529 and every other kind on paced disciplined gossipsub, at seeds 1024, 2048 and 3072 (`sm_gx_…_woofsk4_…`).
  Two controls ran on the same build: EIP-8529 + gossipsub at seed 2048 (`sm_gs_…_woofsk4_…`), which reproduces the
  report's cell (`run-t6`) within 15 points, and paced disciplined gossipsub with all 64 sent at seed 1024.
- **The same arm without the 12 s drop** (`rgx/noexp/run-skgx-1024/`, `-2048/`, `-3072/`): EIP-8529 beside paced
  disciplined gossipsub at the three seeds, with no `SMSG_EXPIRE`, so only EIP-8529's own window for the aggregates
  remains.
- **Paced disciplined gossipsub without the 12 s drop** (`rgx/noexp/run-1024/`, `-2048/`, `-3072/`): the report's gx
  cells with `SMSG_EXPIRE` left out, at the three seeds. The post's Figures 2 and 3 draw its gx from these.
- **At the worst-case payload sizes, with the drop** (`rarms/run-844a/`, `rarms/run-844b/`): paced disciplined
  gossipsub with a 1,677,293 B payload from a staking operator (`_pay1677293`), the same from a 50/25 home node
  (`_pay1677293_paypubhome`) and a 5,584,284 B payload from an operator (`_pay5584284`), each at the three seeds: 9 logs.
- **The time lines of Figure 4** (seed 2048, 50 ms bins, `_tl50`): gossipsub (`rctl/s2/tlink/`), EIP-8529 + gossipsub
  (`rarms/run-sktl/`), SEACAST (`r637/s2/run-02-b/tlink/`), and paced disciplined gossipsub with the drop
  (`rarms/run-gxtl/`) and without it (`rgx/noexp/run-gxtln-2048/`), each a `.timeline.csv` beside its log.
- **PQ-Orbit's slot at seed 1024** (`pqorbit/runs/`): gossipsub (`v7sizes/v2/`), paced disciplined gossipsub with the
  drop (`orbit-acdc/g/`) and without it (`orbit-acdc/x/`), and SEACAST with the columns at 21+21 (`orbit-acdc/s/`).
  These paths are relative to the lab's study directory; the others are relative to its `pqspec/`.

The cells ran on shared servers. In the published logs, `/home/simulator/` and `/home/devops/` in the binaries' and
time lines' paths are shortened to `~/` (59 lines in all); nothing else is changed. `MD5SUMS.logs` gives the md5 of
each decompressed file in `logs/` as published.

## The readers

`read/` holds the readers, copied unchanged from the lab where they were written:
- `agg_only.py`: the share of the votes held through the aggregates, and of the aggregates themselves, by the 12 s
  cutoff, per tier and slot;
- `aggsent.py`: the aggregates sent a slot, and how often each aggregator position sent;
- `agg_bytes.py`: the aggregates' bytes a node receives a slot (p50, MB), at the 100/50 and 50/25 tiers;
- `s41table.py` and `slotshares.py`: the shares in time and p99 delays of every kind, per tier and slot.

`bash rebuild.sh` decompresses the logs into a temporary directory, runs the readers and compares each reading with
the committed one in `out/` (it needs bash, xz and Python 3, no packages, and takes under a second):
- `part1.out`: the aggregates alone, the twelve cells;
- `extra.out`: `run-t6`'s cell and SEACAST without the hold;
- `aggsent.out`: the aggregates sent a slot;
- `agg_bytes.out`: the aggregates' bytes a node;
- `skgx.out`: EIP-8529 beside paced disciplined gossipsub, its control against the report's cell, its p99 delays per
  seed, and the bytes a node receives a slot at the socket.

`out/a6.out` compares paced disciplined gossipsub with and without the 12 s drop at the three seeds: the shares in time
(`s41table.py`), the p99 delays per seed (`slotshares.py`), the socket bytes a slot per tier, and the drop's counters.
`rebuild.sh` does not rebuild it: its cells with the drop are the full report's, whose logs are not in this
directory. The md5s in its first lines are those of the logs before the paths were shortened.

## The figures

`figures/` holds the post's six figures, and `draw/` the script that draws them, `post_figures.py`, with the modules
it imports from the full report's figures. Each figure is drawn as follows:
- `fig_post_slot.png` (Figure 1): the two slots' schedules, from the sizes in the script;
- `fig_post_seacast.png` (the unnumbered diagram): SEACAST's chunks, from the script alone;
- `fig_post_delivery.png` (Figure 2): the share in time by slot, from `data/share_by_slot.csv` for gossipsub,
  EIP-8529 + gossipsub and SEACAST, and from the three logs without the drop (`rgx/noexp/run-<seed>/`) for paced
  disciplined gossipsub;
- `fig_post_time_bytes.png` (Figure 3): the 50/25 tier's p99 delays and bytes a slot, from `data/sixarm_p99.csv` and
  `data/sixarm_bytes.csv` and the same three logs;
- `fig_post_traffic.png` (Figure 4): the 50/25 tier's downlink over the four slots, from the five time lines;
- `fig_post_expiry.png` (Figure 5): paced disciplined gossipsub with all 64 aggregates sent and the aggregates dropped
  at 12 s or at 24 s, from `data/deadlines.csv` (the full report's Tables 14 and 14a).

The CSVs keep the report's arm names: `cg` (gossipsub), `gx` (paced disciplined gossipsub), `sk` (EIP-8529 + gossipsub)
and `all` (SEACAST); `cn` (improved gossipsub) and `ub` (whole-message SEACAST) are the report's other two. The tiers
keep the logs' names: `pools` are the staking operators (10 Gbps), `vps` the VPS, and `upper`, `mid` and `home` the
200/100, 100/50 and 50/25 tiers.

`bash draw.sh` lays out the scripts, the CSVs, `read/slotshares.py` and the decompressed logs in a temporary directory
the way the scripts expect, draws the six figures there and compares each with the committed one (it needs Python 3
with pycairo and the Lato font). `bash draw.sh --write` also copies them into `figures/`. The scripts are the lab's,
with comments reworded and one change: `post_figures.py` skips its check of the post's table against the logs when the
post's text is not beside it, as here.
