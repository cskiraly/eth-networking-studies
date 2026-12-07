
### Largest sigma (B), gossipsub (with IDONTWANT), framing typical, margin 0 B: one packet / two packets

| vote | QUIC quic-go, 1500 path | QUIC quinn, 1500 path | TCP IPv4, 1500 | TCP IPv6, 1500 | QUIC quic-go, PPPoE 1492 IPv6 | QUIC quic-go, WireGuard 1420 IPv4 | QUIC at the IPv6 minimum MTU 1280 | QUIC's 1200 floor | TCP over Tor to the guard, IPv6 1500 |
|---|---|---|---|---|---|---|---|---|---|
| mainnet SingleAttestation (Electra, BLS) | 1179 / 2591 | 1185 / 2603 | 1155 / 2603 | 1135 / 2563 | 1179 / 2591 | 1109 / 2451 | 963 / 2159 | 933 / 2099 | 740 / 2147 |
| pq SingleAttestation (PQ-Gasper) | 1179 / 2591 | 1185 / 2603 | 1155 / 2603 | 1135 / 2563 | 1179 / 2591 | 1109 / 2451 | 963 / 2159 | 933 / 2099 | 740 / 2147 |
| pq PayloadAttestationMessage (PTC) | 1267 / 2679 | 1273 / 2691 | 1243 / 2691 | 1223 / 2651 | 1267 / 2679 | 1197 / 2539 | 1051 / 2247 | 1021 / 2187 | 828 / 2235 |
| EIP-8453 SingleAttestation (FG) | 1225 / 2637 | 1231 / 2649 | 1201 / 2649 | 1181 / 2609 | 1225 / 2637 | 1155 / 2497 | 1009 / 2205 | 979 / 2145 | 786 / 2193 |
| EIP-8453 HeadVoteMessage | 262 / 1674 | 268 / 1686 | 238 / 1686 | 218 / 1646 | 262 / 1674 | 192 / 1534 | 46 / 1242 | 16 / 1182 | none / 1230 |
| pq-dc HeadVoteMessage (bde2349e1e, no VRF proof) | 1286 / 2698 | 1292 / 2710 | 1262 / 2710 | 1242 / 2670 | 1286 / 2698 | 1216 / 2558 | 1070 / 2266 | 1040 / 2206 | 847 / 2254 |
| leanSpec SignedAttestation | 1185 / 2597 | 1191 / 2609 | 1161 / 2609 | 1141 / 2569 | 1185 / 2597 | 1115 / 2457 | 969 / 2165 | 939 / 2105 | 746 / 2153 |

### Largest sigma (B), waggle, framing typical, margin 0 B: one packet / two packets

| vote | QUIC quic-go, 1500 path | QUIC quinn, 1500 path | TCP IPv4, 1500 | TCP IPv6, 1500 | QUIC quic-go, PPPoE 1492 IPv6 | QUIC quic-go, WireGuard 1420 IPv4 | QUIC at the IPv6 minimum MTU 1280 | QUIC's 1200 floor | TCP over Tor to the guard, IPv6 1500 |
|---|---|---|---|---|---|---|---|---|---|
| pq SingleAttestation (PQ-Gasper) | 1225 / 2637 | 1231 / 2649 | n/a | n/a | 1225 / 2637 | 1155 / 2497 | 1009 / 2205 | 979 / 2145 | n/a |
| pq PayloadAttestationMessage (PTC) | 1319 / 2731 | 1325 / 2743 | n/a | n/a | 1319 / 2731 | 1249 / 2591 | 1103 / 2299 | 1073 / 2239 | n/a |
| EIP-8453 SingleAttestation (FG) | 1264 / 2676 | 1270 / 2688 | n/a | n/a | 1264 / 2676 | 1194 / 2536 | 1048 / 2244 | 1018 / 2184 | n/a |
| EIP-8453 HeadVoteMessage | 296 / 1708 | 302 / 1720 | n/a | n/a | 296 / 1708 | 226 / 1568 | 80 / 1276 | 50 / 1216 | n/a |
| pq-dc HeadVoteMessage (bde2349e1e, no VRF proof) | 1320 / 2732 | 1326 / 2744 | n/a | n/a | 1320 / 2732 | 1250 / 2592 | 1104 / 2300 | 1074 / 2240 | n/a |
| leanSpec SignedAttestation | 1233 / 2645 | 1239 / 2657 | n/a | n/a | 1233 / 2645 | 1163 / 2505 | 1017 / 2213 | 987 / 2153 | n/a |

### leanXMSS parameter sets against one-packet budgets (typical framing, margin 0 B)

| w | chain length | v | h | index (B) | sigma (B) | built by the pin | h meets lib.rs:120's index rule | years at one leaf a slot, 12 s / 4 s | pq_att 1 pkt quic-go 1441 (<= 1179) | pq_att 1 pkt TCP IPv6 (<= 1135) | pq_att 1 pkt at 1280 (quinn) (<= 963) | dc_att 1 pkt quic-go 1441 (<= 1225) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 128 | 32 | 4 | 2580 | no | yes | 1,633.2 / 544.4 | no | no | no | no |
| 2 | 4 | 64 | 32 | 4 | 1556 | yes | yes | 1,633.2 / 544.4 | no | no | no | no |
| 2 | 4 | 64 | 28 | 4 | 1492 | no | no | 102.1 / 34.0 | no | no | no | no |
| 2 | 4 | 64 | 24 | 3 | 1427 | no | yes | 6.4 / 2.1 | no | no | no | no |
| 3 | 8 | 42 | 32 | 4 | 1204 | no | yes | 1,633.2 / 544.4 | no | no | no | fits |
| 3 | 8 | 42 | 28 | 4 | 1140 | no | no | 102.1 / 34.0 | fits | no | no | fits |
| 3 | 8 | 42 | 24 | 3 | 1075 | no | yes | 6.4 / 2.1 | fits | fits | no | fits |
| 4 | 16 | 32 | 32 | 4 | 1044 | no | yes | 1,633.2 / 544.4 | fits | fits | no | fits |
| 4 | 16 | 32 | 28 | 4 | 980 | no | no | 102.1 / 34.0 | fits | fits | no | fits |
| 4 | 16 | 32 | 24 | 3 | 915 | no | yes | 6.4 / 2.1 | fits | fits | fits | fits |
| 8 | 256 | 16 | 32 | 4 | 788 | no | yes | 1,633.2 / 544.4 | fits | fits | fits | fits |

leanXMSS as specified (w = 2, h = 32): 1556 B; leanSpec PROD_CONFIG: 2536 B
