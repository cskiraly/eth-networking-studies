# eth-networking-studies

One commit of this repository pins every piece of code behind one published networking
study: the client branch the measurements ran on, the library forks it built against, and
the measurement instruments. Each publication is a tag. Check out a tag, run
`git submodule update --init`, and every directory is at the commit the study used.

The four oldest tags were made in September 2026 from the posts' dates: those posts linked
repositories, not commits, so each directory is at the last commit on the linked branch before
the post went up, and each section says where that leaves a gap.

To cite a study, cite its publication and name this repository's tag for the code; each section
ends with a ready-made citation and its BibTeX. `CITATION.cff` describes the repository itself.

| tag | publication |
| --- | --- |
| `fulldas` | [FullDAS: towards massive scalability with 32MB blocks and beyond](https://ethresear.ch/t/fulldas-towards-massive-scalability-with-32mb-blocks-and-beyond/19529), 2024-05-11 |
| `discv5-crawler` | [Crawling the Ethereum discv5 network, fast](https://ethresear.ch/t/crawling-the-ethereum-discv5-network-fast/20962), 2024-11-12 |
| `batch-publishing` | [Improving DAS performance with GossipSub Batch Publishing](https://ethresear.ch/t/improving-das-performance-with-gossipsub-batch-publishing/21713), 2025-02-10 |
| `pppt` | [PPPT: Fighting the GossipSub Overhead with Push-Pull Phase Transition](https://ethresear.ch/t/pppt-fighting-the-gossipsub-overhead-with-push-pull-phase-transition/22118), 2025-04-09 |
| `rowdas` | [EIP-8371: RowDAS, distributed blobspace reconstruction](https://ethereum-magicians.org/t/eip-8371-rowdas-distributed-blobspace-reconstruction/29320), 2026-08-31 |
| `segmentation-part2` | [Wen fast payload broadcast? Segment, code, push, pull, and everything in between](https://ethresear.ch/t/wen-fast-payload-broadcast-segment-code-push-pull-and-everything-in-between/25913) and [EIP-8411: what segmented payload diffusion is made of](https://ethresear.ch/t/eip-8411-what-segmented-payload-diffusion-is-made-of/26025), 2026-09-17 |
| `shadow-crosscheck` | [EIP-8411 payload segmentation under the Shadow simulator](https://ethresear.ch/t/eip-8411-payload-segmentation-under-the-shadow-simulator/26070) and its technical report [EIP-8411 payload segmentation under Shadow: a cross-check of the simulations](https://notes.ethereum.org/@cskiraly/EIP-8411-shadow-cross-check), 2026-09-23 |
| `seacast-u1` | [SEACAST: fast, lean, sampled broadcast for Ethereum, with an executable spec and a formal model](https://ethresear.ch/t/seacast-fast-lean-sampled-broadcast-for-ethereum-with-an-executable-spec-and-a-formal-model/26167), version 1 of its living text, [`seacast/`](seacast/), and its record, 2026-10-29 |
| `eip-8288-networking` | [EIP-8288 First Questions](https://claude.ai/artifact/18s7FFBBddd3YMFz2kcQHv), version 11, and the first version of its record, [`eip-8288/`](eip-8288/), 2026-11-11 |
| `seacast-u2` | [SEACAST: fast, lean, sampled broadcast for Ethereum, with an executable spec and a formal model](https://ethresear.ch/t/seacast-fast-lean-sampled-broadcast-for-ethereum-with-an-executable-spec-and-a-formal-model/26167), version 2 of its living text, [`seacast/`](seacast/), and its record, [`seacast/updates/u2/`](seacast/updates/u2/), 2026-11-17 |
| `eip-8288-networking-2` | [EIP-8288: the networking side of recursive aggregation](https://ethresear.ch/t/eip-8288-the-networking-side-of-recursive-aggregation/26263) and its reader page, [EIP-8288 First Questions](https://claude.ai/artifact/18s7FFBBddd3YMFz2kcQHv), version 11, and the record's second version, [`eip-8288/`](eip-8288/), which adds 2,299 runs, 2026-11-18 |
| `seacast-u3` | [SEACAST: fast, lean, sampled broadcast for Ethereum, with an executable spec and a formal model](https://ethresear.ch/t/seacast-fast-lean-sampled-broadcast-for-ethereum-with-an-executable-spec-and-a-formal-model/26167), version 3 of its living text, [`seacast/`](seacast/), and its record, [`seacast/updates/u3/`](seacast/updates/u3/), 2026-11-26 |
| `woof-variants` | [WOOF protocol variants: performance and adversarial evaluation](https://notes.ethereum.org/@cskiraly/woof-protocol-variants), its figures, [`woof/figures/`](woof/figures/), 2026-12-03 |
| `eip-8411-schedules` | [Wildcomb and #12671: two schedules for EIP-8411's payload over Waggle](https://notes.ethereum.org/@cskiraly/eip-8411-wildcomb), its figures, [`eip-8411-schedules/figures/`](eip-8411-schedules/figures/), 2026-12-03 |
| `fullslot-pq-slot` | Gossipsub and SEACAST over a full post-quantum slot, a note on notes.ethereum.org, its figures, [`fullslot/figures/`](fullslot/figures/), 2026-12-05 |
| `fullslot-pq-slot-2` | Gossipsub and SEACAST over a full post-quantum slot, its figures after the update of 9 December, [`fullslot/figures/`](fullslot/figures/), 2026-12-09 |
| `fullslot-pq-slot-3` | [Gossipsub and SEACAST over a full post-quantum slot](https://notes.ethereum.org/@cskiraly/pq-slot-over-seacast), its figures after the update of 11 December with six arms, [`fullslot/figures/`](fullslot/figures/), 2026-12-11 |
| `fullslot-pq-slot-4` | [Gossipsub and SEACAST over a full post-quantum slot](https://notes.ethereum.org/@cskiraly/pq-slot-over-seacast), its figures after the evening update of 11 December, SEACAST at 21 + 21 in §2.7–2.9, [`fullslot/figures/`](fullslot/figures/), 2026-12-11 |
| `fullslot-pq-slot-5` | [Gossipsub and SEACAST over a full post-quantum slot](https://notes.ethereum.org/@cskiraly/pq-slot-over-seacast), its figures after the update of 16 December, with five arms and §2.9 at three seeds, [`fullslot/figures/`](fullslot/figures/), 2026-12-16 |
| `fullslot-pq-slot-6` | [Gossipsub and SEACAST over a full post-quantum slot](https://notes.ethereum.org/@cskiraly/pq-slot-over-seacast), its figures after the second update of 16 December, with Figures 4 and 5 at five arms, [`fullslot/figures/`](fullslot/figures/), 2026-12-16 |
| `fullslot-pq-slot-7` | [Gossipsub and SEACAST over a full post-quantum slot](https://notes.ethereum.org/@cskiraly/pq-slot-over-seacast), its figures after the update of 21 December, with Figure 7 at five arms and the pools renamed staking operators, [`fullslot/figures/`](fullslot/figures/), 2026-12-21 |
| `pq-slot-four-arms` | Efficient networking for a post-quantum slot, a post on ethresear.ch that sums up the full-slot report, its logs, readers and figures, [`fullslot/four-arms/`](fullslot/four-arms/), 2026-12-21 |
| `bytes-a-slot` | [What a node must receive in a post-quantum slot](https://notes.ethereum.org/@cskiraly/pq-slot-bytes), its figures and scripts, [`bytes-a-slot/`](bytes-a-slot/), 2026-12-07 |
| `vote-mtu` | [The MTU budget for post-quantum votes](https://notes.ethereum.org/@cskiraly/pq-vote-mtu), its model, measurements and list of pinned sources, [`vote-mtu/`](vote-mtu/), 2026-12-07 |
| `bytes-a-slot-2` | [What a node must receive in a post-quantum slot](https://notes.ethereum.org/@cskiraly/pq-slot-bytes), its figures and scripts with the note's terms in their labels, [`bytes-a-slot/`](bytes-a-slot/), 2026-12-07 |
| `bytes-a-slot-3` | [What a node must receive in a post-quantum slot](https://notes.ethereum.org/@cskiraly/pq-slot-bytes), its model and figures at the specification's head of 7 December 2026, which the note's update box cites, [`bytes-a-slot/`](bytes-a-slot/), 2026-12-08 |
| `bytes-a-slot-4` | [What a node must receive in a post-quantum slot](https://notes.ethereum.org/@cskiraly/pq-slot-bytes), its figures and scripts for the revision of 11 December 2026, which adds pq-orbit, [`bytes-a-slot/`](bytes-a-slot/), 2026-12-11 |
| `bytes-a-slot-5` | [What a node must receive in a post-quantum slot](https://notes.ethereum.org/@cskiraly/pq-slot-bytes), its figures and scripts for the update of 22 December 2026: the specifications of 15-18 December, the payload at 200M gas and the transactions' signatures, [`bytes-a-slot/`](bytes-a-slot/), 2026-12-22 |
| `fullslot-pq-slot-8` | [Gossipsub and SEACAST over a full post-quantum slot](https://notes.ethereum.org/@cskiraly/pq-slot-over-seacast), the logs and readers of its update 9, behind Tables 7a, 16, 16a, 17, 17a and 17b, [`fullslot/pq-slot-8/`](fullslot/pq-slot-8/), 2026-12-22 |
| `pq-slot-code` | [Efficient networking for a post-quantum slot](https://ethresear.ch/t/efficient-networking-for-a-post-quantum-slot/26514) and [Gossipsub and SEACAST over a full post-quantum slot](https://notes.ethereum.org/@cskiraly/pq-slot-over-seacast), the code of the 17 test binaries whose cells they read, 2026-12-22 |
| `pre-distribution` | Rebuilding Ethereum blocks and payloads from data the network already holds, a note on notes.ethereum.org, and its ethresear.ch post, their mempool queries, data and figures, [`pre-distribution/`](pre-distribution/), 2026-12-23 |
| `bytes-a-slot-6` | [What a node must receive in a post-quantum slot](https://notes.ethereum.org/@cskiraly/pq-slot-bytes), its figures and scripts for the update of 23 December 2026, which adds pq-orbit's largest block and the largest payload, [`bytes-a-slot/`](bytes-a-slot/), 2026-12-23 |
| `gossipsub-levels` | [Gossipsub-Plus and Gossipsub-PushPull in simulation](https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull), its logs and tables, [`gossipsub-levels/`](gossipsub-levels/), 2026-12-26 |
| `gossipsub-levels-2` | [Gossipsub-Plus and Gossipsub-PushPull in simulation](https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull), its figures, all of its results, and the logs and tables behind them, after the note was written anew, [`gossipsub-levels/`](gossipsub-levels/), 2026-12-27 |
| `gossipsub-levels-3` | [Gossipsub-Plus and Gossipsub-PushPull in simulation](https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull), its figures, all of its results, and the logs and tables behind them, with simulations of nodes that say whether they want pushes, [`gossipsub-levels/`](gossipsub-levels/), 2026-12-27 |
| `gossipsub-levels-4` | [Gossipsub-Plus and Gossipsub-PushPull in simulation](https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull), its figures, all of its results, and the logs and tables behind them, with simulations of networks where push-pull comes in step by step, [`gossipsub-levels/`](gossipsub-levels/), 2026-12-27 |
| `gossipsub-levels-5` | [Gossipsub-Plus and Gossipsub-PushPull in simulation](https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull), its figures, all of its results, and the logs and tables behind them, with simulations of payloads of 2 and 4 MB, [`gossipsub-levels/`](gossipsub-levels/), 2026-12-29 |
| `gossipsub-levels-6` | [Gossipsub-Plus and Gossipsub-PushPull in simulation](https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull), its figures, all of its results, and the logs and tables behind them, with simulations of 4 MB payloads with silent peers and longer latencies, [`gossipsub-levels/`](gossipsub-levels/), 2026-12-29 |
| `gossipsub-levels-7` | [Gossipsub-Plus and Gossipsub-PushPull in simulation](https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull), its figures, all of its results, and the logs and tables behind them, with two hours of Gossipsub-Plus on a live devnet, [`gossipsub-levels/`](gossipsub-levels/), 2026-12-29 |
| `gossipsub-levels-8` | [Gossipsub-Plus and Gossipsub-PushPull in simulation](https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull), its figures, all of its results, and the logs and tables behind them, with simulations of one queue on each link and of nodes that wait, and three hours on a live devnet, [`gossipsub-levels/`](gossipsub-levels/), 2026-12-30 |

## `gossipsub-levels-8`

The figures, all results, the logs and the tables of [*Gossipsub-Plus and Gossipsub-PushPull in simulation*](https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull), with 45 runs that test two
simplifications of the earlier ones: one queue on each link in place of fair ones, and nodes that wait before they pass on a block or a payload.
`gossipsub-levels/links.tar.xz` has their logs, and `hold.patch` the change to Wavetank v0.9.0 for the waits. `gossipsub-levels/live/` now has three
hours on orb-devnet-1, the third one with fair queues. [`gossipsub-levels/RESULTS.md`](gossipsub-levels/RESULTS.md) has the results in the sections
"On a live devnet" and "One queue on a link, and nodes that wait". The note's figures didn't change, and neither did any earlier log.

**Cite as.** Csaba Kiraly, "Gossipsub-Plus and Gossipsub-PushPull in simulation", notes.ethereum.org, 26 December 2026, updated 30 December 2026, <https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull>. Data and code:
<https://github.com/cskiraly/eth-networking-studies>, tag `gossipsub-levels-8`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026gossipsublevels,
  author       = {Kiraly, Csaba},
  title        = {{Gossipsub-Plus} and {Gossipsub-PushPull} in simulation},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  url          = {https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull},
  note         = {Data and code: \url{https://github.com/cskiraly/eth-networking-studies}, tag gossipsub-levels-8}
}
```

</details>

## `gossipsub-levels-7`

The figures, all results, the logs and the tables of [*Gossipsub-Plus and Gossipsub-PushPull in simulation*](https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull), with the first
measurements on a live network. `gossipsub-levels/live/` has what two Prysm nodes with Gossipsub-Plus and two with plain gossipsub received
and requested on orb-devnet-1 in two separate hours, the patch that they ran, and the simulation of the same nodes.
[`gossipsub-levels/RESULTS.md`](gossipsub-levels/RESULTS.md) has the results in the section "On a live devnet", and its limits now say what the
simulated links and nodes leave out. The note and its figures didn't change, and neither did any log of the earlier simulations.

**Cite as.** Csaba Kiraly, "Gossipsub-Plus and Gossipsub-PushPull in simulation", notes.ethereum.org, 26 December 2026, updated 27 December 2026, <https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull>. Data and code:
<https://github.com/cskiraly/eth-networking-studies>, tag `gossipsub-levels-7`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026gossipsublevels,
  author       = {Kiraly, Csaba},
  title        = {{Gossipsub-Plus} and {Gossipsub-PushPull} in simulation},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  url          = {https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull},
  note         = {Data and code: \url{https://github.com/cskiraly/eth-networking-studies}, tag gossipsub-levels-7}
}
```

</details>

## `gossipsub-levels-6`

The figures, all results, the logs and the tables of [*Gossipsub-Plus and Gossipsub-PushPull in simulation*](https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull), with 27 more
simulations of 1,000 nodes and a payload of 4 MB. `sizesmore.tar.xz` has 24 runs of Gossipsub-Plus and of push-pull for every message, with
the usual and with longer latencies, with and without silent peers. `sizesagain.tar.xz` has three of these runs again, on Wavetank v0.9.0.
[`gossipsub-levels/RESULTS.md`](gossipsub-levels/RESULTS.md) has their results in the section "With silent peers and longer latencies". The note
and its figures didn't change. The folder now holds 1320 logs (68 MB). Every earlier log is unchanged. The tag pins no new code, and the
submodules stay as they were.

**Cite as.** Csaba Kiraly, "Gossipsub-Plus and Gossipsub-PushPull in simulation", notes.ethereum.org, 26 December 2026, updated 27 December 2026, <https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull>. Data and code:
<https://github.com/cskiraly/eth-networking-studies>, tag `gossipsub-levels-6`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026gossipsublevels,
  author       = {Kiraly, Csaba},
  title        = {{Gossipsub-Plus} and {Gossipsub-PushPull} in simulation},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  url          = {https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull},
  note         = {Data and code: \url{https://github.com/cskiraly/eth-networking-studies}, tag gossipsub-levels-6}
}
```

</details>

## `gossipsub-levels-5`

The figures, all results, the logs and the tables of [*Gossipsub-Plus and Gossipsub-PushPull in simulation*](https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull), with 45 more
simulations of 1,000 nodes, `sizes.tar.xz`. They have payloads of 2 and 4 MB, with plain gossipsub, Gossipsub-Plus and push-pull for every
message, and the last two run with two request windows. [`gossipsub-levels/RESULTS.md`](gossipsub-levels/RESULTS.md) has their results in the
section "Larger payloads". The note and its figures didn't change. The new push-pull runs need Wavetank v0.9.0. The folder now holds 1293 logs
(66 MB). Every earlier log is unchanged. The tag pins no new code, and the submodules stay as they were.

**Cite as.** Csaba Kiraly, "Gossipsub-Plus and Gossipsub-PushPull in simulation", notes.ethereum.org, 26 December 2026, updated 27 December 2026, <https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull>. Data and code:
<https://github.com/cskiraly/eth-networking-studies>, tag `gossipsub-levels-5`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026gossipsublevels,
  author       = {Kiraly, Csaba},
  title        = {{Gossipsub-Plus} and {Gossipsub-PushPull} in simulation},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  url          = {https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull},
  note         = {Data and code: \url{https://github.com/cskiraly/eth-networking-studies}, tag gossipsub-levels-5}
}
```

</details>

## `gossipsub-levels-4`

The figures, all results, the logs and the tables of [*Gossipsub-Plus and Gossipsub-PushPull in simulation*](https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull), with 444 more
simulations of 1,000 nodes. In 420 of them only some nodes have push-pull, or all do, and nodes tell their peers that they take announcements
in place of pushes: `flag.tar.xz`, `whosays.tar.xz` and `cases.tar.xz`. [`gossipsub-levels/RESULTS.md`](gossipsub-levels/RESULTS.md) has their
results in the section "When push-pull comes in step by step", and the note in its questions and answers. The other 24, `pullwindow.tar.xz`,
compare two request windows for push-pull at today's message sizes. The runs need Wavetank v0.9.0. The folder now holds 1248 logs
(64 MB). Every earlier log is unchanged. The tag pins no new code, and the submodules stay as they were.

**Cite as.** Csaba Kiraly, "Gossipsub-Plus and Gossipsub-PushPull in simulation", notes.ethereum.org, 26 December 2026, updated 27 December 2026, <https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull>. Data and code:
<https://github.com/cskiraly/eth-networking-studies>, tag `gossipsub-levels-4`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026gossipsublevels,
  author       = {Kiraly, Csaba},
  title        = {{Gossipsub-Plus} and {Gossipsub-PushPull} in simulation},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  url          = {https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull},
  note         = {Data and code: \url{https://github.com/cskiraly/eth-networking-studies}, tag gossipsub-levels-4}
}
```

</details>

## `gossipsub-levels-3`

The figures, all results, the logs and the tables of [*Gossipsub-Plus and Gossipsub-PushPull in simulation*](https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull), with 204 more
simulations of 1,000 nodes, in `wants.tar.xz`. In them, nodes say whether they want pushes or only announcements, or only the publisher
pushes. [`gossipsub-levels/RESULTS.md`](gossipsub-levels/RESULTS.md) has their results in the section "When nodes say whether they want
pushes", and the note in its questions and answers. The runs need Wavetank v0.8.0. The folder now holds 804 logs (43 MB). The
note's Figures 2 to 4 now also show the variant in which the fast nodes ask for pushes. Every earlier log is unchanged. The tag pins no new
code, and the submodules stay as they were.

**Cite as.** Csaba Kiraly, "Gossipsub-Plus and Gossipsub-PushPull in simulation", notes.ethereum.org, 26 December 2026, updated 27 December 2026, <https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull>. Data and code:
<https://github.com/cskiraly/eth-networking-studies>, tag `gossipsub-levels-3`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026gossipsublevels,
  author       = {Kiraly, Csaba},
  title        = {{Gossipsub-Plus} and {Gossipsub-PushPull} in simulation},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  url          = {https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull},
  note         = {Data and code: \url{https://github.com/cskiraly/eth-networking-studies}, tag gossipsub-levels-3}
}
```

</details>

## `gossipsub-levels-2`

The figures, all results, the logs and the tables of [*Gossipsub-Plus and Gossipsub-PushPull in simulation*](https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull). The note was
written anew, to tell what follows from the simulations. The setup, every table and the limits are now in
[`gossipsub-levels/RESULTS.md`](gossipsub-levels/RESULTS.md), with an index for each of the two specifications.
[`gossipsub-levels/figures/`](gossipsub-levels/figures/) has the note's figures and the script that draws them from the logs. Since the tag
`gossipsub-levels`, there are also 30 more simulations of 1,000 nodes, in `measured.tar.xz`: the request window that a router measures for
each peer, with many large votes and at today's message sizes. The folder now holds 600 logs (34 MB). Every earlier log is
unchanged. The tag pins no new code, and the submodules stay as they were.

**Cite as.** Csaba Kiraly, "Gossipsub-Plus and Gossipsub-PushPull in simulation", notes.ethereum.org, 26 December 2026, updated 27 December 2026, <https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull>. Data and code:
<https://github.com/cskiraly/eth-networking-studies>, tag `gossipsub-levels-2`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026gossipsublevels,
  author       = {Kiraly, Csaba},
  title        = {{Gossipsub-Plus} and {Gossipsub-PushPull} in simulation},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  url          = {https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull},
  note         = {Data and code: \url{https://github.com/cskiraly/eth-networking-studies}, tag gossipsub-levels-2}
}
```

</details>

## `gossipsub-levels`

The logs and tables of [*Gossipsub-Plus and Gossipsub-PushPull in simulation*](https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull), a note on notes.ethereum.org. It compares
plain gossipsub with two specifications proposed to ethereum/network-specs: Gossipsub-Plus, which changes how a router requests
messages and spreads its gossip, and Gossipsub-PushPull, where a router that forwards a message usually pushes it to two mesh peers and announces it to the others.
[`gossipsub-levels/`](gossipsub-levels/) holds the logs of 570 simulations of 1,000 nodes, packed by group (32 MB), a list of the
runs, and `tables.py`, which computes the note's tables of results on Wavetank from the logs. The row from Anton Nashatyrev's report is copied, and the check on a second simulator isn't part of it. Its README says
which file holds what.

The simulator is [Wavetank](https://github.com/cskiraly/wavetank-simulator). v0.7.0 can repeat the runs; most of them ran on a development version
just before v0.6.0. The tag pins no new code, and the submodules stay as they were.

**Cite as.** Csaba Kiraly, "Gossipsub-Plus and Gossipsub-PushPull in simulation", notes.ethereum.org, 26 December 2026, <https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull>. Data and code:
<https://github.com/cskiraly/eth-networking-studies>, tag `gossipsub-levels`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026gossipsublevels,
  author       = {Kiraly, Csaba},
  title        = {{Gossipsub-Plus} and {Gossipsub-PushPull} in simulation},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  url          = {https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull},
  note         = {Data and code: \url{https://github.com/cskiraly/eth-networking-studies}, tag gossipsub-levels}
}
```

</details>

## `bytes-a-slot-6`

The figures and scripts of
[*What a node must receive in a post-quantum slot*](https://notes.ethereum.org/@cskiraly/pq-slot-bytes) as updated on
23 December 2026, which the note links at this tag. Since `bytes-a-slot-5`, `python3 traffic.py worst` gives pq-orbit's
floor with its largest block (1,024 signatures, 2.33 MB), with the largest payload that compression cannot shrink at
200M gas (about 5.6 MB, derived from the gas rules scheduled for Glamsterdam), and with both (9.0 MB for a node with 8
columns). `plot_traffic.py` draws the new figure, `fig_worst_case.png`; its right panel copies its counts from Tables 17a
and 17b of [*Gossipsub and SEACAST over a full post-quantum
slot*](https://notes.ethereum.org/@cskiraly/pq-slot-over-seacast). The other two figures and every earlier number are
unchanged.

**Cite as.** Csaba Kiraly, "What a node must receive in a post-quantum slot", notes.ethereum.org, 8 December 2026,
updated 23 December 2026, <https://notes.ethereum.org/@cskiraly/pq-slot-bytes>. Data and code:
<https://github.com/cskiraly/eth-networking-studies>, tag `bytes-a-slot-6`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026bytesaslot,
  author       = {Kiraly, Csaba},
  title        = {What a node must receive in a post-quantum slot},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  url          = {https://notes.ethereum.org/@cskiraly/pq-slot-bytes},
  note         = {Posted 2026-12-08, updated 2026-12-23. Data and code: \url{https://github.com/cskiraly/eth-networking-studies}, tag bytes-a-slot-6}
}
```

</details>

## `pre-distribution`

The mempool measurement and the figures of *Rebuilding Ethereum blocks and payloads from data the network already
holds*, a note on notes.ethereum.org, and of its post on ethresear.ch. The note asks which parts of a block or payload
the network already holds before the block is released, and what a producer would gain by sending references to those
parts instead of the bytes. Its measurement compares three hours of canonical mainnet payloads (3 December 2026 16:00,
6 December 22:00 and 8 December 10:00 UTC) with the transactions ethPandaOps' Xatu mempool sentries reported before
each payload's slot. [`pre-distribution/`](pre-distribution/) holds:

- `xatu/`, the ClickHouse queries and `run.sh`, which reruns them for one hour with ethPandaOps' `panda` CLI and read
  access to Xatu; `xatu/out/<hour>/`, their outputs as JSON (counts, bytes and gas per payload, per transaction type and
  per collector, with no transaction hashes or contents), which suffice to reproduce every number offline; and the
  scripts that summarise them (`analyse.py`, `union_by_type.py`, `tails_by_country.py`).
- `check_numbers.py`, which recomputes the hourly shares and the median savings the texts quote:
  `python3 -I pre-distribution/check_numbers.py pre-distribution/xatu/out`.
- `figures/`, the note's three figures in light and dark (Figures 1 and 3 are schematic), and `pd_figs.py` with
  `render.sh`, which first recomputes the texts' mempool numbers from `xatu/out/` and stops if one differs
  (`bash pre-distribution/figures/render.sh`; Python 3 and `uv` for matplotlib 3.11.2).

Data: [ethPandaOps Xatu](https://github.com/ethpandaops/xatu).

The tag pins no new code. The submodules stay as at `pq-slot-code`.

**Cite as.** Csaba Kiraly, "Rebuilding Ethereum blocks and payloads from data the network already holds",
notes.ethereum.org, December 2026. Data and code: <https://github.com/cskiraly/eth-networking-studies>, tag
`pre-distribution`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026rebuildingblocks,
  author       = {Kiraly, Csaba},
  title        = {Rebuilding {Ethereum} blocks and payloads from data the network already holds},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  note         = {Data and code: \url{https://github.com/cskiraly/eth-networking-studies}, tag pre-distribution}
}
```

</details>

## `pq-slot-code`

The code behind *Efficient networking for a post-quantum slot* and *Gossipsub and SEACAST over a full post-quantum
slot*: the source of each of the 17 test binaries whose cell logs the two texts read. Every cell log's first line
names its binary by md5. The table below gives, for each binary, the Prysm snapshot it was built from, the sibling
commits beside it, and the Go toolchain. The logs are at the texts' own tags: `pq-slot-four-arms`,
`fullslot-pq-slot-8` and the figures' `fullslot-pq-slot-7`.

| directory | repository | commit | role |
| --- | --- | --- | --- |
| `prysm/` | [cskiraly/prysm](https://github.com/cskiraly/prysm), branch `payload-segmentation-snapshot` | `859b393f2f` | the last of 17 snapshots on `d0027569e7` (`seacast-u3`), one commit per binary |
| `seacast-go/` | [cskiraly/seacast-go](https://github.com/cskiraly/seacast-go), branch `snapshot-pq-slot` | `2d3bbc2` | new: the seacast-go that most of the binaries with Waggle were built with; the branch is its history since v0.7.1 |
| `go-waggle/` | [cskiraly/go-waggle](https://github.com/cskiraly/go-waggle), branch `woof-copy` | `49bc0b2` | new: sukunrt's woof package (`sukunrt/go-waggle`, branch `woof`, MIT) copied onto `ae42343` |
| `eth-networking-lab/` | [cskiraly/eth-networking-lab](https://github.com/cskiraly/eth-networking-lab), branch `main` | `f108f3b` | unchanged; every binary was built with it |

Each snapshot is the research tree the binary was built from, without the research notes, with the `testing/segstudy`
package of the earlier snapshots, and with code comments that cited the research notes rewritten line for line; the
code and its string literals are as they ran. Its commit message names the research commit, the binary's md5 and
what the binary ran.

| md5 | Prysm snapshot | Go | seacast-go | go-waggle | what the texts read |
| --- | --- | --- | --- | --- | --- |
| `a4fad386` | `414c0ce49e` | 1.26.5 | – | – | note: Table 4's SEACAST and Gossipsub-Plus, gossipsub at seed 1024, Table 7a's Gossipsub-Plus with and without the 12 s drop, Table 16's gossipsub, SEACAST and Gossipsub-Plus, and Table 16a's lanes A–C; post: Gossipsub-Plus without the 12 s drop and at the worst-case payload sizes, gossipsub with all 64 aggregates sent |
| `0ad4ada1` | `9c596c9a55` | 1.26.5 | – | – | note: gossipsub at seeds 2048 and 3072 |
| `5c9329e6` | `814ae16520` | 1.26.5 | – | – | post: Figure 4's time lines of gossipsub, SEACAST and Gossipsub-Plus |
| `65c218bb` | `a7f5e2f6b1` | 1.26.6 | `bd771ab` | `ae42343` ¹ | post: gossipsub on the aggregates alone |
| `4665c755` | `64a7372e7c` | 1.26.6 | `2d3bbc2` | `49bc0b2` | note: EIP-8529 in Table 4 and §2.7–2.9, and Table 16's EIP-8529 + gossipsub; post: EIP-8529 on the aggregates alone, and the report's EIP-8529 + gossipsub cell |
| `e793bf03` | `b2a38eac45` | 1.26.6 | `2d3bbc2` | `49bc0b2` | post: Figure 4's EIP-8529 time line |
| `215b9eb3` | `a476bea6ca` | 1.26.6 | `2d3bbc2` | `49bc0b2` | post: SEACAST on the aggregates alone |
| `96ca7868` | `d4ff874a2b` | 1.26.6 | `2d3bbc2` | `49bc0b2` | note: EIP-8529 in §2.7–2.9, with StopFetching in Table 13's footnote |
| `767a12dc` | `064eedcbbe` | 1.26.5 | – | – | note: §2.7–2.9 at seed 1024 |
| `f772d08f` | `a0d19e35d1` | 1.26.5 | – | – | note: Figures 4 and 5, whole-message SEACAST's time line |
| `dbb72eee` | `9b5a0e4131` | 1.26.6 | `2d3bbc2` | `49bc0b2` | note: EIP-8529 in §2.7–2.9, with StopFetching in Table 13's footnote |
| `d11cfe66` | `4d835eeeab` | 1.26.5 | – | – | note: §2.7–2.9 at seed 1024, and Gossipsub-Plus with all 16 committees |
| `c52aade4` | `b068bb7516` | 1.26.5 | – | – | note: whole-message SEACAST in Table 4, and §2.7–2.9 |
| `8e43df0c` | `52c8750103` | 1.26.6 | `2d3bbc2` | `49bc0b2` | note: EIP-8529 with all 16 committees (Table 14's footnote ⁴) |
| `ffce9736` | `7800e5cea4` | 1.26.6 | v0.7.0 ² | `ae42343` ¹ | note: Table 17's gossipsub and SEACAST at seed 1024, and Tables 17a and 17b; post: PQ-Orbit's slot |
| `a0f7b6bf` | `bd2090692e` | 1.26.6 | `2d3bbc2` | `49bc0b2` | note: §2.5, EIP-8529 beside Gossipsub-Plus, in Table 7a with and without the 12 s drop, and Table 16a's lanes D–F; post: the same, with and without the 12 s drop, and SEACAST on the aggregates alone without pq-silver's hold |
| `3e13e926` | `859b393f2f` | 1.26.6 | v0.7.0 ² | `ae42343` ¹ | note: Table 17's Gossipsub-Plus, and its gossipsub and SEACAST at seeds 2048 and 3072 and at the larger payloads |

¹ The binary's `go.mod` takes go-waggle by module version, at `cskiraly/go-waggle` `ae42343`, and doesn't use
`go-waggle/`.
² The binary was built with a research commit of seacast-go whose Go code is v0.7.0's (`87746f9`): the two differ only
in the README, `CITATION.cff` and five test files, which a Prysm build doesn't compile.

To build a row, check out the tag, set the snapshot and the row's seacast-go, and build the harness with the row's
toolchain:

```sh
git checkout pq-slot-code && git submodule update --init
git -C prysm checkout <Prysm snapshot>
git -C seacast-go checkout <seacast-go>   # rows with a seacast-go only
cd prysm && GOTOOLCHAIN=go<Go> go test -c -o segmentintegrationtest.test ./beacon-chain/p2p/segmentintegrationtest/
```

Each snapshot was compiled this way before the tag was made. A rebuild doesn't give the logged md5, because a binary
holds its source paths and build ids.

**Cite as.** Csaba Kiraly, "Efficient networking for a post-quantum slot", ethresear.ch, 22 December 2026,
<https://ethresear.ch/t/efficient-networking-for-a-post-quantum-slot/26514>. Data and code:
<https://github.com/cskiraly/eth-networking-studies>, tags `pq-slot-four-arms` and `pq-slot-code`.

**Cite as.** Csaba Kiraly, "Gossipsub and SEACAST over a full post-quantum slot", notes.ethereum.org, 5 December 2026,
updated 22 December 2026, <https://notes.ethereum.org/@cskiraly/pq-slot-over-seacast>. Data and code:
<https://github.com/cskiraly/eth-networking-studies>, tags `fullslot-pq-slot-8` and `pq-slot-code`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026pqfourarms,
  author       = {Kiraly, Csaba},
  title        = {Efficient networking for a post-quantum slot},
  howpublished = {ethresear.ch},
  year         = {2026},
  month        = dec,
  url          = {https://ethresear.ch/t/efficient-networking-for-a-post-quantum-slot/26514},
  note         = {Posted 2026-12-22. Data and code: \url{https://github.com/cskiraly/eth-networking-studies}, tags pq-slot-four-arms and pq-slot-code}
}

@misc{kiraly2026fullslotpq,
  author       = {Kiraly, Csaba},
  title        = {Gossipsub and {SEACAST} over a full post-quantum slot},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  url          = {https://notes.ethereum.org/@cskiraly/pq-slot-over-seacast},
  note         = {Posted 2026-12-05, updated 2026-12-22. Data and code: \url{https://github.com/cskiraly/eth-networking-studies}, tags fullslot-pq-slot-8 and pq-slot-code}
}
```

</details>

## `fullslot-pq-slot-8`

The logs and readers behind update 9 of *Gossipsub and SEACAST over a full post-quantum slot*. The update names paced
disciplined gossipsub "Gossipsub-Plus" and adds four tables:
- Table 7a: the arm and EIP-8529 beside it without the 12 s drop;
- Table 16a: the worst-case payloads without the drop;
- Table 17a: pq-orbit's steady slot at v7's sizes;
- Table 17b: pq-orbit's stress slots at Izar's sizes.

It also corrects Table 17's count for a home builder under Gossipsub-Plus to 99 receivers. The tag adds the logs of
Tables 16 and 17, the worst-case payloads in PQ-Gasper's and pq-orbit's earlier slots, which no earlier tag held.

[`fullslot/pq-slot-8/`](fullslot/pq-slot-8/) holds 133 cell logs (2.3 MB, compressed), the reader that is new here,
and a script that rebuilds every reading from these logs and the post's in `fullslot/four-arms/` and compares it with
the committed one (`bash rebuild.sh`). Its README lists each log and the table that reads it. The figures don't change:
[`fullslot/figures/`](fullslot/figures/) is as at `fullslot-pq-slot-7`.

The tag pins no new code. The submodules stay as at `fullslot-pq-slot-7`.

**Cite as.** Csaba Kiraly, "Gossipsub and SEACAST over a full post-quantum slot", notes.ethereum.org, 5 December 2026,
updated 22 December 2026, <https://notes.ethereum.org/@cskiraly/pq-slot-over-seacast>. Data and code:
<https://github.com/cskiraly/eth-networking-studies>, tag `fullslot-pq-slot-8`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026fullslotpq,
  author       = {Kiraly, Csaba},
  title        = {Gossipsub and {SEACAST} over a full post-quantum slot},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  url          = {https://notes.ethereum.org/@cskiraly/pq-slot-over-seacast},
  note         = {Posted 2026-12-05, updated 2026-12-22. Data and code: \url{https://github.com/cskiraly/eth-networking-studies}, tag fullslot-pq-slot-8}
}
```

</details>

## `bytes-a-slot-5`

The figures and scripts of
[*What a node must receive in a post-quantum slot*](https://notes.ethereum.org/@cskiraly/pq-slot-bytes) as updated on
22 December 2026, which the note links at this tag. Since `bytes-a-slot-4`, `traffic.py` reads consensus-specs' `pq`
branch at `4aa9b2e5dc` and `pq-orbit` at `9954c20cef` (on Izar): 2,264 B signatures, VRF proofs of 33 × 40 B, a core of
7,168 and an orbit of 1,024, and Izar's eleven request lists under pq-orbit; it takes leanVM 0.26.0's proof sizes
(252.2 and 321.4 KiB). It counts the block access list (EIP-7928) in every post-quantum payload, and models that
payload at the 200M gas limit that mainnet adopts with Gloas (`--gas-scale`, 200/60 by default: mainnet's median block
of September 2026 at the same share of the limit). `--tx-mode` (`ecdsa`, `inline` with `--tx-sig`, `--tx-key`,
`--tx-rate` and `--tx-verify`, `eip8288` or `eip8288-12787`) signs the transactions another way while holding the
block's gas, so the count of transactions follows from each one's gas under the calldata floor (EIP-7976, and
EIP-8141's 48 gas a byte for leanSPHINCS). `python3 traffic.py table` gives a node with 8 columns 1.26 MB a slot
today, 9.47 MB under PQ-Gasper, 19.0 MB under EIP-8453 with no finality aggregates reaching the node, and 2.70 MB under
pq-orbit; `python3 traffic.py txtable` gives each design's floor under each way of signing transactions. The 32
payload-timeliness seats count as 32 voters under every post-quantum design. The figures are redrawn at these values.
`plot_traffic.py` and `crosscheck.py` run as before.

The tag pins no new code. The submodules stay as at `seacast-u3`; the note uses none of them.

## `bytes-a-slot-4`

The figures and scripts of the revision of 11 December 2026 of
[*What a node must receive in a post-quantum slot*](https://notes.ethereum.org/@cskiraly/pq-slot-bytes), which the
note links at this tag. The revision reads consensus-specs' `pq` branch at `ba67f6b06e` (10 December 2026) for
PQ-Gasper and EIP-8453, and the `pq-orbit` branch at `6ece4b7bb4` (11 December 2026) for pq-orbit (EIP-8558), a third
post-quantum design that lets only an attesting set of up to 8,192 validators vote and carries their signatures in
the block instead of aggregating them. Since `bytes-a-slot-3` the XMSS signature is 1,894 B (`764c4c7aeb`, 144-bit
leanXMSS) and a VRF proof 1,188 B.

[`bytes-a-slot/scripts/`](bytes-a-slot/scripts/) holds the scripts:

- `traffic.py`, the model, in Python 3 with no dependencies, with a fourth variant, `orbit`, and its parameters
  `core`, `orbit` and `block_sigs`. `python3 traffic.py table` gives a node with 8 columns 1.26 MB a slot today,
  7.19 MB under PQ-Gasper, 15.4 MB under EIP-8453 with no finality aggregates reaching the node, and 1.61 MB under
  pq-orbit. Each protocol input cites its file and line at the two commits; the script refuses an attesting set
  above 16,384 and a block above 1,024 signatures or 16 attestations.
- `plot_traffic.py`, the two figures, now with pq-orbit (Figure 1 draws its second copy of the vote signatures
  hatched): `uv run --no-project --with matplotlib==3.11.2 python3 plot_traffic.py figures/`.
- `crosscheck.py`, unchanged since `bytes-a-slot-2`.

The tag pins no new code. The submodules stay as at `seacast-u3`; the note uses none of them.

**Cite as.** Csaba Kiraly, "What a node must receive in a post-quantum slot", notes.ethereum.org, 8 December 2026,
updated 11 December 2026, <https://notes.ethereum.org/@cskiraly/pq-slot-bytes>. Data and code:
<https://github.com/cskiraly/eth-networking-studies>, tag `bytes-a-slot-4`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026bytesaslot,
  author       = {Kiraly, Csaba},
  title        = {What a node must receive in a post-quantum slot},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  url          = {https://notes.ethereum.org/@cskiraly/pq-slot-bytes},
  note         = {Posted 2026-12-08, updated 2026-12-11. Data and code: \url{https://github.com/cskiraly/eth-networking-studies}, tag bytes-a-slot-4}
}
```

</details>

## `bytes-a-slot-3`

The model and figures of
[*What a node must receive in a post-quantum slot*](https://notes.ethereum.org/@cskiraly/pq-slot-bytes) at
`780d3d1f6f`, the head of consensus-specs' `pq` branch at the end of 7 December 2026. The note reads `3105519e7b`, and its update box cites
this tag. On 7 December the branch set the XMSS signature to 1,556 B instead of 2,404 B (PR #5936), the
payload-timeliness committee to 32 seats instead of 128, and the long-lived vote subnets a node keeps under PQ to one
instead of two (`SUBNETS_PER_NODE_PQ`). The model's defaults follow these values. `--subnets` now defaults to -1,
which takes the specification's count for each variant: 2 today and 1 under PQ. A value of 0 or more sets every
variant to that count. `python3 traffic.py table` gives a node with 8 columns 1.26 MB a slot today, 6.68 MB under
PQ-Gasper and 13.1 MB under EIP-8453 with no finality aggregates on a global topic. The figures are redrawn at these
values. The note itself links the figures at `bytes-a-slot-2`, whose scripts read `3105519e7b`. The commands and
`crosscheck.py` are as in `bytes-a-slot-2`. Each protocol input of `traffic.py` cites its file and line at
`780d3d1f6f`.

The tag pins no new code. The submodules stay as at `seacast-u3`; the note uses none of them.

## `vote-mtu`

The model, measurements and list of pinned sources of
[*The MTU budget for post-quantum votes*](https://notes.ethereum.org/@cskiraly/pq-vote-mtu), a note on
notes.ethereum.org. It works out the largest post-quantum signature that lets one vote (PQ-Gasper's attestation, the
payload timeliness committee's vote, EIP-8453's two votes and the lean consensus line's attestation) travel in one
packet or in two with a 64-byte margin, counting every layer's bytes: the vote's SSZ fields, snappy, gossipsub's
framing and IDONTWANT, libp2p, QUIC or TCP, and IP, on 1,500-byte and 1,280-byte paths and over Tor.
[`vote-mtu/`](vote-mtu/) holds:

- `budget.py`, the model, in Python 3 with no dependencies. `python3 budget.py` prints the note's budget tables;
  section 10 of the note gives the other commands. `measure/out/budget-*.md` are its outputs as the note quotes them.
- `measure/`, the measurements behind the model's per-layer counts, each with its saved output in `measure/out/`:
  `encode/` (each vote's SSZ, snappy and gossip framing, in Go), `quic/` with `qlogpkts.py` (a vote's QUIC packets,
  from quic-go's qlog), `tcp/` (a vote's TCP segments, captured with tcpdump inside a throwaway Docker container),
  `snappyrepeat/` (snappy's overhead on random bytes with a planted repeat) and `realsig.py` (real leanXMSS
  signatures from py-lean-pq).
- `refs/README.md`, the specifications and code the note cites by file name and line, each linked to its origin at
  the pinned commit, with the sha256 of the bytes the note read.

The tag pins no new code. The submodules stay as at `seacast-u3`; the note uses none of them.

**Cite as.** Csaba Kiraly, "The MTU budget for post-quantum votes", notes.ethereum.org, 7 December 2026, <https://notes.ethereum.org/@cskiraly/pq-vote-mtu>. Model and measurements: <https://github.com/cskiraly/eth-networking-studies>, tag `vote-mtu`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026votemtu,
  author       = {Kiraly, Csaba},
  title        = {The {MTU} budget for post-quantum votes},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  url          = {https://notes.ethereum.org/@cskiraly/pq-vote-mtu},
  note         = {Model and measurements: \url{https://github.com/cskiraly/eth-networking-studies}, tag vote-mtu}
}
```

</details>

## `bytes-a-slot-2`

The figures and scripts of
[*What a node must receive in a post-quantum slot*](https://notes.ethereum.org/@cskiraly/pq-slot-bytes), a note on
notes.ethereum.org. It
computes from the consensus specifications the bytes each kind of node must receive in one slot under today's rules,
under PQ-Gasper and under EIP-8453's decoupled consensus, and how that floor grows with the validator count, the
blob count and the signature size. [`bytes-a-slot/figures/`](bytes-a-slot/figures/)
holds the note's two figures, which the note links at this tag's commit.
[`bytes-a-slot/scripts/`](bytes-a-slot/scripts/) holds the scripts behind its numbers:

- `traffic.py`, the model, in Python 3 with no dependencies. `python3 traffic.py table` prints each actor's floor by
  traffic type, `python3 traffic.py sizes` each message's size, and `python3 traffic.py sweep sigma 1000,1556,2404,3000`
  the floors over one parameter's values; `--help` lists the parameters. Each protocol input cites its file and line
  in ethereum/consensus-specs at `3105519e7b`; benchmark inputs and workload assumptions are named as such.
- `plot_traffic.py`, the two figures: `uv run --no-project --with matplotlib==3.11.2 python3 plot_traffic.py figures/`.
- `crosscheck.py`, the floor against the bytes measured in *Gossipsub and SEACAST over a full post-quantum slot*
  (tag `fullslot-pq-slot`): `python3 crosscheck.py`.

The first version is `bytes-a-slot` (2026-12-07). It has the same numbers, with labels that the note no longer uses:
"PQ-DC" for EIP-8453, and "no FG aggregates on gossip" for the scenario with no finality aggregates on a global
topic. Its README and tag name the note by its working title, *Bytes a slot: what each node must receive, from
today's rules to post-quantum consensus*.

The tag pins no new code. The submodules stay as at `seacast-u3`; the note uses none of them.

**Cite as.** Csaba Kiraly, "What a node must receive in a post-quantum slot", notes.ethereum.org, 8 December 2026, <https://notes.ethereum.org/@cskiraly/pq-slot-bytes>. Figures and scripts: <https://github.com/cskiraly/eth-networking-studies>, tag `bytes-a-slot-2`; the model at the specification of 7 December, tag `bytes-a-slot-3`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026bytesaslot,
  author       = {Kiraly, Csaba},
  title        = {What a node must receive in a post-quantum slot},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  url          = {https://notes.ethereum.org/@cskiraly/pq-slot-bytes},
  note         = {Figures and scripts: \url{https://github.com/cskiraly/eth-networking-studies}, tags bytes-a-slot-2 and bytes-a-slot-3}
}
```

</details>

## `pq-slot-four-arms`

The data of *Efficient networking for a post-quantum slot*, a post on ethresear.ch that sums up the full-slot report at four
of its arms: gossipsub, paced disciplined gossipsub, EIP-8529 + gossipsub and SEACAST. The post takes most of its
numbers from the report, whose figures are at tag `fullslot-pq-slot-7`. [`fullslot/four-arms/`](fullslot/four-arms/)
holds what it adds: 41 cell logs and 5 time-line CSVs (2.0 MB, compressed) behind its sections on the aggregates alone,
on EIP-8529 beside paced disciplined gossipsub with and without the 12 s drop, on paced disciplined gossipsub without
the drop and at the worst-case payload sizes, and on PQ-Orbit's slot; the readers, a script that rebuilds every
reading from the logs and compares it with the committed one (`bash rebuild.sh`); and the post's six figures with the
script that redraws them from the logs and CSVs (`bash draw.sh`). Its README lists each log and what the post reads
from it.

The tag pins no new code. The submodules stay as at `fullslot-pq-slot-7`.

**Cite as.** Csaba Kiraly, "Efficient networking for a post-quantum slot", ethresear.ch, December 2026. Data and code:
<https://github.com/cskiraly/eth-networking-studies>, tag `pq-slot-four-arms`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026pqfourarms,
  author       = {Kiraly, Csaba},
  title        = {Efficient networking for a post-quantum slot},
  howpublished = {ethresear.ch},
  year         = {2026},
  month        = dec,
  note         = {Data and code: \url{https://github.com/cskiraly/eth-networking-studies}, tag pq-slot-four-arms}
}
```

</details>

## `fullslot-pq-slot-7`

The figures of *Gossipsub and SEACAST over a full post-quantum slot* after its update of 21 December 2026, which draws
Figure 7 (the share of all members in time with less bandwidth at the staking operators and the VPS) at all five arms,
runs the payload at 1.68 and 5.6 MB in the note's own slot, in the section on the payload at its worst-case sizes, and
renames the tier of 10 Gbps nodes from pools to staking operators. Figures 1, 2, 3 and 5 are redrawn with the new name
in their labels, and Figure 7 carries it too. Figure 7 is now `fig_less_bandwidth5.png`, with
`fig_less_bandwidth5_dark.png` for dark themes; the two-arm `fig_less_bandwidth.png` of the earlier tags stays beside
it. [`fullslot/figures/`](fullslot/figures/) holds the nine figures the note links, and the note links them at this
tag's commit. Tag `fullslot-pq-slot-6` keeps the figures of the second update of 16 December.

**Cite as.** Csaba Kiraly, "Gossipsub and SEACAST over a full post-quantum slot", notes.ethereum.org, 5 December 2026, updated 21 December 2026. Figures: <https://github.com/cskiraly/eth-networking-studies>, tag `fullslot-pq-slot-7`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026fullslotpq,
  author       = {Kiraly, Csaba},
  title        = {Gossipsub and {SEACAST} over a full post-quantum slot},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  note         = {Figures: \url{https://github.com/cskiraly/eth-networking-studies}, tag fullslot-pq-slot-7}
}
```

</details>

## `fullslot-pq-slot-6`

The figures of *Gossipsub and SEACAST over a full post-quantum slot* after its second update of 16 December 2026,
which draws Figures 4 and 5 (the traffic over time, and over the four slots, at seed 2048) at all five arms, each from
its arm's own run with a counter on each node's link. It also adds paced disciplined gossipsub and pq-orbit's newer
sizes to the section on the payload at its worst-case sizes, and EIP-8529 beside paced disciplined gossipsub to the
section on SEACAST on three kinds. Two of the nine figures change, `fig4_traffic_2048.png` and `fig5_volume_2048.png`.
[`fullslot/figures/`](fullslot/figures/) holds all nine, and the note links them at this tag's commit. Tag
`fullslot-pq-slot-5` keeps the figures of the first update of 16 December.

**Cite as.** Csaba Kiraly, "Gossipsub and SEACAST over a full post-quantum slot", notes.ethereum.org, 5 December 2026, updated 16 December 2026. Figures: <https://github.com/cskiraly/eth-networking-studies>, tag `fullslot-pq-slot-6`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026fullslotpq,
  author       = {Kiraly, Csaba},
  title        = {Gossipsub and {SEACAST} over a full post-quantum slot},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  note         = {Figures: \url{https://github.com/cskiraly/eth-networking-studies}, tag fullslot-pq-slot-6}
}
```

</details>

## `fullslot-pq-slot-5`

The figures of *Gossipsub and SEACAST over a full post-quantum slot* after its update of 16 December 2026, which drops the
arm "improved gossipsub", runs all 16 committees (§2.9) at three seeds and adds a section on the payload at its
worst-case sizes. Eight of the nine figures change: every figure but `fig2_speedup.png` is redrawn without the removed
arm, and `fig_subnets.png` also shows the three seeds. [`fullslot/figures/`](fullslot/figures/) holds all nine, and
the note links them at this tag's commit. Tag `fullslot-pq-slot-4` keeps the figures of the evening update of 11
December.

**Cite as.** Csaba Kiraly, "Gossipsub and SEACAST over a full post-quantum slot", notes.ethereum.org, 5 December 2026, updated 16 December 2026. Figures: <https://github.com/cskiraly/eth-networking-studies>, tag `fullslot-pq-slot-5`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026fullslotpq,
  author       = {Kiraly, Csaba},
  title        = {Gossipsub and {SEACAST} over a full post-quantum slot},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  note         = {Figures: \url{https://github.com/cskiraly/eth-networking-studies}, tag fullslot-pq-slot-5}
}
```

</details>

## `fullslot-pq-slot-4`

The figures of *Gossipsub and SEACAST over a full post-quantum slot* after its evening update of 11 December 2026, in which
SEACAST's cells of §2.7–2.9 carry each data column in 21 + 21 chunks, as in §2.1–2.6, in place of 3 + 3. Two of the
nine figures change, `fig_deadlines.png` and `fig_subnets.png`; [`fullslot/figures/`](fullslot/figures/) holds all
nine, and the note links them at this tag's commit. Tag `fullslot-pq-slot-3` keeps the figures of the earlier update of 11
December.

**Cite as.** Csaba Kiraly, "Gossipsub and SEACAST over a full post-quantum slot", notes.ethereum.org, 5 December 2026, updated 11 December 2026. Figures: <https://github.com/cskiraly/eth-networking-studies>, tag `fullslot-pq-slot-4`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026fullslotpq,
  author       = {Kiraly, Csaba},
  title        = {Gossipsub and {SEACAST} over a full post-quantum slot},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  note         = {Figures: \url{https://github.com/cskiraly/eth-networking-studies}, tag fullslot-pq-slot-4}
}
```

</details>

## `fullslot-pq-slot-3`

The figures of *Gossipsub and SEACAST over a full post-quantum slot* after its update of 11 December 2026, which
compares six arms: gossipsub, gossipsub with SEACAST's node rules, paced disciplined gossipsub, EIP-8529 at its
recommended values, SEACAST and whole-message SEACAST. [`fullslot/figures/`](fullslot/figures/) holds the note's nine
figures (`fig_share_by_slot.png`, `fig1_p99_six_arms.png`, `fig3_bytes_six_arms.png`, `fig4_traffic_2048.png`,
`fig5_volume_2048.png`, `fig2_speedup.png`, `fig_less_bandwidth.png`, `fig_deadlines.png`, `fig_subnets.png`), and the
note's update of 11 December linked them at this tag's commit. Tags `fullslot-pq-slot` and `fullslot-pq-slot-2` keep the earlier versions'
figures.

**Cite as.** Csaba Kiraly, "Gossipsub and SEACAST over a full post-quantum slot", notes.ethereum.org, 5 December 2026, updated 11 December 2026. Figures: <https://github.com/cskiraly/eth-networking-studies>, tag `fullslot-pq-slot-3`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026fullslotpq,
  author       = {Kiraly, Csaba},
  title        = {Gossipsub and {SEACAST} over a full post-quantum slot},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  note         = {Figures: \url{https://github.com/cskiraly/eth-networking-studies}, tag fullslot-pq-slot-3}
}
```

</details>

## `fullslot-pq-slot-2`

The figures of *Gossipsub and SEACAST over a full post-quantum slot* after its update of 9 December 2026. SEACAST is
now configured to carry each data column as 21 chunks, one 2,048-byte cell each, with 21 parity chunks, in place of 3
and 3; the numbers and figures come from those runs. [`fullslot/figures/`](fullslot/figures/) holds the note's five
figures, and the note's update of 9 December linked them at this tag's commit. Tag `fullslot-pq-slot` keeps the first draft's figures.

**Cite as.** Csaba Kiraly, "Gossipsub and SEACAST over a full post-quantum slot", notes.ethereum.org, 5 December 2026, updated 9 December 2026. Figures: <https://github.com/cskiraly/eth-networking-studies>, tag `fullslot-pq-slot-2`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026fullslotpq,
  author       = {Kiraly, Csaba},
  title        = {Gossipsub and {SEACAST} over a full post-quantum slot},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  note         = {Figures: \url{https://github.com/cskiraly/eth-networking-studies}, tag fullslot-pq-slot-2}
}
```

</details>

## `fullslot-pq-slot`

The figures of *Gossipsub and SEACAST over a full post-quantum slot*, a note on notes.ethereum.org. It simulates four
post-quantum slots in a row on 1,000 nodes in five bandwidth tiers, at three seeds, with every kind of the slot's
messages, and compares gossipsub, gossipsub with SEACAST's node rules, and SEACAST. The runs used Wavetank, our
simulator, which is built on Marco Munizaga's simnet and simlibp2p. [`fullslot/figures/`](fullslot/figures/) holds
the note's five figures, and the note's first draft linked them at this tag's commit. The tag pins no new code: Wavetank is not
public yet. The submodules stay as at `seacast-u3`; the note uses none of them.

**Cite as.** Csaba Kiraly, "Gossipsub and SEACAST over a full post-quantum slot", notes.ethereum.org, 5 December 2026. Figures: <https://github.com/cskiraly/eth-networking-studies>, tag `fullslot-pq-slot`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026fullslotpq,
  author       = {Kiraly, Csaba},
  title        = {Gossipsub and {SEACAST} over a full post-quantum slot},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  note         = {Figures: \url{https://github.com/cskiraly/eth-networking-studies}, tag fullslot-pq-slot}
}
```

</details>

## `eip-8411-schedules`

The figures of *Wildcomb and #12671: two schedules for EIP-8411's payload over Waggle*, a note on notes.ethereum.org.
It compares two proposals for disseminating EIP-8411's execution payload chunks over Waggle: Wildcomb, which carries
SEACAST's schedule and coding, and the schedule of [ethereum/EIPs#12671](https://github.com/ethereum/EIPs/pull/12671)
as Lighthouse implements it. Both ran in Kamil Salakhiev's simulator ec-sim, on 512, 928 and 3,713 nodes.
[`eip-8411-schedules/figures/`](eip-8411-schedules/figures/) holds its four figures, and the note links them at this
tag's commit. The tag pins no new code: Wildcomb ran local branches of seacast-rs and ec-sim, not public yet. The
submodules stay as at `seacast-u3`; the note uses none of them.

**Cite as.** Csaba Kiraly, "Wildcomb and #12671: two schedules for EIP-8411's payload over Waggle", notes.ethereum.org, 3 December 2026, <https://notes.ethereum.org/@cskiraly/eip-8411-wildcomb>. Figures: <https://github.com/cskiraly/eth-networking-studies>, tag `eip-8411-schedules`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026eip8411schedules,
  author       = {Kiraly, Csaba},
  title        = {Wildcomb and \#12671: two schedules for {EIP-8411}'s payload over Waggle},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  url          = {https://notes.ethereum.org/@cskiraly/eip-8411-wildcomb},
  note         = {Figures: \url{https://github.com/cskiraly/eth-networking-studies}, tag eip-8411-schedules}
}
```

</details>

## `woof-variants`

The figures of *WOOF protocol variants: performance and adversarial evaluation*, a note on notes.ethereum.org that
compares SEACAST's profiles for aggregate proof distribution (SW) with Kamil Salakhiev's WOOF variants (KW) in his
simulator leansim, with and without withholding and lying peers. [`woof/figures/`](woof/figures/) holds its four
figures, and the note links them at this tag's commit. The tag pins no new code: the SW-Pull and SW-Pull+2 profiles
ran local seacast-go branches, and SW-Hybrid (fixed) ran local fixes to seacast-rs, none of them public yet. The
submodules stay as at `seacast-u3`; the note uses none of them.

**Cite as.** Csaba Kiraly, "WOOF protocol variants: performance and adversarial evaluation", notes.ethereum.org, 3 December 2026, <https://notes.ethereum.org/@cskiraly/woof-protocol-variants>. Figures: <https://github.com/cskiraly/eth-networking-studies>, tag `woof-variants`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026woofvariants,
  author       = {Kiraly, Csaba},
  title        = {{WOOF} protocol variants: performance and adversarial evaluation},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  url          = {https://notes.ethereum.org/@cskiraly/woof-protocol-variants},
  note         = {Figures: \url{https://github.com/cskiraly/eth-networking-studies}, tag woof-variants}
}
```

</details>

## `seacast-u3`

Version 3 of the living text of *SEACAST: fast, lean, sampled broadcast for Ethereum, with an executable spec and a formal
model*, in [`seacast/README.md`](seacast/README.md), which <https://notes.ethereum.org/@cskiraly/seacast> mirrors:
SEACAST tuned by payload size, a new line in Figure 6, which now runs from 32 KiB to 4 MiB; the specification at
version 0.12.0, which names its two protocols, SEACAST and SEACAST Lite; and the proofs added since version 0.8. The
record, [`seacast/updates/u3/`](seacast/updates/u3/), holds the tuning's data and scripts, the cells at 32 and 64 KiB,
and Figure 6's script, with ten simulated networks per point.

| directory | repository | commit | role |
| --- | --- | --- | --- |
| `prysm/` | [cskiraly/prysm](https://github.com/cskiraly/prysm), branch `payload-segmentation-snapshot` | `d0027569e7` | the snapshot of research commit `28fe390301`, which the tuning's SEACAST cells ran; the branch also holds the snapshots that Figure 6's other lines ran, `101d06cc79` (SEACAST) and `fe605ca7e3` (gossipsub, ECBroadcast RS), as at `seacast-u2` |
| `eth-networking-lab/` | [cskiraly/eth-networking-lab](https://github.com/cskiraly/eth-networking-lab), branch `main` | `f108f3b` | the revision the tuning's binary was built with; `d0027569e7` compiles with it (`prysm/go.mod` replaces it with `../eth-networking-lab`). The older snapshots compile with `aa43baf`, tag `seacast-u1-2026-10`, which `seacast-u2` pins |

At this tag the other submodules of the earlier publications do not exist.

**Cite as.** Csaba Kiraly, "SEACAST: fast, lean, sampled broadcast for Ethereum, with an executable spec and a formal model", ethresear.ch, 21 October 2026, <https://ethresear.ch/t/seacast-fast-lean-sampled-broadcast-for-ethereum-with-an-executable-spec-and-a-formal-model/26167>, update 3. Data and code: <https://github.com/cskiraly/eth-networking-studies>, tag `seacast-u3`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026seacastu3,
  author       = {Kiraly, Csaba},
  title        = {{SEACAST}: fast, lean, sampled broadcast for {Ethereum}, with an executable spec and a formal model},
  howpublished = {ethresear.ch},
  year         = {2026},
  month        = oct,
  url          = {https://ethresear.ch/t/seacast-fast-lean-sampled-broadcast-for-ethereum-with-an-executable-spec-and-a-formal-model/26167},
  note         = {Update 3. Data and code: \url{https://github.com/cskiraly/eth-networking-studies}, tag seacast-u3}
}
```
</details>

## `eip-8288-networking-2`

The code behind [EIP-8288: the networking side of recursive aggregation](https://ethresear.ch/t/eip-8288-the-networking-side-of-recursive-aggregation/26263) and version 11 of its
reader page, *EIP-8288 First Questions*: a simulator of EIP-8288's mempool aggregation, and the
leanVM whose proving times price it. Their record, [`eip-8288/`](eip-8288/), holds the
configuration of every run, the data behind each figure and table, the scripts that read the runs
into them (each rerun to its file byte for byte), and replays of 42 cells at the pinned code.

The record's first version is `eip-8288-networking` (2026-11-11, [below](#eip-8288-networking)): the
same pins, without the 2,299 runs added since (the 845 ms anchor, the runs at 10,000 nodes and their
controls, pull with one builder at 7,740 B, and seeds 104–107 of cells that had four).

| directory | repository | commit | role |
| --- | --- | --- | --- |
| `stark-mempool-sim/` | [cskiraly/stark-mempool-sim](https://github.com/cskiraly/stark-mempool-sim), tag `first-questions-v11`, branch `netsim/v2` | `d6b1dd919d` | version 2.5 of a discrete-event simulation of EIP-8288 in Python, a fork of [asn-d6/stark-mempool-sim](https://github.com/asn-d6/stark-mempool-sim); every run is one `bench.mainnet` command from its root |
| `leanVM/` | [leanEthereum/leanVM](https://github.com/leanEthereum/leanVM) | `990b935263` | the leanVM whose folds were timed for calibration v2's prices, and for version 11's figures cpu-model and cores |

At this tag the other submodules of the earlier publications do not exist.

How to rerun a cell is in [`eip-8288/README.md`](eip-8288/README.md); each part's README says how its
scripts read the runs.

**Cite as.** Csaba Kiraly, "EIP-8288: the networking side of recursive aggregation", ethresear.ch, 18 November 2026, <https://ethresear.ch/t/eip-8288-the-networking-side-of-recursive-aggregation/26263>. Data and code: <https://github.com/cskiraly/eth-networking-studies>, tag `eip-8288-networking-2`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026eip8288networking2,
  author       = {Kiraly, Csaba},
  title        = {{EIP-8288}: the networking side of recursive aggregation},
  howpublished = {ethresear.ch},
  year         = {2026},
  month        = nov,
  url          = {https://ethresear.ch/t/eip-8288-the-networking-side-of-recursive-aggregation/26263},
  note         = {Data and code: \url{https://github.com/cskiraly/eth-networking-studies}, tag eip-8288-networking-2}
}
```
</details>

## `seacast-u2`

Version 2 of the living text of *SEACAST: fast, lean, sampled broadcast for Ethereum, with an executable spec and a formal
model*, in [`seacast/README.md`](seacast/README.md), which <https://notes.ethereum.org/@cskiraly/seacast> mirrors:
Figure 6, today's gossipsub, ECBroadcast's Reed–Solomon mode and SEACAST against payload size (128 KiB to 4 MiB);
the specification's versions 0.9 to 0.10.2; and an account of the proofs at any size it publishes. Figure 6's
record, [`seacast/updates/u2/`](seacast/updates/u2/), holds the data, the figure's script and which settings each
cell ran, with ten simulated networks per point.

| directory | repository | commit | role |
| --- | --- | --- | --- |
| `prysm/` | [cskiraly/prysm](https://github.com/cskiraly/prysm), branch `payload-segmentation-snapshot` | `4b732cb7d7` | as at `seacast-u1`: Figure 6 ran the same two research trees as Figure 4, the snapshots `101d06cc79` (SEACAST) and `fe605ca7e3` (gossipsub, ECBroadcast RS) |
| `eth-networking-lab/` | [cskiraly/eth-networking-lab](https://github.com/cskiraly/eth-networking-lab), tag `seacast-u1-2026-10` | `aa43baf` | as at `seacast-u1`: every snapshot compiles with it (`prysm/go.mod` replaces it with `../eth-networking-lab`) |

At this tag the other submodules of the earlier publications do not exist.

**Cite as.** Csaba Kiraly, "SEACAST: fast, lean, sampled broadcast for Ethereum, with an executable spec and a formal model", ethresear.ch, 21 October 2026, <https://ethresear.ch/t/seacast-fast-lean-sampled-broadcast-for-ethereum-with-an-executable-spec-and-a-formal-model/26167>, update 2. Data and code: <https://github.com/cskiraly/eth-networking-studies>, tag `seacast-u2`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026seacastu2,
  author       = {Kiraly, Csaba},
  title        = {{SEACAST}: fast, lean, sampled broadcast for {Ethereum}, with an executable spec and a formal model},
  howpublished = {ethresear.ch},
  year         = {2026},
  month        = oct,
  url          = {https://ethresear.ch/t/seacast-fast-lean-sampled-broadcast-for-ethereum-with-an-executable-spec-and-a-formal-model/26167},
  note         = {Update 2. Data and code: \url{https://github.com/cskiraly/eth-networking-studies}, tag seacast-u2}
}
```
</details>

## `eip-8288-networking`

The code behind *EIP-8288: the networking side of recursive aggregation* and version 11 of its
reader page, *EIP-8288 First Questions*: a simulator of EIP-8288's mempool aggregation, and the
leanVM whose proving times price it. Their record, [`eip-8288/`](eip-8288/), holds the
configuration of every run, the data behind each figure and table, the scripts that read the runs
into them (each rerun to its file byte for byte), and a replay of 25 cells at the pinned code.

| directory | repository | commit | role |
| --- | --- | --- | --- |
| `stark-mempool-sim/` | [cskiraly/stark-mempool-sim](https://github.com/cskiraly/stark-mempool-sim), tag `first-questions-v11`, branch `netsim/v2` | `d6b1dd919d` | version 2.5 of a discrete-event simulation of EIP-8288 in Python, a fork of [asn-d6/stark-mempool-sim](https://github.com/asn-d6/stark-mempool-sim); every run is one `bench.mainnet` command from its root |
| `leanVM/` | [leanEthereum/leanVM](https://github.com/leanEthereum/leanVM) | `990b935263` | the leanVM whose folds were timed for calibration v2's prices, and for version 11's figures cpu-model and cores |

How to rerun a cell is in [`eip-8288/README.md`](eip-8288/README.md); each part's README says how its
scripts read the runs.

**Cite as.** Csaba Kiraly, "EIP-8288: the networking side of recursive aggregation", ethresear.ch, 18 November 2026, <https://ethresear.ch/t/eip-8288-the-networking-side-of-recursive-aggregation/26263>. Data and code: <https://github.com/cskiraly/eth-networking-studies>, tag `eip-8288-networking`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026eip8288networking,
  author       = {Kiraly, Csaba},
  title        = {{EIP-8288}: the networking side of recursive aggregation},
  howpublished = {ethresear.ch},
  year         = {2026},
  month        = nov,
  url          = {https://ethresear.ch/t/eip-8288-the-networking-side-of-recursive-aggregation/26263},
  note         = {Data and code: \url{https://github.com/cskiraly/eth-networking-studies}, tag eip-8288-networking}
}
```
</details>

## `seacast-u1`

Version 1 of the living text of *SEACAST: fast, lean, sampled broadcast for Ethereum, with an executable spec and a formal
model*: the announcement post's text carried on in [`seacast/README.md`](seacast/README.md), which
<https://notes.ethereum.org/@cskiraly/seacast> mirrors, with four new measurements: Figures 4 and 5 on the fixed
code, FullDAS in Figure 4, SEACAST and today's gossipsub under Shadow, and SEACAST at 1000 and 2000 nodes. Their
record, [`seacast/updates/u1/`](seacast/updates/u1/), holds the data, the scripts that read the cells' logs into it
(each rerun to its file byte for byte), Figure 5's lower bound with its scripts, and which code each cell ran.
SEACAST's specification and its releases are at
[informed-diffusion-spec](https://github.com/cskiraly/informed-diffusion-spec); these measurements compare with its
v0.6.1.

| directory | repository | commit | role |
| --- | --- | --- | --- |
| `prysm/` | [cskiraly/prysm](https://github.com/cskiraly/prysm), branch `payload-segmentation-snapshot` | `4b732cb7d7` | the last of six snapshots, `fe605ca7e3` to `4b732cb7d7`, one per research tree the cells ran (the record's Code section says which cell ran on which): each that tree without its notes, plus the previous snapshot's `testing/segstudy`, with code comments that cited unpublished notes rewritten. The harness and its arms in `beacon-chain/p2p/segmentintegrationtest`, the Shadow node's cell scripts in `testing/shadowstudy` (its record extractor `msgextract.py` is in the Shadow snapshots `7d4ed67d70` and `d891c63c40`: `git -C prysm show d891c63c40:testing/shadowstudy/msgextract.py`), the library forks vendored under `third_party/` |
| `eth-networking-lab/` | [cskiraly/eth-networking-lab](https://github.com/cskiraly/eth-networking-lab), tag `seacast-u1-2026-10` | `aa43baf` | the Shadow tooling in `shadowsim/`: every Shadow build of this record was built with this commit, and every snapshot compiles with it |
| `shadow/` | [shadow/shadow](https://github.com/shadow/shadow), release 3.3.0 | `5a05740ba` | the simulator |
| `shadow-patches/` | this repository | | the patches the Shadow cells' simulator carried, as at `shadow-crosscheck` |

`prysm/go.mod` replaces `eth-networking-lab` with `../eth-networking-lab`, the sibling directory here. How to run a
cell is in `prysm/testing/shadowstudy/README.md`; each script in the record says how it reads the cells' logs.

**Cite as.** Csaba Kiraly, "SEACAST: fast, lean, sampled broadcast for Ethereum, with an executable spec and a formal model", ethresear.ch, 21 October 2026, <https://ethresear.ch/t/seacast-fast-lean-sampled-broadcast-for-ethereum-with-an-executable-spec-and-a-formal-model/26167>, update 1. Data and code: <https://github.com/cskiraly/eth-networking-studies>, tag `seacast-u1`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026seacastu1,
  author       = {Kiraly, Csaba},
  title        = {{SEACAST}: fast, lean, sampled broadcast for {Ethereum}, with an executable spec and a formal model},
  howpublished = {ethresear.ch},
  year         = {2026},
  month        = oct,
  url          = {https://ethresear.ch/t/seacast-fast-lean-sampled-broadcast-for-ethereum-with-an-executable-spec-and-a-formal-model/26167},
  note         = {Update 1. Data and code: \url{https://github.com/cskiraly/eth-networking-studies}, tag seacast-u1}
}
```
</details>

## `shadow-crosscheck`

The segmentation results rerun cell by cell under the [Shadow](https://shadow.github.io/)
simulator, over QUIC and over TCP, beside their in-process twins; and the same node run as one
process per Linux network namespace on the real kernel stack, with the links shaped by the
kernel's traffic control.

| directory | repository | commit | role |
| --- | --- | --- | --- |
| `prysm/` | [cskiraly/prysm](https://github.com/cskiraly/prysm), branch `payload-segmentation-snapshot` | `c4d72f7959` | the research tree the cells ran (`af6e41eb7d` without its notes, plus the previous snapshot's `testing/segstudy`): the Shadow node `TestShadowNode` and the topology export in `beacon-chain/p2p/segmentintegrationtest`, the arm catalogue and cell scripts for both substrates in `testing/shadowstudy`, the two library forks vendored under `third_party/`. The real-stack cells ran the node with its dial deadline and handshake bound taken from the cell (`0871156c89`), which this commit carries on the snapshot |
| `eth-networking-lab/` | [cskiraly/eth-networking-lab](https://github.com/cskiraly/eth-networking-lab) | `f108f3b` | the Shadow tooling in `shadowsim/`: topology to Shadow config, the stall watchdog, the record extractor, the pairing; and the namespace backend (`nsrun.py`, `nsmesh.py`, `nsextract.py`, `nsunpriv.sh`), which runs the same node on the real Linux network stack. The Shadow cells ran at `0a29198`, the real-stack cells at this commit |
| `shadow/` | [shadow/shadow](https://github.com/shadow/shadow), release 3.3.0 | `5a05740ba` | the simulator |
| `shadow-patches/` | this repository | | three patches the cells' Shadow carried: hosts get their upload rate from `bandwidth_up` (fixed upstream in `28cca3873`, unreleased), `sched_getaffinity` no longer checks that the tid belongs to a known thread and answers for the calling thread (Go's cgo start-up passes glibc's native main-thread tid, which Shadow did not know), UDP `setsockopt` accepts the don't-fragment and receive-TOS requests quic-go makes |

At this tag the other submodules of the earlier publications do not exist: both forks are
vendored inside `prysm/third_party/` at the commits `segmentation-part2` pinned. `prysm/go.mod`
replaces `eth-networking-lab` with `../eth-networking-lab`, which is the sibling directory here.

`build.sh` builds the patched Shadow and the node binary. One cell on each substrate, from
`prysm/testing/shadowstudy/` (details in its README and in the lab's `shadowsim/tools/README.md`):

```sh
git checkout shadow-crosscheck && git submodule update --init && ./build.sh
export STUDY=$PWD/prysm/testing/shadowstudy BIN=$PWD/bin/segshadow.test RES=$PWD/results
$STUDY/cell.sh shadow  atuned_32k 7 quic 500 p1m            # Shadow over QUIC
$STUDY/cell.sh shadow  atuned_32k 7 tcp  500 p1m            # Shadow over TCP
$STUDY/cell.sh harness atuned_32k 7 quic 500 p1m            # the in-process twin
QDISC=round-robin $STUDY/cell.sh shadow wholend 7 tcp 500 p1m   # the fair-share queue cell
python3 -B eth-networking-lab/shadowsim/tools/compare.py --shadow results --harness results
```

`cell.sh` writes every record into `RES`, Shadow and twin alike, and `compare.py` pairs the
Shadow records in a directory with the harness records in it. A 500-node cell needs about
10 GB of memory and a few minutes. Identical inputs and seeds do not guarantee identical Shadow
results, even within a session; treat each run as a sample and compare medians over paired
seeds, as the lab's tools guide explains.

The same cells on the real network stack, at 100 nodes: one process per node in its own
network namespace, virtual links at the topology's rates and delays, the uplink queue a FIFO
or fq_codel. No root is needed, only a kernel with unprivileged user namespaces and the
`iproute2` tools; the machine's CPU is shared by every node, so the records carry the host's
load and a cell counts as a network measurement only when the host had headroom while the
payload spread (the lab's guide, under Validity).

```sh
python3 -B eth-networking-lab/shadowsim/tools/nsmesh.py --study $STUDY --binary $BIN \
  --sizes 100 --delay-scope neighbours --out mesh100     # plans: three arms × two transports × two queues
eth-networking-lab/shadowsim/tools/nsunpriv.sh mesh100/run-all.sh   # builds, runs three times, extracts
python3 -B eth-networking-lab/shadowsim/tools/compare.py --backend shadow=results \
  --backend harness=results --backend netns=mesh100 \
  --queue-agnostic harness   # ratios to Shadow; --reference-backend harness pairs the fq_codel cells with the harness
```

**Cite as.** Csaba Kiraly, "EIP-8411 payload segmentation under the Shadow simulator", ethresear.ch, 23 September 2026, <https://ethresear.ch/t/eip-8411-payload-segmentation-under-the-shadow-simulator/26070>; the technical report is Csaba Kiraly, "EIP-8411 payload segmentation under Shadow: a cross-check of the simulations", notes.ethereum.org, 23 September 2026, <https://notes.ethereum.org/@cskiraly/EIP-8411-shadow-cross-check>. Code: <https://github.com/cskiraly/eth-networking-studies>, tag `shadow-crosscheck`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026shadowpost,
  author       = {Kiraly, Csaba},
  title        = {{EIP-8411} payload segmentation under the {Shadow} simulator},
  howpublished = {ethresear.ch},
  year         = {2026},
  month        = sep,
  url          = {https://ethresear.ch/t/eip-8411-payload-segmentation-under-the-shadow-simulator/26070},
  note         = {Code: \url{https://github.com/cskiraly/eth-networking-studies}, tag shadow-crosscheck}
}
@misc{kiraly2026shadowreport,
  author       = {Kiraly, Csaba},
  title        = {{EIP-8411} payload segmentation under {Shadow}: a cross-check of the simulations},
  howpublished = {notes.ethereum.org, technical report},
  year         = {2026},
  month        = sep,
  url          = {https://notes.ethereum.org/@cskiraly/EIP-8411-shadow-cross-check},
  note         = {Code: \url{https://github.com/cskiraly/eth-networking-studies}, tag shadow-crosscheck}
}
```
</details>

## `segmentation-part2`

Part 1 published no code and deferred to Part 2. Part 2 linked two Prysm trees and two fork
branches, all pinned here.

| directory | repository | commit | role |
| --- | --- | --- | --- |
| `prysm/` | [cskiraly/prysm](https://github.com/cskiraly/prysm), branch `payload-segmentation-snapshot`, tag `followup-part1` | `070d401b34` | the research tree the figures were measured on: variants A, B, C and the rest in `beacon-chain/p2p/segmentintegrationtest`, the fleet scripts and extractors in `testing/segstudy`, the in-process instruments in `testing/gossipsim` |
| `prysm-variant-a/` | [cskiraly/prysm](https://github.com/cskiraly/prysm), branch `variant-a` | `4f53d9d543` | the clean implementation of variant A: segmentation, Merkle commitment, erasure coding, as a reviewable series on `develop` |
| `go-libp2p-pubsub/` | [cskiraly/go-libp2p-pubsub](https://github.com/cskiraly/go-libp2p-pubsub), branch `segments-snapshot`, tag `followup-part1` | `16ca04274f` | the research fork the snapshot builds against: phase forwarding, the IWANT discipline, the experiment machinery |
| `go-libp2p-pubsub-variant-a/` | [cskiraly/go-libp2p-pubsub](https://github.com/cskiraly/go-libp2p-pubsub), branch `variant-a` | `8e0db63ecb` | the fork changes variant A needs, as a clean series |
| `simnet/` | [cskiraly/simnet](https://github.com/cskiraly/simnet), branch `burst-window` | `816b7ffb26` | `LinkSettings.BurstWindow` |
| `eth-networking-lab/` | [cskiraly/eth-networking-lab](https://github.com/cskiraly/eth-networking-lab) | `42eaad1` | the standalone equivalent of `testing/gossipsim` as of the day before publication; the measurements ran on the copy inside `prysm/` |

The snapshot's `go.mod` replaces both libraries with the exact fork commits pinned here; the
`variant-a` series replaces only go-libp2p-pubsub and uses upstream simnet. A build inside either
tree uses its pins without further configuration. How the figures were
produced is in `prysm/testing/segstudy/README.md`.

```sh
git clone --recurse-submodules https://github.com/cskiraly/eth-networking-studies
cd eth-networking-studies && git checkout segmentation-part2 && git submodule update --init
cd prysm && cat testing/segstudy/README.md
```

**Cite as.** Csaba Kiraly, "Wen fast payload broadcast? Segment, code, push, pull, and everything in between", ethresear.ch, 4 September 2026, <https://ethresear.ch/t/wen-fast-payload-broadcast-segment-code-push-pull-and-everything-in-between/25913>. Code: <https://github.com/cskiraly/eth-networking-studies>, tag `segmentation-part2`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026segmentation1,
  author       = {Kiraly, Csaba},
  title        = {Wen fast payload broadcast? {Segment}, code, push, pull, and everything in between},
  howpublished = {ethresear.ch},
  year         = {2026},
  month        = sep,
  url          = {https://ethresear.ch/t/wen-fast-payload-broadcast-segment-code-push-pull-and-everything-in-between/25913},
  note         = {Code: \url{https://github.com/cskiraly/eth-networking-studies}, tag segmentation-part2}
}
```
</details>

**Cite as.** Csaba Kiraly, "EIP-8411: what segmented payload diffusion is made of", ethresear.ch, 17 September 2026, <https://ethresear.ch/t/eip-8411-what-segmented-payload-diffusion-is-made-of/26025>. Code: <https://github.com/cskiraly/eth-networking-studies>, tag `segmentation-part2`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026segmentation2,
  author       = {Kiraly, Csaba},
  title        = {{EIP-8411}: what segmented payload diffusion is made of},
  howpublished = {ethresear.ch},
  year         = {2026},
  month        = sep,
  url          = {https://ethresear.ch/t/eip-8411-what-segmented-payload-diffusion-is-made-of/26025},
  note         = {Code: \url{https://github.com/cskiraly/eth-networking-studies}, tag segmentation-part2}
}
```
</details>

## `rowdas`

| directory | repository | commit | role |
| --- | --- | --- | --- |
| `prysm/` | [cskiraly/prysm](https://github.com/cskiraly/prysm), branch `rowdas` | `2cec8fe20a` | RowDAS behind `--row-das`; the harness `beacon-chain/p2p/rowintegrationtest` and the in-process instruments `testing/gossipsim` |
| `go-libp2p-pubsub/` | [cskiraly/go-libp2p-pubsub](https://github.com/cskiraly/go-libp2p-pubsub), branch `rowdas-partial-messages` | `115d7f6949` | `SetPartialInterest`, `RegisterPartial`, `PublishAction.OnSent`, the experiment machinery |
| `simnet/` | [cskiraly/simnet](https://github.com/cskiraly/simnet), branch `burst-window` | `816b7ffb26` | `LinkSettings.BurstWindow` |
| `eth-networking-lab/` | [cskiraly/eth-networking-lab](https://github.com/cskiraly/eth-networking-lab) | `2167ef4` | the instruments extracted from `testing/gossipsim` as a standalone module, published alongside; the study ran the copy inside Prysm |

At this tag the `prysm-variant-a/` and `go-libp2p-pubsub-variant-a/` directories do not exist.
The experiments are Go tests under `prysm/beacon-chain/p2p/rowintegrationtest`; the
changelog fragment `prysm/changelog/cskiraly_rowdas.md` summarises the change.

```sh
git checkout rowdas && git submodule update --init
cd prysm && go test -count=1 -run 'TestR' ./beacon-chain/p2p/rowintegrationtest/
```

**Cite as.** Csaba Kiraly, "RowDAS (EIP-8371): Distributed Blob Reconstruction, measured", ethresear.ch, 3 September 2026, <https://ethresear.ch/t/rowdas-eip-8371-distributed-blob-reconstruction-measured/25897>. Code: <https://github.com/cskiraly/eth-networking-studies>, tag `rowdas`. The EIP itself is discussed at <https://ethereum-magicians.org/t/eip-8371-rowdas-distributed-blobspace-reconstruction/29320>.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026rowdas,
  author       = {Kiraly, Csaba},
  title        = {{RowDAS} ({EIP-8371}): distributed blob reconstruction, measured},
  howpublished = {ethresear.ch},
  year         = {2026},
  month        = sep,
  url          = {https://ethresear.ch/t/rowdas-eip-8371-distributed-blob-reconstruction-measured/25897},
  note         = {Code: \url{https://github.com/cskiraly/eth-networking-studies}, tag rowdas}
}
```
</details>

## `pppt`

[PPPT: Fighting the GossipSub Overhead with Push-Pull Phase Transition](https://ethresear.ch/t/pppt-fighting-the-gossipsub-overhead-with-push-pull-phase-transition/22118)
linked the Nim DAS simulator only, whose `main` had not moved since `batch-publishing`. The
push-pull strategies themselves are on the `gossipsub-push-pull` branch of the nim-libp2p fork,
which the post did not link; its commit with the PPPT strategies was pushed on 2025-04-15, six
days after the post went up on 2025-04-09, and is pinned here as the closest public code.

| directory | repository | commit | role |
| --- | --- | --- | --- |
| `das-simulator-nim/` | [cskiraly/das-simulator-nim](https://github.com/cskiraly/das-simulator-nim), branch `main` | `4ba1a698e` | the Nim DAS simulator, unchanged since `batch-publishing` |
| `nim-libp2p/` | [cskiraly/nim-libp2p](https://github.com/cskiraly/nim-libp2p), branch `gossipsub-push-pull` | `073bc48cf` | the push-pull strategies including PPPT (`073bc48cf`), IDONTWANT disabled for the experiments (`60185c6a3`), the hop count in the message and the pending-IWANT tracking they build on (`86624760a` to `7b3a5ec46`) |

Build as in `fulldas`, with the simulator's vendored copy pointed at `nim-libp2p/`.

```sh
git checkout pppt && git submodule update --init --recursive
git -C nim-libp2p log --oneline 507242370..HEAD
```

**Cite as.** Csaba Kiraly, "PPPT: Fighting the GossipSub Overhead with Push-Pull Phase Transition", ethresear.ch, 9 April 2025, <https://ethresear.ch/t/pppt-fighting-the-gossipsub-overhead-with-push-pull-phase-transition/22118>. Code: <https://github.com/cskiraly/eth-networking-studies>, tag `pppt`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2025pppt,
  author       = {Kiraly, Csaba},
  title        = {{PPPT}: fighting the {GossipSub} overhead with push-pull phase transition},
  howpublished = {ethresear.ch},
  year         = {2025},
  month        = apr,
  url          = {https://ethresear.ch/t/pppt-fighting-the-gossipsub-overhead-with-push-pull-phase-transition/22118},
  note         = {Code: \url{https://github.com/cskiraly/eth-networking-studies}, tag pppt}
}
```
</details>

## `batch-publishing`

[Improving DAS performance with GossipSub Batch Publishing](https://ethresear.ch/t/improving-das-performance-with-gossipsub-batch-publishing/21713)
linked the two DAS simulators and the `batch-publish` branch of the author's nim-libp2p fork;
the author's comment under the post linked the branch's two commits over `507242370`. The
simulators are at the last commits on their linked branches before the post went up on
2025-02-10, which are still their tips.

| directory | repository | commit | role |
| --- | --- | --- | --- |
| `das-research/` | [logos-storage/das-research](https://github.com/logos-storage/das-research), branch `master` | `c53043bab` | the Python DAS simulator, unchanged since `fulldas` |
| `das-simulator-nim/` | [cskiraly/das-simulator-nim](https://github.com/cskiraly/das-simulator-nim), branch `main` | `4ba1a698e` | the Nim DAS simulator with the FullDAS branch merged, the Shadow configuration templated and Shadow's memory manager in use (2024-09-10). Its vendored nim-libp2p is still `ee5eda960`, older than the branch below |
| `nim-libp2p/` | [cskiraly/nim-libp2p](https://github.com/cskiraly/nim-libp2p), branch `batch-publish` | `ba11226b1` | `batchPublish` in `libp2p/protocols/pubsub/gossipsub.nim`: `ea8c22314` factors the publish path, `ba11226b1` adds the batch call (2025-02-07) |

Build as in `fulldas`; to run the simulator against the batch-publish branch, point its vendored
copy at `nim-libp2p/`.

```sh
git checkout batch-publishing && git submodule update --init --recursive
git -C nim-libp2p log --oneline 507242370..HEAD
```

**Cite as.** Csaba Kiraly, "Improving DAS performance with GossipSub Batch Publishing", ethresear.ch, 10 February 2025, <https://ethresear.ch/t/improving-das-performance-with-gossipsub-batch-publishing/21713>. Code: <https://github.com/cskiraly/eth-networking-studies>, tag `batch-publishing`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2025batchpublishing,
  author       = {Kiraly, Csaba},
  title        = {Improving {DAS} performance with {GossipSub} batch publishing},
  howpublished = {ethresear.ch},
  year         = {2025},
  month        = feb,
  url          = {https://ethresear.ch/t/improving-das-performance-with-gossipsub-batch-publishing/21713},
  note         = {Code: \url{https://github.com/cskiraly/eth-networking-studies}, tag batch-publishing}
}
```
</details>

## `discv5-crawler`

[Crawling the Ethereum discv5 network, fast](https://ethresear.ch/t/crawling-the-ethereum-discv5-network-fast/20962)
linked one repository and no commit. The pin is the last commit on `master` before the post
went up on 2024-11-12, committed five minutes earlier.

| directory | repository | commit | role |
| --- | --- | --- | --- |
| `fast-ethereum-crawler/` | [cskiraly/fast-ethereum-crawler](https://github.com/cskiraly/fast-ethereum-crawler), branch `master` | `0a031926a` | `dcrawl`: the crawler built on nim-eth's discv5, its faster exploration of the node-ID space, the crawl loop with its cycle and discovery-file options, and the post-processing plots. Its own submodules vendor the author's fork of [status-im/nim-eth](https://github.com/status-im/nim-eth) and the Nimbus build system |

The crawler's README has the build (`make update`, then `make`) and the `run.sh` options.

```sh
git checkout discv5-crawler && git submodule update --init --recursive
cat fast-ethereum-crawler/README.md
```

**Cite as.** Csaba Kiraly, "Crawling the Ethereum discv5 network, fast", ethresear.ch, 12 November 2024, <https://ethresear.ch/t/crawling-the-ethereum-discv5-network-fast/20962>. Code: <https://github.com/cskiraly/eth-networking-studies>, tag `discv5-crawler`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2024crawler,
  author       = {Kiraly, Csaba},
  title        = {Crawling the {Ethereum} {discv5} network, fast},
  howpublished = {ethresear.ch},
  year         = {2024},
  month        = nov,
  url          = {https://ethresear.ch/t/crawling-the-ethereum-discv5-network-fast/20962},
  note         = {Code: \url{https://github.com/cskiraly/eth-networking-studies}, tag discv5-crawler}
}
```
</details>

## `fulldas`

[FullDAS: towards massive scalability with 32MB blocks and beyond](https://ethresear.ch/t/fulldas-towards-massive-scalability-with-32mb-blocks-and-beyond/19529)
linked two simulators and no commits. Each directory is at the last commit on the linked
branch before the post went up on 2024-05-11.

| directory | repository | commit | role |
| --- | --- | --- | --- |
| `das-research/` | [logos-storage/das-research](https://github.com/logos-storage/das-research) (linked as `codex-storage/das-research`, since renamed), branch `master` | `c53043bab` | the Python DAS simulator: the abstract, large-scale model of a 2D erasure-coded block spreading over row and column subnets, with custody, sampling and the parameter sweeps that produce the summary figures. `master` has not moved since 2024-03-29; the repository's `develop` branch stood at `04004ed`, 64 commits ahead, on the same day |
| `das-simulator-nim/` | [cskiraly/das-simulator-nim](https://github.com/cskiraly/das-simulator-nim), branch `main` | `0e2810a11` | the Nim DAS simulator: a nim-libp2p test node with row and column topics, cross-forwarding, simulated erasure coding and reconstruction, run under Shadow. It vendors the author's nim-libp2p fork as its own submodule (`shadow/vendor/nim-libp2p` at `ee5eda960`, the partial-publish work) |

Neither simulator has a build script here. `das-research/README.md` describes the Python
environment and the study files, `das-simulator-nim/README.md` the Shadow build; the vendored
fork needs a recursive submodule update.

```sh
git checkout fulldas && git submodule update --init --recursive
cat das-research/README.md das-simulator-nim/README.md
```

**Cite as.** Csaba Kiraly, "FullDAS: towards massive scalability with 32MB blocks and beyond", ethresear.ch, 11 May 2024, <https://ethresear.ch/t/fulldas-towards-massive-scalability-with-32mb-blocks-and-beyond/19529>. Code: <https://github.com/cskiraly/eth-networking-studies>, tag `fulldas`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2024fulldas,
  author       = {Kiraly, Csaba},
  title        = {{FullDAS}: towards massive scalability with 32{MB} blocks and beyond},
  howpublished = {ethresear.ch},
  year         = {2024},
  month        = may,
  url          = {https://ethresear.ch/t/fulldas-towards-massive-scalability-with-32mb-blocks-and-beyond/19529},
  note         = {Code: \url{https://github.com/cskiraly/eth-networking-studies}, tag fulldas}
}
```
</details>
