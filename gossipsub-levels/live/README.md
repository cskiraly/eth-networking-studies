# Gossipsub-Plus on a live devnet: data

What two nodes with Gossipsub-Plus and two with plain gossipsub received and requested on orb-devnet-1 on 29 December 2026, during three separate hours, and the simulations of the same nodes. The results are in the section [On a live devnet](../RESULTS.md#on-a-live-devnet) of `RESULTS.md`.

| File | What it holds |
|---|---|
| `periods.csv` | the periods that count: hour, machine, node, rules (`plain` or `plus`), link (Mbps down/up, or `none` for no limit), first and last slot, and means over all messages, votes included: Mbps down and up on the node's link, MB of gossip messages received a minute, message IDs requested a minute, and the processor time as a share of one core |
| `messages.csv` | every block on the chain in these slots and every execution payload that reached one of the nodes: number, hour, kind, slot, and its size in bytes |
| `events.csv.xz` | what the four nodes saw of these messages: each copy that arrived, each request (IWANT) that the node sent and, from the second hour on, each announcement (IHAVE) that it received, with the time in ms after the start of the message's slot and the peer. The rows of a node are in the order of the events |
| `live.py`, `live.txt` | the reader, and what it prints |
| `simulated.py`, `simulated.txt` | the comparison of the hours with the simulation, and what it prints |
| `prysm.patch` | the four commits on Prysm's branch `orb-devnet-1` (dd5846afe0) that the nodes ran: a flag for the rules, counters, and the logs of arrivals, requests and announcements |
| `sim/` | the simulation: `slow_node_test.go`, `build.sh`, which builds it with `simnet-fifo.patch`, and `box.sh`, which runs a list of runs |
| `sim.tar.xz` | the simulation's output, one file a run |

    python3 live.py
    tar xf sim.tar.xz && python3 simulated.py

`prysm.patch` changes [Prysm](https://github.com/OffchainLabs/prysm), which is under the GPL-3.0 license. `simnet-fifo.patch` changes [simnet](https://github.com/marcopolo/simnet) by Marco Munizaga, which is under a BSD license.

Peers appear as plain numbers, the same number for the same peer in all files. The devnet's other nodes belong to other people, so their peer IDs, addresses and client names aren't here, and neither are the raw logs they come from.
