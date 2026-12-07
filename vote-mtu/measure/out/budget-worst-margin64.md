
### Largest sigma (B), gossipsub (with IDONTWANT), framing worst, margin 64 B: one packet / two packets

| vote | QUIC quic-go, 1500 path | QUIC quinn, 1500 path | TCP IPv4, 1500 | TCP IPv6, 1500 | QUIC quic-go, PPPoE 1492 IPv6 | QUIC quic-go, WireGuard 1420 IPv4 | QUIC at the IPv6 minimum MTU 1280 | QUIC's 1200 floor | TCP over Tor to the guard, IPv6 1500 |
|---|---|---|---|---|---|---|---|---|---|
| mainnet SingleAttestation (Electra, BLS) | 1102 / 2501 | 1113 / 2523 | 1091 / 2539 | 1071 / 2499 | 1102 / 2501 | 1032 / 2361 | 891 / 2079 | 861 / 2019 | 656 / 2063 |
| pq SingleAttestation (PQ-Gasper) | 1102 / 2501 | 1113 / 2523 | 1091 / 2539 | 1071 / 2499 | 1102 / 2501 | 1032 / 2361 | 891 / 2079 | 861 / 2019 | 656 / 2063 |
| pq PayloadAttestationMessage (PTC) | 1190 / 2589 | 1201 / 2611 | 1179 / 2627 | 1159 / 2587 | 1190 / 2589 | 1120 / 2449 | 979 / 2167 | 949 / 2107 | 744 / 2151 |
| EIP-8453 SingleAttestation (FG) | 1148 / 2547 | 1159 / 2569 | 1137 / 2585 | 1117 / 2545 | 1148 / 2547 | 1078 / 2407 | 937 / 2125 | 907 / 2065 | 702 / 2109 |
| EIP-8453 HeadVoteMessage | 185 / 1584 | 196 / 1606 | 174 / 1622 | 154 / 1582 | 185 / 1584 | 115 / 1444 | none / 1162 | none / 1102 | none / 1146 |
| pq-dc HeadVoteMessage (bde2349e1e, no VRF proof) | 1209 / 2608 | 1220 / 2630 | 1198 / 2646 | 1178 / 2606 | 1209 / 2608 | 1139 / 2468 | 998 / 2186 | 968 / 2126 | 763 / 2170 |
| leanSpec SignedAttestation | 1108 / 2507 | 1119 / 2529 | 1097 / 2545 | 1077 / 2505 | 1108 / 2507 | 1038 / 2367 | 897 / 2085 | 867 / 2025 | 662 / 2069 |

### Largest sigma (B), waggle, framing worst, margin 64 B: one packet / two packets

| vote | QUIC quic-go, 1500 path | QUIC quinn, 1500 path | TCP IPv4, 1500 | TCP IPv6, 1500 | QUIC quic-go, PPPoE 1492 IPv6 | QUIC quic-go, WireGuard 1420 IPv4 | QUIC at the IPv6 minimum MTU 1280 | QUIC's 1200 floor | TCP over Tor to the guard, IPv6 1500 |
|---|---|---|---|---|---|---|---|---|---|
| pq SingleAttestation (PQ-Gasper) | 1148 / 2547 | 1159 / 2569 | n/a | n/a | 1148 / 2547 | 1078 / 2407 | 937 / 2125 | 907 / 2065 | n/a |
| pq PayloadAttestationMessage (PTC) | 1242 / 2641 | 1253 / 2663 | n/a | n/a | 1242 / 2641 | 1172 / 2501 | 1031 / 2219 | 1001 / 2159 | n/a |
| EIP-8453 SingleAttestation (FG) | 1187 / 2586 | 1198 / 2608 | n/a | n/a | 1187 / 2586 | 1117 / 2446 | 976 / 2164 | 946 / 2104 | n/a |
| EIP-8453 HeadVoteMessage | 219 / 1618 | 230 / 1640 | n/a | n/a | 219 / 1618 | 149 / 1478 | 8 / 1196 | none / 1136 | n/a |
| pq-dc HeadVoteMessage (bde2349e1e, no VRF proof) | 1243 / 2642 | 1254 / 2664 | n/a | n/a | 1243 / 2642 | 1173 / 2502 | 1032 / 2220 | 1002 / 2160 | n/a |
| leanSpec SignedAttestation | 1156 / 2555 | 1167 / 2577 | n/a | n/a | 1156 / 2555 | 1086 / 2415 | 945 / 2133 | 915 / 2073 | n/a |

### leanXMSS parameter sets against one-packet budgets (worst framing, margin 64 B)

| w | chain length | v | h | index (B) | sigma (B) | built by the pin | h meets lib.rs:120's index rule | years at one leaf a slot, 12 s / 4 s | pq_att 1 pkt quic-go 1441 (<= 1102) | pq_att 1 pkt TCP IPv6 (<= 1071) | pq_att 1 pkt at 1280 (quinn) (<= 891) | dc_att 1 pkt quic-go 1441 (<= 1148) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 128 | 32 | 4 | 2580 | no | yes | 1,633.2 / 544.4 | no | no | no | no |
| 2 | 4 | 64 | 32 | 4 | 1556 | yes | yes | 1,633.2 / 544.4 | no | no | no | no |
| 2 | 4 | 64 | 28 | 4 | 1492 | no | no | 102.1 / 34.0 | no | no | no | no |
| 2 | 4 | 64 | 24 | 3 | 1427 | no | yes | 6.4 / 2.1 | no | no | no | no |
| 3 | 8 | 42 | 32 | 4 | 1204 | no | yes | 1,633.2 / 544.4 | no | no | no | no |
| 3 | 8 | 42 | 28 | 4 | 1140 | no | no | 102.1 / 34.0 | no | no | no | fits |
| 3 | 8 | 42 | 24 | 3 | 1075 | no | yes | 6.4 / 2.1 | fits | no | no | fits |
| 4 | 16 | 32 | 32 | 4 | 1044 | no | yes | 1,633.2 / 544.4 | fits | fits | no | fits |
| 4 | 16 | 32 | 28 | 4 | 980 | no | no | 102.1 / 34.0 | fits | fits | no | fits |
| 4 | 16 | 32 | 24 | 3 | 915 | no | yes | 6.4 / 2.1 | fits | fits | no | fits |
| 8 | 256 | 16 | 32 | 4 | 788 | no | yes | 1,633.2 / 544.4 | fits | fits | fits | fits |

leanXMSS as specified (w = 2, h = 32): 1556 B; leanSpec PROD_CONFIG: 2536 B
