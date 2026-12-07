"""crosscheck.py: the floor of each tier in the full-slot simulations, against the bytes those runs measured.

The runs: "Gossipsub and SEACAST over a full post-quantum slot" (draft, 5 December 2026),
https://notes.ethereum.org/@cskiraly/pq-slot-over-seacast. Its scenario (its Tables 1 and 2):
1,000 nodes; one block of 274,432 B, one payload of 1,048,576 B, 128 columns of 43,008 B, 1,953 votes of
2,548 B in each of 2 vote subnets, 16 to 64 aggregates of 266,240 B (16 a slot under SEACAST, its §1.2), and
512 PTC votes of 2,454 B. A node joins 8, 16 or 128 column topics by tier, and some nodes join the vote subnets.

The floor here is the model's: one copy of each message on each topic the node joins, with 16 aggregates (one a
committee, as every SEACAST slot sent). The measured bytes are its Table 9: the socket bytes the tier's median node
received a slot, least to most over 3 seeds x 4 slots, which include incomplete messages and traffic of other
slots. Their ratio is the median node's socket bytes over that 16-aggregate SSZ floor with no vote subnet. A ratio
above 1 is consistent with the floor but does not validate it; one below 1 would not prove a term missing either,
since socket bytes are compressed and can miss incomplete messages. Under both gossipsub arms later
aggregators sent too in a few slots, up to 35 aggregates in one (§1.2), so their ratio can be up to 1.7 times the
multiple over that slot's own floor; Table 9 gives no per-slot counts to correct it.

Run: python3 -I crosscheck.py
"""
MB = 1e6

BLOCK, PAYLOAD, COLUMN, VOTE, AGG, PTC = 274_432, 1_048_576, 43_008, 2_548, 266_240, 2_454
VOTES_PER_SUBNET = 1_953
COMMON = BLOCK + PAYLOAD + 16 * AGG + 512 * PTC   # every node joins these topics; 16 aggregates (SEACAST's count)

# tier: (column topics, vote subnets of the median node, its Table 1 members a subnet / tier size)
TIERS = {
    "Pools":   (128, 2),     # 100 of 100 in each subnet
    "VPS":     (16, 0),      # 75 of 600 in each: the median node is in none
    "200/100": (8, 0),       # 6 of 100 in each
    "100/50":  (8, 0),
    "50/25":   (8, 0),       # none
}

# Table 9, MB a slot, the tier's median node, (least, most)
MEASURED = {
    "Pools":   {"gossipsub": (131.2, 170.6), "improved gossipsub": (115.0, 145.1), "SEACAST": (70.2, 105.5)},
    "VPS":     {"gossipsub": (51.5, 79.1), "improved gossipsub": (44.5, 47.2), "SEACAST": (18.8, 28.9)},
    "200/100": {"gossipsub": (67.5, 157.6), "improved gossipsub": (49.9, 57.3), "SEACAST": (17.5, 24.2)},
    "100/50":  {"gossipsub": (74.8, 150.0), "improved gossipsub": (60.9, 82.7), "SEACAST": (19.3, 22.3)},
    "50/25":   {"gossipsub": (67.2, 75.0), "improved gossipsub": (41.6, 75.0), "SEACAST": (18.6, 21.2)},
}
CAPPED = {("100/50", "gossipsub"), ("50/25", "gossipsub"), ("50/25", "improved gossipsub")}  # link full (§2.3)


def main():
    print("| tier | floor, 16 aggregates (MB) | arm | measured (MB) | measured / floor |")
    print("|---|---:|---|---:|---:|")
    for tier, (cols, subnets) in TIERS.items():
        floor = COMMON + cols * COLUMN + subnets * VOTES_PER_SUBNET * VOTE
        for arm, (lo, hi) in MEASURED[tier].items():
            note = " (link full)" if (tier, arm) in CAPPED else ""
            print(f"| {tier} | {floor / MB:.2f} | {arm} | {lo}-{hi}{note} | "
                  f"{lo * MB / floor:.1f}-{hi * MB / floor:.1f} |")


if __name__ == "__main__":
    main()
