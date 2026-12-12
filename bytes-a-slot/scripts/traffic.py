"""traffic.py: the bytes each actor must receive in one slot, under each consensus variant.

The floor of an actor is one copy of every message on every pubsub topic its role subscribes to, in one slot, in
SSZ bytes (before snappy, the pubsub protocol's framing and duplicates). Overheads are separate multipliers, not
modelled here.

Variants:
  today  mainnet's rules: Fulu (BPO2), BLS; Gloas's changes are not modelled
  pqg    PQ-Gasper: consensus-specs `pq` at ba67f6b06e (10 December 2026), specs/_features/pq/
  pqdc   PQ decoupled consensus: EIP-8453 on the same commit, specs/_features/eip8453/
  orbit  pq-orbit: consensus-specs branch `pq-orbit` at 6ece4b7bb4 (11 December 2026), specs/_features/pq/ there;
         a separate line from `pq`, which attests with a core and an orbit and aggregates nothing

Each protocol input cites its source by file and line. `eip8453-validator.md:555` is line 555 of
specs/_features/eip8453/validator.md and `pq-beacon-chain.md:442` of specs/_features/pq/beacon-chain.md, both at
`pq` ba67f6b06e; `phase0-p2p-interface.md:306` is specs/phase0/p2p-interface.md, identical there and at master.
`orbit-beacon-chain.md:391` is line 391 of specs/_features/pq/beacon-chain.md on `pq-orbit` at 6ece4b7bb4, and
`orbit-configs.yaml`, `orbit-preset.yaml` are its configs/mainnet.yaml and presets/mainnet/pq.yaml. The other
inputs say what they are: benchmarks (the proofs' sizes, from leanVM's README), mainnet readings (the validator
count, the payload) and workload assumptions (bids, aggregates a committee, head-vote aggregates a slot,
attestations a block).

Run:   python3 -I traffic.py table [--n N] [--sigma S] ...    Markdown tables, MB (10^6 B) a slot
       python3 -I traffic.py sizes [...]                       each message's size, bytes
       python3 -I traffic.py sweep PARAM v1,v2,... [...]       totals for each value of one parameter
No dependencies beyond the standard library.
"""
import argparse
import math

KIB = 1024
MB = 1e6

# --- fixed sizes, bytes -------------------------------------------------------------------------------------
BLS = 96                                 # BLSSignature
OFF = 4                                  # an SSZ offset, one for each variable-size field or list element
ATT_DATA_PHASE0 = 8 + 8 + 32 + 40 + 40   # phase0-beacon-chain.md:758; Checkpoint :736 is 8 + 32: 128 B
PTC_DATA = 32 + 8 + 1 + 1                # gloas-beacon-chain.md:773: 42 B
HEADVOTE_DATA = 8 + 32 + 1               # eip8453-beacon-chain.md:850; PayloadStatus is Uint8 (gloas-fork-choice.md:80)
ATT_DATA_DC = (8 + 32) + 1 + (8 + 32)    # eip8453-beacon-chain.md:632; HeightCheckpoint :804, Height Uint64: 81 B
VRF_PROOF = 36 * (32 + 1)                # pq-beacon-chain.md:271, Bytes36 elements; VRF_TREE_DEPTH 32 (:450): 1,188 B
                                         # (32 x 32 B elements at depth 31 before 764c4c7aeb); pq-orbit the same
                                         # (orbit-beacon-chain.md:266, :423)
CELL = 2048                              # FIELD_ELEMENTS_PER_CELL 64 x 32 B
KZG = 48                                 # KZGCommitment or KZGProof, a compressed G1 point
EMPTY_REQUESTS = 12                      # Electra's ExecutionRequests, its three lists empty: three offsets
EMPTY_REQUESTS_PQ = 10 * OFF             # pq's ExecutionRequests has ten lists (pq-beacon-chain.md:861; pq-orbit
                                         # orbit-beacon-chain.md:622): 40 B
PTC_SIZE_PQ = 32                         # pq-beacon-chain.md:494; EIP-8453 uses it too; pq-orbit orbit-preset.yaml:6
MAX_COMMITTEES_PER_SLOT = 64             # phase0's preset; pq-orbit's CommitteeBits keep it (orbit-validator.md:406)


def bits_bytes(n):
    """A Bitlist or ProgressiveBitList of n bits: the bits and the delimiting bit."""
    return math.ceil((n + 1) / 8)


def distinct(seats, candidates):
    """Expected distinct validators when `seats` are drawn with replacement from `candidates` of equal balance."""
    return candidates * (1 - (1 - 1 / candidates) ** seats)


# --- parameters -----------------------------------------------------------------------------------------------
DEFAULTS = dict(
    n=736_480,          # active validators (mainnet 2026-12-07: 64 committees, 23,015 a slot, beacon API)
    sigma=1894,         # XMSS signature: pq-beacon-chain.md:442, orbit-beacon-chain.md:391 (XMSS_SIGNATURE_SIZE;
                        # 1,556 from PR #5936 to 764c4c7aeb, 2,404 before #5936)
    proof_agg=round(204.4 * KIB),   # STARK proof of one aggregate: leanVM README at b813e6792f, 1,300
                                    # leanXMSS signatures, 204.4 KiB; a model input, the spec bounds it at
                                    # MAX_STARK_PROOF_SIZE 1 MiB (pq-beacon-chain.md:510)
    proof_block=round(247.0 * KIB),  # the block's merged proof: the same README's 2-to-1 recursion over two such
                                     # leaves, 247.0 KiB; a 16-to-1 merge is assumed to be the same size
    payload=178 * KIB,  # execution payload without its block access list, SSZ: mainnet's median transactions
                        # 177.0 KiB (2026-09-10..16, 60M gas, still 60M on 2026-12-07) and about 1 KiB of header
                        # fields and withdrawals
    bal=round(132.5 * KIB),  # block access list (EIP-7928), carried in the PQ payload as its RLP bytes
                             # (gloas-beacon-chain.md:469, :1029): the median of EIP-7928's size analysis of 1,000
                             # consecutive mainnet blocks at 60M gas of October 2026 (blocks 26,095,544-26,096,543;
                             # assets/eip-7928/bal_size_analysis_60m_2026_10.md at 943f8d14e3), 132.5 KiB raw, 89.4
                             # KiB with snappy, 15.9-322.2 KiB raw; the December 2025 sample gave 106.0 KiB; today's
                             # Fulu payload has none
    tx_count=240,       # transactions a block: mainnet's median, 2026-09-10..16 (the same Xatu sample)
    tx_mode="ecdsa",    # the transactions' signatures under PQ: "ecdsa" (today's 65 B, the key recovered from it),
                        # "inline" (each transaction carries tx_sig and tx_key instead) or "eip8288" (EIP-8288: a
                        # 96 B dependency instead of the signature, and one block-level STARK of tx_proof bytes)
    tx_sig=65,          # a transaction's signature in the inline mode, bytes
    tx_key=0,           # the public key a transaction carries in the inline mode, bytes
    tx_proof=round(247.0 * KIB),  # EIP-8288's dependency proof, a recursive STARK in the payload (EIP-8288 at
                                  # 7188434ff8: at most MAX_DEPENDENCY_PROOF_BYTES 1 MiB; STARKs "over 128 kB, or as
                                  # much as 512 kB"); stand-in: leanVM's 2-to-1 recursion benchmark
    gas_scale=1.0,      # the payload's gas relative to 60M: scales the transactions, their count and the BAL
    blobs=21,           # blobs a block (BPO2's maximum; mainnet's mean was 6.1 in 2026-09)
    cell_proof=KZG,     # bytes that authenticate a cell: a KZG proof, 48; EIP-8479's Merkle path, 224
    custody=8,          # columns a node samples: max(SAMPLES_PER_SLOT 8, custody groups) (fulu-das-core.md:359);
                        # custody groups are the attached balance // 32 ETH (fulu-validator.md:127, :134), so
                        # 2,048 ETH gives 64 and 4,096 ETH or more all 128
    subnets=-1,         # long-lived vote subnets a node keeps; -1: the spec's, today SUBNETS_PER_NODE 2
                        # (phase0-p2p-interface.md:306, a SHOULD at :1818), pq SUBNETS_PER_NODE_PQ 1
                        # (pq-p2p-interface.md:60, compute_subscribed_subnets :141), which EIP-8453 inherits;
                        # pq-orbit has one subnet that every node joins (orbit-p2p-interface.md:61, :765), so it
                        # ignores this parameter
    agg_per_committee=1,    # aggregates a committee puts on a global topic: 1 when the skip rule holds
                            # (pq-validator.md, should_broadcast_aggregate), up to AGGREGATORS_PER_COMMITTEE 4
                            # (pq-beacon-chain.md:434)
    committees=0,       # PQ-Gasper's committees a slot; 0: get_committee_count_per_slot (devnet-2 rotates 16..1)
    bids=1,             # payload bids a node receives a slot (topic execution_payload_bid; one wins)
    block_atts=0,       # attestations in a block; 0: today 3 (mainnet's median block), PQ 2 (pq-devnet-1: 1-2),
                        # pq-orbit one for each slot whose votes the block carries: voters of a timely block all set
                        # data.index 0 (gloas-validator.md:104), so one slot's votes share one data
    dc_aggs="none",     # PQ-DC's FG aggregates on a global topic, a TODO in EIP-8453 (p2p :537-551): "none",
                        # "global" (pq's form: one topic every node follows) or "weave" (merged proofs only)
    weave_merged=16,    # merged proofs a slot on Weave's global topic (4 to 16)
    hv_aggs=1,          # head vote aggregates a slot on a global topic, a TODO (p2p :528); a block holds up to 8
                        # (MAX_HEAD_VOTES)
    core=6144,          # pq-orbit's CORE_SIZE (orbit-configs.yaml:158; orbit-beacon-chain.md:533)
    orbit=2048,         # pq-orbit's ORBIT_SIZE (orbit-configs.yaml:160; :534); core + orbit at most
                        # ATTESTING_SET_LIMIT 16,384 (orbit-beacon-chain.md:471)
    block_sigs=-1,      # signatures in a pq-orbit block; -1: one slot's votes; at most
                        # MAX_ATTESTATION_SIGNATURES_PER_BLOCK 1,024 (orbit-beacon-chain.md:493), shared with the
                        # block's attester slashings, after missed slots
)
MAX_ATTESTATION_SIGNATURES_PER_BLOCK = 1024   # orbit-beacon-chain.md:493
MAX_ATTESTATIONS_PQ = 16                      # orbit-beacon-chain.md:492
ATTESTING_SET_LIMIT = 16384                   # orbit-beacon-chain.md:471: core + orbit at most this


def attesters(p):
    """pq-orbit's attesting set, full: a core of up to CORE_SIZE by balance, then an orbit drawn from the rest."""
    if p["core"] + p["orbit"] > ATTESTING_SET_LIMIT:
        raise ValueError(f"core + orbit is at most ATTESTING_SET_LIMIT, {ATTESTING_SET_LIMIT}")
    core = min(p["core"], p["n"])
    return core + min(p["orbit"], p["n"] - core)


def committees(v, p):
    """(committees a slot, votes a committee, votes a slot)."""
    n = p["n"]
    if v == "today":   # phase0 get_committee_count_per_slot; MAX_COMMITTEES_PER_SLOT 64, TARGET_COMMITTEE_SIZE 128
        c = max(1, min(64, n // 32 // 128))
        votes = n / 32
    elif v == "pqg":   # the same, capped at MAX_COMMITTEES_PER_SLOT_PQ 16 (pq-beacon-chain.md:493)
        c = p["committees"] or max(1, min(16, n // 32 // 128))
        votes = n / 32
    elif v == "orbit":  # phase0's count over the attesting set, which get_active_validator_indices returns
        a = attesters(p)                                       # (orbit-beacon-chain.md:1341): 2 committees a slot
        c = max(1, min(64, a // 32 // 128))
        votes = a / 32
    else:              # EIP-8453: 2,048 committees a round of 8 slots (eip8453.yaml:13, :15); one vote a round
        c = 2048 // 8
        votes = n / 8
    return c, votes / c, votes


# --- message sizes ------------------------------------------------------------------------------------------
def tx_extra(p):
    """Bytes a payload's transactions add, against ECDSA, under the transaction mode of p."""
    n = p["tx_count"] * p["gas_scale"]
    if p["tx_mode"] == "ecdsa":
        return 0
    if p["tx_mode"] == "inline":                       # the signature and key replace ECDSA's 65 B
        return n * (p["tx_sig"] + p["tx_key"] - 65)
    if p["tx_mode"] == "eip8288":                      # a 96 B dependency replaces it; one STARK a block, with
        return n * (96 - 65) + OFF + (p["tx_proof"] if n > 0 else 0)   # the proof field's offset is always there
    # both modes hold the rest of a transaction's framing fixed
    raise ValueError(f"unknown tx_mode {p['tx_mode']}")


def payload_bytes(p):
    """The payload without its block access list: today's transactions scaled by gas, about 1 KiB of other fields,
    Gloas's slot number (8 B) and the BAL's offset (gloas-beacon-chain.md:1029-1031), and the PQ extra."""
    return (p["payload"] - KIB) * p["gas_scale"] + KIB + 8 + OFF + tx_extra(p)


def sizes(v, p):
    s = {}
    c, csize, votes = committees(v, p)
    b = p["blobs"]
    if v == "today":
        s["vote"] = 8 + 8 + ATT_DATA_PHASE0 + BLS                            # electra-beacon-chain.md:449: 240
        att = OFF + ATT_DATA_PHASE0 + BLS + 8 + bits_bytes(round(csize))     # electra :493, CommitteeBits 64 bits
        s["aggregate"] = OFF + (8 + OFF + BLS + att) + BLS                   # phase0-validator.md:131, :140
        s["sync message"] = 8 + 32 + 8 + BLS                                 # altair-validator.md:112: 144
        s["sync contribution"] = (8 + (8 + 32 + 8 + 16 + BLS) + BLS) + BLS   # altair-validator :122, :133, :142: 360
        header = (8 + 8 + 32 + 32 + 32) + BLS                                # phase0 :826, :964: 208
        s["column"] = 8 + 3 * OFF + header + 4 * 32 + b * (CELL + p["cell_proof"] + KZG)   # fulu-das-core.md:181
        natt = p["block_atts"] or 3
        att_block = OFF + OFF + ATT_DATA_PHASE0 + BLS + 8 + bits_bytes(round(votes))
        # SignedBeaconBlock: an offset, the block (slot, proposer, two roots, the body's offset) and a signature;
        # the body (electra-beacon-chain.md:471): RANDAO reveal, Eth1Data 72, graffiti 32, nine offsets, the sync
        # aggregate 64 + 96, empty requests, and the payload, commitments and attestations; empty operation lists
        payload = (p["payload"] - KIB) * p["gas_scale"] + KIB       # the transactions scale with gas, ~1 KiB doesn't
        body = BLS + 72 + 32 + 9 * OFF + 160 + EMPTY_REQUESTS + payload + b * KZG + natt * att_block
        s["block"] = OFF + (8 + 8 + 32 + 32 + OFF + body) + BLS
        return s
    sig = p["sigma"]
    # pq, EIP-8453 and pq-orbit keep Gloas's envelope, bid and columns; the envelope, bid, PTC vote and
    # preferences are signed with XMSS, the column sidecar carries no signature; pq-orbit's containers for these
    # five messages are the same as pq's (its lines: orbit-beacon-chain.md:829, :863, :874, orbit-p2p-interface.md:74)
    # Gloas's ExecutionPayload carries the block access list too (gloas-beacon-chain.md:1029)
    s["payload envelope"] = (OFF + (payload_bytes(p) + p["bal"] * p["gas_scale"] + 2 * OFF + EMPTY_REQUESTS_PQ + 8
                                    + 32 + 32) + sig)                       # pq :960, gloas :842
    s["bid"] = OFF + (32 * 4 + 20 + 8 * 5 + OFF + 32 + b * KZG) + sig       # pq :949, gloas :814
    s["column"] = 8 + 2 * OFF + 8 + 32 + b * (CELL + p["cell_proof"])      # gloas-p2p-interface.md:141
    s["PTC vote"] = 8 + PTC_DATA + sig                                     # pq :900: 1,944 at 1,894
    s["preferences"] = (32 + 8 + 8 + 20 + 8) + sig                         # pq-p2p-interface.md:69, gloas :164
    if v == "orbit":
        s["vote"] = 8 + 8 + ATT_DATA_PHASE0 + sig                          # orbit-beacon-chain.md:580: 2,038
        # the block's attestations carry their attesters' signatures, concatenated (orbit :548, :242;
        # orbit-validator.md:381): aggregation bits over the slot's committees, the data, the signatures and
        # CommitteeBits of 64 bits; one attestation for each data, at most MAX_ATTESTATIONS_PQ 16 (orbit :492)
        nsig = votes if p["block_sigs"] < 0 else p["block_sigs"]
        if nsig > MAX_ATTESTATION_SIGNATURES_PER_BLOCK:
            raise ValueError(f"a block holds at most {MAX_ATTESTATION_SIGNATURES_PER_BLOCK} attestation signatures")
        # one data a slot of votes, assuming a slot's voters agree on the block and the checkpoints; none if empty
        natt = p["block_atts"] or (math.ceil(nsig / votes) if nsig > 0 else 0)
        if natt > MAX_ATTESTATIONS_PQ:
            raise ValueError(f"a block holds at most {MAX_ATTESTATIONS_PQ} attestations")
        att_block = natt * (OFF + OFF + ATT_DATA_PHASE0 + OFF + MAX_COMMITTEES_PER_SLOT // 8
                            + bits_bytes(round(votes))) + nsig * sig
        s["block signatures"] = nsig * sig
        # the body (orbit :593): the VRF proof, graffiti, five offsets, the attestations, the bid, empty requests
        body = VRF_PROOF + 32 + 5 * OFF + att_block + s["bid"] + EMPTY_REQUESTS_PQ
        s["block"] = OFF + (8 + 8 + 32 + 32 + OFF + body) + sig            # orbit :841
        return s
    natt = p["block_atts"] or 2
    if v == "pqg":
        s["vote"] = 8 + 8 + ATT_DATA_PHASE0 + sig                          # pq :971: 2,038 at 1,894
        att = OFF + ATT_DATA_PHASE0 + 2 + bits_bytes(round(csize))         # pq :681; CommitteeBits 16 bits (:232)
        s["aggregate"] = OFF + (8 + 2 * OFF + att + p["proof_agg"]) + sig  # pq-validator.md:108, :122
        att_block = OFF + OFF + ATT_DATA_PHASE0 + 2 + bits_bytes(round(votes))
        body = VRF_PROOF + 32 + 6 * OFF + natt * att_block + s["bid"] + EMPTY_REQUESTS_PQ + p["proof_block"]
        s["block"] = OFF + (8 + 8 + 32 + 32 + OFF + body) + sig            # pq :927, :696
        return s
    s["vote"] = 8 + 8 + ATT_DATA_DC + sig + 8                              # eip8453 :787: 1,999 at 1,894
    s["head vote"] = 8 + HEADVOTE_DATA + sig + VRF_PROOF                   # eip8453 :872: 3,131 at 1,894
    # a block's FG attestation covers a slot's 256 committees; AttestationCommitteeBits are 2,048 bits (:274)
    att_block = OFF + OFF + ATT_DATA_DC + 256 + 8 + 8 + bits_bytes(round(votes))
    # head votes: an index and a VRF proof for each distinct voter (HeadVoteCredential :842, at most 2 x 512, :330)
    voters = distinct(512, p["n"])
    head_votes = p["hv_aggs"] * (OFF + OFF + HEADVOTE_DATA) + voters * (8 + VRF_PROOF)
    # the proposer's declarations of the previous slot's votes, 41 B each (:597), one support bit each (:366);
    # one declaration a voter is assumed (the spec's note at :591 sizes 1,024 participants)
    declarations = voters * (8 + 32 + 1) + bits_bytes(round(voters))
    body = (VRF_PROOF + 32 + 9 * OFF + natt * att_block + s["bid"] + EMPTY_REQUESTS_PQ + p["proof_block"]
            + head_votes + declarations)
    s["block"] = OFF + (8 + 8 + 32 + 32 + OFF + body) + sig                # eip8453 :652
    # the wire forms below are TODO in EIP-8453 (validator :79, p2p :528-551): pq's form is assumed
    att = OFF + ATT_DATA_DC + 256 + 8 + 8 + bits_bytes(round(csize))       # Attestation :613
    s["aggregate"] = OFF + (8 + 2 * OFF + att + p["proof_agg"]) + sig
    s["merged proof"] = OFF + (8 + 2 * OFF + att + p["proof_block"]) + sig
    # an aggregate head vote is a HeadVote: the data and a credential for each voter (eip8453-validator.md:585,
    # get_aggregate_head_vote; beacon-chain :842, :862), assumed here to carry all the slot's voters
    head_vote = OFF + HEADVOTE_DATA + voters * (8 + VRF_PROOF)
    s["head vote aggregate"] = OFF + (8 + 2 * OFF + head_vote + p["proof_agg"]) + sig
    return s


# --- floors -------------------------------------------------------------------------------------------------
def floors(v, p):
    """{actor: {type: bytes}} for one slot."""
    s = sizes(v, p)
    c, csize, votes = committees(v, p)
    n = p["n"]
    # ATTESTATION_SUBNET_COUNT 64; ATTESTATION_SUBNET_COUNT_PQ 16 (pq-p2p-interface.md:59), 1 under pq-orbit
    nsub = {"today": 64, "orbit": 1}.get(v, 16)
    full = {"block": s["block"]}
    if v != "today":                                   # the envelope, with its block access list shown apart
        full["block access list"] = p["bal"] * p["gas_scale"]
        full["payload"] = s["payload envelope"] - full["block access list"]
        full["bids, preferences"] = p["bids"] * s["bid"] + s["preferences"]
    col = s["column"] if p["blobs"] > 0 else 0          # no blobs, no column sidecars
    full["columns"] = p["custody"] * col
    # the mean over a node's uniformly chosen long-lived subnets; under pq-orbit every node joins the one subnet
    sub = p["subnets"] if p["subnets"] >= 0 else (2 if v == "today" else 1)
    if v == "orbit":
        sub = 1
    full["votes"] = votes * min(sub, nsub) / nsub * s["vote"]
    if v == "today":
        aggs = c * csize / max(1, int(csize) // 16)      # phase0-validator.md:737, TARGET 16 a committee (:105)
        full["aggregates"] = aggs * s["aggregate"]
        full["sync contributions"] = 4 * 16 * s["sync contribution"]   # 4 subnets x 16 (altair-validator.md:95)
    elif v in ("pqg", "orbit"):
        if v == "pqg":
            full["aggregates"] = c * p["agg_per_committee"] * s["aggregate"]
        # seats from the slot's committees (compute_ptc: pq-beacon-chain.md:1190, orbit-beacon-chain.md:1085), filled
        # by a walk through the candidates in order that accepts each with probability balance / maximum balance
        # (compute_balance_weighted_selection, shuffle_indices False: gloas-beacon-chain.md:1239, orbit :1041); a
        # validator repeats only after the walk has passed every candidate. At mainnet's count a wrap through
        # PQ-Gasper's 23,015 candidates is negligible (a pass accepts ~360 at 32 ETH); pq-orbit's 256 wrap when
        # balances are low (30.2 distinct voters at 32 ETH each), almost never with a core at 2,048 ETH or more
        # (d0/ptc_walk.py); the model counts 32, a full-seat workload
        full["PTC votes"] = PTC_SIZE_PQ * s["PTC vote"]
        if v == "orbit":                                 # the block's copy of the votes' signatures, shown apart
            full["block"] = s["block"] - s["block signatures"]
            full["vote signatures in the block"] = s["block signatures"]
    else:
        # seats from all validators (E3), by the same walk over a fixed permutation of them (shuffle_indices True,
        # eip8453-beacon-chain.md:987-1004), which at mainnet's count fills 32 seats long before a wrap
        full["PTC votes"] = PTC_SIZE_PQ * s["PTC vote"]
        # one message per distinct voter, expected from independent equal-weight draws; the seats are drawn by
        # balance-proportional tickets (eip8453-beacon-chain.md:166)
        full["head votes"] = distinct(512, n) * s["head vote"]
        full["head vote aggregates"] = p["hv_aggs"] * s["head vote aggregate"]
        if p["dc_aggs"] == "global":
            full["aggregates"] = c * p["agg_per_committee"] * s["aggregate"]
        elif p["dc_aggs"] == "weave":
            full["aggregates"] = p["weave_merged"] * s["merged proof"]
    out = {"node": full}
    val = dict(full)
    val["columns"] = 64 * col                            # 2,048 ETH of effective balance: 64 custody groups
    out["node with 64 validators"] = val
    sup = dict(full)
    sup["columns"] = 128 * col
    out["supernode"] = sup
    if v == "orbit":                                     # no aggregators (orbit-validator.md:695), no sync committee
        return out
    # an aggregator also takes its committee's subnet, unless it keeps that one already; that subnet carries
    # votes / min(c, nsub) this slot (one committee when c <= nsub, c / nsub committees otherwise)
    agg = dict(full)
    agg["votes"] = full["votes"] + votes / min(c, nsub) * s["vote"] * (1 - min(sub, nsub) / nsub)
    out["aggregator"] = agg
    if v == "today":
        sync = dict(full)
        sync["sync messages"] = 128 * s["sync message"]   # one subnet of 128 positions
        out["sync committee member"] = sync
    return out


def total(d):
    return sum(d.values())


def label(actor, p):
    """The actor's name with the columns it receives under p."""
    return {"node": f"node, {p['custody']} columns",
            "node with 64 validators": "node with 64 validators (64 columns)",
            "supernode": "supernode, 128 columns",
            "aggregator": f"aggregator ({p['custody']} columns)"}.get(actor, actor)


VARIANTS = [("today (Fulu, BLS)", "today", {}),
            ("PQ-Gasper", "pqg", {}),
            ("EIP-8453, no finality aggregates reach the node", "pqdc", {"dc_aggs": "none"}),
            ("EIP-8453, one finality aggregate a committee on a global topic", "pqdc", {"dc_aggs": "global"}),
            ("EIP-8453, Weave's merged proofs", "pqdc", {"dc_aggs": "weave"}),
            ("pq-orbit", "orbit", {})]


def table(p):
    lines = []
    for name, v, over in VARIANTS:
        q = dict(p, **over)
        fl = floors(v, q)
        types = []
        for a in fl.values():
            types += [t for t in a if t not in types]
        lines.append(f"\n**{name}**, MB a slot\n")
        lines.append("| actor | " + " | ".join(types) + " | total |")
        lines.append("|---|" + "---:|" * (len(types) + 1))
        for actor, d in fl.items():
            row = [f"{d[t] / MB:.3g}" if t in d else "" for t in types]
            lines.append(f"| {label(actor, q)} | " + " | ".join(row) + f" | **{total(d) / MB:.3g}** |")
    return "\n".join(lines)


def size_table(p):
    names = {"today": "today", "pqg": "PQ-Gasper", "pqdc": "EIP-8453", "orbit": "pq-orbit"}
    ss = {v: sizes(v, p) for v in names}
    keys = []
    for s in ss.values():
        keys += [k for k in s if k not in keys and k != "block signatures"]   # a part of the block, not a message
    lines = ["| message | " + " | ".join(names.values()) + " |", "|---|" + "---:|" * len(names)]
    for k in keys:
        lines.append(f"| {k} | " + " | ".join(f"{ss[v][k]:,.0f}" if k in ss[v] else "" for v in ss) + " |")
    return "\n".join(lines)


TX_SCENARIOS = [("ECDSA, as today", dict(tx_mode="ecdsa")),
                ("Falcon-512 in each transaction: 666 B signature, 897 B key", dict(tx_mode="inline", tx_sig=666, tx_key=897)),
                ("hash-based in each transaction: 2,000 B signature, 32 B key", dict(tx_mode="inline", tx_sig=2000, tx_key=32)),
                ("hash-based in each transaction: 3,000 B signature, 32 B key", dict(tx_mode="inline", tx_sig=3000, tx_key=32)),
                ("ML-DSA-44 in each transaction: 2,420 B signature, 1,312 B key", dict(tx_mode="inline", tx_sig=2420, tx_key=1312)),
                ("hash-based in each transaction: 7,740 B signature, 32 B key", dict(tx_mode="inline", tx_sig=7740, tx_key=32)),
                ("Falcon-512 in each transaction, the key kept in state: 666 B signature", dict(tx_mode="inline", tx_sig=666, tx_key=0)),
                ("ML-DSA-44 in each transaction, the key kept in state: 2,420 B signature", dict(tx_mode="inline", tx_sig=2420, tx_key=0)),
                ("EIP-8288: 96 B a transaction and one block STARK", dict(tx_mode="eip8288"))]


FLOOR_GAS_PER_BYTE = 64    # EIP-7976's calldata floor, TOTAL_COST_FLOOR_PER_TOKEN 16 x 4 (eip-7976 at ethereum/EIPs
                           # 7620737a0a, lines 35, 41), which EIP-8141 applies to every byte of a frame transaction
                           # (eip-8141 at 7620737a0a, lines 37, 65); pins under wt/spec-watch/notes/references/
                           # pq-tx-signature-pricing-2026-12-11/
TX_BASE_COST = 12_000      # EIP-2780 (eip-2780 at 7620737a0a, line 40)
LEANSTARK_VERIFICATION_GAS = 30_000   # EIP-8288 at 7188434ff8 (refs/eip-8288-7188434ff8.md:42, :430-436): added to a
                                      # transaction's intrinsic and floor gas for each dependency triple


def floor_gas(p, sig=None, key=0):
    """An estimate of the least gas the transactions take under the drafts' floor: 64 gas for every byte of the
    transactions (the floor charges calldata, EIP-7976, and frame bytes, EIP-8141; charging the whole transaction
    overstates it by the ~110 B of other fields each), plus each one's base cost. Under EIP-8288 at 7188434ff8, the
    version the note reads, each transaction's one dependency triple adds LEANSTARK_VERIFICATION_GAS. sig/key price the
    transactions as if they carried that signature and key inline: EIP-8288's open update (PR #12787 at a57434695a,
    lines 223-225) keeps a stripped leanSPHINCS proof's floor."""
    n = p["tx_count"] * p["gas_scale"]
    raw = (p["payload"] - KIB) * p["gas_scale"]
    if sig is not None:
        return FLOOR_GAS_PER_BYTE * (raw + n * (sig + key - 65)) + n * TX_BASE_COST
    if p["tx_mode"] == "inline":
        return FLOOR_GAS_PER_BYTE * (raw + n * (p["tx_sig"] + p["tx_key"] - 65)) + n * TX_BASE_COST
    if p["tx_mode"] == "eip8288":
        return (FLOOR_GAS_PER_BYTE * (raw + n * (96 - 65)) + n * (TX_BASE_COST + LEANSTARK_VERIFICATION_GAS))
    return FLOOR_GAS_PER_BYTE * raw + n * TX_BASE_COST


def tx_table(p):
    """A node's floor (8 columns) under each design and each way of signing transactions, with the gas the
    transactions take at least by the calldata floor."""
    designs = [("PQ-Gasper", "pqg", {}), ("EIP-8453", "pqdc", {"dc_aggs": "none"}), ("pq-orbit", "orbit", {})]
    lines = ["| transactions | payload envelope | " + " | ".join(d[0] for d in designs) + " | floor gas (M) |",
             "|---|---:|" + "---:|" * len(designs) + "---:|"]
    for name, over in TX_SCENARIOS:
        q = dict(p, **over)
        env = sizes("pqg", q)["payload envelope"]
        row = [f"{total(floors(v, dict(q, **o))['node']) / MB:.2f}" for _, v, o in designs]
        if q["tx_mode"] == "eip8288":
            gas = (f"{floor_gas(q) / 1e6:.1f} (7188434ff8); {floor_gas(q, 7740, 32) / 1e6:.1f} (PR #12787, 7,740 B "
                   "leanSPHINCS kept at its floor)")
        else:
            gas = f"{floor_gas(q) / 1e6:.1f}"
        lines.append(f"| {name} | {env / MB:.3f} | " + " | ".join(row) + f" | {gas} |")
    return "\n".join(lines)


def sweep(p, param, values):
    cols = "custody" if param == "custody" else p["custody"]     # a custody sweep's rows give the count
    lines = [f"| {param} | variant | node, {cols} columns | aggregator ({cols} columns) | supernode, 128 columns |",
             "|---:|---|---:|---:|---:|"]
    for x in values:
        for name, v, over in VARIANTS:
            q = dict(p, **over)
            q[param] = x
            fl = floors(v, q)
            agg = f"{total(fl['aggregator']) / MB:.3g}" if "aggregator" in fl else "–"
            lines.append(f"| {x:,} | {name} | {total(fl['node']) / MB:.3g} | {agg} | "
                         f"{total(fl['supernode']) / MB:.3g} |")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["table", "sizes", "sweep", "txtable"])
    ap.add_argument("param", nargs="?")
    ap.add_argument("values", nargs="?")
    # dc_aggs is set by each PQ-DC row of VARIANTS, so it is neither an option nor a sweep parameter
    numeric = [k for k, v in DEFAULTS.items() if not isinstance(v, str)]
    for k in numeric:
        ap.add_argument("--" + k.replace("_", "-"), type=type(DEFAULTS[k]), default=DEFAULTS[k])
    ap.add_argument("--tx-mode", choices=["ecdsa", "inline", "eip8288"], default=DEFAULTS["tx_mode"])
    a = ap.parse_args()
    p = dict(DEFAULTS, **{k: getattr(a, k) for k in numeric}, tx_mode=a.tx_mode)
    points = [p] + ([dict(p, **{a.param: type(DEFAULTS[a.param])(x)}) for x in a.values.split(",")]
                    if a.cmd == "sweep" and a.param in numeric and a.values else [])
    for q in points:                         # refuse inputs the pinned pq-orbit cannot have, at every sweep point
        try:
            floors("orbit", q)
        except ValueError as e:
            ap.error(str(e))
    if a.cmd == "table":
        print(table(p))
    elif a.cmd == "sizes":
        print(size_table(p))
    elif a.cmd == "txtable":
        print(tx_table(p))
    else:
        if a.param not in numeric:
            ap.error(f"sweep takes one of: {', '.join(numeric)}")
        print(sweep(p, a.param, [type(DEFAULTS[a.param])(x) for x in a.values.split(",")]))


if __name__ == "__main__":
    main()
