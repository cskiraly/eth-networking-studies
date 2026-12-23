"""traffic.py: the bytes each actor must receive in one slot, under each consensus variant.

The floor of an actor is one copy of every message on every pubsub topic its role subscribes to, in one slot, in
SSZ bytes (before snappy, the pubsub protocol's framing and duplicates). Overheads are separate multipliers, not
modelled here.

Variants:
  today  mainnet's rules: Fulu (BPO2), BLS; Gloas's changes are not modelled
  pqg    PQ-Gasper: consensus-specs `pq` at 4aa9b2e5dc (15 December 2026), specs/_features/pq/
  pqdc   PQ decoupled consensus: EIP-8453 on the same commit, specs/_features/eip8453/
  orbit  pq-orbit: consensus-specs branch `pq-orbit` at 9954c20cef (18 December 2026), on Izar (specs/izar/) with
         its own files in specs/_features/pq/; it attests with a core and an orbit and aggregates nothing
  The payload of the PQ designs is the median block at Gloas's 200M gas limit (master's configs/mainnet.yaml at
  3231cd0c2c, GAS_LIMIT_SCHEDULE, lines 257-259), scaled from mainnet's at 60M; today's stays at 60M, as measured.

Each protocol input cites its source by file and line. `eip8453-validator.md:555` is line 555 of
specs/_features/eip8453/validator.md and `pq-beacon-chain.md:444` of specs/_features/pq/beacon-chain.md, both at
`pq` 4aa9b2e5dc (`gloas-*`, `heze-*` and `pq :NNN` are that branch's files too); `phase0-p2p-interface.md:306` is
specs/phase0/p2p-interface.md, unchanged from master of 6 December to `pq` 4aa9b2e5dc. On `pq-orbit` at 9954c20cef,
`orbit-beacon-chain.md:168` (and `orbit :NNN`) is specs/_features/pq/beacon-chain.md, `izar-beacon-chain.md:353`
(and `izar :NNN`) specs/izar/beacon-chain.md, and `orbit-configs.yaml`, `orbit-preset.yaml`, `izar-preset.yaml` its
configs/mainnet.yaml, presets/mainnet/pq.yaml and presets/mainnet/izar.yaml. Copies of each, with sha256, are in
refs/ (refs/README.md). The other
inputs say what they are: benchmarks (the proofs' sizes, from leanVM's README), mainnet readings (the validator
count, the payload) and workload assumptions (bids, aggregates a committee, head-vote aggregates a slot,
attestations a block).

Run:   python3 -I traffic.py table [--n N] [--sigma S] ...    Markdown tables, MB (10^6 B) a slot
       python3 -I traffic.py sizes [...]                       each message's size, bytes
       python3 -I traffic.py worst                             pq-orbit's largest block and payload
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
VRF_TREE_DEPTH = 32                      # pq-beacon-chain.md:452; a VRF proof is VRF_TREE_DEPTH + 1 elements of
                                         # vrf_elem bytes (pq-beacon-chain.md:273): 1,188 B at the pins (32 x 32 B
                                         # elements at depth 31 before 764c4c7aeb); pq-orbit the same
                                         # (izar-beacon-chain.md:217, izar-beacon-chain.md:361)
CELL = 2048                              # FIELD_ELEMENTS_PER_CELL 64 x 32 B
KZG = 48                                 # KZGCommitment or KZGProof, a compressed G1 point
EMPTY_REQUESTS = 12                      # Electra's ExecutionRequests, its three lists empty: three offsets
EMPTY_REQUESTS_PQ = 10 * OFF             # pq's ExecutionRequests has ten lists (pq-beacon-chain.md:863-864): 40 B
EMPTY_REQUESTS_IZAR = 11 * OFF           # Izar's has eleven, sweep_thresholds added (izar-beacon-chain.md:823-840 on
                                         # pq-orbit): 44 B
PTC_SIZE_PQ = 32                         # pq-beacon-chain.md:496; EIP-8453 uses it too; pq-orbit izar-preset.yaml:6
MAX_COMMITTEES_PER_SLOT = 64             # phase0's preset; pq-orbit's CommitteeBits keep it (orbit-validator.md:164)


def bits_bytes(n):
    """A Bitlist or ProgressiveBitList of n bits: the bits and the delimiting bit."""
    return math.ceil((n + 1) / 8)


def distinct(seats, candidates):
    """Expected distinct validators when `seats` are drawn with replacement from `candidates` of equal balance."""
    return candidates * (1 - (1 - 1 / candidates) ** seats)


# --- parameters -----------------------------------------------------------------------------------------------
DEFAULTS = dict(
    n=736_480,          # active validators (mainnet 2026-12-07: 64 committees, 23,015 a slot, beacon API)
    sigma=2264,         # XMSS signature: pq-beacon-chain.md:444, izar-beacon-chain.md:353 on pq-orbit
                        # (XMSS_SIGNATURE_SIZE; leanVM 0.24's 160-bit leanXMSS, on pq from #6006 and on pq-orbit
                        # from e956b70f8f and #6005, 15 December 2026; 1,894 before, 1,556 from PR #5936 to
                        # 764c4c7aeb, 2,404 before #5936)
    vrf_elem=40,        # bytes of a VRF proof element: Bytes40 (pq-beacon-chain.md:273); Bytes36 before 15 December
    proof_agg=round(252.2 * KIB),   # STARK proof of one aggregate: leanVM README at bindings-v0.26.0 (5693a0f899,
                                    # line 104), 1,300 leanXMSS signatures, 252.2 KiB; a model input, the spec
                                    # bounds it at MAX_STARK_PROOF_SIZE 1 MiB
    proof_block=round(321.4 * KIB),  # the block's merged proof: the same README's 2-to-1 recursion over two such
                                     # leaves (line 154), 321.4 KiB; a 16-to-1 merge is assumed to be the same size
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
    tx_rate=64,         # floor gas a byte of the inline signature: FLOOR_GAS_PER_BYTE, or 48 for the proof of an
                        # EIP-8141 protocol verifier (PROOF_FLOOR_GAS_PER_BYTE, eip-8141 at 1465ee1f10, :39, :574-579)
    tx_verify=-1,       # gas to verify the inline signature; -1: not set, counted as ECDSA's
    tx_proof=round(321.4 * KIB),  # EIP-8288's dependency proof, a recursive STARK in the payload (EIP-8288 at
                                  # 7188434ff8: at most MAX_DEPENDENCY_PROOF_BYTES 1 MiB; STARKs "over 128 kB, or as
                                  # much as 512 kB"); stand-in: leanVM 0.26.0's 2-to-1 recursion benchmark
    gas_scale=200 / 60,  # the PQ designs' payload gas relative to today's 60M: Gloas's 200M limit, the median block
                         # keeping its share of it (EIP-1559 holds the mean at the target, half the limit; mainnet's
                         # median used 28.9M of 60M). Scales the gas, and with it the transactions and the BAL;
                         # today's block keeps its measured payload
    blobs=21,           # blobs a block (BPO2's maximum; mainnet's mean was 6.1 in 2026-09)
    cell_proof=KZG,     # bytes that authenticate a cell: a KZG proof, 48; EIP-8479's Merkle path, 224
    custody=8,          # columns a node samples: max(SAMPLES_PER_SLOT 8, custody groups) (fulu-das-core.md:359);
                        # custody groups are the attached balance // 32 ETH (fulu-validator.md:127, :134), so
                        # 2,048 ETH gives 64 and 4,096 ETH or more all 128
    subnets=-1,         # long-lived vote subnets a node keeps; -1: the spec's, today SUBNETS_PER_NODE 2
                        # (phase0-p2p-interface.md:306, a SHOULD at :1818), pq SUBNETS_PER_NODE_PQ 1
                        # (pq-p2p-interface.md:60, compute_subscribed_subnets :141), which EIP-8453 inherits;
                        # pq-orbit has one subnet that every node joins (orbit-p2p-interface.md:49, :52), so it
                        # ignores this parameter
    agg_per_committee=1,    # aggregates a committee puts on a global topic: 1 when the skip rule holds
                            # (pq-validator.md, should_broadcast_aggregate), up to AGGREGATORS_PER_COMMITTEE 4
                            # (pq-beacon-chain.md:436)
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
    core=7168,          # pq-orbit's CORE_SIZE (orbit-configs.yaml:163)
    orbit=1024,         # pq-orbit's ORBIT_SIZE (orbit-configs.yaml:165); core + orbit at most
                        # ATTESTING_SET_LIMIT 16,384 (orbit-beacon-chain.md:168)
    block_sigs=-1,      # signatures in a pq-orbit block; -1: one slot's votes; at most
                        # MAX_ATTESTATION_SIGNATURES_PER_BLOCK 1,024 (orbit-beacon-chain.md:179), shared with the
                        # block's attester slashings, after missed slots
)
MAX_ATTESTATION_SIGNATURES_PER_BLOCK = 1024   # orbit-beacon-chain.md:179
MAX_ATTESTATIONS_PQ = 16                      # orbit-beacon-chain.md:178
ATTESTING_SET_LIMIT = 16384                   # orbit-beacon-chain.md:168: core + orbit at most this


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
    elif v == "pqg":   # the same, capped at MAX_COMMITTEES_PER_SLOT_PQ 16 (pq-beacon-chain.md:495)
        c = p["committees"] or max(1, min(16, n // 32 // 128))
        votes = n / 32
    elif v == "orbit":  # phase0's count over the attesting set, which get_active_validator_indices returns
        a = attesters(p)                                       # (orbit-beacon-chain.md:558): 2 committees a slot
        c = max(1, min(64, a // 32 // 128))
        votes = a / 32
    else:              # EIP-8453: 2,048 committees a round of 8 slots (eip8453.yaml:13, :15); one vote a round
        c = 2048 // 8
        votes = n / 8
    return c, votes / c, votes


# --- message sizes ------------------------------------------------------------------------------------------
def tx_shape(p):
    """(bytes, gas) of one transaction under p's signing mode. The base is mainnet's median block at 60M: its 177 KiB
    of transactions and its 28.9M gas over its 240 transactions, 755 B and 120,417 gas each. A post-quantum
    transaction replaces ECDSA's 65 B and holds the rest fixed; it pays the larger of two sides (EIP-7976; EIP-8141's
    max_gas): the standard side, today's gas plus 16 gas for each byte it adds and the change in verification gas,
    and the floor, 64 gas for each byte of the transaction (charging every byte overstates it by the ~110 B of
    other fields), the signature's bytes at tx_rate, plus FRAME_TX_INTRINSIC_COST."""
    n0 = p["tx_count"]
    b0 = (p["payload"] - KIB) / n0
    g0 = MEDIAN_GAS / n0
    m = p["tx_mode"]
    if m == "ecdsa":
        return b0, g0
    if m == "inline":
        sig, key = p["tx_sig"], p["tx_key"]
        b = b0 - 65 + sig + key
        verify = p["tx_verify"] - ECDSA_VERIFY_GAS if p["tx_verify"] >= 0 else 0
        std = g0 + STANDARD_GAS_PER_BYTE * (sig + key - 65) + verify
        floor = FLOOR_GAS_PER_BYTE * (b - sig) + p["tx_rate"] * sig + FRAME_TX_INTRINSIC_COST
        return b, max(std, floor)
    if m in ("eip8288", "eip8288-12787"):
        # a 96 B dependency replaces the signature; the version read adds LEANSTARK_VERIFICATION_GAS to both sides
        # (EIP-8288 at 7188434ff8); its open update (#12787 at a57434695a, lines 223-225) has the stripped
        # leanSPHINCS proof keep the floor it had in the transaction, priced here at EIP-8141's sizes and rate
        b = b0 - 65 + 96
        std = g0 + STANDARD_GAS_PER_BYTE * (96 - 65) - ECDSA_VERIFY_GAS + LEANSTARK_VERIFICATION_GAS
        if m == "eip8288":
            floor = FLOOR_GAS_PER_BYTE * b + FRAME_TX_INTRINSIC_COST + LEANSTARK_VERIFICATION_GAS
        else:
            s = LEANSPHINCS
            floor = FLOOR_GAS_PER_BYTE * (b0 - 65 + s["key"]) + s["rate"] * s["sig"] + FRAME_TX_INTRINSIC_COST
        return b, max(std, floor)
    raise ValueError(f"unknown tx_mode {p['tx_mode']}")


def tx_block(p):
    """(transactions a block, their bytes, the gas they use) at the gas the PQ payload uses: the same gas whatever
    the signatures, since EIP-1559 sets the gas a block uses, not its count of transactions."""
    b, g = tx_shape(p)
    gas = MEDIAN_GAS * p["gas_scale"]
    n = gas / g
    return n, n * b, gas


def payload_bytes(p):
    """The PQ payload without its block access list: its transactions (tx_block), about 1 KiB of other fields,
    Gloas's slot number (8 B) and the BAL's offset (gloas-beacon-chain.md:1029-1031), and under EIP-8288 the
    proof's offset and the proof."""
    extra = OFF + p["tx_proof"] if p["tx_mode"].startswith("eip8288") else 0
    return tx_block(p)[1] + KIB + 8 + OFF + extra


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
        payload = p["payload"]                       # today's measured median payload, at 60M gas
        body = BLS + 72 + 32 + 9 * OFF + 160 + EMPTY_REQUESTS + payload + b * KZG + natt * att_block
        s["block"] = OFF + (8 + 8 + 32 + 32 + OFF + body) + BLS
        return s
    sig = p["sigma"]
    vrf = p["vrf_elem"] * (VRF_TREE_DEPTH + 1)                            # a VRFProof: 1,188 B at the pins
    # pq, EIP-8453 and pq-orbit keep Gloas's envelope, bid and columns; the envelope, bid, PTC vote and
    # preferences are signed with XMSS, the column sidecar carries no signature; pq-orbit's containers for these
    # five messages are the same as pq's (its lines: izar-beacon-chain.md:901, izar-beacon-chain.md:1003, izar-beacon-chain.md:1026, izar-p2p-interface.md:61)
    # Gloas's ExecutionPayload carries the block access list too (gloas-beacon-chain.md:1029)
    req = EMPTY_REQUESTS_IZAR if v == "orbit" else EMPTY_REQUESTS_PQ
    s["payload envelope"] = (OFF + (payload_bytes(p) + p["bal"] * p["gas_scale"] + 2 * OFF + req + 8
                                    + 32 + 32) + sig)                       # pq :962, gloas :842
    s["bid"] = OFF + (32 * 4 + 20 + 8 * 5 + OFF + 32 + b * KZG) + sig       # pq :951, gloas :814
    s["column"] = 8 + 2 * OFF + 8 + 32 + b * (CELL + p["cell_proof"])      # gloas-p2p-interface.md:141
    s["PTC vote"] = 8 + PTC_DATA + sig                                     # pq :902: 1,944 at 1,894
    s["preferences"] = (32 + 8 + 8 + 20 + 8) + sig                         # pq-p2p-interface.md:69, gloas :164
    if v == "orbit":
        s["vote"] = 8 + 8 + ATT_DATA_PHASE0 + sig                          # izar-beacon-chain.md:1049: 2,038
        # the block's attestations carry their attesters' signatures, as a list (orbit :223, :114;
        # orbit-validator.md:138): aggregation bits over the slot's committees, the data, the signatures and
        # CommitteeBits of 64 bits; one attestation for each data, at most MAX_ATTESTATIONS_PQ 16 (orbit :178)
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
        # the body (izar :507): the VRF proof, graffiti, five offsets, the attestations, the bid, empty requests
        body = vrf + 32 + 5 * OFF + att_block + s["bid"] + EMPTY_REQUESTS_IZAR
        s["block"] = OFF + (8 + 8 + 32 + 32 + OFF + body) + sig            # izar :957
        return s
    natt = p["block_atts"] or 2
    if v == "pqg":
        s["vote"] = 8 + 8 + ATT_DATA_PHASE0 + sig                          # pq :973: 2,038 at 1,894
        att = OFF + ATT_DATA_PHASE0 + 2 + bits_bytes(round(csize))         # pq :683; CommitteeBits 16 bits (:234)
        s["aggregate"] = OFF + (8 + 2 * OFF + att + p["proof_agg"]) + sig  # pq-validator.md:108, :122
        att_block = OFF + OFF + ATT_DATA_PHASE0 + 2 + bits_bytes(round(votes))
        body = vrf + 32 + 6 * OFF + natt * att_block + s["bid"] + EMPTY_REQUESTS_PQ + p["proof_block"]
        s["block"] = OFF + (8 + 8 + 32 + 32 + OFF + body) + sig            # pq :929, :698
        return s
    s["vote"] = 8 + 8 + ATT_DATA_DC + sig + 8                              # eip8453 :787: 1,999 at 1,894
    s["head vote"] = 8 + HEADVOTE_DATA + sig + vrf                         # eip8453 :872: 3,131 at 1,894
    # a block's FG attestation covers a slot's 256 committees; AttestationCommitteeBits are 2,048 bits (:274)
    att_block = OFF + OFF + ATT_DATA_DC + 256 + 8 + 8 + bits_bytes(round(votes))
    # head votes: an index and a VRF proof for each distinct voter (HeadVoteCredential :842, at most 2 x 512, :330)
    voters = distinct(512, p["n"])
    head_votes = p["hv_aggs"] * (OFF + OFF + HEADVOTE_DATA) + voters * (8 + vrf)
    # the proposer's declarations of the previous slot's votes, 41 B each (:597), one support bit each (:366);
    # one declaration a voter is assumed (the spec's note at :591 sizes 1,024 participants)
    declarations = voters * (8 + 32 + 1) + bits_bytes(round(voters))
    body = (vrf + 32 + 9 * OFF + natt * att_block + s["bid"] + EMPTY_REQUESTS_PQ + p["proof_block"]
            + head_votes + declarations)
    s["block"] = OFF + (8 + 8 + 32 + 32 + OFF + body) + sig                # eip8453 :652
    # the wire forms below are TODO in EIP-8453 (validator :79, p2p :528-551): pq's form is assumed
    att = OFF + ATT_DATA_DC + 256 + 8 + 8 + bits_bytes(round(csize))       # Attestation :613
    s["aggregate"] = OFF + (8 + 2 * OFF + att + p["proof_agg"]) + sig
    s["merged proof"] = OFF + (8 + 2 * OFF + att + p["proof_block"]) + sig
    # an aggregate head vote is a HeadVote: the data and a credential for each voter (eip8453-validator.md:585,
    # get_aggregate_head_vote; beacon-chain :842, :862), assumed here to carry all the slot's voters
    head_vote = OFF + HEADVOTE_DATA + voters * (8 + vrf)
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
        # seats from the slot's committees (compute_ptc: pq-beacon-chain.md:1192, izar-beacon-chain.md:1400), filled
        # by a walk through the candidates in order that accepts each with probability balance / maximum balance
        # (compute_balance_weighted_selection, shuffle_indices False: gloas-beacon-chain.md:1239, izar :1317); a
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
    if v == "orbit":                                     # no aggregators (izar-validator.md:772), no sync committee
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


FLOOR_GAS_PER_BYTE = 64    # EIP-7976's calldata floor, TOTAL_COST_FLOOR_PER_TOKEN 16 x 4 (eip-7976 at 1465ee1f10,
                           # lines 35, 41), which EIP-8141 applies to every byte of a frame (eip-8141 at 1465ee1f10,
                           # lines 71, 574-579); Glamsterdam schedules EIP-7976 (eip-7773 at 1465ee1f10, line 34)
STANDARD_GAS_PER_BYTE = 16  # the standard side's price of a non-zero byte: 4 tokens of STANDARD_TOKEN_COST 4
                            # (eip-7976 :35-41; a proof frame's proof is priced as all non-zero, eip-8141 :549-553)
TX_BASE_COST = 12_000      # EIP-2780 (eip-2780 at 1465ee1f10, line 40), scheduled for Glamsterdam (eip-7773 :24)
FRAME_TX_INTRINSIC_COST = 9_000   # a frame transaction's base in its floor (eip-8141 at 1465ee1f10, :37, :581); every
                                  # post-quantum mode here is a frame transaction (EIP-8288 requires EIP-8141)
MEDIAN_GAS = 28.9e6        # mainnet's median gas used, 2026-09-10..16 at 60M, the sample of payload and tx_count
                           # (notes/references/mainnet-payload-sizes-2026-09.md, line 20)
ECDSA_VERIFY_GAS = 3_000   # SECP256K1_VERIFIER's verification gas (eip-8141 :280)
LEANSPHINCS = dict(sig=6772, key=40, rate=48, verify=23_500)   # EIP-8141's LEANSPHINCS_VERIFIER (:281): a 40 B
                           # key, a 6,772 B signature, 23,500 gas; its proof's floor is PROOF_FLOOR_GAS_PER_BYTE 48
LEANSTARK_VERIFICATION_GAS = 30_000   # EIP-8288 at 7188434ff8 (refs/eip-8288-7188434ff8.md:42, :430-436): added to a
                                      # transaction's intrinsic and floor gas for each dependency triple

TX_SCENARIOS = [
    ("ECDSA, as today", dict(tx_mode="ecdsa")),
    ("Falcon-512, the key kept in state: 666 B signature", dict(tx_mode="inline", tx_sig=666, tx_key=0)),
    ("Falcon-512, 666 B signature and 897 B key", dict(tx_mode="inline", tx_sig=666, tx_key=897)),
    ("ML-DSA-44, the key kept in state: 2,420 B signature", dict(tx_mode="inline", tx_sig=2420, tx_key=0)),
    ("ML-DSA-44, 2,420 B signature and 1,312 B key", dict(tx_mode="inline", tx_sig=2420, tx_key=1312)),
    ("leanSPHINCS as EIP-8141 has it: 6,772 B signature at 48 gas a byte, 40 B key",
     dict(tx_mode="inline", tx_sig=LEANSPHINCS["sig"], tx_key=LEANSPHINCS["key"], tx_rate=LEANSPHINCS["rate"],
          tx_verify=LEANSPHINCS["verify"])),
    ("EIP-8288 as read: 96 B a transaction, one recursive STARK", dict(tx_mode="eip8288")),
    ("EIP-8288 with its open update: the stripped signature keeps its floor", dict(tx_mode="eip8288-12787")),
]


def tx_table(p):
    """For each way of signing transactions, at the PQ payload's gas: the gas a transaction pays, the transactions
    a block holds, the envelope and a node's floor (8 columns) under each design."""
    designs = [("PQ-Gasper", "pqg", {}), ("EIP-8453", "pqdc", {"dc_aggs": "none"}), ("pq-orbit", "orbit", {})]
    lines = ["| transactions | gas a transaction (k) | transactions a block | their bytes (MB) | payload envelope | "
             + " | ".join(d[0] for d in designs) + " |",
             "|---|---:|---:|---:|---:|" + "---:|" * len(designs)]
    for name, over in TX_SCENARIOS:
        q = dict(p, **over)
        n, tb, _ = tx_block(q)
        g = tx_shape(q)[1]
        env = sizes("pqg", q)["payload envelope"]
        row = [f"{total(floors(v, dict(q, **o))['node']) / MB:.2f}" for _, v, o in designs]
        lines.append(f"| {name} | {g / 1e3:.0f} | {n:,.0f} | {tb / MB:.2f} | {env / MB:.2f} | " + " | ".join(row) + " |")
    full = dict(p, gas_scale=200 / MEDIAN_GAS * 1e6)
    lines.append("")
    lines.append(f"At the 200M limit itself (gas_scale {full['gas_scale']:.2f}): " + "; ".join(
        f"{name.split(':')[0]}: {tx_block(dict(full, **over))[0]:,.0f} transactions, "
        f"{tx_block(dict(full, **over))[1] / MB:.2f} MB" for name, over in TX_SCENARIOS))
    return "\n".join(lines)


# --- the largest payload Glamsterdam's gas rules allow (derived here; no EIP states it) -----------------------
TX_BASE_COST = 12_000            # EIP-2780, inside a transaction's floor too
TX_MAX_GAS_LIMIT = 1 << 24       # a transaction's execution cap (EIP-8037 at 7620737a0a, :77-78)
TX_OTHER_BYTES = 110             # a transaction's bytes besides its calldata; an estimate
COLD_READ_GAS = 2_100 + 25       # a cold storage read (EIP-8038's COLD_STORAGE_ACCESS) and about 25 gas of loop
COLD_ACCOUNT_GAS = 3_000         # the call to the contract that reads (EIP-8038)
KEY_BYTES = 33                   # a storage key in the access list: 32 B and its RLP prefix (EIP-7928)
CPSB, ACCOUNT_STATE_BYTES, MAX_CODE = 1_530, 120, 24_576    # EIP-8037's state gas a byte; its bytes a new account


def worst_payload(gas, zeros=False):
    """{part: bytes} of the largest payload a block of `gas` can hold with ordinary transactions. Every transaction
    is full of non-zero calldata and pays the floor, 64 gas a byte, of which 16 are its standard cost. The other 48
    let it run code at no further charge, and it spends them on cold storage reads, whose keys the block access list
    carries. zeros: calldata of zero bytes, whose standard cost is 4 gas, frees 60 a byte for reads; that payload is
    larger in SSZ bytes, but its calldata compresses away. EIP-7981 closes the same route through access lists. EIP-8037's separate state budget, as large again, deploys code, which the list carries too."""
    n = -(-gas // TX_MAX_GAS_LIMIT)
    calldata = (gas - n * TX_BASE_COST) / FLOOR_GAS_PER_BYTE
    left = (FLOOR_GAS_PER_BYTE - (4 if zeros else STANDARD_GAS_PER_BYTE)) * calldata - n * COLD_ACCOUNT_GAS
    code = gas / CPSB
    code -= ACCOUNT_STATE_BYTES * math.ceil(code / (MAX_CODE + ACCOUNT_STATE_BYTES))
    return {"transactions": calldata + n * TX_OTHER_BYTES, "storage keys": left // COLD_READ_GAS * KEY_BYTES,
            "code": code}


def worst_params(p, gas=200_000_000):
    """p with the largest payload of worst_payload(gas) in place of the median block's."""
    w = worst_payload(gas)
    s = p["gas_scale"]                       # payload and bal are given at 60M and scaled by gas_scale
    return dict(p, tx_mode="ecdsa", payload=w["transactions"] / s + KIB, bal=(w["storage keys"] + w["code"]) / s)


# (label, the largest payload?, signatures in the block)
WORST_CASES = [("a usual slot", False, 256), ("the largest block", False, MAX_ATTESTATION_SIGNATURES_PER_BLOCK),
               ("the largest payload", True, 256), ("both", True, MAX_ATTESTATION_SIGNATURES_PER_BLOCK)]


def worst_table(p):
    lines = ["| pq-orbit, MB | block | payload envelope | node, 8 columns |", "|---|---:|---:|---:|"]
    for name, big, sigs in WORST_CASES:
        q = dict(worst_params(p) if big else p, block_sigs=sigs)
        s = sizes("orbit", q)
        lines.append(f"| {name} | {s['block'] / MB:.2f} | {s['payload envelope'] / MB:.2f} | "
                     f"{total(floors('orbit', q)['node']) / MB:.2f} |")
    lines.append("")
    for gas in (60_000_000, 200_000_000):
        w = worst_payload(gas)
        lines.append(f"The largest payload at {gas // 10**6}M gas: " + ", ".join(
            f"{k} {v:,.0f} B" for k, v in w.items()) + f"; in all {sum(w.values()):,.0f} B")
    lines.append(f"With zero bytes as calldata, 200M gas: {sum(worst_payload(200_000_000, True).values()):,.0f} B")
    q = worst_params(p)
    lines.append("A node's floor with the largest payload at 200M gas: " + ", ".join(
        f"{n} {total(floors(v, dict(q, **o))['node']) / MB:.2f} MB" for n, v, o in
        (("PQ-Gasper", "pqg", {}), ("EIP-8453", "pqdc", {"dc_aggs": "none"}), ("pq-orbit", "orbit", {}))))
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
    ap.add_argument("cmd", choices=["table", "sizes", "sweep", "txtable", "worst"])
    ap.add_argument("param", nargs="?")
    ap.add_argument("values", nargs="?")
    # dc_aggs is set by each PQ-DC row of VARIANTS, so it is neither an option nor a sweep parameter
    numeric = [k for k, v in DEFAULTS.items() if not isinstance(v, str)]
    for k in numeric:
        ap.add_argument("--" + k.replace("_", "-"), type=type(DEFAULTS[k]), default=DEFAULTS[k])
    ap.add_argument("--tx-mode", choices=["ecdsa", "inline", "eip8288", "eip8288-12787"], default=DEFAULTS["tx_mode"])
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
    elif a.cmd == "worst":
        print(worst_table(p))
    else:
        if a.param not in numeric:
            ap.error(f"sweep takes one of: {', '.join(numeric)}")
        print(sweep(p, a.param, [type(DEFAULTS[a.param])(x) for x in a.values.split(",")]))


if __name__ == "__main__":
    main()
