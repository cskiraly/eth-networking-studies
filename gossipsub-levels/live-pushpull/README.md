# Push-pull on a live devnet: data

What two home nodes received and requested on orb-devnet-1 on 30 December 2026, during three separate hours. Four hours before them were trials, described below. orb-devnet-1 is a public post-quantum devnet with slots of 12 s and blocks of about 600 kB.

**Setup.** Each of two machines ran five Prysm nodes of ours. Nodes 1 to 4 had no limit on their link, followed the devnet and forwarded by push-pull to a peer that takes announcements. Node 5, the *home node*, had a link of 25/10 Mbps with fair queues (FQ-CoDel), and nodes 1 to 4 of its own machine were its only peers. We set the round trips to them to 6, 48, 115 and 175 ms. So that the blocks come at different times, as they do from the devnet's other nodes, nodes 1 to 4 also waited before they forwarded a block or a payload to the home node, between 0.03 and 4.2 s, drawn anew for each message and node. An answer to a request didn't wait. All nodes followed Gossipsub-Plus. In each period one of the two home nodes also said that it takes announcements, so that its peers announced blocks and payloads to it in place of pushing them, and the two swapped from period to period. We compare the two for each slot. No node had validators.

<!-- table -->
| | Copies through gossip | Of these, pushed | Requests | MB | There by 3 s, through gossip | There by 3 s, also counting direct fetches | There by 6 s, the same |
|---|---|---|---|---|---|---|---|
| Two hours over TCP: blocks, neighbours push | 2.36 | 2.36 | 0.00 | 1.42 | 371 of 448 | 384 | 448 |
| Two hours over TCP: blocks, neighbours announce | 1.01 | 0.01 | 1.00 | 0.61 | 390 of 448 | 398 | 448 |
| Two hours over TCP: payloads, neighbours push | 2.20 | 2.20 | 0.00 | 0.17 | 362 of 448 | 364 | 448 |
| Two hours over TCP: payloads, neighbours announce | 0.98 | 0.02 | 0.95 | 0.07 | 352 of 448 | 367 | 448 |
| One hour over QUIC, three periods: blocks, neighbours push | 2.61 | 2.61 | 0.00 | 1.53 | 120 of 162 | 121 | 162 |
| One hour over QUIC, three periods: blocks, neighbours announce | 1.17 | 0.02 | 1.14 | 0.69 | 123 of 162 | 132 | 161 |
| One hour over QUIC, three periods: payloads, neighbours push | 2.02 | 2.02 | 0.00 | 0.15 | 119 of 162 | 120 | 160 |
| One hour over QUIC, three periods: payloads, neighbours announce | 0.97 | 0.04 | 0.94 | 0.07 | 108 of 162 | 115 | 160 |
<!-- end table -->

**Over TCP, the node that takes announcements received 57 % fewer copies of blocks,** 53 to 60 % in the eight periods. We had written the rule shortly after midnight on 30 December, while the first of our trials ran and before the two hours that it judges: fewer copies in all eight periods, by at least 10 % on average, and at most four blocks fewer by 3 s into the slot. The rule was made to show that blocks don't come later, so 390 against 371 blocks by 3 s doesn't show that they come sooner. Payloads through gossip were 10 fewer by 3 s. The home node fetched some of them directly from a peer instead, and with these it had 3 more.

**Over QUIC, the hour has no verdict by this rule.** Three periods give 53, 54 and 59 % fewer copies. In the fourth, the home node that takes announcements received the blocks but imported none, because of a fault of Prysm after a restart. That period is in the data with `counts` = `no`, and the tables leave it out.

**Four earlier hours were trials, and the data leave them out.** They ran in the night to 30 December, over TCP and with the same comparison.

| Trial | Copies of a block, neighbours push and announce | Fewer copies, by period | Why it is a trial |
|---|---|---|---|
| 1, three neighbours | 2.35 and 1.92 | 14, 29 and 11 % | The fast nodes still pushed many blocks to the node that takes announcements, because Prysm held these blocks back and passed them on late. One period didn't run. |
| 2 | 2.43 and 1.06 | 54, 58, 57 and 58 % | More blocks than allowed by our limit went through Prysm's queue of waiting blocks. None of them was late. |
| 3 | 2.26 and 1.01 | 58, 54 and 55 % | A fast node refused the home node after a restart, so one period didn't run. |
| 4 | 2.24 and 1.05, without period 3 | 49, 56 and 54 %, without period 3 | In period 3 the node that takes announcements received none of 55 blocks through gossip. |

In that period the node had stopped requesting from its neighbours, although they went on announcing. We think that it had lowered their peer scores because answers came late while its own uplink was full. This is a risk of push-pull and not of the devnet: a node that requests every message can count many late answers against a peer. The two patches have what we changed after the trials. A waiting block is passed on as soon as gossip delivers it. A node remembers which peers have a message that waits, and doesn't push it to everyone as if it were its own. And at most one late answer counts against a peer in a heartbeat. In the three hours here no score would have fallen below 0 without this last change either, so they don't show whether it is enough.

**How far this goes.** These are two home nodes with four peers each, all of them ours, on one devnet. An ordinary node has about eight peers that push to it, so the size of the saving isn't that of an ordinary node.

| File | What it holds |
|---|---|
| `periods.csv` | the periods: hour, period, transport of the home node's four links, machine, what the home node's peers do (`push` or `announce`), first and last slot, and whether the tables count the period |
| `messages.csv` | every block on the chain in these slots and its execution payload, if it reached one of our nodes through gossip: number, hour, period, kind, slot, size in bytes, and when the first of our ten nodes had it, in ms after the start of the slot |
| `events.csv.xz` | what the two home nodes saw of these messages: each copy that arrived through gossip, each request (`IWANT`) that the node queued, each announcement (`IHAVE`) that it received, and when Prysm took the message into its chain (`in_chain`), with the time in ms after the start of the message's slot and the peer |
| `pushpull.py`, `pushpull.txt` | the reader, and what it prints |
| `prysm.patch` | the commits on Prysm's branch `orb-devnet-1` (dd5846afe0) that the nodes ran: flags for Gossipsub-Plus, for push-pull and for the late forwarding, counters, logs, and the changes after the trials |
| `go-libp2p-pubsub.patch` | the commits on the branch [`gossipsub-pushpull`](https://github.com/cskiraly/go-libp2p-pubsub/tree/gossipsub-pushpull) (6d2c755) that the nodes ran |

    python3 pushpull.py

The two patches are what we ran in an experiment, not a proposal for either project. [Prysm](https://github.com/OffchainLabs/prysm) is under the GPL-3.0 license, and [go-libp2p-pubsub](https://github.com/libp2p/go-libp2p-pubsub) under the MIT and Apache-2.0 licenses.

A peer appears by the number of its node on the same machine, 1 to 4 in the order of the round trips above. All peers are our own nodes. The raw logs also hold the addresses and peer IDs of other people's nodes, so they aren't here.
