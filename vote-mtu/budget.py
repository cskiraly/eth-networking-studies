"""The largest signature that lets one vote travel in one packet, or in two.

Run from the folder that holds it and mtu-budget.md (stdlib only):

    uv run --no-project python budget.py            # tables, margin 64 B
    uv run --no-project python budget.py --margin 0 --framing typical
    uv run --no-project python budget.py --sigma 1204 # one vote's layers

The signature size sigma is the free variable. For every vote type, transport and path the
script counts each layer's bytes as a function of sigma and solves for the largest sigma that
fits. The sources of every number are in mtu-budget.md (same directory), sections 3 to 7; the
values measured with a real library or a real QUIC connection are marked there as measured.
"""

from __future__ import annotations

import argparse
import math
from dataclasses import dataclass


def uvarint(n: int) -> int:
    """Bytes of an unsigned LEB128 varint (protobuf, libp2p length prefixes)."""
    return max(1, math.ceil(n.bit_length() / 7))


def qvarint(n: int) -> int:
    """Bytes of a QUIC variable-length integer (RFC 9000 section 16)."""
    return 1 if n < 2**6 else 2 if n < 2**14 else 4 if n < 2**30 else 8


def snappy_len(n: int) -> int:
    """Snappy block format, incompressible input: the uvarint length, one literal tag, the bytes.

    A literal of up to 60 bytes has a 1-byte tag, up to 256 bytes a 2-byte tag, up to 65,536 a
    3-byte tag. Real votes compress a little (measured: 5 to 44 B less for attestations, 1 to
    4 B more for the incompressible ones); the budget counts none of that gain.
    """
    tag = 1 if n <= 60 else 2 if n <= 256 else 3
    return uvarint(n) + tag + n


def gossipsub_len(data: int, topic: int) -> int:
    """One gossipsub RPC with one Message {data, topic}, after its uvarint length prefix.

    StrictNoSign: no from, seqno, signature or key (consensus-specs phase0 p2p-interface).
    RPC.publish is field 2, Message.data field 2, Message.topic field 4: one tag byte each.
    Checked against go-libp2p-pubsub's own marshaller (measure/encode).
    """
    msg = 1 + uvarint(data) + data + 1 + uvarint(topic) + topic
    rpc = 1 + uvarint(msg) + msg
    return uvarint(rpc) + rpc


def waggle_len(ssz: int) -> int:
    """One vote as go-waggle's attestation simulation frames it: uvarint length, then an
    ObjectPieces message with a 32-byte objectID and pieces = the vote data, a 4-byte vote id
    and the signature (SSZ, not compressed). The topic goes once, when the stream opens."""
    pieces = ssz + 4
    msg = 1 + uvarint(32) + 32 + 1 + uvarint(pieces) + pieces
    return uvarint(msg) + msg


IDONTWANT_RPC = 27  # measured: one IDONTWANT RPC for one 20-byte message id, with its length prefix
# A node sends IDONTWANT to its mesh peers before its copy of a message this large:
# go-libp2p-pubsub when the snappy data is >= 1,024 B (on publish and on forward), rust-libp2p when
# the Message's protobuf is > 1,000 B (on forward to peers on gossipsub 1.2; on publish only if
# configured). The script approximates both with one shortcut, data >= 1,000 B: the first sigma it
# counts IDONTWANT for is 851 for PQ-Gasper's attestation, against 875 in Go and 800 in Rust.
# IDONTWANT is a separate RPC: on TCP it pays its own yamux and Noise framing (go-yamux v5.0.1
# writes each frame alone, its write coalescing disabled at session.go's sendLoop).
IDONTWANT_THRESHOLD = 1000
IDONTWANT = True  # --no-idontwant drops it


@dataclass(frozen=True)
class Vote:
    key: str
    label: str
    fixed: int  # SSZ bytes other than the signature
    topic: int  # topic string length on the wire (worst subnet id)
    refs: tuple[int, ...]  # reference signature sizes


VOTES = [
    Vote("mainnet_att", "mainnet SingleAttestation (Electra, BLS)", 144, 47, (96,)),
    Vote("pq_att", "pq SingleAttestation (PQ-Gasper)", 144, 47, (2404, 1556)),
    Vote("pq_ptc", "pq PayloadAttestationMessage (PTC)", 50, 53, (2404, 1556)),
    Vote("dc_att", "EIP-8453 SingleAttestation (FG)", 105, 40, (2404, 1556)),
    Vote("dc_head", "EIP-8453 HeadVoteMessage", 49 + 1024, 35, (2404, 1556)),
    Vote("pqdc_head", "pq-dc HeadVoteMessage (bde2349e1e, no VRF proof)", 49, 35, (2404, 1556)),
    Vote("lean_att", "leanSpec SignedAttestation", 136, 49, (2536,)),  # Signature declares a fixed size: no offset
]


@dataclass(frozen=True)
class Framing:
    """Per-packet bytes of one transport inside its packet limit."""

    name: str
    header: int  # QUIC: short header + packet number + AEAD tag; TCP: 0 (outside the MSS)
    stream: int  # QUIC STREAM frame header; TCP: 0
    per_message: int  # TCP: yamux header + Noise length prefix and tag; QUIC: 0
    per_vote: int = 0  # bytes a vote may lose once: Tor's forced short cell (20 B) in the worst framing


QUICGO = {
    # 1 flags + 4 DCID (quic-go DefaultConnectionIDLength) + 2 PN + 16 tag; STREAM type 1 +
    # stream id 1 + offset 4 (16 KiB..1 GiB into the stream) + no length (last frame).
    "typical": Framing("quic-go", 1 + 4 + 2 + 16, 1 + 1 + 4 + 0, 0),
    # 8-byte DCID (what quinn uses), 4-byte PN, 2-byte stream id, 8-byte offset (past 1 GiB),
    # 2-byte length.
    "worst": Framing("quic-go", 1 + 8 + 4 + 16, 1 + 2 + 8 + 2, 0),
}
QUINN = {
    # quinn: 8-byte CIDs, a 1-byte PN while fewer than 128 packets are unacknowledged, the
    # length encoded whenever the frame does not fill the packet.
    "typical": Framing("quinn", 1 + 8 + 1 + 16, 1 + 1 + 4 + 2, 0),
    "worst": Framing("quinn", 1 + 8 + 4 + 16, 1 + 2 + 8 + 2, 0),
}
TCP = {"typical": Framing("tcp", 0, 0, 12 + 2 + 16), "worst": Framing("tcp", 0, 0, 12 + 2 + 16)}
# libp2p's TCP framing inside a Tor stream. C tor counts down 50 to 99 cells and, if no cell since the last reset
# carried enough padding, cuts the next one short by 4 + 16 = 20 B for randomness (relay.c lines 2239-2244,
# 2260-2276, 2293-2307); the worst framing assumes a vote's cells include one such cell.
TOR = {"typical": Framing("tor", 0, 0, 12 + 2 + 16, 0), "worst": Framing("tor", 0, 0, 12 + 2 + 16, 20)}
TOR_CELL = 514  # circuit id 4 + command 1 + body 509 (link protocol 4 and later)
TLS_RECORD = 5 + 1 + 16  # TLS 1.3 record: header, inner content type, AEAD tag


@dataclass(frozen=True)
class Path:
    key: str
    label: str
    framing: dict[str, Framing]
    limit: int  # bytes a packet can carry inside the framing: UDP payload for QUIC, MSS for TCP (and Tor)
    why: str
    cell_data: int = 0  # Tor: stream bytes a relay cell carries; 0 on the other paths


PATHS = [
    Path("qgo1500", "QUIC quic-go, 1500 path", QUICGO, 1441,
         "quic-go's MTU search settles at 1,441 B (measured) below its 1,452 cap"),
    Path("quinn1500", "QUIC quinn, 1500 path", QUINN, 1452, "quinn's MTU search reaches its 1,452 upper bound"),
    Path("tcp4", "TCP IPv4, 1500", TCP, 1448, "1500 - 20 IP - 20 TCP - 12 timestamps"),
    Path("tcp6", "TCP IPv6, 1500", TCP, 1428, "1500 - 40 IP - 20 TCP - 12 timestamps"),
    Path("qgo_pppoe6", "QUIC quic-go, PPPoE 1492 IPv6", QUICGO, 1441, "1492 - 48 = 1444 path limit; search ends at 1,441"),
    Path("qgo_wg4", "QUIC quic-go, WireGuard 1420 IPv4", QUICGO, 1392 - 21,
         "1420 - 28 = 1392 path limit, less up to 21 B the search stops short"),
    Path("q1280", "QUIC at the IPv6 minimum MTU 1280", QUINN, 1230,
         "1280 - 48 = 1232 path limit; quinn's search settles at 1,230 (1326, 1262 fail, 1230 passes, 1261 fails); "
         "quic-go pads its first datagram to 1,280 B of UDP payload, which cannot cross it"),
    Path("q1200", "QUIC's 1200 floor", QUINN, 1200, "every QUIC path must carry it; quinn's first size"),
    Path("tor", "TCP over Tor to the guard, IPv6 1500", TOR, 1428,
         "exit stream in v1 cells: 509 - 21 = 488 B of stream data in each 514-byte cell; TCP cuts the TLS stream "
         "at the guard link's MSS (1,428), so k packets carry the whole cells that fit in k x 1,428 B",
         cell_data=488),
]


def stream_room(path: Path, framing: Framing, packets: int) -> int:
    """Stream bytes (transport framing included) that the given number of packets carry from a packet boundary.
    On Tor, the cells that fit in packets x MSS bytes of TLS stream, with the worse of one TLS record for all of
    them (C tor writes a lone vote's cells with one SSL_write) and one record per cell (arti may flush each cell
    on its own), less the forced short cell in the worst framing."""
    if not path.cell_data:
        return packets * (path.limit - framing.header - framing.stream)
    tls = packets * path.limit
    cells = min((tls - TLS_RECORD) // TOR_CELL, tls // (TOR_CELL + TLS_RECORD))
    return cells * path.cell_data - framing.per_vote


def wire_len(vote: Vote, sigma: int, carrier: str, per_rpc: int = 0) -> int:
    """The vote's bytes on the stream: SSZ, then snappy and gossipsub, or Waggle's framing, with
    per_rpc bytes of transport framing for each RPC (TCP's yamux and Noise; 0 on QUIC). The
    IDONTWANT, when there is one, is a second RPC. Its bytes are packed with the vote's: the
    tables give packed-byte budgets, and an IDONTWANT sent in a packet of its own adds a packet."""
    ssz = vote.fixed + sigma
    if carrier == "waggle":
        return waggle_len(ssz) + per_rpc
    data = snappy_len(ssz)
    idw = IDONTWANT_RPC + per_rpc if IDONTWANT and data >= IDONTWANT_THRESHOLD else 0
    return idw + gossipsub_len(data, vote.topic) + per_rpc


def packets_needed(nbytes: int, path: Path, framing: Framing) -> int:
    """Packets for nbytes of stream data (transport framing included) from a packet boundary."""
    packets = 1
    while stream_room(path, framing, packets) < nbytes:
        packets += 1
    return packets


def max_sigma(vote: Vote, path: Path, framing: Framing, packets: int, margin: int, carrier: str) -> int:
    """Largest sigma whose vote, plus the margin, fits in the given number of packets."""
    room = stream_room(path, framing, packets) - margin
    fr = framing.per_message
    lo, hi = 0, 20000
    if wire_len(vote, lo, carrier, fr) > room:
        return -1
    while lo < hi:  # wire_len is monotone in sigma
        mid = (lo + hi + 1) // 2
        if wire_len(vote, mid, carrier, fr) <= room:
            lo = mid
        else:
            hi = mid - 1
    return lo


def lean_xmss_index_bytes(h: int) -> int:
    """The leaf index's bytes. leanVM asserts LOG_LIFETIME == 8 * LEAF_INDEX_SIZE (lib.rs line
    120), so a tree of height h has an index of h / 8 bytes; a height that is not a multiple of 8
    needs that rule changed, and is given here the whole bytes that hold it."""
    return -(-h // 8)


def lean_xmss_buildable(h: int) -> bool:
    """Whether the height meets lib.rs line 120's rule, LOG_LIFETIME == 8 * LEAF_INDEX_SIZE. The pin
    itself builds only w = 2, h = 32 (it asserts V == 64 and SIG_SIZE == 1556, lines 116-117, and
    W == 2 in wots.rs line 78), so every other set needs code changes beyond this rule."""
    return h % 8 == 0 and 8 <= h <= 32


def lean_xmss_sigma(w: int, h: int, zero: int = 0) -> int:
    """leanVM's leanXMSS: leaf index (h / 8 bytes) + randomizer 16 + (v chain values + h path
    nodes) * 16, with v = 8 * N // w digits of a 128-bit digest (N = 16), less the digits ground
    to zero. At h = 32 this is 16 * (v + h) + 20 (lib.rs line 67)."""
    v = 128 // w - zero
    return lean_xmss_index_bytes(h) + 16 + 16 * (v + h)


YEAR_S = 365.25 * 86400


def lifetime_years(h: int, slot_s: float) -> float:
    """Years a key of 2^h leaves lasts at one leaf a slot."""
    return 2**h * slot_s / YEAR_S


def lean_sig_sigma(h: int, dim: int, hash_fe: int = 8, rand_fe: int = 7) -> int:
    """leanSpec's XMSS (KoalaBear, 4 bytes an element): path + rho + chain ends + 3 SSZ offsets."""
    return 4 * hash_fe * h + 4 * rand_fe + 4 * hash_fe * dim + 12


def table(margin: int, framing_key: str, md: bool) -> None:
    cols = PATHS
    for carrier in ("gossipsub", "waggle"):
        votes = VOTES if carrier == "gossipsub" else [v for v in VOTES if v.key != "mainnet_att"]
        idw = " (with IDONTWANT)" if carrier == "gossipsub" and IDONTWANT else ""
        print(f"\n### Largest sigma (B), {carrier}{idw}, framing {framing_key}, margin {margin} B: one packet / two packets\n")
        print("| vote | " + " | ".join(p.label for p in cols) + " |")
        print("|---|" + "---|" * len(cols))
        for v in votes:
            cells = []
            for p in cols:
                if carrier == "waggle" and p.framing in (TCP, TOR):
                    cells.append("n/a")
                    continue
                fr = p.framing[framing_key]
                one = max_sigma(v, p, fr, 1, margin, carrier)
                two = max_sigma(v, p, fr, 2, margin, carrier)
                cells.append(f"{one if one >= 0 else 'none'} / {two}")
            print(f"| {v.label} | " + " | ".join(cells) + " |")


def layers(sigma: int, vote: Vote) -> None:
    ssz = vote.fixed + sigma
    sn = snappy_len(ssz)
    gs = wire_len(vote, sigma, "gossipsub")  # QUIC: no per-RPC framing
    print(f"\n{vote.label} at sigma = {sigma} B")
    print(f"  SSZ                 {ssz:6d}  = {vote.fixed} + {sigma}")
    print(f"  snappy (1 literal)  {sn:6d}  (+{sn - ssz}: length varint and literal tag; not a strict bound)")
    idw = gs - gossipsub_len(sn, vote.topic)
    print(f"  gossipsub RPC       {gs - idw:6d}  (+{gs - idw - sn}: topic {vote.topic} B and protobuf tags and lengths)")
    print(f"  IDONTWANT ahead     {gs:6d}  (+{idw})")
    for p in PATHS:
        fr = p.framing["typical"]
        w = wire_len(vote, sigma, "gossipsub", fr.per_message)
        n = packets_needed(w, p, fr)
        wire = w + n * (fr.header + fr.stream)
        print(f"  {p.label:36s} limit {p.limit:5d}: {n} packet(s), {wire} B inside the limits")


def xmss_table(margin: int, framing_key: str) -> None:
    pq = next(v for v in VOTES if v.key == "pq_att")
    dc = next(v for v in VOTES if v.key == "dc_att")
    marks = [
        ("pq_att 1 pkt quic-go 1441", pq, PATHS[0]),
        ("pq_att 1 pkt TCP IPv6", pq, PATHS[3]),
        ("pq_att 1 pkt at 1280 (quinn)", pq, PATHS[6]),
        ("dc_att 1 pkt quic-go 1441", dc, PATHS[0]),
    ]
    budgets = [(name, max_sigma(v, p, p.framing[framing_key], 1, margin, "gossipsub")) for name, v, p in marks]
    print(f"\n### leanXMSS parameter sets against one-packet budgets ({framing_key} framing, margin {margin} B)\n")
    print("| w | chain length | v | h | index (B) | sigma (B) | built by the pin | h meets lib.rs:120's index rule | "
          "years at one leaf a slot, 12 s / 4 s | "
          + " | ".join(f"{n} (<= {b})" for n, b in budgets) + " |")
    print("|---|---|---|---|---|---|---|---|---|" + "---|" * len(budgets))
    for w, h in [(1, 32), (2, 32), (2, 28), (2, 24), (3, 32), (3, 28), (3, 24), (4, 32), (4, 28), (4, 24), (8, 32)]:
        s = lean_xmss_sigma(w, h)
        built = "yes" if (w, h) == (2, 32) else "no"
        ok = "yes" if lean_xmss_buildable(h) else "no"
        life = f"{lifetime_years(h, 12):,.1f} / {lifetime_years(h, 4):,.1f}"
        print(f"| {w} | {2**w} | {128 // w} | {h} | {lean_xmss_index_bytes(h)} | {s} | {built} | {ok} | {life} | "
              + " | ".join("fits" if s <= b else "no" for _, b in budgets) + " |")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--margin", type=int, default=64, help="bytes kept free in the packet(s) (default 64)")
    ap.add_argument("--framing", choices=["typical", "worst"], default="worst")
    ap.add_argument("--sigma", type=int, help="print one vote's layers at this sigma instead")
    ap.add_argument("--vote", default="pq_att", choices=[v.key for v in VOTES])
    ap.add_argument("--no-idontwant", action="store_true", help="leave out the IDONTWANT that precedes a vote of 1 KB or more")
    a = ap.parse_args()
    global IDONTWANT
    IDONTWANT = not a.no_idontwant
    if a.sigma is not None:
        layers(a.sigma, next(v for v in VOTES if v.key == a.vote))
        return
    table(a.margin, a.framing, md=True)
    xmss_table(a.margin, a.framing)
    print("\nleanXMSS as specified (w = 2, h = 32):", lean_xmss_sigma(2, 32), "B; leanSpec PROD_CONFIG:", lean_sig_sigma(32, 46), "B")


if __name__ == "__main__":
    main()
