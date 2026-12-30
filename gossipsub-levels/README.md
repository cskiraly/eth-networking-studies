# Gossipsub-Plus and Gossipsub-PushPull in simulation: logs and tables

These are the logs behind [Gossipsub-Plus and Gossipsub-PushPull in simulation](https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull), its figures, and all of its results.

To look up a setting or a number, open [RESULTS.md](RESULTS.md). It holds the setup, every table and the limits, with an index for each of the two specifications.

| File | What it holds |
|---|---|
| `orbit.tar.xz` | 204 runs of PQ-Orbit's slot: six situations, ten variants, six seeds, and Anton Nashatyrev's setup with three seeds |
| `pushes.tar.xz` | 36 runs with one, two and four mesh peers to push to, push-pull for the block and the payload |
| `pushesall.tar.xz` | the same 36 with push-pull for every message |
| `pusheshome.tar.xz` | 24 runs with two and four mesh peers to push to, push-pull for every message, a home proposer and twelve seeds |
| `loads.tar.xz` | 42 runs of the two other loads: many large votes, and today's message sizes |
| `adoption.tar.xz` | 24 runs of networks where one node in ten follows Gossipsub-Plus |
| `home.tar.xz` | 36 runs with a home proposer, twelve seeds |
| `every.tar.xz` | 24 runs of the two other loads with push-pull for the block and payload, and for every message |
| `idontwant.tar.xz` | 12 runs at today's message sizes with the same two, and `IDONTWANT` for messages from 100 B on with push-pull for every message |
| `window.tar.xz` | 12 runs with request windows of 200 and 800 ms at today's message sizes, with silent peers |
| `ownwait.tar.xz` | 18 runs on the publisher's wait: 12 of Gossipsub-Plus without it, and 6 of plain gossipsub with it and with a home proposer. The runs to compare them with are in `orbit.tar.xz` |
| `twelveslots.tar.xz` | 102 runs of PQ-Orbit's slot with twelve slots each: 72 with three ways to choose the next peer to ask, half of them with nodes that leave requests unanswered, and 30 on the measured request window |
| `measured.tar.xz` | 30 runs of the two other loads with the measured request window. The runs to compare them with are in `loads.tar.xz`, `every.tar.xz` and `window.tar.xz` |
| `wants.tar.xz` | 204 runs of PQ-Orbit's slot where nodes say whether they want pushes, in three ways, and where only the publisher pushes, beside Gossipsub-Plus and push-pull for every message: the typical situation, a home proposer and silent peers, twelve seeds each |
| `pullwindow.tar.xz` | 24 runs with request windows of 200 and 800 ms at today's message sizes, push-pull for every message, with and without silent peers |
| `flag.tar.xz` | 156 runs of PQ-Orbit's slot where 0, 10, 50, 90 or 100 % of the nodes have push-pull and say that they take announcements, and the others run plain gossipsub or Gossipsub-Plus, twelve seeds |
| `whosays.tar.xz` | 144 runs of the same beside Gossipsub-Plus, with three choices of who says it, twelve other seeds |
| `cases.tar.xz` | 120 runs of Gossipsub-Plus and of the third of these choices, where the nodes below 500 Mbps say it: 72 with a home proposer, 24 of them with the two other choices, and 48 with silent peers, twelve seeds each |
| `sizes.tar.xz` | 45 runs of PQ-Orbit's slot with payloads of 2.03 and 4.05 MB, each with two request windows, and of plain gossipsub at the usual 1,048,576 B, three seeds. The other runs at that size to compare them with are in `whosays.tar.xz` |
| `sizesmore.tar.xz` | 24 runs of the same slot with a payload of 4.05 MB, for Gossipsub-Plus and push-pull for every message, with the usual and with longer latencies, with and without silent peers, three seeds. In five of them a check of the simulator failed, and their logs end with `FAIL`. `RESULTS.md` says why they count |
| `sizesagain.tar.xz` | 3 of these 24 runs again, on Wavetank v0.9.0: push-pull with longer latencies and without silent peers. One of them ends with `FAIL`, by the same check |
| `links.tar.xz` | 45 runs of the same slot with one queue on each link, with nodes that wait before they pass on a block or a payload, with both, and nine with neither, for plain gossipsub, Gossipsub-Plus and push-pull for every message, three seeds. The other runs to compare them with are in `orbit.tar.xz` |
| `hold.patch` | the change to Wavetank v0.9.0 for these waits, the setting `SMSG_HOLD_MS` |
| `live/` | three hours of Gossipsub-Plus on a live devnet beside plain gossipsub, block by block, the patch to Prysm that the nodes ran, and the simulation of the same nodes, with its own [README](live/README.md) |
| `live-pushpull/` | three hours on the same devnet in which a home node's neighbours push blocks to it or announce them, block by block, the patches that the nodes ran, and the results, in its own [README](live-pushpull/README.md) |
| `runs.csv` | for every run its log, the test binary's checksum, the wall time and the peak memory |
| `RESULTS.md` | the setup and all results |
| `figures/` | the note's five figures, `figures.json` with the numbers that they show, the script that draws them, and `render.sh`, which runs it |
| `figures/live.png` | the copies of a block that home nodes with 25/10 Mbps received on the devnet, from `live/` (left) and `live-pushpull/` (right, over QUIC three periods), at one scale, drawn by `figures/live_figure.py` |
| `tables.py` | computes the tables of `RESULTS.md` on Wavetank from the logs. The row from Anton Nashatyrev's report is copied. The check on a second simulator isn't part of it |
| `tables.txt` | what it prints: the document's tables, and more with figures that the document gives in its text only |

    for f in *.tar.xz; do tar xf $f; done
    python3 tables.py logs

The first line of a log has all settings of the run. The runs come from [Wavetank](https://github.com/cskiraly/wavetank-simulator), `adoption.tar.xz` from v0.6.0's code, `twelveslots.tar.xz` from a development version just before v0.7.0, `wants.tar.xz` from one just before v0.8.0, `pullwindow.tar.xz` from v0.8.0, `flag.tar.xz`, `whosays.tar.xz`, `cases.tar.xz` and `sizes.tar.xz` from two just before v0.9.0, `sizesmore.tar.xz` from an unpublished version that adds two settings to v0.9.0, both off in these runs, `sizesagain.tar.xz` from v0.9.0, `links.tar.xz` from v0.9.0 with `hold.patch`, and all others from one just before v0.6.0. Ten binaries therefore appear in the logs. The document says what changed between them ("Reproducing the runs").

Wavetank v0.9.0 can repeat the runs, those of `links.tar.xz` that have waits only with `hold.patch`. v0.8.0 can repeat all but `flag.tar.xz`, `links.tar.xz`, `whosays.tar.xz`, `cases.tar.xz`, `sizesagain.tar.xz` and the push-pull runs of `sizes.tar.xz` and `sizesmore.tar.xz`, and v0.6.0 has no settings for these, `wants.tar.xz` and `twelveslots.tar.xz`. For PQ-Orbit's slot, start from the scenario files in its `scenarios/pq-orbit/`; the section "PQ-Orbit's slot" of its `docs/scenarios.md` lists what to set for the other variants and situations. For the two other loads, the other numbers of pushes, the runs on the publisher's wait, those with twelve slots and those with larger payloads, take the settings from the first line of a log.

Two runs of one seed have the same network and the same scheduled senders. They differ a little in times and bytes, and what arrives when can change which block a vote is for and which aggregates are sent.

The logs are complete but for one thing: the path of the test binary is cut to its name.
