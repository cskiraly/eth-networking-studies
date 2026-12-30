# Gossipsub-Plus and Gossipsub-PushPull in simulation: setup and all results

This document holds the setup, every table and the limits of the simulations behind two proposals to ethereum/network-specs. The note [Gossipsub-Plus and Gossipsub-PushPull in simulation](https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull) tells what follows from them, with figures. Read the note first, and come here to check a number or to look up a setting. [`tables.py`](tables.py) computes the tables from the logs in this folder.

## Evidence for Gossipsub-Plus

| What the specification or the note says | Where to check |
|---|---|
| What each variant does, the nodes, the situations and the measures | [The slot and the network](#the-slot-and-the-network) |
| Less traffic and shorter times at home nodes in the post-quantum slot | [Gossipsub-Plus against plain gossipsub](#gossipsub-plus-against-plain-gossipsub) |
| How many copies of a message a node receives | [Copies of a message](#copies-of-a-message) |
| Nodes that nobody pushes to wait longer, silent peers, the large block after missed slots | [What it costs](#what-it-costs) |
| The window `W`: 200 ms, 800 ms or measured | [The request window](#the-request-window), [with silent peers at today's sizes](#the-request-window-with-silent-peers-at-todays-sizes), [the measured window in the two other loads](#the-measured-window-in-the-two-other-loads) |
| The publisher waits before it announces its own message | [Without the publisher's wait](#without-the-publishers-wait) |
| One router can follow the rules alone | [When only some nodes follow Gossipsub-Plus](#when-only-some-nodes-follow-gossipsub-plus), [On a live devnet](#on-a-live-devnet) |
| Payloads of 2 and 4 MB | [Larger payloads](#larger-payloads), [with silent peers and longer latencies](#with-silent-peers-and-longer-latencies) |
| Many large votes, and today's message sizes | [Other loads](#other-loads) |
| Where the simulated router differs from the specification | [Limits](#limits) |

## Evidence for Gossipsub-PushPull

| What the specification or the note says | Where to check |
|---|---|
| Less traffic at home nodes, by kind of message | [Gossipsub-PushPull against Gossipsub-Plus](#gossipsub-pushpull-against-gossipsub-plus), [Copies of a message](#copies-of-a-message) |
| Push-pull for every message or for the two large ones only, and what the faster nodes lose | [Which messages to pull](#which-messages-to-pull), [When half of the nodes have a message](#when-half-of-the-nodes-have-a-message), [Who requests, and how often](#who-requests-and-how-often) |
| More votes for an older block when a home node proposes | [When a home node proposes](#when-a-home-node-proposes) |
| The limit on announcements | [The announcement limit](#the-announcement-limit) |
| Push to one, two or four peers (`R`) | [How many peers to push to](#how-many-peers-to-push-to) |
| Nodes that ask for pushes or for announcements only, and a network where only the publisher pushes | [When nodes say whether they want pushes](#when-nodes-say-whether-they-want-pushes) |
| Networks where only some nodes have push-pull, and who should say that it takes announcements | [When push-pull comes in step by step](#when-push-pull-comes-in-step-by-step) |
| Which peer to ask next | [Whom to ask next](#whom-to-ask-next) |
| Payloads of 2 and 4 MB, and the window `W` for them | [Larger payloads](#larger-payloads), [with silent peers and longer latencies](#with-silent-peers-and-longer-latencies) |
| Many large votes, today's message sizes, and `IDONTWANT` for small messages | [Other loads](#other-loads), [Push-pull for every message in these loads](#push-pull-for-every-message-in-these-loads) |
| Silent peers | [What it costs](#what-it-costs), [Which messages to pull](#which-messages-to-pull) |
| Peer scores: no simulation has them | [Limits](#limits) |

## Summary

<!-- table summary -->
| Home nodes | Nobody cut off: received, MB | Nobody cut off: block p99, s | Nobody cut off: payload p99, s | Typical: received, MB | Typical: block p99, s | Typical: payload p99, s |
|---|---|---|---|---|---|---|
| Plain gossipsub | 74.7 | 6.57 | 10.46 | 74.6 | 6.55 | 10.51 |
| Gossipsub-Plus | 26.1 | 2.79 | 3.66 | 25.0 | 2.73 | 3.65 |
| PushPull for every message | 4.7 | 2.34 | 2.55 | 4.8 | 2.42 | 2.71 |
<!-- end summary -->

Two specifications, both proposed to ethereum/network-specs, change how gossipsub routers forward messages: Gossipsub-Plus in [pull request 345](https://github.com/ethereum/network-specs/pull/345) and Gossipsub-PushPull in [pull request 346](https://github.com/ethereum/network-specs/pull/346). We simulated them on one slot of a post-quantum Ethereum with 1,000 nodes, and all nodes of a network follow the same rules. The table shows the home nodes, with 50 Mbps down and 25 Mbps up, when a node with 10 Gbps proposes the block. In the typical network, one node in ten is cut off from pushes, and the table leaves those out. *Received* is what the median node receives in a slot. *Block p99* is the time by which 99 % of the nodes have the block, from the start of the slot. *Payload p99* counts from the payload's release. Each figure is the mean of six runs.

- **Gossipsub-Plus** changes how a router requests messages and when it sends its gossip. A router can adopt it alone. In the typical network, a home node receives a third of the bytes that it receives with plain gossipsub. The block's p99 falls by 3.8 s and the payload's by 6.9 s.
- **Gossipsub-PushPull** builds on it. A router that forwards a message usually pushes it to two mesh peers, to fewer when it knows that others have it, and announces it to the rest. If a peer may ignore the announcement, it pushes instead. A network switches it on for all its nodes, or its nodes [tell each other what they take](#when-push-pull-comes-in-step-by-step). For every message of this slot, it brings the bytes down to about a sixteenth of plain gossipsub's, and both p99 times of the home nodes fall again.
- **The price** of push-pull is time at the faster nodes. With push-pull for every message, 99 % of the VPS nodes (500 Mbps) that receive pushes have the block at 2.04 s in place of 0.70 s, and the payload at 2.26 s in place of 1.04 s. Both levels also cost time at nodes that receive neither pushes nor immediate announcements. For those with 500 Mbps links, the block's p99 is 2.3 to 2.6 s in place of 1.1 s. When a home node proposes, more voters don't have the block in time and vote for an older one. Of the slot's 256 votes, home nodes then have 93.7 % for its block by 5 s with push-pull for every message, and 98.6 % with Gossipsub-Plus. With plain gossipsub it is 1.1 %, on other seeds: 41 % of the votes are for that block, but most of them reach home nodes later, because plain gossipsub fills their downlinks.
- **The fast nodes can have their pushes back.** In newer runs, the operators and the VPS nodes ask their peers for pushes, and all other nodes ask for announcements only. The fast nodes then have both messages about as soon as with Gossipsub-Plus, and a home node receives 3.7 MB in place of 4.8 MB. With a home proposer, 1.3 % of the votes go to an older block in place of 8.6 %. The fast nodes pay in traffic: an operator receives 43.4 MB in place of 11.4 MB. The section [When nodes say whether they want pushes](#when-nodes-say-whether-they-want-pushes) has these runs.
- **Push-pull can come in step by step.** One flag in the first message of gossipsub v1.3 is enough: *announce to me in place of pushing.* In our runs, the nodes below 500 Mbps say it, whether they forward with push-pull or follow Gossipsub-Plus alone. With half of the network on push-pull, a home node of either kind then receives 13 MB in place of 25 MB, and with nine in ten 5.5 to 5.7 MB. Up to nine in ten, the mean delay of the operators and VPS nodes changes by 0.01 s at most. The nodes in between receive less, too, but wait longer: with nine in ten on push-pull, 99 % of the 200/100 Mbps nodes have the block 0.81 s later, and with silent peers 1.25 s. With a home proposer, home nodes have about as many votes in time as with Gossipsub-Plus, 98 %. [When push-pull comes in step by step](#when-push-pull-comes-in-step-by-step) has these runs, two choices that do worse, and the figures that aren't settled.
- **With larger payloads,** plain gossipsub brings the payload to none of the home nodes in time. Gossipsub-Plus brings 2 MB to most of them, but not 4 MB. Push-pull for every message brings 4 MB to 97 to 100 of the 100 home nodes, with little time to spare. When messages take 146 ms from one node to the next in place of 55 ms, 74 of them have it in time on average, and as few as 37 in a single slot. [Larger payloads](#larger-payloads) has these runs, which are on three seeds.
- **At today's message sizes,** with a home node as the proposer, Gossipsub-Plus saves a fifth of the bytes that the median home node receives. Nodes of all kinds that receive pushes have the messages about as soon as before. Push-pull for every message halves the rest, but the block's p99 over these nodes is then 0.25 s and the payload's 0.51 s later than with Gossipsub-Plus.
- **On a live devnet,** we ran Prysm nodes with Gossipsub-Plus beside plain ones for three hours. In the first two, each limited link had one queue. With 25/10 Mbps, a node with Gossipsub-Plus requested a block 1.2 times in place of 4.2, and received 3.6 MB of block copies in place of 5.7. The first copy of a block didn't come reliably sooner. In the third hour the links had fair queues. With 25/10 Mbps, it requested a block 1.8 times in place of 11.6 and received 4.4 MB in place of 10.4, and its first copy came 1.4 s sooner. With 50/25 Mbps, only the first hour shows a saving for blocks. Our simulation of the same nodes had expected a larger effect in the first two hours. The section [On a live devnet](#on-a-live-devnet) has the runs and what we know about the reasons.
- **The savings in traffic hold with other queues and with nodes that forward later, but some gains in time disappear.** The devnet led us to two simplifications in our simulations: fair queues on every link, and nodes that forward a message at once. We changed them on three networks with a fast proposer. Compared with plain gossipsub, the median home node still receives 66 to 74 % less with Gossipsub-Plus and 91 to 93 % less with push-pull. But with one queue and no wait, plain gossipsub brings the block to 58 % of the home nodes in time, in place of 9 %. With long waits, many home nodes get it too late with all three protocols. And push-pull brings the block to home nodes sooner on average than Gossipsub-Plus only with fair queues and no wait. The section [One queue on a link, and nodes that wait](#one-queue-on-a-link-and-nodes-that-wait) has these runs.

To cite these results, cite the note. Its "Cite as" line names the tag of the data and the code that it uses.

## The slot and the network

We simulate one slot of a post-quantum Ethereum, as the PQ-Orbit proposal ([EIP-8558](https://eips.ethereum.org/EIPS/eip-8558)) describes it. Few validators vote in each slot, and their signatures are large.

| Message | Count per slot | Size | Sent |
|---|---|---|---|
| Block, with the signatures of 256 votes | 1 | 587,029 B | at 0 s |
| Payload | 1 | 1,048,576 B | at 1 s |
| Data columns, one per topic | 128 | 44,072 B | at 1 s |
| Votes | 256 | 2,408 B | when the voter has the block, at 3 s at the latest |
| Payload votes | 32 | 2,314 B | at 9 s |

A node holds a vote back until it has the block that the vote is for, as the proposal asks. A voter that doesn't have the slot's block at 3 s votes for an older one. Home nodes subscribe to eight of the columns.

**Nodes.** The network has 1,000 nodes, and each is connected to 100 others:

| Nodes | Download / upload |
|---|---|
| 100 operators | 10 / 10 Gbps |
| 600 VPS nodes | 500 / 500 Mbps |
| 100 | 200 / 100 Mbps |
| 100 | 100 / 50 Mbps |
| 100 home nodes | 50 / 25 Mbps |

One-way latency is 55 ms on average. A slot lasts 12 s, so a home node can download at most 75 MB in one.

**Who sends.** The proposal has 224 of the 256 votes come from the largest validators. We assume that operators run those, and spread the other 32 evenly over all other nodes. We draw the
host of each vote independently, so the number varies a little from slot to slot. An operator proposes the block and sends the payload and the columns, unless we say otherwise.

**Cut-off nodes.** In most situations one node in ten of each class is *cut off*: its mesh peers send it neither messages nor immediate announcements. It hears of a message only through the
heartbeat's gossip from its other peers. This is harder than what a real node meets. It shows how well gossip and requests alone repair a gap.

**Situations.**

| Situation | What differs |
|---|---|
| Typical | one node in ten is cut off |
| Nobody cut off | the same without such nodes |
| Silent peers | typical, and one node in ten announces messages but never answers a request |
| Longer latencies | typical, with every latency times 2.65, so 146 ms one way on average |
| Home proposer | typical, but a home node proposes the block; an operator sends the payload and the columns once it has that block, at 1 s at the earliest |
| Missed slots | typical, but after a first slot three slots have no block, and the block of the fifth carries 1,024 signatures (2,326,324 B) |

**Protocols.** All nodes of a network run the same one, unless we say otherwise.

- *Plain gossipsub* is go-libp2p-pubsub with the rules of both specifications off. It pushes to every mesh peer, eight for the median node, and requests a message from every peer that announces it.
- *Gossipsub-Plus* stores the announcements and asks one peer at a time. It may ask the next one when the *request window* is over. The window is 800 ms unless we say otherwise. With the *measured window*, a router
  uses the 80th percentile of its peers' response times, at least 200 ms and at most 3 s.
- *PushPull* adds the rules of Gossipsub-PushPull, for the block and the payload or for every message. A router that forwards a message pushes it to two mesh peers, less those that it knows to have it, and announces it to
  the others. When a peer may ignore the announcement because of its limit, the router pushes the message to that peer too. A publisher still pushes to its whole mesh. Unless we give another limit, a node accepts 10 announcement messages from a peer in a heartbeat, and 512 with push-pull for every message.

**Figures.** Each variant runs with the same six seeds. A seed fixes the graph, the latencies, the voters and the proposers. A run has four slots. The first starts with cold connections, so we
read slots 2 to 4. With missed slots a run has five slots, and we read the fifth. Unless we say otherwise, figures are for home nodes that aren't cut off:

- *Bytes* are what the median node's link receives in a slot, duplicates and control messages included. Bytes by kind of message are means over the nodes. They count whole messages, duplicates included, and leave
  control messages and the transport's overhead out.
- *Block p99* and *payload p99* are the times by which 99 % of these nodes have the message, over the nodes of all slots that we read in a run. The block's time counts from the start of the slot,
  the payload's from its release. A node that never gets the message counts with the end of the slot, and the table then says "at least" and how many such cases there were.
- *Sooner* and *later*, with a number, give the difference between two p99 times, unless we name another measure.
- *Delivery* is a share of what these nodes should receive: the block by 3 s, the payload by 6 s, the columns that a node subscribes to by 6 s, the slot's 256 votes by 5 s, and the payload votes by the
  end of the slot. A vote for an older block counts as not delivered.
- A table shows the mean of the six runs.
- In the runs with twelve slots, we compute each p99 over all 1,000 nodes, the cut-off ones included, in each slot separately, and take the mean over the slots that we name. The comparison of whom to ask next uses twelve seeds, and the comparison of windows six.
- The comparison of nodes that say whether they want pushes and the networks where push-pull comes in step by step use twelve seeds, and their tables show the mean of twelve runs.
- Brackets give the 95 % interval of the difference between two variants, paired by seed.

## Gossipsub-Plus against plain gossipsub

**A home node receives a third of the bytes and has the messages seconds sooner.** Plain gossipsub fills a home node's downlink: 74.6 MB of the 75 MB that it can take in a slot. With Gossipsub-Plus the node receives 25.0 MB. 99 % of the home nodes have the block at 2.73 s in place of 6.55 s, and the payload 3.65 s after its release in place of 10.51 s. The gain is about the same where nobody is cut off.

<!-- table plus -->
| Situation | Home nodes | Plain gossipsub | Gossipsub-Plus | Difference |
|---|---|---|---|---|
| Nobody cut off | Received, MB | 74.7 | 26.1 | −48.6 [−49.2, −48.0] |
| Nobody cut off | Block p99, s | 6.57 | 2.79 | −3.77 [−3.99, −3.55] |
| Nobody cut off | Payload p99, s | 10.46 | 3.66 | −6.80 [−6.92, −6.67] |
| Typical | Received, MB | 74.6 | 25.0 | −49.6 [−50.0, −49.2] |
| Typical | Block p99, s | 6.55 | 2.73 | −3.82 [−3.94, −3.70] |
| Typical | Payload p99, s | 10.51 | 3.65 | −6.86 [−7.11, −6.61] |
<!-- end plus -->

The next table shows how much arrives by the time limits given above, in the typical situation. It fits the times: with plain gossipsub, most home nodes have neither the block nor the payload when the limit comes. (With one queue on each link, [more than half have the block](#one-queue-on-a-link-and-nodes-that-wait).) With the other three protocols nearly all of them do.

<!-- table delivery -->
| Arrived in time, % | home: votes | home: block | home: payload | home: columns | home: payload votes | cut off: votes | cut off: block | cut off: payload | cut off: columns | cut off: payload votes |
|---|---|---|---|---|---|---|---|---|---|---|
| Plain gossipsub | 48.8 | 9.3 | 0.1 | 100.0 | 100.0 | 97.2 | 94.7 | 90.1 | 99.5 | 100.0 |
| Gossipsub-Plus | 100.0 | 99.7 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 99.8 | 100.0 |
| PushPull for block and payload | 99.9 | 98.3 | 99.9 | 100.0 | 100.0 | 99.9 | 99.9 | 100.0 | 99.9 | 100.0 |
| PushPull for every message | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 99.8 | 100.0 |
<!-- end delivery -->

### What it costs

- **A node that nobody pushes to waits longer.** The cut-off VPS nodes have the block at 1.08 s with plain gossipsub and at 2.27 s with Gossipsub-Plus. Plain gossipsub requests a message from every peer that announces it, so one of the answers comes soon. It pays with bytes: the median of all 100 cut-off nodes receives 13.3 MB in place of 4.0 MB.
- **Silent peers delay the same nodes further.** With Gossipsub-Plus, the cut-off VPS nodes then have the block 0.49 s later [0.15, 0.83] and the payload 0.69 s later [0.37, 1.01]. At home nodes, no delay shows with Gossipsub-Plus. With push-pull for every message, home nodes have the block 0.36 s later [0.09, 0.63] and the payload 0.35 s later [0.04, 0.67].
- **A home proposer delays the block.** Its uplink is slow, so home nodes have the block 1.61 s later [1.34, 1.87] with Gossipsub-Plus, and 1.36 s later [1.05, 1.68] with push-pull for every message. The cut-off VPS nodes then have the payload 0.64 s later [0.52, 0.75] with push-pull for every message than with Gossipsub-Plus. On the twelve other seeds of "When a home node proposes", they have the payload 0.36 s later [0.13, 0.58] and the block 0.36 s later [0.09, 0.64].
- **With a home proposer, push-pull costs votes.** More voters don't have the block at 3 s and vote for an older one: 6.3 % with push-pull for every message, and 1.4 % with Gossipsub-Plus, on twelve other seeds (see "When a home node proposes").
- **The large block after missed slots takes long with Gossipsub-Plus.** Home nodes have it at 8.71 s and receive 51.8 MB in that slot. With push-pull for every message they have it at 3.84 s and receive 9.0 MB. With plain gossipsub, 493 of 540 home nodes don't get it within the slot.

<!-- table prices -->
| Situation | Protocol | Received, MB | Block p99, s | Payload p99, s | Block p99 at cut-off VPS nodes, s | Payload p99 there, s |
|---|---|---|---|---|---|---|
| Nobody cut off | Plain gossipsub | 74.7 | 6.57 | 10.46 | – | – |
| Nobody cut off | Gossipsub-Plus | 26.1 | 2.79 | 3.66 | – | – |
| Nobody cut off | PushPull for block and payload | 11.2 | 3.19 | 3.75 | – | – |
| Nobody cut off | PushPull for every message | 4.7 | 2.34 | 2.55 | – | – |
| Typical | Plain gossipsub | 74.6 | 6.55 | 10.51 | 1.08 | 1.27 |
| Typical | Gossipsub-Plus | 25.0 | 2.73 | 3.65 | 2.27 | 2.38 |
| Typical | PushPull for block and payload | 10.5 | 3.24 | 3.84 | 2.52 | 2.51 |
| Typical | PushPull for every message | 4.8 | 2.42 | 2.71 | 2.57 | 2.73 |
| Silent peers | Gossipsub-Plus | 24.4 | 2.71 | 3.54 | 2.76 | 3.06 |
| Silent peers | PushPull for block and payload | 10.4 | 3.47 | 4.22 | 2.97 | 3.45 |
| Silent peers | PushPull for every message | 4.6 | 2.78 | 3.06 | 2.96 | 3.14 |
| Home proposer | Plain gossipsub | 74.1 | at least 11.86 (133 never) | at least 9.72 (1329 never) | 7.21 | 1.30 |
| Home proposer | Gossipsub-Plus | 26.7 | 4.34 | 4.15 | 3.52 | 2.29 |
| Home proposer | PushPull for block and payload | 11.0 | 4.70 | 3.60 | 3.79 | 2.64 |
| Home proposer | PushPull for every message | 4.8 | 3.78 | 2.77 | 3.86 | 2.92 |
| Missed slots | Plain gossipsub | 70.3 | at least 12.00 (493 never) | at least 11.00 (50 never) | 1.55 | 1.25 |
| Missed slots | Gossipsub-Plus | 51.8 | 8.71 | 4.88 | 3.19 | 2.51 |
| Missed slots | PushPull for block and payload | 17.5 | 5.42 | 3.63 | 3.30 | 2.34 |
| Missed slots | PushPull for every message | 9.0 | 3.84 | 2.63 | 3.40 | 2.79 |
<!-- end prices -->

With a home proposer, the payload's times count from a release that depends on the protocol. On average it is at 4.01 s with plain gossipsub, 1.77 s with Gossipsub-Plus, 2.16 s with push-pull for the block and the payload and 2.52 s with push-pull for every message.

### The request window

**At home nodes, 800 ms is far better than 200 ms.** They receive 13.0 MB less [12.0, 13.9] and have the payload 2.05 s sooner [1.64, 2.46]. With 200 ms, many requests expire while the answer is still on its way, and the node asks a second peer. The payload alone then takes 21.6 MB, against 10.9 MB with 800 ms.

**Cut-off nodes pay for the longer window.** With 800 ms, the cut-off VPS nodes have the block 0.45 s later than with 200 ms [0.30, 0.60]. With silent peers it is 0.95 s [0.71, 1.19], and with longer latencies 0.80 s [0.42, 1.18].

**A measured window comes close to 800 ms at home nodes.** In the typical situation and with silent peers, 800 ms is no worse there than the measured window, with margins of 1 MB and 0.25 s. At the cut-off VPS nodes, the p99 times in these two situations are 0.26 to 0.50 s shorter on average with the measured window. For three of the four times this gain shows, and for none of them do six seeds settle whether it is larger than 0.25 s. So the specification starts with a constant, 800 ms for a load like this one. At today's sizes 200 ms does better (see "The request window with silent peers at today's sizes"). For payloads of 2 and 4 MB see "Larger payloads".

<!-- table window -->
| Situation | Window | Received, MB | Block p99, s | Payload p99, s | Block p99 at cut-off VPS nodes, s | Payload p99 there, s |
|---|---|---|---|---|---|---|
| Typical | 200 ms | 38.0 | 3.28 | 5.70 | 1.81 | 2.06 |
| Typical | 800 ms | 25.0 | 2.73 | 3.65 | 2.27 | 2.38 |
| Typical | measured | 25.6 | 2.66 | 3.84 | 1.88 | 2.12 |
| Silent peers | 200 ms | 35.7 | 3.13 | 5.56 | 1.80 | 2.10 |
| Silent peers | 800 ms | 24.4 | 2.71 | 3.54 | 2.76 | 3.06 |
| Silent peers | measured | 25.3 | 2.70 | 3.77 | 2.46 | 2.57 |
| Longer latencies | 200 ms | 35.8 | 3.34 | 5.47 | 2.95 | 3.21 |
| Longer latencies | 800 ms | 24.9 | 2.95 | 3.77 | 3.75 | 4.23 |
| Longer latencies | measured | 25.2 | 3.02 | 3.89 | 3.51 | 4.15 |
<!-- end window -->

**With push-pull for every message, the measured window costs more bytes.** A home node then receives 7.0 MB in place of the 4.8 MB with 800 ms, so 2.3 MB more [2.2, 2.4]. It is the same with silent peers. The p99 times in the two situations, at home nodes and at cut-off VPS nodes, are 0.28 to 0.72 s shorter on average with the measured window. For five of these eight times the gain shows, and for none of them do six seeds settle whether it is larger than 0.25 s.

**Is that only the start?** A router has no measurements at first, and the figures above are from slots 2 to 4. We ran twelve slots with every peer answering. With Gossipsub-Plus the extra traffic falls from 5.0 MB in slot 1 to 0.7 MB per slot in slots 9 to 12, about 3 % more than with 800 ms. Six seeds don't settle whether it is below 1 MB. With push-pull for every message, the traffic stays about 40 % above that with 800 ms, and the times stay shorter.

<!-- table windowslots -->
| Measured less 800 ms | Slot 1, MB | Slot 2 | Slot 3 | Slot 4 | Slots 5 to 8 | Slots 9 to 12, MB | Block p99, all nodes, slots 9 to 12, s | Payload p99, the same, s |
|---|---|---|---|---|---|---|---|---|
| Gossipsub-Plus | +5.0 | +0.7 | +0.9 | +1.0 | +0.8 | +0.7 [+0.3, +1.2] | −0.04 [−0.15, +0.08] | +0.06 [−0.02, +0.15] |
| PushPull for every message | +3.2 | +2.4 | +2.4 | +2.2 | +2.0 | +1.9 [+1.8, +2.1] | −0.37 [−0.51, −0.24] | −0.44 [−0.53, −0.35] |
<!-- end windowslots -->

With push-pull for every message, nearly all requests are for votes. The router measures answers of all sizes together, for each peer once it has enough samples. In slot 12, two thirds of all home nodes' payload requests still use the shortest window, 200 ms. We also tried one window per topic over all peers, starting at 800 ms in place of 200 ms. The extra traffic is then gone, but with Gossipsub-Plus 86 % of the home nodes' payload requests in slot 12 have a window between 1.2 and 3 s. We didn't test what that costs when peers fail.

**At another load it was worse with push-pull.** The figures above are for PQ-Orbit's slot. On the simulator in which we first built these runs, we compared the two windows with many large votes and push-pull for the block and the payload. The router chose the next peer at random and used a parking timer of 30 s. There, 99 % of the nodes that aren't cut off had the payload 1.25 s later with the measured window [1.01, 1.49], in the slowest slot. We didn't repeat that comparison on Wavetank. There we ran the measured window with many large votes for Gossipsub-Plus and for push-pull for every message: see "The measured window in the two other loads".

### Without the publisher's wait

With Gossipsub-Plus, a router leaves a message that it publishes itself out of its gossip until its pushes are written, a peer has shown the message, or ten heartbeats have passed. We ran the slot without this wait, on the same six networks.

<!-- table ownwait -->
| Proposer | Figure | Without the wait | With it | Difference |
|---|---|---|---|---|
| 50/25 Mbps | Block p99, s | 8.00 | 3.82 | −4.18 [−5.12, −3.23] |
| 50/25 Mbps | Payload p99 from the slot's start, s | 9.30 | 5.44 | −3.86 [−4.71, −3.00] |
| 50/25 Mbps | Votes cast for the block, % | 5.2 | 98.4 | +93.2 (65.0 to 99.2 over the six networks) |
| 50/25 Mbps | Votes by 5 s at home nodes, % | 5.2 | 98.4 | +93.2 (65.0 to 99.2 over the six networks) |
| 50/25 Mbps | The proposer's answers, MB | 17.4 | 0.2 | −17.2 [−18.5, −15.9] |
| 10 Gbps | Block p99, s | 2.23 | 2.16 | −0.07 [−0.23, +0.09] |
| 10 Gbps | Payload p99 from its release at 1 s, s | 3.08 | 3.06 | −0.02 [−0.22, +0.19] |
| 10 Gbps | The proposer's answers, MB | 16.2 | 3.7 | −12.4 [−15.2, −9.7] |
<!-- end ownwait -->

**A home proposer needs the wait.** Without it, the proposer announces the block while it is still pushing it, and answers the requests over the same 25 Mbps uplink. The block then comes after the voters' limit, and nearly all votes are for an older one. With the wait, the payload also comes sooner in the slot, because the operator that sends it waits for the block: it is released at 1.77 s with the wait and at 5.85 s without it, on average.

With plain gossipsub, 41 % of the votes are cast for the block. So without the wait, Gossipsub-Plus is worse than plain gossipsub for a home proposer.

The wait also helps on its own. We added only this rule to plain gossipsub. The table gives the mean over the six networks, with the lowest and the highest in brackets.

<!-- table plainwait -->
| Plain gossipsub, home proposer | Without the wait | With it | Difference |
|---|---|---|---|
| Votes cast for the block, % | 41.4 (0 to 66) | 70.8 (59 to 96) | +29 [+4, +54] |
| Votes by 5 s at home nodes, % | 1.1 (0 to 3) | 5.4 (1 to 9) | +4 [+1, +7] |
<!-- end plainwait -->

With the wait, 71 % of the votes are cast for a home proposer's block, in place of 41 %, but the six networks differ widely. Home nodes receive as much traffic as before, and only 5 % of the slot's votes for its block reach them by 5 s.

**With a 10 Gbps proposer, the wait saves answers and no difference in time shows.** Six networks don't settle it for the home nodes alone, nor for the payload at the cut-off VPS nodes. The times in the table are over all nodes that receive pushes.

### When only some nodes follow Gossipsub-Plus

A router can follow Gossipsub-Plus alone, because it needs nothing from its peers. We ran networks where one node in ten of each class follows it, with the window of 200 ms, and the others run plain gossipsub. The first table compares the home nodes of the two groups in the same network. It doesn't show what one certain router gains when it switches, because the followers are other nodes with other peers. We didn't run such networks with a window of 800 ms.

**In these networks, the home nodes that follow Gossipsub-Plus receive less than the others.** Counted in whole messages, duplicates included, it is 43 % less in the PQ-Orbit slot, and 41 % with silent peers. At today's sizes it is 21 % less, and 14 % with silent peers. These are medians over nine followers and 81 others, without the cut-off nodes. For no kind of message do the followers get a smaller share in time.

**No longer wait shows for them.** In the PQ-Orbit slot, where the others' links are full, the followers have the block 2.2 to 3.2 s sooner on average, and the payload about 5 s sooner. In the typical situation, one seed had four cases where one of the others never got the payload, and none among the followers. We leave that seed out of the payload's delay. At today's sizes the followers have the payload 0.07 to 0.09 s sooner, and for the block no difference shows.

**Followers that nobody pushes to wait a little longer at today's sizes:** 0.03 to 0.05 s for the block and 0.10 to 0.12 s for the payload, on average over all classes. In the PQ-Orbit slot they have the payload 0.5 to 0.6 s sooner than the others that nobody pushes to.

<!-- table adoption -->
| Slot | Situation | Whole messages received, others, MB | Followers less others, MB | % | Block, mean delay, ms | Payload, mean delay, ms | Without pushes: block, ms | Without pushes: payload, ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PQ-Orbit | Typical | 71.5 | −30.5 [−34.8, −26.3] | −43 | −3224 [−3555, −2894] | −5531 [−6089, −4973] (5 seeds) | −118 [−166, −70] | −615 [−672, −558] |
| PQ-Orbit | Silent peers | 69.2 | −28.3 [−31.7, −24.8] | −41 | −2228 [−2399, −2057] | −4941 [−5369, −4513] | −19 [−68, +31] | −504 [−586, −422] |
| Today's sizes | Typical | 12.7 | −2.7 [−3.0, −2.4] | −21 | −1 [−10, +8] | −91 [−124, −58] | +25 [+9, +42] | +102 [+63, +140] |
| Today's sizes | Silent peers | 12.2 | −1.7 [−2.3, −1.1] | −14 | +2 [−6, +10] | −67 [−88, −47] | +47 [+15, +78] | +124 [+55, +193] |
<!-- end adoption -->

The nodes with 100/50 Mbps save as well in the PQ-Orbit slot, but not at today's sizes. In the faster classes little changes. The VPS nodes receive 0.3 MB less in one case and 0.2 MB more in another, about 2 % each. No other difference in bytes shows in these classes. A run has 54 followers among the VPS nodes and nine in each other class, not counting the cut-off ones.

<!-- table classes -->
| Followers less others, MB | PQ-Orbit, typical | PQ-Orbit, silent peers | Today's sizes, typical | Today's sizes, silent peers |
| --- | --- | --- | --- | --- |
| 50/25 Mbps, home nodes | −30.5 [−34.8, −26.3] | −28.3 [−31.7, −24.8] | −2.7 [−3.0, −2.4] | −1.7 [−2.3, −1.1] |
| 100/50 Mbps | −14.8 [−16.1, −13.6] | −13.5 [−17.5, −9.5] | +0.2 [−0.2, +0.5] | −0.1 [−0.2, +0.1] |
| 200/100 Mbps | −0.8 [−2.7, +1.1] | −0.3 [−1.0, +0.4] | +0.1 [−0.2, +0.3] | +0.2 [−0.2, +0.6] |
| 500/500 Mbps | −0.1 [−0.6, +0.3] | −0.3 [−0.4, −0.2] | +0.2 [+0.0, +0.4] | +0.1 [−0.0, +0.3] |
| 10/10 Gbps | −0.5 [−2.8, +1.7] | −0.6 [−3.3, +2.2] | −1.2 [−3.3, +0.9] | −0.5 [−2.3, +1.3] |
<!-- end classes -->

### On a live devnet

All other sections of this document are about simulations. On 29 December 2026 we also ran Gossipsub-Plus in Prysm on a live network. orb-devnet-1 is a public post-quantum devnet with about 50 nodes and slots of 12 s. Its votes carry signatures of 2,264 B, so its blocks have about 600 kB. That is close to the block of the PQ-Orbit slot, and more than twice the block that we use for today's sizes. The folder [`live/`](live/) has the patch to Prysm and what our nodes received and requested, block by block. On 30 December we ran push-pull there too: the results and the data are in [`live-pushpull/`](live-pushpull/), and the rest of this section is about Gossipsub-Plus.

**Setup.** Each of two machines ran two Prysm nodes side by side, one with the flag for Gossipsub-Plus and one without it. Each node had a software router of its own, which limited its link to 50/25 Mbps, like the home nodes of our simulations, to 25/10 Mbps or not at all. We compare the two nodes of a machine for each block of the chain. The run took three separate hours. In each, both machines had each of the two limits for two periods, and the flag moved to the other node in between, because the two nodes have different peers. In each hour the nodes had new identities, so also new peers, and in the second hour the machines had the limits in the other order. In the first two hours, a limited link had one queue of at most 100 ms for all connections. In the third it had FQ-CoDel, the fair queue of Linux, which gives each connection an equal share, as in most of our simulations. Still, this is a small sample: four nodes, three hours and one devnet.

**What it can show is the first rule,** one request at a time for a message. The rules hold for every gossipsub message, but our nodes have no validators and publish nothing, so the rules about gossip have little to do. All other nodes of the devnet run their usual clients, so this is one router that follows the rules alone.

**When we call a difference.** We fixed the rule before the first hour: the difference has the same sign in all four periods of a link, and it is large enough: at least 10 % and 0.1 for requests and copies, 10 % and 0.05 MB for the bytes, and 50 ms for the first copy. For the first two hours together, we fixed before the second one that seven of the eight periods have to agree. The third hour stands alone, because its queues differ.

<!-- live -->
| Link, Mbps | Hour | Node | Blocks | Requests | Copies | Of these, answers | MB | First copy, mean, s | 90 % by, s | After 3 s |
|---|---|---|---|---|---|---|---|---|---|---|
| 50/25 | 1 | plain | 158 | 1.84 | 7.09 | 1.84 | 4.39 | 1.53 | 2.37 | 6 |
| 50/25 | 1 | Gossipsub-Plus | 158 | 0.68 | 4.29 | 0.67 | 2.59 | 1.38 | 2.31 | 6 |
| 50/25 | 2 | plain | 164 | 1.05 | 5.04 | 1.05 | 3.11 | 1.38 | 2.34 | 5 |
| 50/25 | 2 | Gossipsub-Plus | 164 | 0.84 | 4.66 | 0.84 | 2.81 | 1.50 | 2.35 | 5 |
| 50/25 | 3 | plain | 166 | 2.08 | 6.25 | 2.08 | 3.71 | 1.46 | 2.44 | 3 |
| 50/25 | 3 | Gossipsub-Plus | 166 | 0.95 | 5.33 | 0.93 | 3.20 | 1.53 | 2.57 | 4 |
| 25/10 | 1 | plain | 163 | 4.16 | 9.25 | 4.08 | 5.69 | 1.97 | 3.30 | 23 |
| 25/10 | 1 | Gossipsub-Plus | 163 | 1.28 | 5.83 | 1.28 | 3.57 | 1.98 | 3.72 | 24 |
| 25/10 | 2 | plain | 165 | 4.17 | 8.92 | 4.13 | 5.61 | 2.09 | 3.58 | 28 |
| 25/10 | 2 | Gossipsub-Plus | 165 | 1.18 | 5.87 | 1.15 | 3.62 | 1.83 | 2.88 | 13 |
| 25/10 | 3 | plain | 165 | 11.60 | 17.35 | 11.28 | 10.38 | 3.65 | 6.04 | 90 |
| 25/10 | 3 | Gossipsub-Plus | 165 | 1.79 | 7.35 | 1.78 | 4.38 | 2.28 | 3.58 | 35 |
| none | 1 | plain | 100 | 0.35 | 3.71 | 0.35 | 2.27 | 1.35 | 2.43 | 4 |
| none | 1 | Gossipsub-Plus | 100 | 0.35 | 2.97 | 0.35 | 1.82 | 1.37 | 2.46 | 4 |
| none | 2 | plain | 110 | 0.31 | 2.84 | 0.31 | 1.66 | 1.07 | 1.97 | 0 |
| none | 2 | Gossipsub-Plus | 110 | 0.25 | 2.74 | 0.25 | 1.60 | 1.13 | 1.95 | 1 |
| none | 3 | plain | 108 | 0.43 | 3.07 | 0.43 | 1.79 | 1.20 | 2.14 | 0 |
| none | 3 | Gossipsub-Plus | 108 | 0.54 | 3.27 | 0.52 | 1.91 | 1.27 | 2.14 | 0 |
<!-- end live -->

A *request* is an `IWANT` for the block to one peer. An *answer* is a copy from a peer that the node had asked; all other copies are pushes. The times count from the start of the slot, and the last column is the number of blocks whose first copy came after 3 s, when validators vote at the latest.

These figures cover gossip only. When a vote, a payload attestation or a payload names a block that Prysm doesn't have, Prysm also requests that block by its root from the peer that sent the message. With 25/10 Mbps, the plain node used a block fetched this way for at most 44 of the 493 blocks, and the node with Gossipsub-Plus for at most 47. With 50/25 Mbps it was at most 78 and 108 of 488, and without a limit at most 13 and 46 of 318.

**With 25/10 Mbps and one queue, the second hour shows the same as the first.** The node with Gossipsub-Plus requested a block 1.2 to 1.3 times in place of 4.2, received about 6 copies in place of 9, and 3.6 MB a block in place of 5.6 to 5.7. Its requests were lower in all eight periods.

**With 50/25 Mbps, only the first of the three hours shows a difference:** 0.7 requests in place of 1.8, and 4.3 copies in place of 7.1. In the second hour the plain node itself requested a block only 1.05 times, so there was little to save, and the sign changed from period to period. Over both hours the requests were lower in six of the eight periods. That is one too few for our rule. In the third hour the first period had the other sign.

**With one queue, the first copy doesn't come reliably sooner.** With 25/10 Mbps, the second hour alone passes our rule: 1.83 s in place of 2.09 s, most of it from one period. In the first hour, the first copy came later with Gossipsub-Plus in three of the four periods. With 50/25 Mbps, neither hour shows a difference. Most first copies are pushes, which the rules don't change: with 25/10 Mbps, 282 of the plain node's 328 and 308 of the other node's.

**With fair queues and 25/10 Mbps, Gossipsub-Plus saves much more, and the block comes sooner.** In the third hour, the plain node sent 11.6 requests for a block and received 17.3 copies. The node with Gossipsub-Plus sent 1.8 requests and received 7.3 copies. The first copy came after 3.65 s on average at the plain node and after 2.28 s at the other one. It came after 3 s for 90 of the 165 blocks at the plain node and for 35 at the other one. All four periods show each of these differences in the same direction.

**We don't know how much of the larger saving is due to the queues.** The hour and the peers changed together with the queues. In our simulation of these nodes, where nothing else changes, the plain node requests more with fair queues at both links ([below](#why-our-simulation-of-these-nodes-showed-more)). With 25/10 Mbps the third hour is closer to the simulation with fair queues, and with 50/25 Mbps to the one with one queue. A run in which only the queue changes from period to period would tell more.

**Without a limit, the nodes hardly request blocks,** 0.3 to 0.5 times each with and without Gossipsub-Plus, and with two periods an hour we call no difference there. The devnet's payloads are small, about 75 kB. For them no difference in copies shows in the first two hours. In the third, the node with Gossipsub-Plus received fewer copies with both limits. [`live.txt`](live/live.txt) has their figures.

This table has the differences behind these statements, period by period. Of each four values, the first two are from one machine and the last two from the other. So with 50/25 Mbps, each machine had one period of each sign for the requests of the second hour:

<!-- live-periods -->
| Gossipsub-Plus less plain gossipsub, a block | Link, Mbps | Hour 1, by period | Hour 2, by period | Hour 3, by period |
|---|---|---|---|---|
| Requests | 50/25 | −0.49, −1.64, −1.43, −1.05 | +0.19, −1.36, +0.68, −0.15 | +0.24, −1.20, −3.36, −0.30 |
| Requests | 25/10 | −4.46, −1.07, −0.79, −5.36 | −5.78, −1.07, −3.16, −2.50 | −4.46, −10.59, −8.63, −14.77 |
| Answers | 50/25 | −0.49, −1.64, −1.43, −1.07 | +0.19, −1.36, +0.68, −0.15 | +0.21, −1.22, −3.38, −0.30 |
| Answers | 25/10 | −4.41, −0.91, −0.79, −5.26 | −5.76, −1.07, −3.08, −2.52 | −4.51, −10.20, −8.37, −14.20 |
| Pushed copies | 50/25 | −1.90, −2.38, +0.70, −2.75 | +0.19, +0.86, +0.35, −1.87 | +2.76, −0.20, −1.41, −0.02 |
| Pushed copies | 25/10 | −0.97, +0.27, −1.59, −0.38 | +0.49, +0.58, −1.35, −0.13 | −0.18, −0.14, −1.87, +0.05 |
| First copy, s | 50/25 | −0.08, −0.30, +0.09, −0.31 | −0.00, +0.04, +0.46, +0.02 | +0.53, −0.03, −0.51, +0.30 |
| First copy, s | 25/10 | −0.74, +0.15, +0.08, +0.45 | −0.78, −0.02, −0.28, −0.05 | −0.11, −1.72, −1.01, −2.48 |
<!-- end live-periods -->

The pushed copies differ in both directions. The rules don't touch pushes, and the two nodes of a machine have different peers. We split the copies into answers and pushes only after the first hour, so for these rows only the later hours are a test.

#### Why our simulation of these nodes showed more

This part is about the first two hours, and the third comes at its end. Before the first hour we had simulated the same setup: two slow nodes, one of them with Gossipsub-Plus, among 51 fast ones. With a link of 25/10 Mbps, the 18 blocks of that simulation had the plain node request a block 22.6 times and have its first copy 2.4 s after the other node. The 72 blocks that we simulated later with the same settings, the first row of the simulation in the table below, give 21.5 requests and 1.5 s. In the first two hours on the devnet the plain node made 4.2 requests, and its first copy came 0.1 s after the other node's on average.

A plain node requests a block from every peer that announces it, until its first copy is complete. So what counts is how many peers announce it before that. Two things in the simulation were simpler than on the devnet, and both raise this number:

- **All peers pass a block on at almost the same moment,** so more announcements come before the first copy is complete. A simulated node did so 30 ms after it had the block. On the devnet, the peers are further apart. At the nodes without a limit, a tenth of the first announcements came within 0.5 s of the block's earliest copy at any of our nodes, half within 1.5 s and nine in ten within 3.3 s. In the simulation it was 0.2, 0.9 and 1.9 s.
- **The link has fair queues,** so the first copy takes longer to complete. Each connection gets the same share of a simulated link. One copy of a block needs about 0.2 s on a link of 25 Mbps, but when eight peers push it at once, all eight copies finish together after about 1.5 s. Until then the node requests the block from everybody who announces it, and the answers share the same link. In the first two hours, our own routers in front of the two nodes had one queue of 100 ms, where one copy can get ahead of the others.

We suspected the first from the start. The second we added after a first set of runs, in which a delay alone didn't close the gap. We then ran the simulation with each of the two changed, and with both, for 72 blocks each on the limited links. The delays are fitted: we chose them so that the announcements at the nodes *without* a limit came at about the times measured there in the second hour. Nothing was fitted to the limited links.

<!-- live-sim -->
| Link, Mbps | What | Plain: requests | Plain: peers that announced the block before the first copy | Plain: first copy, s | Plus: requests | Plus: peers before the first copy | Plus: first copy, s |
|---|---|---|---|---|---|---|---|
| 25/10 | Devnet, hour 1 | 4.2 | not logged | 0.71 | 1.3 | not logged | 0.72 |
| 25/10 | Devnet, hour 2 | 4.2 | 4.4 | 0.87 | 1.2 | 3.2 | 0.62 |
| 25/10 | Devnet, hour 3, fair queues | 11.6 | 11.9 | 2.43 | 1.8 | 8.0 | 1.06 |
| 25/10 | Simulation: fair queues, no delay | 21.5 | 21.5 | 1.54 | 2.0 | 17.6 | 0.04 |
| 25/10 | Simulation: one queue, no delay | 15.6 | 15.5 | 0.56 | 1.4 | 12.3 | 0.11 |
| 25/10 | Simulation: fair queues, fitted delays | 9.3 | 9.1 | 1.46 | 1.4 | 5.8 | 0.21 |
| 25/10 | Simulation: one queue, fitted delays | 6.8 | 6.6 | 0.94 | 1.0 | 3.3 | 0.08 |
| 50/25 | Devnet, hour 1 | 1.8 | not logged | 0.30 | 0.7 | not logged | 0.14 |
| 50/25 | Devnet, hour 2 | 1.1 | 1.1 | 0.16 | 0.8 | 2.0 | 0.28 |
| 50/25 | Devnet, hour 3, fair queues | 2.1 | 2.1 | 0.24 | 0.9 | 3.0 | 0.32 |
| 50/25 | Simulation: fair queues, no delay | 8.8 | 8.8 | 0.28 | 0.8 | 5.6 | 0.03 |
| 50/25 | Simulation: one queue, no delay | 3.9 | 3.9 | 0.11 | 0.6 | 3.7 | 0.06 |
| 50/25 | Simulation: fair queues, fitted delays | 3.5 | 3.5 | 0.33 | 0.8 | 2.2 | 0.13 |
| 50/25 | Simulation: one queue, fitted delays | 2.2 | 2.1 | 0.20 | 0.6 | 1.5 | 0.06 |
<!-- end live-sim -->

Here the first copy counts from the block's earliest copy at any of our nodes.

**The two together explain most of the gap, but not all of it.** With 25/10 Mbps, the plain node's requests fall from 21.5 to 6.8 a block, against 4.2 on the devnet. With 50/25 Mbps they fall from 8.8 to 2.2, against 1.05 in the second hour. We had set a factor of 1.5 at both links as the limit for calling the gap explained, and factors of 1.6 and 2.0 are left. In the simulation as on the devnet, the plain node requests a block about once for each peer that announces it before the first copy. So what is left is the number of these peers: 6.6 against 4.4, and 2.1 against 1.1. We don't know why the simulation still has more.

**With fair queues on the devnet too, the plain node's requests come much closer to the simulation at 25/10 Mbps, but not at both links.** In the third hour it made 11.6 requests, where the simulation with fair queues and fitted delays has 9.3. That is a factor of 1.2, and now the devnet has more. With 50/25 Mbps it made 2.1 against 3.5, a factor of 1.7. We had fixed the same limit of 1.5 at both links before the hour, so the simulation doesn't pass. With 25/10 Mbps the first copy also came later than in this simulation: 2.43 s after the block's earliest copy in place of 1.46 s, and with Gossipsub-Plus 1.06 s in place of 0.21 s. The plain node again requested a block about once for each peer that announced it before the first copy: 11.9 of them with 25/10 Mbps, where the second hour had 4.4.

<!-- live-sim-free -->
| No limit on the link | Plain: requests | Plain: copies | Plus: requests | Plus: copies |
|---|---|---|---|---|
| Devnet, hour 1 | 0.3 | 3.7 | 0.3 | 3.0 |
| Devnet, hour 2 | 0.3 | 2.8 | 0.3 | 2.7 |
| Devnet, hour 3 | 0.4 | 3.1 | 0.5 | 3.3 |
| Simulation: fair queues, no delay | 0.4 | 2.8 | 0.2 | 2.8 |
| Simulation: fair queues, fitted delays | 0.9 | 2.3 | 0.6 | 2.3 |
<!-- end live-sim-free -->

**The fitted delays cost some agreement elsewhere.** This table has 36 blocks for each simulation. Without a limit, the plain node of the simulation matches the devnet's requests better with no delay than with the fitted ones, 0.4 against 0.9 a block, where the devnet had 0.3 in the first two hours and 0.4 in the third. It also receives fewer copies with them. So the delays give the announcements about the right times, but they don't reproduce everything that these nodes saw.

**What it means for the other tables.** The simulations with 1,000 nodes have both simplifications: their links have fair queues, and a node passes on a block or a payload the moment it has it. The third hour shows that a real node behind fair queues can get into this kind of trouble, but on a slower link than the home nodes there: with 25/10 Mbps, 90 of the plain node's 165 blocks came after 3 s, and with their 50/25 Mbps 3 of 166. We don't know which kind of queue is more common on home links. So we ran that network without them too. The savings in traffic hold there, and the gains in time get smaller: [One queue on a link, and nodes that wait](#one-queue-on-a-link-and-nodes-that-wait).

## Gossipsub-PushPull against Gossipsub-Plus

**Push-pull for the block and the payload saves more than half of the remaining bytes, and no gain in time shows.** A home node receives 10.5 MB in place of 25.0 MB. The block arrives about half a second later: +0.51 s [+0.18, +0.85]. For the payload, six seeds don't settle the difference: +0.19 s [−0.19, +0.56]. We had expected the payload to arrive sooner.

<!-- table pushpull -->
| Situation | Home nodes | Gossipsub-Plus | PushPull for block and payload | Difference |
|---|---|---|---|---|
| Nobody cut off | Received, MB | 26.1 | 11.2 | −14.9 [−15.5, −14.4] |
| Nobody cut off | Block p99, s | 2.79 | 3.19 | +0.40 [+0.15, +0.64] |
| Nobody cut off | Payload p99, s | 3.66 | 3.75 | +0.08 [−0.18, +0.35] |
| Typical | Received, MB | 25.0 | 10.5 | −14.5 [−14.8, −14.2] |
| Typical | Block p99, s | 2.73 | 3.24 | +0.51 [+0.18, +0.85] |
| Typical | Payload p99, s | 3.65 | 3.84 | +0.19 [−0.19, +0.56] |
<!-- end pushpull -->

The bytes show why more can be saved. With Gossipsub-Plus, a home node receives the payload about ten times and the block about nine times. Push-pull brings both down to about two copies. After that, the votes and the columns are the largest part: 5.9 MB, against 3.7 MB for the other three kinds together.

<!-- table kinds -->
| Typical, MB a home node receives in a slot | Plain gossipsub | Gossipsub-Plus | PushPull for block and payload | PushPull for every message |
|---|---|---|---|---|
| Votes | 13.2 | 4.0 | 3.1 | 0.7 |
| Block | 23.4 | 5.1 | 1.2 | 0.9 |
| Payload | 30.5 | 10.9 | 1.9 | 1.7 |
| Columns | 3.2 | 2.9 | 2.8 | 0.5 |
| Payload votes | 0.7 | 0.6 | 0.6 | 0.1 |
| Whole link, median node | 74.6 | 25.0 | 10.5 | 4.8 |
<!-- end kinds -->

### Copies of a message

This table divides the bytes of the block and of the payload that a home node receives by the size of one message. It holds the mean over the nodes, in the typical situation. The nodes that are cut off get no pushes, so each of their copies is the answer to a request.

<!-- table copies -->
| Typical, copies received per message | Plain gossipsub | Gossipsub-Plus | PushPull for block and payload | PushPull for every message |
|---|---|---|---|---|
| Block, home nodes that receive pushes | 39.8 | 8.7 | 2.0 | 1.5 |
| Payload, home nodes that receive pushes | 29.1 | 10.4 | 1.9 | 1.6 |
| Block, home nodes that are cut off | 31.7 | 1.2 | 1.2 | 1.2 |
| Payload, home nodes that are cut off | 27.1 | 1.3 | 1.2 | 1.4 |
<!-- end copies -->

**With plain gossipsub, requests alone bring about thirty copies.** A cut-off home node receives the block 31.7 times, because it asks every peer that announces the block. With the other three protocols, which ask one peer at a time, it receives the block 1.2 times.

### When half of the nodes have a message

The p99 times say when the last nodes have a message. This table adds the times by which half and 90 % of the nodes have it, for the home nodes and for the operators.

<!-- table quantiles -->
| Typical, nodes that receive pushes | Plain gossipsub | Gossipsub-Plus | PushPull for block and payload | PushPull for every message |
|---|---|---|---|---|
| Block, half of the home nodes have it after, s | 4.99 | 1.10 | 1.40 | 0.95 |
| Block, 90 % of the home nodes have it after, s | 5.97 | 2.16 | 2.43 | 1.78 |
| Block, 99 % of the home nodes have it after, s | 6.55 | 2.73 | 3.24 | 2.42 |
| Block, half of the operators have it after, s | 0.38 | 0.41 | 0.66 | 0.82 |
| Block, 90 % of the operators have it after, s | 0.55 | 0.56 | 1.16 | 1.45 |
| Block, 99 % of the operators have it after, s | 0.64 | 0.71 | 2.06 | 1.98 |
| Payload, half of the home nodes have it after, s | 9.19 | 2.35 | 1.43 | 1.20 |
| Payload, 90 % of the home nodes have it after, s | 9.88 | 3.06 | 2.41 | 1.97 |
| Payload, 99 % of the home nodes have it after, s | 10.51 | 3.65 | 3.84 | 2.71 |
| Payload, half of the operators have it after, s | 0.59 | 0.64 | 0.81 | 0.94 |
| Payload, 90 % of the operators have it after, s | 0.75 | 0.89 | 1.30 | 1.63 |
| Payload, 99 % of the operators have it after, s | 0.88 | 1.02 | 1.99 | 2.29 |
<!-- end quantiles -->

**Push-pull for the block and the payload brings the payload sooner to most home nodes, but not to the last ones.** Half of the home nodes have the payload after 1.43 s in place of 2.35 s. For the p99 six seeds don't settle the difference, as said above.

**Operators wait longer throughout, not only at the end.** Half of them have the block after 0.82 s with push-pull for every message, and after 0.41 s with Gossipsub-Plus.

### Who requests, and how often

With push-pull a router pushes a message to few peers and announces it to the others, so most nodes request it. The table counts the requests for the block and the payload, per 100 nodes. A router repeats a request when the message hasn't arrived within the window of 800 ms, at another peer that announced it. Operators and home nodes are those that receive pushes, unless the row says otherwise.

<!-- table requests -->
| Typical | Gossipsub-Plus | PushPull for block and payload | PushPull for every message |
|---|---|---|---|
| Operators: request the block, of 100 | 10 | 93 | 93 |
| Operators: repeated requests for the block, per 100 | 0 | 8 | 9 |
| Operators: request the payload, of 100 | 14 | 93 | 93 |
| Operators: repeated requests for the payload, per 100 | 0 | 4 | 12 |
| Home nodes: request the block, of 100 | 87 | 98 | 97 |
| Home nodes: repeated requests for the block, per 100 | 46 | 71 | 26 |
| Home nodes: request the payload, of 100 | 100 | 100 | 99 |
| Home nodes: repeated requests for the payload, per 100 | 134 | 58 | 30 |
| Cut-off home nodes: request the block, of 100 | 100 | 100 | 100 |
| Cut-off home nodes: repeated requests for the block, per 100 | 22 | 23 | 19 |
| Cut-off home nodes: request the payload, of 100 | 100 | 100 | 100 |
| Cut-off home nodes: repeated requests for the payload, per 100 | 33 | 24 | 39 |
| Sent by the median operator in a slot, MB | 50.6 | 43.5 | 9.8 |
<!-- end requests -->

**Nearly every operator now requests the block.** Of the operators that receive pushes, 93 % request it with push-pull for every message, and 10 % with Gossipsub-Plus. Some of them are pushed a copy as well. A request takes a round trip more than a push. If the answer doesn't come within the window, the node waits those 800 ms too. We think that these two waits explain much of the delay at operators, but no run separates them.

**Repeated requests bring second copies.** A cut-off node receives only answers, so it gets a second copy only when it repeats a request. That is why these home nodes receive 1.2 copies of the block and 1.4 of the payload with push-pull for every message, though nobody pushes to them. For every hundred of the other home nodes there are 26 repeated requests for the block, and about 52 copies beyond the first.

**Few bytes are left to save.** With push-pull for every message, a home node receives 3.9 MB of whole messages, and one copy of each is 2.7 MB. So all duplicates together are 1.2 MB in a slot. With one push in place of two, a home node saves 0.6 MB (see [How many peers to push to](#how-many-peers-to-push-to)). When only the publisher pushes, it saves 0.7 MB, and the operators have the block 0.34 s later (see [When nodes say whether they want pushes](#when-nodes-say-whether-they-want-pushes)). The cut-off nodes don't stand for such a network, because they learn of a message only from the periodic gossip.

**The operators' links stay nearly empty.** A 10 Gbps link can carry 15,000 MB in a slot. The median of all operators, the cut-off ones included, sends 9.8 MB with push-pull for every message, and 50.6 MB with Gossipsub-Plus.

### Which messages to pull

**At home nodes, push-pull for every message is better in bytes and in time.** Compared with push-pull for the block and the payload only, a home node receives 4.8 MB in place of 10.5 MB. It has the block 0.83 s sooner [0.37, 1.28] and the payload 1.13 s sooner [0.66, 1.60]. The gains are about the same with silent peers. So we recommend push-pull for every message.

It needs a higher limit on announcements than usual, 512 in these runs (see the next section). That limit alone changes nothing that shows: with it, push-pull for the block and the payload receives 10.6 MB.

<!-- table coverage -->
| Situation | Home nodes | PushPull for block and payload | PushPull for every message | Difference |
|---|---|---|---|---|
| Typical | Received, MB | 10.5 | 4.8 | −5.7 [−5.8, −5.6] |
| Typical | Block p99, s | 3.24 | 2.42 | −0.83 [−1.28, −0.37] |
| Typical | Payload p99, s | 3.84 | 2.71 | −1.13 [−1.60, −0.66] |
| Typical | Votes by 5 s, % | 99.9 | 100.0 | +0.1 [−0.1, +0.3] |
| Typical | Votes by 5 s at cut-off nodes, % | 99.9 | 100.0 | +0.1 [−0.1, +0.3] |
| Silent peers | Received, MB | 10.4 | 4.6 | −5.8 [−6.0, −5.5] |
| Silent peers | Block p99, s | 3.47 | 2.78 | −0.69 [−0.93, −0.46] |
| Silent peers | Payload p99, s | 4.22 | 3.06 | −1.15 [−1.63, −0.68] |
| Silent peers | Votes by 5 s, % | 99.5 | 99.7 | +0.2 [−0.2, +0.7] |
| Silent peers | Votes by 5 s at cut-off nodes, % | 99.5 | 99.7 | +0.2 [−0.2, +0.7] |
<!-- end coverage -->

Against Gossipsub-Plus, push-pull for every message takes a fifth of the bytes. In the typical situation and where nobody is cut off, both the block and the payload arrive sooner. With silent peers the payload does, by 0.48 s [0.27, 0.69]. For the block, six seeds don't settle the difference there: +0.07 s [−0.32, +0.45]. One copy of everything that a home node needs in a slot is about 2.7 MB, so the 4.8 MB are less than two copies.

**Faster nodes wait longer.** Only the home nodes have the messages sooner than with Gossipsub-Plus. For all other nodes that receive pushes, both p99 times are 1.0 to 1.3 s longer. In two sets of runs, 99.9 to 100 % of all nodes that receive pushes have the block by 3 s after the slot's start, and all have the payload by 6 s.

<!-- table fasternodes -->
| Typical, nodes that receive pushes, p99, s | Gossipsub-Plus | PushPull for block and payload | PushPull for every message | PushPull for every message less Gossipsub-Plus |
|---|---|---|---|---|
| Block, operators (10 Gbps) | 0.71 | 2.06 | 1.98 | +1.27 [+1.13, +1.42] |
| Block, VPS nodes (500 Mbps) | 0.70 | 2.02 | 2.04 | +1.34 [+1.15, +1.53] |
| Block, 200/100 Mbps nodes | 0.79 | 2.32 | 2.13 | +1.34 [+1.02, +1.67] |
| Block, 100/50 Mbps nodes | 1.18 | 2.56 | 2.18 | +1.00 [+0.66, +1.33] |
| Block, home nodes (50/25 Mbps) | 2.73 | 3.24 | 2.42 | −0.31 [−0.53, −0.10] |
| Payload, operators (10 Gbps) | 1.02 | 1.99 | 2.29 | +1.28 [+0.88, +1.68] |
| Payload, VPS nodes (500 Mbps) | 1.04 | 2.01 | 2.26 | +1.22 [+0.91, +1.53] |
| Payload, 200/100 Mbps nodes | 1.12 | 2.35 | 2.35 | +1.23 [+0.84, +1.62] |
| Payload, 100/50 Mbps nodes | 1.48 | 2.98 | 2.44 | +0.95 [+0.60, +1.31] |
| Payload, home nodes (50/25 Mbps) | 3.65 | 3.84 | 2.71 | −0.94 [−1.46, −0.43] |
<!-- end fasternodes -->

The next table has the home nodes, in the typical situation and where nobody is cut off.

<!-- table recommended -->
| Situation | Home nodes | Gossipsub-Plus | PushPull for every message | Difference |
|---|---|---|---|---|
| Nobody cut off | Received, MB | 26.1 | 4.7 | −21.4 [−21.8, −20.9] |
| Nobody cut off | Block p99, s | 2.79 | 2.34 | −0.45 [−0.68, −0.22] |
| Nobody cut off | Payload p99, s | 3.66 | 2.55 | −1.11 [−1.45, −0.78] |
| Typical | Received, MB | 25.0 | 4.8 | −20.3 [−20.5, −20.0] |
| Typical | Block p99, s | 2.73 | 2.42 | −0.31 [−0.53, −0.10] |
| Typical | Payload p99, s | 3.65 | 2.71 | −0.94 [−1.46, −0.43] |
<!-- end recommended -->

### When a home node proposes

We ran this situation again on twelve new seeds, because the first six left a question open: does push-pull cost votes there?

**It does.** Of the slot's 256 votes, home nodes have 98.6 % for its block by 5 s with Gossipsub-Plus. With push-pull for every message it is 93.7 %, 4.9 points less [2.1, 7.7]. No vote is lost in these runs, and next to none comes after 5 s. The other 6.3 % are votes for an older block, because the voter didn't have the slot's block at 3 s. With push-pull for the block and the payload it is much the same: 94.9 %. We didn't run plain gossipsub on these seeds. On the six seeds of the other tables, home nodes had 1.1 % of the votes by 5 s with it, 98.4 % with Gossipsub-Plus, 94.6 % with push-pull for the block and the payload and 90.3 % with push-pull for every message. With plain gossipsub, 41 % of the votes were for the block, but most of them reached the home nodes after 5 s.

**The block comes later to the voters.** Operators cast 87.5 % of the votes. Of the operators that receive pushes, half have the block at 2.10 s with push-pull for every message and at 1.66 s with Gossipsub-Plus, and 99 % at 3.26 s and at 2.10 s. The voters' limit is 3 s. We estimate that about three quarters of the additional votes for an older block come from nodes that receive pushes. The others come from cut-off nodes: at 3 s, 76 % of these have the block, and 89 % with Gossipsub-Plus.

**More home nodes have the block in time, and fewer votes are for it.** The next table shows both. The first two rows are over the nodes that receive pushes, and the last one over all votes of the slot.

<!-- table homeby3s -->
| Home proposer | Gossipsub-Plus | PushPull for block and payload | PushPull for every message |
| --- | --- | --- | --- |
| Block by 3 s at home nodes that receive pushes, % | 46.5 | 63.8 | 87.6 |
| Block by 3 s at operators that receive pushes, % | 100.0 | 97.4 | 95.6 |
| Votes for an older block, % of the slot's 256 votes | 1.4 | 4.9 | 6.3 |
<!-- end homeby3s -->

**Home nodes gain in the same runs.** With push-pull for every message they receive 4.8 MB in place of 26.6 MB. They have the block 0.72 s sooner and the payload 0.90 s sooner than with Gossipsub-Plus, both from the start of the slot. The payload's release isn't fixed here: its operator waits for the block, and releases it at 1.72 s with Gossipsub-Plus and at 2.07 s with push-pull for every message, on average.

Between the two kinds of push-pull, no difference in the votes shows: −1.2 points [−4.8, +2.3]. Push-pull for every message receives 6.3 MB less than push-pull for the block and the payload, and home nodes have the block 0.86 s and the payload 1.04 s sooner, the payload counted from its release. The cut-off VPS nodes pay for it: they have the payload 0.16 s later [0.04, 0.29], also from its release. We still recommend push-pull for every message for this slot.

The table's first row is over the home nodes that aren't cut off. A vote for an older block counts as missing there. The second row is over all 100 cut-off nodes, in the three slots of each run: the time by which 90 % of them have the block, its p90.

<!-- table homecost -->
| Home proposer | Gossipsub-Plus | PushPull for block and payload | PushPull for every message | PushPull for block and payload less Gossipsub-Plus | PushPull for every message less Gossipsub-Plus |
| --- | --- | --- | --- | --- | --- |
| Of the slot's 256 votes, those for its block that home nodes have by 5 s, % | 98.6 | 94.9 | 93.7 | −3.7 [−5.4, −2.0] | −4.9 [−7.7, −2.1] |
| Block p90 over all cut-off nodes, s | 2.96 | 3.21 | 3.26 | +0.25 [+0.02, +0.48] | +0.30 [+0.11, +0.49] |
| Received, MB | 26.6 | 11.1 | 4.8 | −15.5 [−15.8, −15.1] | −21.8 [−22.2, −21.4] |
| Block p99, s | 4.31 | 4.45 | 3.59 | +0.14 [−0.06, +0.35] | −0.72 [−0.94, −0.50] |
| Payload p99, s | 4.16 | 3.68 | 2.64 | −0.48 [−0.64, −0.33] | −1.53 [−1.67, −1.38] |
| Payload p99 from the slot's start, s | 5.95 | 5.82 | 5.05 | −0.13 [−0.50, +0.23] | −0.90 [−1.27, −0.53] |
<!-- end homecost -->

### The announcement limit

**A burst of votes needs a higher limit than 10.** A gossipsub router accepts a limited number of announcement messages from a peer in each heartbeat, 10 in go-libp2p-pubsub. When a sender has used them up, it pushes the message instead. With the limit of 10, push-pull for every message still spends 2.9 MB on votes. With 512 it spends 0.7 MB, and the whole link receives 2.9 MB less [2.9, 3.0]. 512 is the value that we tested. No router reached it in this slot. We don't know the smallest one that works.

<!-- table limit -->
| Typical, home nodes | Limit | Votes, MB | Columns, MB | Whole link, MB | Votes by 5 s, % |
|---|---|---|---|---|---|
| PushPull for block and payload | 10 | 3.1 | 2.8 | 10.5 | 99.9 |
| PushPull for block and payload | 512 | 3.2 | 2.8 | 10.6 | 100.0 |
| PushPull for every message | 10 | 2.9 | 0.6 | 7.7 | 100.0 |
| PushPull for every message | 512 | 0.7 | 0.5 | 4.8 | 100.0 |
<!-- end limit -->

### How many peers to push to

In the other runs with push-pull, a router that forwards a message pushes it to two mesh peers, less those that it knows to have it. We also ran one and four in place of two, with push-pull for the block and the payload. These runs are separate from the ones above, with the same six seeds.

**Two peers are a fair middle.** With four, a home node receives 2.0 MB more, about a fifth. In the typical situation the block then comes 0.43 s sooner [0.04, 0.82]. That is the only gain in time that shows. The payload there, and both messages with silent peers, come 0.2 to 0.6 s sooner on average, but six seeds don't settle that. With one, a home node saves only 0.4 MB, and with silent peers it has the payload 0.52 s later [0.20, 0.85].

<!-- table pushes -->
| Situation | Pushed to | Received, MB | Block p99, s | Payload p99, s | Block p99 at cut-off VPS nodes, s | Payload p99 there, s |
|---|---|---|---|---|---|---|
| Typical | 1 peer | 10.2 | 3.43 | 4.07 | 2.51 | 2.63 |
| Typical | 2 peers | 10.6 | 3.33 | 3.82 | 2.54 | 2.64 |
| Typical | 4 peers | 12.6 | 2.90 | 3.18 | 2.47 | 2.54 |
| Silent peers | 1 peer | 10.1 | 3.63 | 4.68 | 3.24 | 3.36 |
| Silent peers | 2 peers | 10.3 | 3.43 | 4.16 | 2.78 | 2.97 |
| Silent peers | 4 peers | 12.4 | 3.22 | 3.70 | 2.94 | 2.97 |
<!-- end pushes -->

<!-- table pushesdiff -->
| Situation | Comparison | Received, MB | Block p99, s | Payload p99, s | Block p99 at cut-off VPS nodes, s | Payload p99 there, s |
|---|---|---|---|---|---|---|
| Typical | 1 peer less 2 | −0.4 [−0.6, −0.2] | +0.10 [−0.31, +0.50] | +0.25 [−0.25, +0.76] | −0.03 [−0.39, +0.33] | −0.01 [−0.36, +0.34] |
| Typical | 4 peers less 2 | +2.0 [+1.5, +2.4] | −0.43 [−0.82, −0.04] | −0.63 [−1.28, +0.01] | −0.08 [−0.34, +0.19] | −0.10 [−0.31, +0.11] |
| Silent peers | 1 peer less 2 | −0.2 [−0.4, −0.1] | +0.19 [−0.07, +0.45] | +0.52 [+0.20, +0.85] | +0.45 [+0.14, +0.76] | +0.39 [+0.03, +0.76] |
| Silent peers | 4 peers less 2 | +2.1 [+1.8, +2.4] | −0.21 [−0.52, +0.10] | −0.46 [−0.97, +0.06] | +0.16 [−0.28, +0.59] | −0.00 [−0.33, +0.32] |
<!-- end pushesdiff -->

**With push-pull for every message, two stays our choice, but four buys more time.** With four, a home node receives 3.2 MB more in the typical situation, 7.9 in place of 4.7 MB, so two thirds more. The block then comes 0.55 s sooner [0.30, 0.81] and the payload 0.54 s [0.17, 0.91]. With silent peers it is 3.1 MB more and the block 0.46 s sooner [0.22, 0.69], and six seeds don't settle the payload. With one, a home node saves 0.6 MB, and in the typical situation it has the payload 0.30 s later [0.16, 0.43]. With silent peers, the cut-off VPS nodes have it 0.36 s later [0.18, 0.55]. We had set the rule beforehand: in both situations, another value has to be better in the bytes or in one of the two p99 times at home nodes, and the intervals of the other two have to stay within 1 MB and 0.25 s. A network with room on its home downlinks may prefer four.

<!-- table pushesall -->
| Situation | Pushed to | Received, MB | Block p99, s | Payload p99, s | Block p99 at cut-off VPS nodes, s | Payload p99 there, s |
|---|---|---|---|---|---|---|
| Typical | 1 peer | 4.1 | 2.58 | 2.98 | 2.50 | 2.96 |
| Typical | 2 peers | 4.7 | 2.71 | 2.68 | 2.75 | 2.81 |
| Typical | 4 peers | 7.9 | 2.16 | 2.14 | 2.38 | 2.51 |
| Silent peers | 1 peer | 4.0 | 2.70 | 3.23 | 3.00 | 3.49 |
| Silent peers | 2 peers | 4.6 | 2.84 | 3.07 | 2.95 | 3.13 |
| Silent peers | 4 peers | 7.7 | 2.38 | 2.74 | 2.85 | 3.03 |
<!-- end pushesall -->

<!-- table pushesalldiff -->
| Situation | Comparison | Received, MB | Block p99, s | Payload p99, s | Block p99 at cut-off VPS nodes, s | Payload p99 there, s |
|---|---|---|---|---|---|---|
| Typical | 1 peer less 2 | −0.6 [−0.8, −0.5] | −0.12 [−0.43, +0.18] | +0.30 [+0.16, +0.43] | −0.26 [−0.80, +0.29] | +0.15 [−0.17, +0.47] |
| Typical | 4 peers less 2 | +3.2 [+3.1, +3.3] | −0.55 [−0.81, −0.30] | −0.54 [−0.91, −0.17] | −0.37 [−0.86, +0.11] | −0.30 [−0.60, +0.00] |
| Silent peers | 1 peer less 2 | −0.6 [−0.7, −0.4] | −0.14 [−0.48, +0.19] | +0.16 [−0.44, +0.75] | +0.05 [−0.22, +0.33] | +0.36 [+0.18, +0.55] |
| Silent peers | 4 peers less 2 | +3.1 [+2.9, +3.3] | −0.46 [−0.69, −0.22] | −0.33 [−0.94, +0.28] | −0.10 [−0.29, +0.09] | −0.10 [−0.26, +0.06] |
<!-- end pushesalldiff -->

**Four pushes also shorten the wait of the faster nodes.** In the typical situation with push-pull for every message, 99 % of the VPS nodes that receive pushes have the block at 1.62 s in place of 2.30 s, and the payload at 1.62 s in place of 2.34 s. The median one receives 7.9 MB in place of 4.9 MB. At the operators that receive pushes, the same times are 1.64 s in place of 2.16 s for the block and 1.59 s in place of 2.28 s for the payload.

**With a home proposer, four pushes bring the block sooner, but no gain in votes shows.** We ran this with push-pull for every message on the twelve seeds of "When a home node proposes". 99 % of the operators that receive pushes have the block at 2.94 s in place of 3.39 s, 0.45 s sooner [0.18, 0.72]. Home nodes have 96.2 % of the slot's 256 votes for its block by 5 s in place of 91.0 %: +5.2 points [−0.02, +10.4]. They receive 8.1 MB in place of 4.8 MB.

### When nodes say whether they want pushes

With push-pull, the faster nodes wait longer for messages than with Gossipsub-Plus, although their connections have room. Here they get their pushes back, and home nodes don't get more. Each node tells its mesh peers whether to push to it or only to announce. The proposed [Choke extension for gossipsub](https://github.com/libp2p/specs/pull/681) has messages for this. In our runs the 100 operators and the 600 VPS nodes ask for pushes, and the 300 slower nodes ask for announcements only.

We tried three ways to act on it, all with push-pull for every message. A router that forwards a message always leaves out the peers that it knows to have it.

- *All push to those who ask.* A router pushes the message to every mesh peer that asked for pushes, and announces it to the others.
- *Fast nodes push to those who ask.* The operators and the VPS nodes do the same. A slower node pushes to only two of the peers that asked.
- *The same on top of two pushes.* A router first chooses two mesh peers to push to, whatever they asked for, as in the other runs with push-pull. An operator or a VPS node also pushes to all others that asked.

Beside them stands *only the publisher pushes*: a router that forwards a message pushes it to nobody and announces it to its whole mesh. In all variants the publisher pushes to its whole mesh, and no router reached the limit of 512 announcements.

These runs have twelve seeds, the six of the other tables and six more. Gossipsub-Plus and push-pull ran again beside them, so their figures differ a little from those above.

<!-- table wants -->
| Typical | Received, MB | Block p99, s | Payload p99, s | Block p99 at operators, s | Payload p99 there, s | Block p99 at VPS nodes, s | Payload p99 there, s |
|---|---|---|---|---|---|---|---|
| Gossipsub-Plus | 24.9 | 2.65 | 3.61 | 0.66 | 0.92 | 0.68 | 0.94 |
| PushPull for every message | 4.8 | 2.37 | 2.82 | 1.83 | 2.29 | 1.96 | 2.27 |
| All push to those who ask | 3.8 | 2.09 | 2.44 | 0.64 | 0.93 | 0.67 | 0.94 |
| Fast nodes push to those who ask | 3.7 | 1.93 | 2.32 | 0.70 | 0.92 | 0.72 | 0.95 |
| The same on top of two pushes | 4.9 | 1.85 | 2.27 | 0.69 | 0.89 | 0.71 | 0.92 |
| Only the publisher pushes | 4.0 | 2.43 | 2.73 | 2.17 | 2.30 | 2.16 | 2.40 |
<!-- end wants -->

**The fast nodes have both messages about as soon as with Gossipsub-Plus.** That holds for all three ways. At the operators and the VPS nodes that receive pushes, both p99 times are 1.1 to 1.4 s lower than with push-pull alone. None of them differs from Gossipsub-Plus's by more than 0.05 s on average, and the 95 % intervals of these differences all end at +0.12 s or below.

**Home nodes gain too.** They have the block 0.3 to 0.5 s sooner than with push-pull alone, and the payload 0.4 to 0.5 s sooner. In the first two ways nobody pushes to them but the publisher of a message, and they receive about 1 MB less. In the third they receive 0.1 MB more. The cut-off VPS nodes, which nobody pushes to at all, also have both messages 0.4 to 0.6 s sooner.

<!-- table wantsdiff -->
| Less PushPull for every message | Received, MB | Block p99, s | Payload p99, s | Block p99 at operators, s | Payload p99 there, s | Block p99 at VPS nodes, s | Payload p99 there, s |
|---|---|---|---|---|---|---|---|
| All push to those who ask | −0.9 [−1.0, −0.9] | −0.29 [−0.40, −0.17] | −0.38 [−0.60, −0.17] | −1.19 [−1.30, −1.07] | −1.36 [−1.57, −1.15] | −1.29 [−1.36, −1.22] | −1.32 [−1.49, −1.16] |
| Fast nodes push to those who ask | −1.0 [−1.1, −1.0] | −0.45 [−0.56, −0.33] | −0.50 [−0.70, −0.30] | −1.13 [−1.23, −1.02] | −1.37 [−1.54, −1.21] | −1.25 [−1.32, −1.17] | −1.32 [−1.45, −1.18] |
| The same on top of two pushes | +0.1 [+0.1, +0.2] | −0.53 [−0.66, −0.39] | −0.55 [−0.76, −0.34] | −1.14 [−1.28, −1.01] | −1.40 [−1.56, −1.24] | −1.26 [−1.35, −1.16] | −1.35 [−1.49, −1.20] |
| Only the publisher pushes | −0.7 [−0.8, −0.6] | +0.06 [−0.09, +0.21] | −0.09 [−0.29, +0.11] | +0.34 [+0.22, +0.46] | +0.01 [−0.21, +0.22] | +0.19 [+0.12, +0.26] | +0.13 [−0.03, +0.29] |
<!-- end wantsdiff -->

**The fast nodes pay in traffic.** The next table gives the median node of each class, in MB a slot. What a node sends is counted over all nodes of the class, the cut-off ones included. An operator receives about four times as much as with push-pull alone and sends about four and a half times as much, a little less than with Gossipsub-Plus. A VPS node receives about three times and sends about four times as much. Their connections could carry 15,000 MB and 750 MB in a slot.

<!-- table wantstraffic -->
| Typical | Received by the median operator | Sent by the median operator | Received by the median VPS node | Sent by the median VPS node | Received by the median home node | Sent by the median home node |
|---|---|---|---|---|---|---|
| Gossipsub-Plus | 47.0 | 50.6 | 16.3 | 18.2 | 24.9 | 8.0 |
| PushPull for every message | 11.4 | 9.7 | 4.8 | 3.6 | 4.8 | 2.0 |
| All push to those who ask | 45.3 | 44.2 | 15.5 | 14.1 | 3.8 | 2.3 |
| Fast nodes push to those who ask | 43.4 | 44.3 | 14.6 | 14.1 | 3.7 | 1.0 |
| The same on top of two pushes | 43.6 | 44.7 | 14.6 | 14.4 | 4.9 | 1.0 |
| Only the publisher pushes | 9.4 | 6.9 | 4.1 | 2.8 | 4.0 | 1.8 |
<!-- end wantstraffic -->

**A slow node needn't push to everyone that asks.** When it does, the median home node sends 2.3 MB in a slot, and 1.0 MB when it pushes to two of them. The fast nodes wait little longer for it, if at all. When the slow nodes push less, 99 % of the operators have the block 0.06 s later [−0.01, +0.13]. With a home proposer it is 0.13 s [−0.03, +0.29], and with silent peers 0.06 s [−0.01, +0.13]. The home nodes themselves have the block 0.16 s sooner then [0.01, 0.31].

**Pushing nothing saves little.** When only the publisher pushes, a home node receives 0.7 MB less than with push-pull, and no difference in its times shows. The block comes 0.34 s later to the operators [0.22, 0.46] and 0.19 s later to the VPS nodes [0.12, 0.26].

**The nodes in between gain less.** The 100 nodes with 200/100 Mbps and the 100 with 100/50 Mbps ask for announcements only. When the fast nodes push to those who ask, 99 % of them have the block at 1.60 s and 1.84 s. With push-pull alone it is 2.00 s and 2.12 s, and with Gossipsub-Plus 0.75 s and 1.12 s. They receive 3.7 MB, as home nodes do, where Gossipsub-Plus brings them 16.3 and 19.6 MB. We haven't tried what happens when these nodes ask for pushes too.

**With a home proposer, the votes come back.** We ran the twelve networks of "When a home node proposes" again. With push-pull alone, 8.6 % of the slot's votes go to an older block, and with the three ways 1.1 to 1.3 %. The nodes that ask for pushes cast 96 % of the votes in this slot, so this result depends on who holds them. The shares of the votes that home nodes have in time are 7.2 to 7.4 points higher than with push-pull alone, and the 95 % intervals of these gains lie between 4.7 and 9.9 points. Against Gossipsub-Plus, no way loses more than 0.2 points at the lower end of its interval. In the earlier runs on these networks, 6.3 % of the votes went to an older block with push-pull for every message and 1.4 % with Gossipsub-Plus.

<!-- table wantshome -->
| Home proposer | Gossipsub-Plus | PushPull for every message | All push to those who ask | Fast nodes push to those who ask | The same on top of two pushes |
|---|---|---|---|---|---|
| Of the slot's 256 votes, those for its block that home nodes have by 5 s, % | 98.0 | 91.4 | 98.9 | 98.7 | 98.7 |
| Votes for an older block, % of the slot's 256 votes | 2.0 | 8.6 | 1.1 | 1.3 | 1.3 |
| Block p90 over all cut-off nodes, s | 3.05 | 3.37 | 3.04 | 3.08 | 3.03 |
| Received, MB | 26.8 | 4.8 | 3.9 | 3.8 | 4.9 |
| Block p99, s | 4.41 | 3.82 | 3.64 | 3.48 | 3.33 |
| Payload p99, s | 4.14 | 2.73 | 2.37 | 2.33 | 2.27 |
| Block p99 at operators, s | 2.13 | 3.42 | 2.16 | 2.29 | 2.19 |
<!-- end wantshome -->

The first row is over the home nodes that aren't cut off, and the third one over all 100 cut-off nodes, as in "When a home node proposes".

**With silent peers, the three ways keep their times.** One node in ten announces messages and never answers a request. The operators and VPS nodes that receive pushes have the block at 0.61 to 0.71 s, against 2.40 s with push-pull alone. Home nodes have the block 0.2 to 0.4 s sooner than with push-pull alone, and the payload 0.35 to 0.44 s sooner. The cut-off VPS nodes, which have to request everything, have both messages 0.25 to 0.40 s sooner.

<!-- table wantssilent -->
| Silent peers | Received, MB | Block p99, s | Payload p99, s | Block p99 at operators, s | Payload p99 there, s | Block p99 at VPS nodes, s | Payload p99 there, s | Block p99 at cut-off VPS nodes, s | Payload p99 there, s |
|---|---|---|---|---|---|---|---|---|---|
| Gossipsub-Plus | 24.4 | 2.73 | 3.62 | 0.72 | 0.93 | 0.74 | 0.95 | 2.73 | 2.86 |
| PushPull for every message | 4.6 | 2.65 | 3.04 | 2.40 | 2.70 | 2.40 | 2.76 | 2.85 | 3.22 |
| All push to those who ask | 3.7 | 2.45 | 2.69 | 0.61 | 0.90 | 0.65 | 0.93 | 2.53 | 2.98 |
| Fast nodes push to those who ask | 3.7 | 2.22 | 2.68 | 0.67 | 0.90 | 0.68 | 0.91 | 2.50 | 2.82 |
| The same on top of two pushes | 4.7 | 2.27 | 2.60 | 0.67 | 1.02 | 0.71 | 0.99 | 2.46 | 2.92 |
| Only the publisher pushes | 4.0 | 2.71 | 3.22 | 2.51 | 2.81 | 2.64 | 2.89 | 2.96 | 3.31 |
<!-- end wantssilent -->

When only the publisher pushes, a home node receives 0.7 MB less than with push-pull here too. No difference in time shows at home nodes and operators. The block's p99 is 0.24 s later at VPS nodes [0.16, 0.32] and 0.30 s later at nodes with 200/100 Mbps [0.15, 0.44].

We had set the rule for the typical situation beforehand. A variant passes if the operators have the block sooner than with push-pull, and if six other differences stay within 1 MB and 0.25 s: the bytes and both p99 times at home nodes, the payload's p99 at operators, and both p99 times at VPS nodes. All three pass. The rule for the two other situations was also set before we read any of these runs. With a home proposer, a variant costs no votes if the 95 % interval of its share in time, less push-pull's, begins at −1 point or above. With silent peers it has to pass the rule of the typical situation, where both p99 times at cut-off VPS nodes count too. All three pass both. One thing stays open with silent peers: whether the third way brings the payload to the operators as soon as Gossipsub-Plus does. It is 0.09 s later [−0.09, +0.26], and our margin was 0.25 s.

**What these runs leave out.** Every node knows from the start what its peers want. These runs don't simulate the messages that say so, a peer that hasn't said anything yet, or a node that changes its mind. The runs of the next section have the messages, and peers that say nothing. The third way pushes to some peers that asked for announcements only, which the proposed extension advises against. What a node asks for is its own choice: if all nodes asked for pushes, the first way would push as much as Gossipsub-Plus does.

**In the note's figures.** The note's Figures 2 to 4 show *fast nodes push to those who ask* beside the runs of the earlier tables. That variant comes from the runs of this section, on the same networks as the rest of each figure: the six of the earlier tables in Figures 2 and 3, and the twelve with a home proposer in Figure 4. The next two tables have its values there. Their other two columns repeat Gossipsub-Plus and push-pull on these networks. The traffic then differs from the earlier runs by up to 0.2 MB, and the p99 times by up to 0.17 s. With a home proposer, the share of home nodes that have the block by 3 s differs by up to 7.0 points, the share of operators by up to 1.9 points, and the votes for an older block by up to 2.3 points.

<!-- table wantsfigures -->
| Typical, the six networks of the other tables | Gossipsub-Plus | PushPull for every message | Fast nodes push to those who ask |
|---|---|---|---|
| Votes, MB a home node receives in a slot | 4.1 | 0.7 | 0.6 |
| Block, MB a home node receives in a slot | 5.1 | 0.9 | 0.7 |
| Payload, MB a home node receives in a slot | 10.8 | 1.7 | 1.4 |
| Columns, MB a home node receives in a slot | 2.9 | 0.5 | 0.4 |
| Payload votes, MB a home node receives in a slot | 0.6 | 0.1 | 0.1 |
| Whole link, median home node, MB | 24.8 | 4.8 | 3.7 |
| Block, 99 % of the home nodes have it after, s | 2.67 | 2.40 | 1.95 |
| Block, 99 % of the operators have it after, s | 0.66 | 1.87 | 0.76 |
| Payload, 99 % of the home nodes have it after, s | 3.67 | 2.88 | 2.37 |
| Payload, 99 % of the operators have it after, s | 0.98 | 2.42 | 0.97 |
<!-- end wantsfigures -->

<!-- table wantsby3s -->
| Home proposer | Gossipsub-Plus | PushPull for every message | Fast nodes push to those who ask |
|---|---|---|---|
| Block by 3 s at home nodes that receive pushes, % | 39.5 | 85.2 | 93.3 |
| Block by 3 s at operators that receive pushes, % | 100.0 | 93.6 | 100.0 |
| Votes for an older block, % of the slot's 256 votes | 2.0 | 8.6 | 1.3 |
<!-- end wantsby3s -->

### When push-pull comes in step by step

A node with push-pull announces a message to most of its peers, so it has to know that they will ask for it. A network can switch at one moment. Or each node tells its peers what it takes. Since version 1.3, gossipsub nodes send an `Extensions` message when they connect, which names the extensions that they support. In the runs of this section it has one new flag: *announce to me in place of pushing.*

- A node that says the flag asks one peer at a time, as Gossipsub-Plus does, and reads up to 512 announcements from a peer in a heartbeat. The flag says nothing about how the node itself forwards.
- A node with push-pull pushes to every peer that hasn't said the flag. Towards the others it works as before: it pushes to two of them, to fewer when it knows that others have the message, and announces it to the rest.
- A node without push-pull pushes to its whole mesh, whatever its peers say.

10, 50 or 90 % of each class of nodes have push-pull for every message, and the others don't. We compare each part of the nodes with the same nodes in a network where nobody has push-pull. The tables leave the cut-off nodes out. The times are mean delays over the nodes, each from the message's release. The block and the payload count the same in them, and so do the two classes with 500 Mbps and more. *Later* is the difference to that network without push-pull, and a minus means sooner. Every table here is over twelve seeds.

#### Only the nodes with push-pull say the flag

The other nodes run plain gossipsub or Gossipsub-Plus.

<!-- table flagfirst -->
| The others run | Nodes with push-pull | Which nodes | Received at home, MB | The same nodes in a network without push-pull, MB | Later at home, ms | Later at 500 Mbps and more, ms | Later at 200/100 Mbps, ms | Later at 100/50 Mbps, ms |
|---|---|---|---|---|---|---|---|---|
| plain gossipsub | 10 % | with push-pull | 26.1 | 74.7 | −5279 [−5366, −5192] | −7 [−38, +25] | −12 [−40, +16] | −423 [−522, −324] |
| plain gossipsub | 10 % | the others | 74.7 | 74.7 | −27 [−90, +35] | −0 [−31, +30] | −4 [−33, +26] | −66 [−120, −12] |
| plain gossipsub | 50 % | with push-pull | 15.7 | 74.7 | −5844 [−5893, −5795] | +44 [+9, +79] | +14 [−16, +45] | −533 [−600, −465] |
| plain gossipsub | 50 % | the others | 74.8 | 74.7 | −56 [−139, +26] | +15 [−20, +49] | +11 [−27, +49] | −180 [−271, −89] |
| plain gossipsub | 90 % | with push-pull | 6.4 | 74.7 | −5945 [−6004, −5886] | +302 [+253, +350] | +275 [+232, +317] | −334 [−373, −295] |
| plain gossipsub | 90 % | the others | 74.4 | 74.7 | −375 [−630, −120] | +149 [+100, +197] | +135 [+90, +181] | −281 [−348, −214] |
| Gossipsub-Plus | 10 % | with push-pull | 23.3 | 24.7 | −132 [−246, −17] | +14 [−16, +44] | +19 [−9, +47] | −1 [−62, +60] |
| Gossipsub-Plus | 10 % | the others | 24.8 | 24.7 | +9 [−40, +57] | +10 [−23, +42] | +10 [−19, +39] | +4 [−25, +34] |
| Gossipsub-Plus | 50 % | with push-pull | 13.3 | 24.6 | −645 [−682, −608] | +51 [+13, +88] | +40 [+8, +72] | −47 [−87, −7] |
| Gossipsub-Plus | 50 % | the others | 26.0 | 24.9 | +99 [+23, +174] | +19 [−16, +55] | +21 [−12, +54] | +21 [−18, +60] |
| Gossipsub-Plus | 90 % | with push-pull | 6.1 | 24.7 | −768 [−829, −708] | +257 [+203, +311] | +248 [+191, +304] | +103 [+50, +155] |
| Gossipsub-Plus | 90 % | the others | 25.6 | 25.6 | +88 [+3, +173] | +104 [+52, +155] | +93 [+44, +142] | +79 [+24, +134] |
<!-- end flagfirst -->

**A home node gains as soon as it switches.** Beside plain gossipsub, the first 10 % receive 26 MB in place of 75 MB and have the two messages 5.3 s sooner on average. Beside Gossipsub-Plus they receive 1.4 MB less [0.2, 2.5], and 11.4 MB less when half of the network has switched. When nine in ten have switched, their home nodes receive 6 MB in either network.

**The nodes that stay with Gossipsub-Plus gain nothing, and later they pay.** Their home nodes receive no less than before, and 1.1 MB more when half of the network has push-pull [0.7, 1.4]. They have the payload 0.15 s later then [0.10, 0.20], and 0.22 s later when nine in ten have push-pull [0.11, 0.33].

**The fast nodes pay too.** With nine in ten on push-pull, the nodes with 500 Mbps and more have the messages 0.26 to 0.30 s later if they have push-pull themselves, and 0.10 to 0.15 s later if they don't.

**Without the flag, the nodes with Gossipsub-Plus do better.** We also ran networks where half of the nodes have push-pull and nobody says anything. A node with push-pull then announces to all its peers. It goes over to pushes for a peer that it has sent ten RPCs with a control message in a heartbeat, because the peer may ignore more. Beside Gossipsub-Plus, the home nodes with push-pull receive 16.5 MB in place of 13.3 MB with the flag. But those that stay with Gossipsub-Plus receive 16.9 MB in place of 26.0 MB, and have the messages 0.48 s sooner than in a network without push-pull. They ask one peer at a time, so announcements are enough for them. So in the next runs nodes with Gossipsub-Plus say the flag too.

**Counting the pushes changes little.** A node with push-pull pushes to two peers that said the flag, on top of those that didn't. We also let the second kind count towards the two. With half of the network on push-pull, its home nodes then receive 12.4 MB in place of 13.3 MB beside Gossipsub-Plus, and 14.7 MB in place of 15.7 MB beside plain gossipsub. No other difference is larger than our margins, 0.1 s for a mean delay and 0.25 s for a p99.

#### Who should say it?

These runs use twelve other networks, which we had used with other loads, but not with this slot. The nodes without push-pull all follow Gossipsub-Plus, and we tried three choices:

- *The nodes with push-pull* say the flag, as above.
- *Every node* says it.
- *The nodes below 500 Mbps* say it, with push-pull or without. Here the pushes to peers that didn't say it count towards the two, and with the first choice they come on top. So the comparison is of three ways to do it, and not of the flag alone. In the runs above, with half of the network on push-pull, counting changed little.

<!-- table whosays -->
| Who says the flag | Nodes with push-pull | Which nodes | Received at home, MB | The same nodes in a network without push-pull, MB | Later at home, ms | Later at 500 Mbps and more, ms | Later at 200/100 Mbps, ms | Later at 100/50 Mbps, ms |
|---|---|---|---|---|---|---|---|---|
| the nodes with push-pull | 50 % | with push-pull | 13.4 | 25.1 | −678 [−737, −619] | +38 [+6, +70] | +21 [−12, +54] | −71 [−102, −40] |
| the nodes with push-pull | 50 % | the others | 26.1 | 24.9 | +110 [+15, +205] | +8 [−21, +37] | +6 [−28, +41] | +8 [−31, +48] |
| the nodes with push-pull | 90 % | with push-pull | 6.1 | 25.0 | −744 [−808, −681] | +305 [+271, +339] | +289 [+249, +329] | +164 [+120, +209] |
| the nodes with push-pull | 90 % | the others | 26.1 | 24.5 | +264 [+98, +430] | +156 [+128, +184] | +159 [+133, +185] | +115 [+77, +152] |
| every node | 10 % | with push-pull | 23.1 | 26.0 | −202 [−265, −138] | +36 [−0, +72] | +5 [−31, +41] | −13 [−58, +31] |
| every node | 10 % | the others | 22.9 | 24.8 | −104 [−176, −33] | +33 [−3, +69] | +29 [−5, +64] | +10 [−32, +52] |
| every node | 50 % | with push-pull | 13.3 | 25.1 | −631 [−673, −589] | +114 [+92, +136] | +85 [+58, +112] | −32 [−62, −2] |
| every node | 50 % | the others | 13.7 | 24.9 | −618 [−683, −553] | +117 [+92, +141] | +113 [+91, +135] | +4 [−30, +38] |
| every node | 90 % | with push-pull | 5.8 | 25.0 | −714 [−770, −657] | +355 [+309, +402] | +336 [+297, +375] | +203 [+151, +255] |
| every node | 90 % | the others | 6.2 | 24.5 | −614 [−742, −486] | +366 [+320, +412] | +360 [+316, +404] | +259 [+180, +338] |
| the nodes below 500 Mbps | 10 % | with push-pull | 23.3 | 26.0 | −230 [−324, −137] | +0 [−21, +22] | −3 [−24, +17] | −28 [−59, +3] |
| the nodes below 500 Mbps | 10 % | the others | 22.8 | 24.8 | −153 [−209, −96] | −0 [−19, +19] | −2 [−18, +15] | −22 [−45, +1] |
| the nodes below 500 Mbps | 50 % | with push-pull | 13.3 | 25.1 | −715 [−768, −661] | +4 [−22, +31] | +36 [+11, +60] | −71 [−100, −43] |
| the nodes below 500 Mbps | 50 % | the others | 13.2 | 24.9 | −720 [−801, −640] | +6 [−21, +32] | +35 [+13, +57] | −62 [−96, −29] |
| the nodes below 500 Mbps | 90 % | with push-pull | 5.5 | 25.0 | −900 [−955, −845] | −14 [−39, +10] | +156 [+129, +182] | +29 [+4, +55] |
| the nodes below 500 Mbps | 90 % | the others | 5.7 | 24.5 | −858 [−994, −722] | −12 [−41, +18] | +182 [+137, +228] | +44 [−18, +106] |
<!-- end whosays -->

**When the slower nodes say it, home nodes gain with push-pull and without.** With half of the network on push-pull, both parts receive 13 MB in place of 25 MB and have the messages 0.7 s sooner. With nine in ten it is 5.5 to 5.7 MB, and 0.9 s. What a node receives depends on how its neighbours forward.

**The nodes with 500 Mbps and more hardly lose time up to 90 %.** Their mean delay changes by −0.01 to +0.01 s, and all 95 % intervals lie between −0.04 and +0.03 s. One difference shows at 50 %: the payload's p99 is 0.09 s longer at VPS nodes [0.02, 0.15] and 0.08 s at operators [0.01, 0.15]. At 10 and 90 % none does. They keep their traffic: a VPS node receives 16 MB and an operator 45 to 47 MB at every share up to 90 %.

**The nodes in between trade time for traffic.** With nine in ten on push-pull, the 200/100 Mbps nodes have the messages 0.16 to 0.18 s later and receive 11 MB less. The 100/50 Mbps nodes receive 14 MB less. Those with push-pull have the messages 0.03 s later [0.00, 0.06]. For the others it isn't settled whether they lose time: 0.04 s [−0.02, 0.11]. The slowest nodes of both classes lose much more than the average. At nine in ten, 99 % of the 200/100 Mbps nodes have the block 0.81 s later than in the network without push-pull [0.67, 0.94] and the payload 0.92 s later [0.83, 1.01]. For the 100/50 Mbps nodes it is 0.62 s [0.43, 0.82] and 0.72 s [0.60, 0.84]. The 200/100 Mbps nodes wait longer already at half, by 0.21 s for the block [0.12, 0.30] and 0.38 s for the payload [0.30, 0.47]. All of them still have the block before 3 s, the latest at 2.71 s. The two classes were about as late in the section above, where every node had push-pull and the fast nodes asked for pushes.

**The two other choices cost time at the fast nodes.** When every node says the flag, home nodes gain nearly as much, but with nine in ten on push-pull the nodes with 500 Mbps and more have the messages 0.36 to 0.37 s later. When only the nodes with push-pull say it, the prices of the first runs are there again.

**The higher limits alone show no saving.** A node that says the flag also reads more announcements than gossipsub's usual ten in a heartbeat. We gave the nodes with Gossipsub-Plus these limits without the flag, with half of the network on push-pull. Their home nodes then receive 25.8 MB in place of 24.9 MB. When every node says the flag, it is 13.7 MB.

The next table has the third choice for whole classes, from no push-pull to push-pull everywhere. What a node sends is counted over all nodes of the class, the cut-off ones included.

<!-- table whosaysshares -->
| Nodes with push-pull | none | 10 % | 50 % | 90 % | all |
|---|---|---|---|---|---|
| Received by the median home node, MB | 25.0 | 22.8 | 13.2 | 5.5 | 3.8 |
| Block p99 at home nodes, s | 2.74 | 2.58 | 1.91 | 1.99 | 2.11 |
| Payload p99 at home nodes, s | 3.60 | 3.34 | 2.26 | 2.24 | 2.46 |
| Block p99 at operators, s | 0.67 | 0.68 | 0.65 | 0.63 | 0.66 |
| Payload p99 at operators, s | 0.88 | 0.91 | 0.97 | 0.88 | 1.02 |
| Block p99 at VPS nodes, s | 0.70 | 0.67 | 0.67 | 0.65 | 0.69 |
| Payload p99 at VPS nodes, s | 0.90 | 0.92 | 0.98 | 0.91 | 1.03 |
| Block p99 at 200/100 Mbps nodes, s | 0.79 | 0.79 | 1.00 | 1.60 | 1.76 |
| Payload p99 at 200/100 Mbps nodes, s | 1.00 | 1.03 | 1.38 | 1.92 | 2.29 |
| Block p99 at 100/50 Mbps nodes, s | 1.17 | 1.04 | 1.11 | 1.79 | 1.87 |
| Payload p99 at 100/50 Mbps nodes, s | 1.36 | 1.35 | 1.47 | 2.08 | 2.36 |
| Received by the median node with 10 Gbps, MB | 46.8 | 46.6 | 46.1 | 45.4 | 45.0 |
| Received by the median node with 500 Mbps, MB | 16.3 | 16.3 | 16.1 | 15.7 | 15.5 |
| Received by the median of the 200/100 Mbps nodes, MB | 16.5 | 15.4 | 10.5 | 5.3 | 3.8 |
| Received by the median of the 100/50 Mbps nodes, MB | 19.4 | 17.8 | 11.2 | 5.3 | 3.8 |
| Sent by the median home node, MB | 8.0 | 6.9 | 3.6 | 2.7 | 2.4 |
<!-- end whosaysshares -->

**When every node has push-pull,** two of the choices are left, because all nodes say the flag or only the slower ones.

<!-- table whosayseverybody -->
| Every node has push-pull | Gossipsub-Plus, for comparison | Every node says the flag | The nodes below 500 Mbps say it | The last less Gossipsub-Plus |
|---|---|---|---|---|
| Received by the median home node, MB | 25.0 | 4.7 | 3.8 | −21.2 [−21.5, −20.9] |
| Block p99 at home nodes, s | 2.74 | 2.36 | 2.11 | −0.63 [−0.73, −0.53] |
| Payload p99 at home nodes, s | 3.60 | 2.73 | 2.46 | −1.14 [−1.41, −0.87] |
| Block p99 at operators, s | 0.67 | 1.95 | 0.66 | −0.01 [−0.13, +0.11] |
| Payload p99 at operators, s | 0.88 | 2.14 | 1.02 | +0.14 [−0.14, +0.42] |
| Block p99 at VPS nodes, s | 0.70 | 2.05 | 0.69 | −0.02 [−0.11, +0.08] |
| Payload p99 at VPS nodes, s | 0.90 | 2.28 | 1.03 | +0.13 [−0.16, +0.42] |
<!-- end whosayseverybody -->

**One figure isn't settled: how soon the fast nodes have the payload then.** Its p99 at the VPS nodes is 0.13 s later than with Gossipsub-Plus [−0.16, 0.42], and at the operators 0.14 s [−0.14, 0.42]. One slot of one network causes this. There the operator that sent the payload pushed it to four peers at first, and the first four nodes to have it were two with 100/50 Mbps and two home nodes. The first fast node had it after 1.7 s. In that network the VPS nodes' p99 is 1.52 s later than with Gossipsub-Plus, and in the other eleven between 0.21 s sooner and 0.28 s later. Every variant has slots that start slowly, Gossipsub-Plus too, but this one is the slowest of the 144 runs.

**The rule we had set beforehand picks none of the choices.** It asked four things. The nodes that stay with Gossipsub-Plus must not lose more than 0.1 s, nor receive over 10 % more at home. A mixed network must not be worse than both ends. Home nodes with Gossipsub-Plus have to receive less than when only the nodes with push-pull say the flag. And when every node has push-pull, the p99 times of the fast nodes have to stay within 0.25 s of Gossipsub-Plus. *Every node* fails the first. *The nodes below 500 Mbps* pass the first three, and the fourth stays open, because of that one slot.

#### With a home proposer and with silent peers

The runs above have a fast proposer, and every peer answers. We ran the third choice, where the nodes below 500 Mbps say the flag, in two harder situations. The home proposer ran on the twelve networks of "When a home node proposes", and the silent peers on twelve networks that we hadn't used before. With a home proposer, one more column has nine in ten nodes with push-pull, and only they say the flag.

<!-- table caseshome -->
| Home proposer, nodes with push-pull | none | 50 % | 90 % | all | 90 %, and only they say the flag |
|---|---|---|---|---|---|
| Of the slot's 256 votes, those for its block that home nodes have by 5 s, % | 95.6 | 98.1 | 98.4 | 98.3 | 95.7 |
| Received by the median home node, MB | 26.5 | 14.3 | 5.6 | 4.0 | 6.4 |
| Block p99 at home nodes, s | 4.45 | 3.70 | 3.66 | 3.70 | 4.09 |
| Payload p99 at home nodes, s | 4.11 | 2.79 | 2.36 | 2.36 | 3.77 |
| Block p99 at operators, s | 2.20 | 2.32 | 2.24 | 2.27 | 3.16 |
| Payload p99 at operators, s | 0.91 | 0.92 | 0.93 | 0.90 | 1.93 |
| Block p99 at VPS nodes, s | 2.23 | 2.35 | 2.27 | 2.30 | 3.09 |
| Payload p99 at VPS nodes, s | 0.93 | 0.94 | 0.95 | 0.93 | 1.97 |
| Block p99 at 200/100 Mbps nodes, s | 2.34 | 2.66 | 3.20 | 3.39 | 3.11 |
| Payload p99 at 200/100 Mbps nodes, s | 1.04 | 1.31 | 2.04 | 2.25 | 1.99 |
| Block p99 at 100/50 Mbps nodes, s | 2.89 | 2.86 | 3.38 | 3.55 | 3.22 |
| Payload p99 at 100/50 Mbps nodes, s | 1.68 | 1.52 | 2.22 | 2.32 | 2.17 |
| Slots of 36 in which no node faster than a home node had the block by 2.5 s | 1 | 0 | 0 | 0 | 0 |
<!-- end caseshome -->

**With a home proposer, home nodes have about as many votes in time as with Gossipsub-Plus.** They have 98.1 to 98.4 % of the slot's votes for its block by 5 s, and 95.6 % with Gossipsub-Plus alone. With nine in ten on push-pull that is 2.8 points more, but the interval is wide [−3.5, 9.2], because of one network in which Gossipsub-Plus had 65 %. In one of its slots, home nodes were the first to have the block, and no faster node had it before 3.02 s. Without that network, the third choice is 0.0 to 0.4 points below Gossipsub-Plus, with intervals from −1.4 to +1.0. We had asked for at most 1 point less, so this isn't settled.

**Such a slow start can happen to every variant.** We count a slot as slow when no node faster than a home node has the block by 2.5 s. Gossipsub-Plus had one in its 36 slots, and the four variants with push-pull in the table had none. That is too few to say that any of them avoids it.

**The fast nodes probably have a home proposer's block a little later.** When every node has push-pull, 99 % of the operators have it 0.07 s later than with Gossipsub-Plus [−0.27, 0.41], and 99 % of the VPS nodes 0.06 s [−0.28, 0.40]. The slow slot of Gossipsub-Plus hides a part of this. Without that network it is 0.21 s [0.02, 0.39] and 0.19 s [0.00, 0.39]. We decided to look at the other eleven networks only after a check of these runs had failed (see below). The payload's times at these nodes don't change by more than 0.02 s, counted from its release.

**The home nodes keep their gain.** With half of the network on push-pull, 99 % of them have the block 0.74 s sooner [0.42, 1.07] and the payload 1.32 s sooner [1.23, 1.42]. When only the nodes with push-pull say the flag, the fast nodes pay with a home proposer too: 99 % of the operators then have the block 0.96 s later [0.49, 1.43] and the payload 1.02 s later [0.84, 1.19].

<!-- table casessilent -->
| One node in ten silent, nodes with push-pull | none | 50 % | 90 % | all |
|---|---|---|---|---|
| Of the slot's 256 votes, those for its block that home nodes have by 5 s, % | 100.0 | 100.0 | 100.0 | 100.0 |
| Received by the median home node, MB | 24.4 | 12.8 | 5.4 | 3.8 |
| Block p99 at home nodes, s | 2.59 | 2.07 | 2.34 | 2.46 |
| Payload p99 at home nodes, s | 3.48 | 2.28 | 2.62 | 2.78 |
| Block p99 at operators, s | 0.63 | 0.68 | 0.65 | 0.60 |
| Payload p99 at operators, s | 0.94 | 0.86 | 0.91 | 0.87 |
| Block p99 at VPS nodes, s | 0.66 | 0.71 | 0.66 | 0.63 |
| Payload p99 at VPS nodes, s | 0.94 | 0.89 | 0.92 | 0.88 |
| Block p99 at 200/100 Mbps nodes, s | 0.74 | 1.10 | 1.99 | 2.27 |
| Payload p99 at 200/100 Mbps nodes, s | 1.02 | 1.44 | 2.40 | 2.57 |
| Block p99 at 100/50 Mbps nodes, s | 1.12 | 1.24 | 2.16 | 2.43 |
| Payload p99 at 100/50 Mbps nodes, s | 1.41 | 1.52 | 2.47 | 2.60 |
| Block p99 at cut-off VPS nodes, s | 2.74 | 2.57 | 2.54 | 2.53 |
| Payload p99 at cut-off VPS nodes, s | 2.83 | 2.94 | 2.87 | 2.75 |
<!-- end casessilent -->

**With silent peers, the votes arrive in time, and the fast nodes lose nothing that shows.** Home nodes have at least 99.9 % of the votes by 5 s at every share. The p99 times of the operators and VPS nodes are at most 0.06 s longer than with Gossipsub-Plus, and every interval ends below 0.15 s. The cut-off nodes, which get neither pushes nor immediate announcements, do about as well as before. Of their six differences at the VPS nodes, one isn't settled: with half of the network on push-pull they have the payload 0.10 s later [−0.06, 0.27], and our margin is 0.25 s.

**The nodes in between lose the most with silent peers.** With nine in ten on push-pull, 99 % of the 200/100 Mbps nodes have the block 1.25 s later than with Gossipsub-Plus [1.16, 1.33] and the payload 1.38 s later [1.20, 1.55]. For the 100/50 Mbps nodes it is 1.04 s [0.87, 1.22] and 1.06 s [0.90, 1.22]. Nearly all of them still have the block before 3 s: at nine in ten, two of 6,480 cases come later. With a home proposer, the 200/100 Mbps nodes lose 0.86 s [0.58, 1.14] and 1.01 s [0.89, 1.12], and the 100/50 Mbps nodes 0.49 s [0.22, 0.75] and 0.54 s [0.41, 0.67].

The next table has the mean delays, as in the tables above.

<!-- table casesstep -->
| Situation | Nodes with push-pull | Which nodes | Received at home, MB | The same nodes in a network without push-pull, MB | Later at home, ms | Later at 500 Mbps and more, ms | Later at 200/100 Mbps, ms | Later at 100/50 Mbps, ms |
|---|---|---|---|---|---|---|---|---|
| home proposer | 50 % | with push-pull | 14.1 | 26.4 | −850 [−943, −757] | +47 [−66, +161] | +65 [−42, +173] | −142 [−244, −40] |
| home proposer | 50 % | the others | 14.5 | 26.7 | −845 [−937, −754] | +50 [−64, +163] | +80 [−34, +195] | −133 [−233, −33] |
| home proposer | 90 % | with push-pull | 5.5 | 26.5 | −1309 [−1415, −1203] | +2 [−113, +118] | +190 [+74, +306] | −93 [−200, +14] |
| home proposer | 90 % | the others | 5.7 | 26.5 | −1255 [−1409, −1102] | +4 [−114, +122] | +191 [+103, +279] | −72 [−185, +41] |
| silent peers | 50 % | with push-pull | 12.5 | 24.3 | −659 [−721, −596] | −28 [−51, −6] | +0 [−24, +25] | −84 [−112, −56] |
| silent peers | 50 % | the others | 13.0 | 24.6 | −645 [−694, −596] | −29 [−53, −6] | +13 [−11, +36] | −74 [−96, −51] |
| silent peers | 90 % | with push-pull | 5.4 | 24.4 | −763 [−808, −718] | −26 [−62, +10] | +204 [+166, +243] | +84 [+39, +130] |
| silent peers | 90 % | the others | 5.7 | 24.6 | −762 [−857, −667] | −23 [−60, +14] | +225 [+191, +260] | +115 [+45, +186] |
<!-- end casesstep -->

**By the rule for these runs, the third choice isn't settled.** We had set the rule before them. It asked for the votes, for what the nodes that stay with Gossipsub-Plus lose, for the fast nodes when every node has push-pull, and for the cut-off nodes with silent peers. None of these is shown to be worse than we allowed. With a home proposer the first three stay open, and with silent peers one figure of the last. The rule didn't ask about the nodes in between, which do lose time.

**A check of these runs failed.** Two of the variants with a home proposer repeat earlier runs on the same networks. Gossipsub-Plus gave the same results as before. In the other, every node has push-pull and says the flag, and the block's p99 came 0.29 to 0.44 s later than in the earlier runs without the flag. We had allowed 0.25 s. One slow slot causes most of it. Without the two networks that had a slow slot, two of its twenty p99 times are still 0.25 s or more away from the earlier ones. We found no reason in the code: when every node says the flag, a router chooses the same peers for its pushes as without it. No point of the rule uses this variant, and we leave it out of the table.

**So the share of votes for an older block varies between runs.** On these twelve networks, Gossipsub-Plus has now run three times, and 1.4, 2.0 and 4.4 % of the slot's votes went to an older block. Push-pull at every node has run four times, and it was 6.3, 9.0, 8.6 and 13.1 %. The last figure of each is from the runs of this section, the 13.1 % with the flag.

**What these runs leave out.** All nodes connect and send the flag before the first slot. No node changes what it says, and none says the flag without keeping to it. The share of nodes with push-pull is the same in every class. We ran this only with PQ-Orbit's slot, with a request window of 800 ms, and not at today's sizes. As everywhere here, the routers don't score their peers.

### Whom to ask next

When a requested message hasn't arrived within the window, the router turns to its stored offers again. We compared three ways to choose the next peer, with push-pull for every message and a window of 800 ms:

- *Any peer:* a random one among those that announced the message and weren't asked for it yet.
- *Not one that just failed:* a random one among those that haven't left a request unanswered since their last answer.
- *Soonest expected answer:* the one that should answer first, by how long its earlier answers took, how large they were, and how much it still has to send.

All other runs on Wavetank with our request rules use the second way.

These runs have twelve slots, because the router has to learn. We read slots 5 to 12, on twelve networks.

**Asking the peer with the soonest expected answer is best.** With one node in five leaving half of the requests unanswered, all times are about half a second shorter than with a random choice. When every peer answers, the payload comes 0.15 s sooner and the block 0.16 s. No order changes what a home node receives by more than 0.1 MB. Where some peers fail, avoiding a peer that just failed gains only 0.07 s, because the router forgets the failure at the peer's next answer.

<!-- table asknext -->
| Situation | Slots 5 to 12 | Any peer | Not one that just failed | Soonest expected answer | Soonest less any peer | Soonest less the second |
|---|---|---|---|---|---|---|
| One node in five leaves half of the requests unanswered | Payload p99, all nodes, s | 2.61 | 2.55 | 2.11 | −0.51 [−0.55, −0.47] | −0.44 [−0.52, −0.36] |
| One node in five leaves half of the requests unanswered | Block p99, all nodes, s | 2.36 | 2.28 | 1.86 | −0.49 [−0.53, −0.46] | −0.42 [−0.47, −0.37] |
| One node in five leaves half of the requests unanswered | Received, home nodes, MB | 4.5 | 4.5 | 4.4 | −0.1 [−0.1, −0.0] | −0.0 [−0.1, +0.0] |
| Every peer answers | Payload p99, all nodes, s | 2.03 | 2.03 | 1.88 | −0.15 [−0.24, −0.06] | −0.15 [−0.21, −0.09] |
| Every peer answers | Block p99, all nodes, s | 1.78 | 1.79 | 1.63 | −0.16 [−0.19, −0.13] | −0.16 [−0.22, −0.11] |
| Every peer answers | Received, home nodes, MB | 4.6 | 4.6 | 4.6 | −0.0 [−0.1, +0.0] | −0.0 [−0.1, +0.0] |
<!-- end asknext -->

**It learns fast, and it asks a few peers more often.** Where some peers fail, the payload already comes 0.37 s sooner in slots 2 to 4 than with a random choice [0.28, 0.46]. The busiest node gets 1,759 repeated requests in twelve slots, against 685 with a random choice. Both are means over the twelve networks, where some peers fail. In slots 5 to 12, no increase shows in the 99th percentile of the data that the nodes of a class send per slot.

*What this doesn't show:* the same nodes fail in every slot, which helps a router that learns. No peer tries to look fast in order to attract requests. We ran it with push-pull for every message only.

## One queue on a link, and nodes that wait

All other simulations with 1,000 nodes in this document simplify two things. Every link has fair queues, so each connection gets an equal share of it. And a node passes a block or a payload on the moment it has it. [On a live devnet](#why-our-simulation-of-these-nodes-showed-more), both made a small simulation show more requests by plain gossipsub than a real node behind one queue made. So we ran the PQ-Orbit slot again without them.

**The settings:**

- *One queue.* Every link has one queue for all connections, in place of 128 fair ones. It is CoDel, which drops packets when they have waited too long. In the first two hours on the devnet, the queue of our routers was simpler: it dropped only what didn't fit into it. The FQ-CoDel of the third hour had 1,024 queues.
- *Long waits.* A node waits before it passes on a block or a payload, 0.9 s on average and 7.5 s at most. These are the delays that we fitted to the times at which blocks were announced to our nodes on the devnet. Those times already include the time that messages take between nodes, and a network of 1,000 nodes adds some of it again at every step. So we take 0.9 s as a high estimate. The longest tenth lies between 1.4 and 7.5 s, so a few long waits weigh heavily in the mean times.
- *Short waits.* 0.1 s on average and 0.5 s at most, a guess at the near end. We ran them with one queue only.

The wait is random, for each node and message. The node that publishes doesn't wait, and nobody waits with votes or columns. A block or a payload counts as arrived when the receiving node's own wait is over, so the times below include that wait. The rest is the typical situation of the other sections, with a 10 Gbps proposer, 800 ms as the request window and push-pull for every message. We ran three of the six networks. The published setting ran again too, as a check: over the three networks, no figure moved by more than 0.13 MB or 0.18 s.

The table counts the home nodes that receive pushes, in the last three of four slots.

<!-- table links -->
| Links and nodes | Received, MB: plain | Plus | push-pull | Block by 3 s, %: plain | Plus | push-pull | Payload by 6 s, %: plain | Plus | push-pull |
|---|---|---|---|---|---|---|---|---|---|
| As in all other runs | 74.6 | 25.0 | 4.7 | 8.6 | 99.8 | 100 | 0 | 100 | 100 |
| One queue | 72.9 | 24.5 | 4.8 | 58.4 | 100 | 100 | 3.5 | 100 | 100 |
| One queue, short waits | 72.7 | 23.4 | 4.8 | 52.2 | 98.0 | 98.1 | 4.3 | 100 | 100 |
| Fair queues, long waits | 70.0 | 17.9 | 5.1 | 36.2 | 62.6 | 56.3 | 23.7 | 91.5 | 91.2 |
| One queue, long waits | 57.9 | 18.4 | 5.1 | 56.8 | 57.0 | 53.6 | 50.0 | 91.6 | 90.9 |
<!-- end links -->

**The savings in traffic hold.** Gossipsub-Plus saves 66 to 74 % of what plain gossipsub receives, where our other runs of these networks give 67 %. Push-pull saves 91 to 93 % in place of 94 %, and 71 to 80 % of what Gossipsub-Plus receives in place of 81 %. Before the runs, we had fixed that a saving holds if it stays within 10 points. The last one is the closest call: with fair queues and long waits it is 9.7 points lower.

**With one queue, plain gossipsub brings the block to more than half of the home nodes in time,** 58 % in place of 9 %. With short waits it is 52 %. Both fall from slot to slot: 72, 55 and 48 % in the second, third and fourth slot, and 63, 54 and 39 % with short waits. So four slots don't show where they settle. The payload still comes in time to only 3.5 and 4.3 % of the home nodes. The votes reach them, though: with one queue, home nodes have 91 % of the slot's votes by 5 s with plain gossipsub, in place of 48 %. With Gossipsub-Plus and with push-pull, at least 98 % have the block in time, and all have the payload.

**With long waits, many home nodes get the block too late with any of the three.** Between 37 and 46 % miss it with Gossipsub-Plus and push-pull. The payload has more time, and 91 to 92 % have it with either, against 24 and 50 % with plain gossipsub. The votes suffer too, and most with push-pull: with fair queues, home nodes have 73 % of the slot's votes by 5 s with Gossipsub-Plus and 57 % with push-pull, and with one queue 67 and 57 %. Plain gossipsub gives 52 and 72 %. We had set no rule for the votes before the runs.

The next table compares the mean arrival times, in seconds. A minus means that the first of the two is sooner. The three values in parentheses are the three networks. We speak of a gain or a loss only if all three agree in its direction and the mean is at least 0.1 s, a rule that we fixed before the runs. Each comparison is over the nodes that have the message with both protocols by the end of the slot.

<!-- table links-time -->
| Links and nodes | Block: Plus less plain | Block: push-pull less Plus | Payload: Plus less plain | Payload: push-pull less Plus |
|---|---|---|---|---|
| As in all other runs | −3.47 (−3.53, −3.40, −3.49) | −0.30 (−0.24, −0.30, −0.37) | −6.84 (−6.89, −6.87, −6.76) | −1.13 (−0.88, −1.14, −1.36) |
| One queue | −1.86 (−1.93, −1.87, −1.78) | +0.13 (+0.11, +0.31, −0.02) | −5.26 (−5.18, −5.28, −5.30) | −0.80 (−0.81, −0.68, −0.90) |
| One queue, short waits | −1.65 (−1.50, −1.67, −1.76) | +0.17 (+0.06, +0.23, +0.21) | −5.27 (−5.05, −5.42, −5.33) | −0.70 (−0.73, −0.61, −0.76) |
| Fair queues, long waits | −1.35 (−1.25, −1.64, −1.16) | +0.01 (−0.02, +0.10, −0.04) | −3.89 (−3.77, −4.46, −3.43) | −0.18 (−0.30, +0.11, −0.34) |
| One queue, long waits | −0.19 (−0.30, −0.28, +0.02) | −0.07 (+0.10, −0.01, −0.30) | −2.01 (−1.99, −2.11, −1.91) | −0.03 (+0.34, −0.17, −0.26) |
<!-- end links-time -->

**Gossipsub-Plus gains less time than in our other runs.** The block comes 1.4 to 1.9 s sooner than with plain gossipsub in three of the four new settings, in place of 3.5 s. With one queue and long waits no gain shows. The payload comes 2.0 to 5.3 s sooner in place of 6.8 s. Leaving out what never arrives favours plain gossipsub: with fair queues and long waits, 9 of its 810 blocks and 187 of its 810 payloads are missing, and with one queue and long waits 2 and 26. With Gossipsub-Plus none is missing, and with push-pull one payload.

**Push-pull brings the block sooner than Gossipsub-Plus only with fair queues and no waits.** Otherwise no gain shows, and with one queue and short waits it comes 0.17 s later. The payload comes 0.7 to 0.8 s sooner with one queue, without and with short waits. With long waits no gain shows.

**What we didn't run:** a home proposer, the other loads, larger payloads, silent peers, and networks where only some nodes follow a rule. The figures of those sections have fair queues and no waits. We also don't know how long real nodes in a large network wait before they forward.

## Larger payloads

All runs above have a payload of 1,048,576 B, 1.05 MB in the tables here. We ran the typical situation with payloads of 2,030,000 B and 4,050,000 B, too, on three seeds. Nothing else in the load differs, and the columns keep their size. The proposer is always an operator with 10 Gbps, so the payload leaves 1 s after the start of the slot. It is in time if a node has it by 6 s, so within 5 s of its release.

Each size runs with the usual request window of 800 ms and with a longer one, 1.6 s for 2.03 MB and 3.2 s for 4.05 MB. Plain gossipsub has no such window. Push-pull is for every message, and all nodes say that they take announcements. In the variant called *fast nodes keep their pushes*, only the nodes below 500 Mbps say so, and the operators and VPS nodes still receive pushes (see [Who should say it?](#who-should-say-it)).

**The figures of this section cover every node of a class, the cut-off ones too.** So they are for all 100 home nodes, and they differ a little from those of the same variants elsewhere in this document.

<!-- table sizes -->
| Payload | Protocol | Window | Home nodes with the payload in time, of 100: mean (lowest to highest slot) | Their payload p99, s | They have the block by 3 s, % | Votes by 5 s, % | Received, MB |
|---|---|---|---|---|---|---|---|
| 1.05 MB | Plain gossipsub | – | 0.3 (0 to 2) | 10.28 | 13.4 | 52.8 | 74.5 |
| 1.05 MB | Gossipsub-Plus | 800 ms | 100.0 (100 to 100) | 3.49 | 99.8 | 100.0 | 24.6 |
| 1.05 MB | PushPull for every message | 800 ms | 100.0 (100 to 100) | 2.91 | 100.0 | 100.0 | 4.6 |
| 1.05 MB | The same, fast nodes keep their pushes | 800 ms | 100.0 (100 to 100) | 2.33 | 100.0 | 100.0 | 3.7 |
| 2.03 MB | Plain gossipsub | – | 0.0 (0 to 0) | 11.00 | 0.2 | 5.5 | 75.0 |
| 2.03 MB | Gossipsub-Plus | 800 ms | 95.4 (92 to 98) | 5.54 | 100.0 | 100.0 | 37.1 |
| 2.03 MB | Gossipsub-Plus | 1,600 ms | 98.8 (96 to 100) | 4.98 | 99.9 | 100.0 | 33.0 |
| 2.03 MB | PushPull for every message | 800 ms | 100.0 (100 to 100) | 3.60 | 100.0 | 100.0 | 6.5 |
| 2.03 MB | PushPull for every message | 1,600 ms | 100.0 (100 to 100) | 4.01 | 99.6 | 99.9 | 5.4 |
| 2.03 MB | The same, fast nodes keep their pushes | 800 ms | 100.0 (100 to 100) | 3.18 | 100.0 | 100.0 | 5.5 |
| 2.03 MB | The same, fast nodes keep their pushes | 1,600 ms | 100.0 (100 to 100) | 3.75 | 99.9 | 100.0 | 4.7 |
| 4.05 MB | Plain gossipsub | – | 0.0 (0 to 0) | 11.00 | 6.0 | 26.8 | 75.0 |
| 4.05 MB | Gossipsub-Plus | 800 ms | 20.0 (16 to 27) | 11.00 | 95.0 | 100.0 | 68.5 |
| 4.05 MB | Gossipsub-Plus | 3,200 ms | 45.4 (41 to 52) | 8.38 | 99.8 | 99.8 | 54.2 |
| 4.05 MB | PushPull for every message | 800 ms | 99.3 (97 to 100) | 4.80 | 99.8 | 100.0 | 13.8 |
| 4.05 MB | PushPull for every message | 3,200 ms | 87.3 (79 to 95) | 6.92 | 97.9 | 99.4 | 8.8 |
| 4.05 MB | The same, fast nodes keep their pushes | 800 ms | 99.3 (97 to 100) | 4.66 | 99.9 | 100.0 | 11.5 |
| 4.05 MB | The same, fast nodes keep their pushes | 3,200 ms | 86.9 (81 to 94) | 6.40 | 98.3 | 100.0 | 6.8 |
<!-- end sizes -->

**Plain gossipsub** already fails at the usual size: at most 2 of the 100 home nodes have the payload in time. At the larger sizes none does. At every size, most home nodes don't have the block by 3 s.

**Gossipsub-Plus** brings 2.03 MB to 92 to 98 of the 100 home nodes with a window of 800 ms, and to 96 to 100 with 1.6 s. At 4.05 MB it fails: with 800 ms a home node receives 68.5 MB in a slot, near the 75 MB that its link can carry, and 20 of the 100 have the payload in time. With 3.2 s it is 45.

**Push-pull** brings 2.03 MB to every home node in time, and 4.05 MB to 97 to 100 of them with a window of 800 ms. There is little time to spare at 4.05 MB: 99 % of the home nodes have the payload 4.8 s after its release, and the limit is 5 s. When the fast nodes keep their pushes, as many home nodes have the payload in time, and 99 % of the operators and VPS nodes have it 0.8 to 1.0 s sooner than with push-pull alone.

<!-- table sizesclasses -->
| Payload p99 after its release, s | Protocol | Operators | VPS nodes | 200/100 Mbps nodes | 100/50 Mbps nodes | Home nodes |
|---|---|---|---|---|---|---|
| 1.05 MB | Plain gossipsub | 1.00 | 1.04 | 1.10 | 4.25 | 10.28 |
| 1.05 MB | Gossipsub-Plus | 1.85 | 1.88 | 1.92 | 1.80 | 3.49 |
| 1.05 MB | PushPull for every message | 2.52 | 2.56 | 2.46 | 2.57 | 2.91 |
| 1.05 MB | The same, fast nodes keep their pushes | 1.72 | 1.82 | 2.21 | 2.25 | 2.33 |
| 2.03 MB | Plain gossipsub | 1.24 | 1.28 | 1.88 | 8.50 | 11.00 |
| 2.03 MB | Gossipsub-Plus | 2.07 | 2.26 | 2.36 | 2.38 | 5.54 |
| 2.03 MB | PushPull for every message | 2.95 | 3.05 | 3.19 | 3.19 | 3.60 |
| 2.03 MB | The same, fast nodes keep their pushes | 1.98 | 2.23 | 2.88 | 2.92 | 3.18 |
| 4.05 MB | Plain gossipsub | 2.06 | 2.20 | 5.73 | 11.00 | 11.00 |
| 4.05 MB | Gossipsub-Plus | 2.94 | 3.27 | 3.25 | 4.72 | 11.00 |
| 4.05 MB | PushPull for every message | 3.55 | 3.84 | 4.00 | 4.29 | 4.80 |
| 4.05 MB | The same, fast nodes keep their pushes | 2.72 | 3.01 | 4.05 | 3.98 | 4.66 |
<!-- end sizesclasses -->

This table is for the window of 800 ms, and plain gossipsub has none.

**With push-pull, a longer window saves bytes and costs time.** At 4.05 MB, 87 of the 100 home nodes have the payload in time with 3.2 s, against 99 with 800 ms, and a home node receives 8.8 MB in place of 13.8 MB in a slot. At 2.03 MB all of them have it in time with both windows, but 99 % have it 0.4 s later with 1.6 s. They receive 5.4 MB in place of 6.5 MB.

**With Gossipsub-Plus the longer window does better.** At 4.05 MB more than twice as many home nodes have the payload in time. At 2.03 MB the gain is 3 nodes in 100 on average, less than the 5 that we had set beforehand as the smallest difference to count.

With push-pull, the time seems to be lost while a node waits for a slow answer. With 4.05 MB and 3.2 s, the home nodes repeat 16 requests for the payload in a slot, each after a full window, and 13 nodes are late. Slots with more repeated requests have more late nodes (correlation 0.91 over the nine slots). Nearly all requests are answered: over all four slots, 2,536 answers with a block or a payload came for 2,570 requests, and 255 of them took more than 3 s. We don't know whether a slow answer waits in the peer's queue or on its link.

### With silent peers and longer latencies

In the runs above, every peer answers, and a message takes 55 ms from one node to the next on average. We ran Gossipsub-Plus and push-pull for every message with 4.05 MB in harder conditions, too: with one node in ten that announces messages but never answers a request, and with every latency times 2.65. That makes 146 ms one way and about 290 ms per round trip on average, as in Anton Nashatyrev's simulations. The window is 800 ms, and the three seeds are the same as above.

<!-- table sizesmore -->
| Latencies | Peers | Protocol | Home nodes with the payload in time, of 100: mean (lowest to highest slot) | Their payload p99, s | They have the block by 3 s, % | Votes by 5 s, % | Received, MB |
|---|---|---|---|---|---|---|---|
| Usual | all answer | Gossipsub-Plus | 17.8 (14 to 23) | 11.00 | 92.4 | 99.8 | 69.2 |
| Usual | all answer | PushPull for every message | 99.1 (97 to 100) | 4.83 | 100.0 | 100.0 | 13.5 |
| Usual | one in ten silent | Gossipsub-Plus | 21.2 (18 to 25) | 11.00 | 95.2 | 99.9 | 67.2 |
| Usual | one in ten silent | PushPull for every message | 98.1 (94 to 100) | 5.21 | 99.6 | 100.0 | 12.5 |
| Longer | all answer | Gossipsub-Plus | 13.7 (10 to 17) | 11.00 | 91.7 | 99.5 | 63.1 |
| Longer | all answer | PushPull for every message | 74.2 (37 to 96) | 7.67 | 84.9 | 90.3 | 18.0 |
| Longer | one in ten silent | Gossipsub-Plus | 16.0 (11 to 22) | 11.00 | 90.8 | 99.2 | 62.2 |
| Longer | one in ten silent | PushPull for every message | 68.8 (38 to 92) | 7.76 | 78.7 | 86.9 | 17.2 |
<!-- end sizesmore -->

The first two rows repeat two variants of the first table of this section. They came out at 17.8 and 99.1 home nodes in place of 20.0 and 99.3, which shows how much two runs of one seed differ.

**Longer latencies cost push-pull a quarter of the home nodes.** On average 74 of the 100 have the payload in time, and between 37 and 96 in a single slot. The block is later, too: 85 % of them have it by 3 s. That costs votes for the block. Of the slot's 256 votes, 90 % are for its block and reach the home nodes by 5 s, and 58 % in the worst slot. Nearly all the others are for an older block, because their voters didn't have this one by 3 s. This isn't a matter of the home nodes' links alone, because all nodes are later. 99 % of the operators have the block at 3.9 s in place of 2.1 s.

**Silent peers cost less.** With the usual latencies, 98 of the 100 home nodes still have the payload in time with push-pull, and 94 in the worst slot. With both conditions together it is 69.

**Gossipsub-Plus fails at this size in all four networks,** with 14 to 21 home nodes in time. A home node receives 62 to 69 MB in a slot. With longer latencies it does bring the block sooner than push-pull: 92 % of the home nodes have it by 3 s, against 85 %.

**A check failed in five of the six push-pull runs with longer latencies, and we count them all the same.** At the end of a slot, the simulator checks that every node knows which of its peers take announcements. In these five runs, one or two of the 100,000 connections (counted once from each side) lacked that information at the end of one slot. We had set the rule before anybody read a result of these runs: a run counts if at most 10 connections lack it at the end of each slot, and if nothing else failed. The likely cause is a limit in go-libp2p-pubsub. It gives a write to a peer 30 s, and then it resets the stream, so the peer forgets the flag until the next stream. We saw that in a smaller network with the same payload, where a busy node with 50 Mbps up answered many peers at once. The logs of these runs don't say why a stream ended. A client that wants to carry payloads of this size whole has to look at that limit.

*What the two parts of this section don't show:* a home node as the proposer, windows between those that we ran, or payloads above 4.05 MB. Silent peers and longer latencies ran only with 4.05 MB and a window of 800 ms, without plain gossipsub and without the variant in which the fast nodes keep their pushes. As in all runs here, checking the payload takes no time. Three seeds are few. At 4.05 MB, single slots with push-pull differ by up to 3 home nodes with 800 ms in the first table, by up to 16 with 3.2 s, and by up to 59 with longer latencies.

## Other loads

The PQ-Orbit slot has few votes. We also ran two loads with the order and the vote counts of today's design:

| Message | Many large votes | Today's sizes | Sent |
|---|---|---|---|
| Block, from a home node | 274,432 B | 8,192 B | at 0 s |
| Payload | 1,048,576 B | 196,608 B | at 1 s |
| 128 data columns | 43,008 B each | 43,008 B each | at 1 s |
| Votes, in two subnets that home nodes don't join | 3,906 of 2,548 B | 976 of 240 B | at 3 s |
| Aggregates | up to 64 of 266,240 B | 1,024 of 500 B | from 7.2 s; from 8 s |
| Payload votes | 512 of 2,454 B | 512 of 146 B | at 9 s |

*Many large votes* is today's design with post-quantum signatures, as in the PQ-Gasper proposal. It nearly fills a home node's downlink. An aggregator skips an aggregate that adds no votes, so fewer than 64 go
out. In both loads a home node proposes the block, and one node in ten is cut off. The six seeds are others than above. These figures cover other nodes than the ones above, because they repeat the
measures of earlier runs:

- *Received* is for the median of all 100 home nodes, the 10 cut-off ones included.
- *Block p99* and *payload p99* are over all 900 nodes of the network that aren't cut off, without the message's own publisher, in the slowest of the three slots that we read. So they aren't the times of home nodes alone.
- *At cut-off VPS nodes* is over those 60 nodes, as the mean of the three slots.
- The bytes of the aggregates are for the median of all 100 home nodes, in whole messages, duplicates included.

A node that never gets the message counts with the end of the slot, in the differences too.

<!-- table loads -->
| Load | Protocol | Received, all home nodes, MB | Block p99, all nodes not cut off, s | Payload p99, the same nodes, s | Block p99, cut-off VPS nodes, s | Payload p99, cut-off VPS nodes, s |
| --- | --- | --- | --- | --- | --- | --- |
| Many large votes | Plain gossipsub | 75.0 | 7.63 | at least 11.00 | 2.00 | 1.14 |
| Many large votes | Gossipsub-Plus | 68.4 | 3.16 | 4.59 | 2.86 | 2.26 |
| Many large votes | PushPull for block and payload | 59.3 | 3.13 | 3.53 | 2.79 | 2.40 |
| Today's sizes | Plain gossipsub | 16.6 | 0.20 | 0.97 | 0.45 | 0.82 |
| Today's sizes | Gossipsub-Plus, 200 ms | 13.3 | 0.21 | 0.79 | 0.76 | 1.32 |
| Today's sizes | Gossipsub-Plus | 13.3 | 0.20 | 0.78 | 0.74 | 1.37 |
| Today's sizes | PushPull for block and payload | 11.8 | 0.45 | 1.30 | 0.83 | 1.60 |
<!-- end loads -->

<!-- table loadsdiff -->
| Load | Comparison | Received, all home nodes, MB | Block p99, all nodes not cut off, s | Payload p99, the same nodes, s |
| --- | --- | --- | --- | --- |
| Many large votes | Gossipsub-Plus less plain gossipsub | −6.5 [−7.6, −5.5] | −4.46 [−5.82, −3.11] | −6.41 [−6.62, −6.20] |
| Many large votes | PushPull for block and payload less Gossipsub-Plus | −9.1 [−10.2, −8.1] | −0.03 [−0.43, +0.36] | −1.06 [−1.51, −0.61] |
| Today's sizes | Gossipsub-Plus, 200 ms less plain gossipsub | −3.3 [−3.5, −3.1] | +0.01 [−0.01, +0.02] | −0.18 [−0.20, −0.15] |
| Today's sizes | Gossipsub-Plus less plain gossipsub | −3.4 [−3.7, −3.1] | +0.00 [−0.01, +0.02] | −0.19 [−0.21, −0.16] |
| Today's sizes | Gossipsub-Plus less Gossipsub-Plus, 200 ms | −0.0 [−0.2, +0.1] | −0.01 [−0.01, +0.00] | −0.01 [−0.03, +0.01] |
| Today's sizes | PushPull for block and payload less Gossipsub-Plus | −1.4 [−1.7, −1.2] | +0.25 [+0.23, +0.28] | +0.52 [+0.32, +0.72] |
<!-- end loadsdiff -->

**With many large votes, both levels bring the messages sooner to the slowest nodes,** and these set the p99 over all nodes. The bytes fall less than in the PQ-Orbit slot, because much of the traffic is aggregates: a home node still receives about 37 MB of them with Gossipsub-Plus. With it, the block's p99 is 3.16 s in place of 7.63 s, and the payload's is 4.59 s, where with plain gossipsub fewer than 99 % of the nodes have the payload when the slot ends. Push-pull for the block and the payload saves another 9.1 MB and has the payload 1.06 s sooner. For the block no difference shows: −0.03 s [−0.43, +0.36].

**At today's sizes, Gossipsub-Plus helps a little and push-pull delays.** Gossipsub-Plus saves 3.4 of 16.6 MB and has the payload 0.19 s sooner. Between the windows of 200 ms and 800 ms, no difference shows in bytes or in time. Push-pull for the block and the payload saves another 1.4 MB, but the block then comes 0.25 s later and the payload 0.52 s later. The links have room there, and each pull takes a round trip more than a push.

**Cut-off nodes wait longer in both loads.** With many large votes, the cut-off VPS nodes have the payload at 1.14 s with plain gossipsub, 2.26 s with Gossipsub-Plus and 2.40 s with push-pull. At today's sizes it is 0.82, 1.37 and 1.60 s.

### Push-pull for every message in these loads

We then ran push-pull for every message in both loads, with the limit of 512 announcements. Beside it we ran push-pull for the block and the payload again, with the limit of 10. So these figures show what the messages and the limit change together.

**With many large votes, it takes most of the remaining bytes away.** A home node receives 12.9 MB in place of 59.2 MB. The aggregates change most: 7.1 MB in place of 39.2 MB. The payload arrives 1.42 s sooner [1.07, 1.77].

**There too, only the slowest nodes gain time.** 99 % of the VPS nodes that receive pushes have the payload at 1.95 s with push-pull for every message, and at 0.84 s with Gossipsub-Plus.

**For the block, six seeds don't settle the difference there:** −1.26 s [−3.04, +0.51]. This figure takes the slowest of three slots, and a single slow slot moves it. With push-pull for every message, the block's p99 is 1.6 to 2.2 s in 17 of the 18 slots and 5.7 s in the other one. With push-pull for the block and the payload it is 2.5 to 3.5 s in 16 slots, and 4.6 and 6.2 s in the other two. We had decided beforehand to recommend push-pull for every message for a load only if it saves at least 1 MB and the 95 % intervals leave no room for a delay of more than 0.25 s in either p99 time. So we give the figures for this load, and no recommendation.

At today's sizes we ran it in two ways. Gossipsub-PushPull asks that nodes send an `IDONTWANT` for every message that push-pull is on for. In the first runs they send it only from 1 KiB on, as gossipsub usually does, so not for the votes of 240 B, the aggregates of 500 B and the payload votes of 146 B. A router then doesn't learn from an `IDONTWANT` which peers have one of these. In the second runs they send it from 100 B on, so for all of them. Only the second runs do what the specification asks. Push-pull for the block and the payload keeps 1 KiB in both, because those two messages are larger. In the other loads every message is larger than 1 KiB.

**At today's sizes, push-pull for every message takes 5.1 MB more away, and no further delay shows.** In the second runs, a home node receives 6.6 MB in place of the 11.7 MB with push-pull for the block and the payload [5.0, 5.2 less]. For neither message does a difference in time show, and the intervals leave no room for a delay of more than 0.25 s. So a network that uses push-pull at these sizes does better with every message.

**Compared with Gossipsub-Plus, both kinds of push-pull delay the messages there.** With push-pull for every message, a home node receives half as much, 6.6 in place of 13.3 MB. The block comes 0.25 s later [0.21, 0.28] and the payload 0.51 s [0.47, 0.55]. The figures for Gossipsub-Plus are those of the table above, on the same seeds.

**The cut-off VPS nodes wait longer too.** With push-pull for every message, they have the payload 0.22 s later than with Gossipsub-Plus at today's sizes [0.14, 0.31], and 0.19 s later with many large votes [0.13, 0.26].

The `IDONTWANT`s for small messages save 0.6 MB of the 5.1. Not all of them were read. go-libp2p-pubsub reads at most ten IDs in one RPC, and at most about 12 % of the IDs came after the tenth. In the PQ-Orbit slot with push-pull for every message it was at most 8 %. Both are upper bounds, because the logs count an entry with several IDs once. It also ignores the `IDONTWANT`s of a peer that has sent 1,000 RPCs with them in a heartbeat, and that happened to 50,000 to 75,000 RPCs in a run. A router could split its IDs over more RPCs, but then it reaches the second limit sooner. We tried neither that nor other limits.

<!-- table every -->
| Load | Figure | PushPull for block and payload | PushPull for every message | Difference |
| --- | --- | --- | --- | --- |
| Many large votes | Received, all home nodes, MB | 59.2 | 12.9 | −46.3 [−47.3, −45.3] |
| Many large votes | Block p99, all nodes not cut off, s | 3.94 | 2.67 | −1.26 [−3.04, +0.51] |
| Many large votes | Payload p99, the same nodes, s | 3.71 | 2.29 | −1.42 [−1.77, −1.07] |
| Many large votes | Block p99, cut-off VPS nodes, s | 3.20 | 2.49 | −0.70 [−1.33, −0.07] |
| Many large votes | Payload p99, cut-off VPS nodes, s | 2.27 | 2.45 | +0.18 [−0.05, +0.41] |
| Today's sizes, no `IDONTWANT` below 1 KiB | Received, all home nodes, MB | 11.7 | 7.2 | −4.5 [−4.6, −4.4] |
| Today's sizes, no `IDONTWANT` below 1 KiB | Block p99, all nodes not cut off, s | 0.44 | 0.44 | −0.00 [−0.03, +0.03] |
| Today's sizes, no `IDONTWANT` below 1 KiB | Payload p99, the same nodes, s | 1.27 | 1.28 | +0.02 [−0.05, +0.08] |
| Today's sizes, no `IDONTWANT` below 1 KiB | Block p99, cut-off VPS nodes, s | 0.80 | 0.81 | +0.00 [−0.04, +0.05] |
| Today's sizes, no `IDONTWANT` below 1 KiB | Payload p99, cut-off VPS nodes, s | 1.61 | 1.57 | −0.04 [−0.19, +0.12] |
<!-- end every -->

<!-- table idontwant -->
| Load | Figure | PushPull for block and payload | PushPull for every message | Difference |
| --- | --- | --- | --- | --- |
| Today's sizes | Received, all home nodes, MB | 11.7 | 6.6 | −5.1 [−5.2, −5.0] |
| Today's sizes | Block p99, all nodes not cut off, s | 0.44 | 0.45 | +0.01 [−0.03, +0.05] |
| Today's sizes | Payload p99, the same nodes, s | 1.30 | 1.29 | −0.00 [−0.13, +0.12] |
| Today's sizes | Block p99, cut-off VPS nodes, s | 0.82 | 0.83 | +0.01 [−0.04, +0.06] |
| Today's sizes | Payload p99, cut-off VPS nodes, s | 1.55 | 1.59 | +0.04 [−0.06, +0.14] |
<!-- end idontwant -->

**In these loads, routers reached the limit of 512.** They then pushed in place of an announcement: 5.0 to 5.4 million times in a run at today's sizes, and 8.7 to 9.8 million times with many large votes. A run has 1,000 nodes and four slots. A higher limit might save more bytes there. We didn't try one.

### The request window with silent peers at today's sizes

With Gossipsub-Plus at today's sizes, no difference shows between the two windows as long as every peer answers. We ran them again with one node in ten silent.

**With silent peers, 800 ms costs the cut-off nodes much time there.** The cut-off VPS nodes have the block 0.91 s later than with 200 ms [0.75, 1.07], and the payload 0.64 s later [0.40, 0.88]. Nothing else shows: for the bytes that a home node receives the difference is −0.1 MB [−0.2, +0.0], and for the nodes that aren't cut off both p99 times stay within 0.02 s. With 200 ms, the home nodes repeat more requests, but no more bytes show. So the constant has to fit the load: 200 ms here, and 800 ms where large messages fill the home downlinks.

<!-- table silentwindow -->
| Load | Figure | Gossipsub-Plus, 200 ms | Gossipsub-Plus, 800 ms | Difference |
| --- | --- | --- | --- | --- |
| Today's sizes, silent peers | Received, all home nodes, MB | 13.3 | 13.2 | −0.1 [−0.2, +0.0] |
| Today's sizes, silent peers | Block p99, all nodes not cut off, s | 0.20 | 0.20 | −0.00 [−0.02, +0.01] |
| Today's sizes, silent peers | Payload p99, the same nodes, s | 0.78 | 0.78 | +0.00 [−0.01, +0.01] |
| Today's sizes, silent peers | Block p99, cut-off VPS nodes, s | 0.88 | 1.79 | +0.91 [+0.75, +1.07] |
| Today's sizes, silent peers | Payload p99, cut-off VPS nodes, s | 1.42 | 2.07 | +0.64 [+0.40, +0.88] |
<!-- end silentwindow -->

**With push-pull, 800 ms delays other nodes too.** We ran the same comparison with push-pull for every message. With one node in ten silent, the cut-off VPS nodes have the block 0.63 s later with 800 ms than with 200 ms [0.52, 0.74], and the payload 0.67 s later [0.36, 0.99]. For the nodes that aren't cut off, the p99 is 0.59 s longer for the block [0.56, 0.63] and 0.78 s longer for the payload [0.66, 0.90]. When every peer answers, the block's p99 differs by 0.03 s at most in each class. The payload's is still longer with 800 ms, by 0.17 s at home nodes [0.06, 0.27] and by 0.09 s at VPS nodes [0.01, 0.18]. With 200 ms a home node receives 0.3 MB more, with and without silent peers. So the window at today's sizes is 200 ms for push-pull too.

<!-- table pullwindow -->
| Load | Figure | Push-pull, 200 ms | Push-pull, 800 ms | Difference |
| --- | --- | --- | --- | --- |
| Today's sizes | Received, all home nodes, MB | 6.9 | 6.6 | −0.3 [−0.4, −0.3] |
| Today's sizes | Block p99, all nodes not cut off, s | 0.45 | 0.44 | −0.01 [−0.04, +0.03] |
| Today's sizes | Payload p99, the same nodes, s | 1.20 | 1.34 | +0.14 [−0.02, +0.30] |
| Today's sizes | Block p99, cut-off VPS nodes, s | 0.81 | 0.82 | +0.01 [−0.04, +0.06] |
| Today's sizes | Payload p99, cut-off VPS nodes, s | 1.50 | 1.60 | +0.10 [−0.05, +0.25] |
| Today's sizes, silent peers | Received, all home nodes, MB | 6.8 | 6.5 | −0.3 [−0.4, −0.2] |
| Today's sizes, silent peers | Block p99, all nodes not cut off, s | 0.61 | 1.21 | +0.59 [+0.56, +0.63] |
| Today's sizes, silent peers | Payload p99, the same nodes, s | 1.27 | 2.05 | +0.78 [+0.66, +0.90] |
| Today's sizes, silent peers | Block p99, cut-off VPS nodes, s | 0.96 | 1.59 | +0.63 [+0.52, +0.74] |
| Today's sizes, silent peers | Payload p99, cut-off VPS nodes, s | 1.59 | 2.27 | +0.67 [+0.36, +0.99] |
<!-- end pullwindow -->

### The measured window in the two other loads

We also ran the measured window in both loads, on the same six seeds as the constants.

**With many large votes, push-pull for every message costs more bytes with it.** A home node receives 2.7 MB more than with 800 ms [2.2, 3.1]. Over all nodes that aren't cut off, the payload's p99 is 0.73 s later on average, but six seeds don't settle whether it is later at all [−0.07, +1.52].

**Gossipsub-Plus saves bytes with it there, but fewer votes arrive.** A home node receives 2.9 MB less than with 800 ms [2.0, 3.8], and none of the four p99 times is worse, with a margin of 0.25 s. By the end of the slot, the home nodes that aren't cut off have 95.7 % of the votes in the aggregates that were sent, against 98.2 % with 800 ms. (A slot's aggregates hold up to 31,248 votes, 1,953 for each of 16 committees.) The share is lower in all six seeds. We had set no rule for this figure before the runs. But the simulator in which we first built them shows the same, on twelve seeds that include these six: 65.7 in place of 68.9 MB, and 96.1 in place of 98.1 % of the votes.

<!-- table measuredloads -->
| Many large votes | Figure | 800 ms | Measured | Difference |
| --- | --- | --- | --- | --- |
| Gossipsub-Plus | Received, all home nodes, MB | 68.4 | 65.5 | −2.9 [−3.8, −2.0] |
| Gossipsub-Plus | Block p99, all nodes not cut off, s | 3.16 | 2.84 | −0.32 [−0.51, −0.13] |
| Gossipsub-Plus | Payload p99, the same nodes, s | 4.59 | 4.27 | −0.32 [−0.66, +0.02] |
| Gossipsub-Plus | Block p99, cut-off VPS nodes, s | 2.86 | 2.61 | −0.26 [−0.54, +0.02] |
| Gossipsub-Plus | Payload p99, cut-off VPS nodes, s | 2.26 | 2.13 | −0.13 [−0.35, +0.10] |
| Gossipsub-Plus | Votes in aggregates that home nodes not cut off have by 12 s, % | 98.2 | 95.7 | −2.5 [−3.9, −1.1] |
| PushPull for every message | Received, all home nodes, MB | 12.9 | 15.6 | +2.7 [+2.2, +3.1] |
| PushPull for every message | Block p99, all nodes not cut off, s | 2.67 | 2.64 | −0.03 [−2.21, +2.15] |
| PushPull for every message | Payload p99, the same nodes, s | 2.29 | 3.01 | +0.73 [−0.07, +1.52] |
| PushPull for every message | Block p99, cut-off VPS nodes, s | 2.49 | 2.44 | −0.05 [−0.81, +0.71] |
| PushPull for every message | Payload p99, cut-off VPS nodes, s | 2.45 | 2.13 | −0.32 [−0.52, −0.12] |
| PushPull for every message | Votes in aggregates that home nodes not cut off have by 12 s, % | 100.0 | 99.9 | −0.1 [−0.2, −0.0] |
<!-- end measuredloads -->

**At today's sizes it is no worse than a constant, as long as every peer answers.** We compared it with 200 ms for Gossipsub-Plus and with 800 ms for push-pull for every message, without `IDONTWANT` below 1 KiB. The margins are 1 MB and 0.25 s.

**With silent peers at today's sizes, the times at the cut-off VPS nodes lie between those with the two constants.** With Gossipsub-Plus, the block's p99 there is 1.44 s on average, against 0.88 s with 200 ms and 1.79 s with 800 ms. The payload's is 1.85 s, against 1.42 and 2.07 s. The difference to 200 ms is 0.56 s for the block [0.01, 1.10] and 0.43 s for the payload [0.06, 0.79], so six seeds don't settle whether it is more than 0.25 s. Nor do they settle whether the times are shorter than with 800 ms.

These runs were made hours after those with the constants. In another comparison, two sets of runs with the same settings, made at different times, were 0.21 to 0.24 s apart in the block's p99 at nodes with links of 200/100 Mbps or less. So a difference of that size in the times above may not come from the window.

## Differences from Anton Nashatyrev's simulations

Anton Nashatyrev published [27 simulations of the PQ-Orbit block](https://nashatyrev.github.io/jvm-libp2p/pq-orbit/) on 23 December 2026, on jvm-libp2p. They ask another question than ours: how should the *block* travel? Whole, in parts, or rebuilt
from the votes that a node already has? We ask what the two gossipsub levels change for the *whole slot*. The two studies complement each other. A block sent in parts would also travel over one of
these routers.

Anton's runs aren't all of one kind. A node has eight or four mesh peers, and four improvements to gossipsub are on or off. Runs without them exist only with four mesh peers. With them, a node asks one announcer at a time, and the next one after
200 ms. It leaves a peer out for 30 s if that peer hasn't answered after 400 ms. Where a block travels in parts, a node asks three peers for each missing part. We compare our results with the run that is nearest to ours: the whole block, one slot
of votes, eight mesh peers and the improvements.

**What is alike in that run:** 1,000 nodes in the same five link classes, eight mesh peers, 256 votes per slot, 128 columns, and requests to one peer at a time.

**What differs:**

| | Anton's | Ours |
|---|---|---|
| Connections per node (peer count) | 200 for operators, 100 for the others | 100 |
| One-way latency | 146 ms on average | 55 ms; 146 ms in one situation |
| Block | 518 KiB; also with two and three slots of votes | 587,029 B; 2,326,324 B after missed slots |
| Votes | 2,048 B, all at 3 s | 2,408 B, when the voter has the block, at 3 s at the latest |
| Voters | operators and VPS nodes | operators, and some from every class |
| Payload | 64 messages of 16 KiB on 64 topics | one message of 1 MiB |
| Payload votes | none | 32 |
| Cost of checking a vote | none | 32 µs |
| Votes held until the block arrives | no | yes |
| `IDONTWANT` | for messages from 16 KiB on, so never for a vote | from 1 KiB on |
| Request window | 200 ms; a peer that hasn't answered after 400 ms gets no request for 30 s | 200 ms, 800 ms and measured |
| Silent peers, cut-off nodes | none | one node in ten each, in the situations that have them |
| Runs | one per setting; the second of two slots is read | six seeds; three slots are read |

Two of these differences matter most for reading the results side by side:

- **A window of 200 ms is shorter than the mean round trip in Anton's network,** 292 ms. An answer that is still on its way can then bring a second request, if another peer has announced the message. In our
  network the mean round trip is 110 ms. We don't know how many requests expire in Anton's runs.
- **The payload as one message** has to arrive whole before a node can pass it on. In 64 parts, each part moves on as soon as it arrives.

**Anton's setup in our simulator.** We also ran Anton's sizes, voters, latencies and request rules in our simulator, as closely as we could. The payload's figure is over its 64 parts, each taken as a message of its own:

<!-- table anton -->
| Second slot, home nodes | Received per slot, mean | Block p99 | Payload chunk p99, from release |
|---|---|---|---|
| Anton's simulator, one run | 24.2 MB | 3.54 s | 1.71 s |
| Ours, Anton's request rules, three seeds | 28.7 MB (28.2 to 29.1) | 4.11 s (4.00 to 4.22) | 1.62 s (1.56 to 1.69) |
| Ours, Gossipsub-Plus with 800 ms, three seeds | 24.9 MB (24.7 to 25.1) | 3.97 s (3.53 to 4.36) | 1.60 s (1.48 to 1.69) |
<!-- end anton -->

Some differences remain in these runs. Anton's operators have 200 peers. Anton draws the senders of block, payload and columns separately, and we use one operator for all three. Anton's nodes announce a
message to each peer once, drop queued copies when an `IDONTWANT` arrives, and take turns between the messages of a batch. The graph, the distribution of the latencies and the model of the
transport differ too. No run isolates any of these, so we can't say which one causes how much of the gap.

**What only Anton's simulations show:** the block in parts, the block rebuilt from votes that the node has, and four mesh peers in place of eight.

**What only ours show:** Gossipsub-PushPull, the comparison of request windows, silent peers, nodes that nobody pushes to, votes that depend on the block, and the spread over seeds.

## Check on a second simulator

We ran three of the six seeds of every situation of the PQ-Orbit slot on a second simulator too, and all three seeds of Anton's setup, the one in which we first built these runs. For each seed, both draw the same network, the same senders and the same silent and cut-off nodes.

| | Second simulator | Wavetank |
|---|---|---|
| Slot, network and measurements | built into Prysm's test code | written separately |
| Simulated links | simnet with our changes | the same code |
| Router | go-libp2p-pubsub 0.17.0 with the changes for the two levels | 0.19.0 with the same changes, ported |
| Connections | go-libp2p 0.48.0, quic-go 0.59.0 | go-libp2p 0.51.0, quic-go 0.64.1 |

- **The router's two releases handle messages alike.** What 0.19 adds is a tracing hook, which Wavetank uses only to count bytes, and a query for partial messages, which we don't use.
- **The port also corrects three cases that no run has:** a peer that disconnects, a push to peers outside the mesh, and an announcement from a peer that already has too many open.
- **The newer QUIC version sends differently in two ways.** While a connection is still speeding up, it paces its packets at twice the window per round trip, and the older version at 1.25 times. When it takes packets for lost and cuts its window, and all of them arrive after all, it takes the cut back. The older version keeps the cut.
- **The meshes differ.** The order of events isn't the same in the two simulators, so a node has other mesh peers. The second simulator also draws some choices of whom to ask next from a source that the run's seed doesn't fix.
- **One diagnostic counter means something else.** It gives the highest number of announcements that a peer received in a heartbeat. With Gossipsub-PushPull, the second simulator counts only the control messages that carry an `IHAVE` there, and Wavetank counts all of them. We don't compare it. The limit on announcements itself follows the same rule in both.

We set the margins before we read any result: 10 % or 0.5 MB for bytes, 0.4 s or 15 % for the p99 times, 5 percentage points for a share of deliveries, and the same sign for a difference between two variants, unless the interval of either simulator includes zero.

**Of the 347 figures that we compared, 340 lie within these margins.** The numbers and sizes of the messages, the voters and the pairs of nodes that count are equal in both simulators for every seed.

**One of the other seven is a p99 time:** the payload's in the typical situation, with Gossipsub-PushPull for block and payload. It was 3.22 s on the second simulator and 3.88 s on Wavetank, and the margin allows 0.48 s. We repeated six pairs of seed and situation, typical and with silent peers, three times on each simulator. Over all of them the two differ by −0.02 s, with a 99 % interval from −0.38 to +0.34 s, and the margin for the repeats was 0.58 s. The first gap is no larger than what repeated runs of one seed can differ by.

**The other six are shares of deliveries by a fixed time.** Five belong to the home proposer: the block by 3 s with three variants, the votes with one, and the columns with plain gossipsub. The sixth is the block by 3 s after missed slots. We first repeated these runs on the same seeds, with a rule for how much chance may explain. Two of the six failed that rule. For the votes with a home proposer, Wavetank had 5.3 points more in the repeats, with a 99 % interval from 0.4 to 10.2. For the block after missed slots, the first runs were 9.6 points apart, and chance allows 9.4. In both cases the repeats pointed the other way than the first runs, but a smaller steady difference remained possible. So we ran both again on twelve new seeds, twice on each simulator, with the test fixed beforehand: the 90 % interval of the difference has to stay within 5 points.

| Home nodes, Gossipsub-PushPull for every message | Second simulator | Wavetank | Difference, 90 % interval | |
|---|---|---|---|---|
| Home proposer, votes by 5 s | 92.9 % | 92.7 % | −0.2 points [−2.5, +2.1] | agrees |
| Missed slots, block by 3 s | 80.9 % | 82.1 % | +1.3 points [−4.7, +7.2] | undecided |

**The second figure stays undecided.** Many home nodes get the large block at about 3 s, so a small shift in time moves many of them across the limit. From seed to seed, the difference ran from −18 to +22 points. The block's p99 time in the same runs differs by only +0.03 s [−0.17, +0.23]. For this reason no conclusion in this document rests on such a share alone.

**Two small differences remain** in the runs on the new seeds. All intervals for these runs, also those of times and bytes, are 90 % intervals. With a home proposer, a home node on Wavetank receives 0.06 MB less [0.01, 0.10], of 4.80 MB, and the payload's p99 is 0.11 s sooner [0.02, 0.20]. Both are far inside the margins.

## Limits

- **No attacker.** The only misbehaviour we simulate is that nodes leave all or half of the IDs requested from them unanswered.
- **No peer scores in the simulations.** The simulated routers don't score their peers. The Prysm nodes on the devnet did. Gossipsub's score can punish a mesh peer that delivers too few messages (`P₃`). A copy counts there if it is the first or arrives shortly after it, whether it was pushed or requested. An announcement doesn't count. With push-pull most mesh peers only announce, so a network that uses `P₃` has to check it first.
- **One implementation.** All runs use a modified go-libp2p-pubsub. Other routers differ in details that the specification leaves open.
- **Who runs the validators is an assumption.** With more votes from home nodes, their uplinks would carry more.
- **Simulated links have fair queues, and a node passes on a block or a payload the moment it has it.** Without these simplifications the savings in traffic hold, and the gains in time get smaller ([One queue on a link, and nodes that wait](#one-queue-on-a-link-and-nodes-that-wait)). We checked that only for the PQ-Orbit slot with a 10 Gbps proposer, on three networks.
- **No blobs beyond the 128 columns, no bids and no proposer preferences** are sent.
- **The large block after missed slots is a test of size.** The specification also limits how many such signatures a block may take, so a real block could be smaller.
- **The simulated router differs from the specifications:**
  - It can request a message from the same peer again without a limit.
  - It starts a request's window without checking that its send queue took the request.
  - It sends each repeated request in an RPC of its own.
  - It drops the offers for a message as soon as a copy arrives, so it doesn't request a message again if it loses the copy before validation.
  - It removes offers older than 30 s at its heartbeat, so it can still use one for up to a heartbeat longer.
  - It sends no `IDONTWANT` for messages below 1 KiB, unless we say otherwise. That matters only for push-pull for every message at today's sizes.
  - It chooses the peers that it pushes to by a hash of its own ID, the peer's ID and the message's ID. That spreads the pushes as a random choice would, but we didn't compare the two.
- **Parking.** On Wavetank, the simulator's separate parking timer is 1 ms with our request rules, so it has next to no effect, and 30 s with Anton's. Except in the comparison of whom to ask next, a router with our rules also prefers peers that haven't failed since their last answer, among those that it hasn't asked for the message yet.

## Reproducing the runs

The simulator is [Wavetank](https://github.com/cskiraly/wavetank-simulator) v0.9.0. Its folder `scenarios/pq-orbit/` has one file for each protocol, with every setting of the typical situation:

    git clone --branch v0.9.0 https://github.com/cskiraly/wavetank-simulator && cd wavetank-simulator
    go run ./cmd/wavetank run scenarios/pq-orbit/plus.toml > plus.log
    go run ./cmd/wavetank run -set segment_seed=2048 -set smsg_silent_pct=10 scenarios/pq-orbit/plus.toml > plus-silent.log

The section "PQ-Orbit's slot" of `docs/scenarios.md` there lists what to set for the other variants and situations of that slot. For the other loads, the other numbers of pushes, the runs on the publisher's wait, those with twelve slots and those with larger payloads, take the settings from the first line of a run's log. A run of the PQ-Orbit slot took 2 to 12 minutes on 20 to 48 threads and up to 84 GiB of memory, so it needs a server. With many large votes the longest took 31 minutes, and with twelve slots 22. With larger payloads it took up to 11 minutes, and with 4.05 MB up to 167 GiB for plain gossipsub and 80 GiB for the two levels.

A seed fixes the network and the planned senders. It doesn't fix the order in which the simulator handles events at the same moment, so two runs of one seed differ a little in times and bytes. What arrives when can also change which block a vote is for, and which aggregates are sent. With Gossipsub-PushPull for block and payload, we ran six pairs of seed and situation three times each. Within one seed, the standard deviation is 0.14 MB for the bytes that a home node receives in a slot, 0.27 s for the time by which 99 % of the home nodes have the block, and 0.38 s for the same time of the payload.

**The logs** of the Wavetank runs behind the tables, apart from the check on a second simulator, and the script that computes the tables from them, are in the folder `gossipsub-levels/` of [eth-networking-studies](https://github.com/cskiraly/eth-networking-studies), tag `gossipsub-levels-8`.

**The version that ran.** Most runs used a development version of Wavetank from just before v0.6.0, with the go-libp2p-pubsub fork at commit e0f8bf0. The runs of "When only some nodes follow Gossipsub-Plus" used v0.6.0's code and the fork's commit that it names, 8fec240. v0.6.0 has three more changes than the development version, and no figure here depends on them:

- *What happens to a payload that waits for a block* when the block arrives at the very end of the slot is now settled, and a cell without a block in some slots can use that rule. No simulation combines missed slots with a payload that waits.
- *The offers of a peer that disconnects* are dropped also when the request rules are off. All our variants of the two levels have the request rules on, and no node leaves the network.
- *Networks where only some nodes follow the rules* can run. The setting is off by default.

Eight small simulations on both of these versions agreed on all 1,114 settings and counts that we compared. We left out the aggregates that depend on what has arrived.

The runs with twelve slots used a development version from just before v0.7.0, with the fork's commit 8d9da60, which v0.7.0 names. v0.7.0 adds to v0.6.0 the two other ways to choose the next peer, a window for each topic, and nodes that leave some requests unanswered. All three are off by default.

The runs of "When nodes say whether they want pushes" used a development version from just before v0.8.0, with the fork's commit 69b708e, which v0.8.0 names. v0.8.0 adds to v0.7.0 the settings for these runs, `SMSG_PP_WANT`, `SMSG_PP_WANT_ALL` and `SMSG_PP_OTHERS`. All three are off by default.

The runs of push-pull with two request windows at today's sizes used v0.8.0.

The runs of "When push-pull comes in step by step" used two development versions from just before v0.9.0. Those of "Only the nodes with push-pull say the flag" ran with the fork's commit 1f41c12, and all others with af5a2d9, which v0.9.0 names. v0.9.0 adds to v0.8.0 the settings for these runs, `SMSG_PP_EXTENSION`, `SMSG_PP_SAY`, `SMSG_ADOPT_OTHERS` and `SMSG_PP_LIMIT_COUNTS`, all off by default. Between the two commits, the fork also corrected what a router does when a peer reconnects with a newer version of gossipsub. In these runs no peer does.

The runs of "Larger payloads" used the version with af5a2d9, too. To repeat them, set the payload's `bytes=` in `SMSG_BG`, the window in `SEGMENT_IWANT_DISCIPLINE_MS`, and twice the window in `SEGMENT_IHAVE_PARK_PROMISE_MS`.

The 24 runs of "With silent peers and longer latencies" used a version that isn't public. It adds two settings to v0.9.0 and to the fork, for an experiment that isn't in this document. Both settings are off in these runs. We read all that the version adds: with the settings off, the router takes none of the new steps, so the rules and the messages are those of v0.9.0. We also repeated three of the runs on v0.9.0 itself, on another server: push-pull with longer latencies, where all peers answer (`sizesagain.tar.xz`). On average 74.6 home nodes have the payload in time in place of 74.2, and 35 to 89 in a single slot in place of 37 to 96. The payload's p99 is 7.45 s in place of 7.67 s. With this spread, three seeds wouldn't show a difference of up to about 30 home nodes, so what we read in the code says more than the repeat.

The 45 runs of "One queue on a link, and nodes that wait" used v0.9.0 with one addition, the setting `SMSG_HOLD_MS` for the waits. No release has it yet, so the folder with the logs has the change as `hold.patch`. For one queue on each link, set `SEGMENT_FLOW_BUCKETS=1`, which v0.9.0 has. Nine of these runs have neither, as a check against the earlier runs.

**A minimal version of the rules.** The fork's branch [`gossipsub-plus`](https://github.com/cskiraly/go-libp2p-pubsub/commits/gossipsub-plus) has Gossipsub-Plus in eight patches on go-libp2p-pubsub's master, and [`gossipsub-pushpull`](https://github.com/cskiraly/go-libp2p-pubsub/commits/gossipsub-pushpull) adds Gossipsub-PushPull in five more. We wrote them after the simulations, to show what the two proposals take. No simulation here ran them. They leave out the measured request window, the preference for the peer expected to answer soonest, and the choice of who gets pushes.

### All six seeds

The differences behind the main claims, seed by seed:

<!-- table seeds -->
| Situation | Comparison | Figure | Six seeds |
|---|---|---|---|
| Nobody cut off | Gossipsub-Plus less plain gossipsub | Received, MB | −48.5 −49.1 −48.7 −48.8 −47.6 −48.9 |
| Nobody cut off | Gossipsub-Plus less plain gossipsub | Block p99, s | −3.66 −3.74 −3.50 −3.96 −3.72 −4.07 |
| Nobody cut off | Gossipsub-Plus less plain gossipsub | Payload p99, s | −6.63 −6.85 −6.69 −6.89 −6.93 −6.80 |
| Typical | Gossipsub-Plus less plain gossipsub | Received, MB | −49.4 −49.8 −49.9 −49.0 −50.0 −49.7 |
| Typical | Gossipsub-Plus less plain gossipsub | Block p99, s | −3.93 −3.85 −3.61 −3.79 −3.83 −3.89 |
| Typical | Gossipsub-Plus less plain gossipsub | Payload p99, s | −7.04 −6.94 −6.39 −6.94 −7.03 −6.82 |
| Nobody cut off | PushPull for block and payload less Gossipsub-Plus | Received, MB | −14.8 −14.5 −15.1 −14.5 −15.9 −14.8 |
| Nobody cut off | PushPull for block and payload less Gossipsub-Plus | Block p99, s | +0.26 +0.30 +0.19 +0.23 +0.71 +0.68 |
| Nobody cut off | PushPull for block and payload less Gossipsub-Plus | Payload p99, s | −0.25 +0.30 −0.20 +0.10 +0.34 +0.21 |
| Typical | PushPull for block and payload less Gossipsub-Plus | Received, MB | −14.7 −14.6 −14.4 −15.0 −14.1 −14.5 |
| Typical | PushPull for block and payload less Gossipsub-Plus | Block p99, s | +0.48 +0.21 +1.13 +0.34 +0.47 +0.45 |
| Typical | PushPull for block and payload less Gossipsub-Plus | Payload p99, s | +0.35 −0.06 +0.13 +0.79 +0.16 −0.25 |
| Typical | PushPull for every message less PushPull for block and payload | Received, MB | −5.6 −5.7 −5.7 −5.7 −5.8 −5.8 |
| Typical | PushPull for every message less PushPull for block and payload | Block p99, s | −0.96 −0.47 −1.61 −0.76 −0.41 −0.74 |
| Typical | PushPull for every message less PushPull for block and payload | Payload p99, s | −0.95 −1.24 −1.87 −1.31 −0.71 −0.69 |
| Typical | PushPull for every message less PushPull for block and payload | Block in time, home nodes, points | +1.5 +2.6 +1.5 +2.2 +1.1 +1.1 |
| Typical | PushPull for every message less PushPull for block and payload | Payload in time, home nodes, points | +0.0 +0.4 +0.0 +0.0 +0.0 +0.0 |
| Typical | PushPull for every message less PushPull for block and payload | Columns in time, home nodes, points | +0.0 +0.0 +0.0 +0.0 +0.0 +0.0 |
| Typical | PushPull for every message less PushPull for block and payload | Votes in time, home nodes, points | +0.4 +0.0 +0.0 +0.1 +0.0 +0.0 |
| Typical | PushPull for every message less PushPull for block and payload | Payload votes in time, home nodes, points | +0.0 +0.0 +0.0 +0.0 +0.0 +0.0 |
| Typical | PushPull for every message less PushPull for block and payload | Block in time, cut-off nodes, points | +0.0 +0.0 +0.0 +0.3 +0.0 +0.0 |
| Typical | PushPull for every message less PushPull for block and payload | Payload in time, cut-off nodes, points | +0.0 +0.0 +0.0 +0.0 +0.0 +0.0 |
| Typical | PushPull for every message less PushPull for block and payload | Columns in time, cut-off nodes, points | +0.1 +0.0 −0.2 −0.2 −0.1 +0.0 |
| Typical | PushPull for every message less PushPull for block and payload | Votes in time, cut-off nodes, points | +0.4 +0.0 +0.0 +0.1 +0.0 +0.0 |
| Typical | PushPull for every message less PushPull for block and payload | Payload votes in time, cut-off nodes, points | +0.0 +0.0 +0.0 +0.0 +0.0 +0.0 |
| Silent peers | PushPull for every message less PushPull for block and payload | Received, MB | −5.6 −5.8 −5.5 −5.8 −6.1 −5.7 |
| Silent peers | PushPull for every message less PushPull for block and payload | Block p99, s | −0.61 −0.71 −0.73 −1.01 −0.79 −0.32 |
| Silent peers | PushPull for every message less PushPull for block and payload | Payload p99, s | −2.00 −1.18 −0.90 −0.67 −1.11 −1.05 |
| Silent peers | PushPull for every message less PushPull for block and payload | Block in time, home nodes, points | +5.2 +3.7 +2.2 +2.6 +1.5 +1.5 |
| Silent peers | PushPull for every message less PushPull for block and payload | Payload in time, home nodes, points | +0.4 +0.0 +0.0 +0.0 +0.0 +0.0 |
| Silent peers | PushPull for every message less PushPull for block and payload | Columns in time, home nodes, points | +0.0 +0.0 +0.0 +0.0 +0.0 +0.0 |
| Silent peers | PushPull for every message less PushPull for block and payload | Votes in time, home nodes, points | +0.4 −0.1 +0.1 +0.7 −0.4 +0.7 |
| Silent peers | PushPull for every message less PushPull for block and payload | Payload votes in time, home nodes, points | +0.0 +0.0 +0.0 +0.0 +0.0 +0.0 |
| Silent peers | PushPull for every message less PushPull for block and payload | Block in time, cut-off nodes, points | −0.7 +0.0 +0.0 −1.3 +1.0 +0.3 |
| Silent peers | PushPull for every message less PushPull for block and payload | Payload in time, cut-off nodes, points | +0.0 +0.0 +0.0 +0.0 +0.0 +0.0 |
| Silent peers | PushPull for every message less PushPull for block and payload | Columns in time, cut-off nodes, points | +0.1 +0.0 −0.1 +0.1 +0.0 +0.0 |
| Silent peers | PushPull for every message less PushPull for block and payload | Votes in time, cut-off nodes, points | +0.4 −0.1 +0.1 +0.6 −0.4 +0.6 |
| Silent peers | PushPull for every message less PushPull for block and payload | Payload votes in time, cut-off nodes, points | +0.0 +0.0 +0.0 +0.0 +0.0 +0.0 |
| Typical | PushPull for every message less PushPull for every message, limit 10 | Received, MB | −3.0 −2.9 −2.9 −3.0 −2.9 −3.0 |
| Typical | PushPull for every message less PushPull for every message, limit 10 | Votes in time, home nodes, points | +0.0 +0.0 +0.0 +0.0 +0.0 +0.0 |
| Nobody cut off | PushPull for every message less Gossipsub-Plus | Received, MB | −21.3 −21.2 −21.4 −20.9 −22.2 −21.4 |
| Nobody cut off | PushPull for every message less Gossipsub-Plus | Block p99, s | −0.71 −0.24 −0.72 −0.27 −0.32 −0.45 |
| Nobody cut off | PushPull for every message less Gossipsub-Plus | Payload p99, s | −1.35 −0.52 −1.14 −1.33 −1.02 −1.32 |
| Typical | PushPull for every message less Gossipsub-Plus | Received, MB | −20.3 −20.3 −20.1 −20.7 −19.9 −20.2 |
| Typical | PushPull for every message less Gossipsub-Plus | Block p99, s | −0.47 −0.25 −0.48 −0.43 +0.06 −0.30 |
| Typical | PushPull for every message less Gossipsub-Plus | Payload p99, s | −0.60 −1.30 −1.74 −0.52 −0.55 −0.94 |
| Typical | PushPull for every message less half of PushPull for every message, limit 10 | Votes, MB | −0.76 −0.73 −0.70 −0.72 −0.71 −0.71 |
<!-- end seeds -->
