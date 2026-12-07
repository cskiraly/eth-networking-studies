
### Largest sigma (B), gossipsub, framing typical, margin 0 B: one packet / two packets

| vote | QUIC quic-go, 1500 path | QUIC quinn, 1500 path | TCP IPv4, 1500 | TCP IPv6, 1500 | QUIC quic-go, PPPoE 1492 IPv6 | QUIC quic-go, WireGuard 1420 IPv4 | QUIC at the IPv6 minimum MTU 1280 | QUIC's 1200 floor | TCP over Tor to the guard, IPv6 1500 |
|---|---|---|---|---|---|---|---|---|---|
| mainnet SingleAttestation (Electra, BLS) | 1206 / 2618 | 1212 / 2630 | 1212 / 2660 | 1192 / 2620 | 1206 / 2618 | 1136 / 2478 | 990 / 2186 | 960 / 2126 | 740 / 2204 |
| pq SingleAttestation (PQ-Gasper) | 1206 / 2618 | 1212 / 2630 | 1212 / 2660 | 1192 / 2620 | 1206 / 2618 | 1136 / 2478 | 990 / 2186 | 960 / 2126 | 740 / 2204 |
| pq PayloadAttestationMessage (PTC) | 1294 / 2706 | 1300 / 2718 | 1300 / 2748 | 1280 / 2708 | 1294 / 2706 | 1224 / 2566 | 1078 / 2274 | 1048 / 2214 | 828 / 2292 |
| EIP-8453 SingleAttestation (FG) | 1252 / 2664 | 1258 / 2676 | 1258 / 2706 | 1238 / 2666 | 1252 / 2664 | 1182 / 2524 | 1036 / 2232 | 1006 / 2172 | 786 / 2250 |
| EIP-8453 HeadVoteMessage | 289 / 1701 | 295 / 1713 | 295 / 1743 | 275 / 1703 | 289 / 1701 | 219 / 1561 | 73 / 1269 | 43 / 1209 | none / 1287 |
| pq-dc HeadVoteMessage (bde2349e1e, no VRF proof) | 1313 / 2725 | 1319 / 2737 | 1319 / 2767 | 1299 / 2727 | 1313 / 2725 | 1243 / 2585 | 1097 / 2293 | 1067 / 2233 | 847 / 2311 |
| leanSpec SignedAttestation | 1212 / 2624 | 1218 / 2636 | 1218 / 2666 | 1198 / 2626 | 1212 / 2624 | 1142 / 2484 | 996 / 2192 | 966 / 2132 | 746 / 2210 |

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

| w | chain length | v | h | index (B) | sigma (B) | built by the pin | h meets lib.rs:120's index rule | years at one leaf a slot, 12 s / 4 s | pq_att 1 pkt quic-go 1441 (<= 1206) | pq_att 1 pkt TCP IPv6 (<= 1192) | pq_att 1 pkt at 1280 (quinn) (<= 990) | dc_att 1 pkt quic-go 1441 (<= 1252) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 128 | 32 | 4 | 2580 | no | yes | 1,633.2 / 544.4 | no | no | no | no |
| 2 | 4 | 64 | 32 | 4 | 1556 | yes | yes | 1,633.2 / 544.4 | no | no | no | no |
| 2 | 4 | 64 | 28 | 4 | 1492 | no | no | 102.1 / 34.0 | no | no | no | no |
| 2 | 4 | 64 | 24 | 3 | 1427 | no | yes | 6.4 / 2.1 | no | no | no | no |
| 3 | 8 | 42 | 32 | 4 | 1204 | no | yes | 1,633.2 / 544.4 | fits | no | no | fits |
| 3 | 8 | 42 | 28 | 4 | 1140 | no | no | 102.1 / 34.0 | fits | fits | no | fits |
| 3 | 8 | 42 | 24 | 3 | 1075 | no | yes | 6.4 / 2.1 | fits | fits | no | fits |
| 4 | 16 | 32 | 32 | 4 | 1044 | no | yes | 1,633.2 / 544.4 | fits | fits | no | fits |
| 4 | 16 | 32 | 28 | 4 | 980 | no | no | 102.1 / 34.0 | fits | fits | fits | fits |
| 4 | 16 | 32 | 24 | 3 | 915 | no | yes | 6.4 / 2.1 | fits | fits | fits | fits |
| 8 | 256 | 16 | 32 | 4 | 788 | no | yes | 1,633.2 / 544.4 | fits | fits | fits | fits |

leanXMSS as specified (w = 2, h = 32): 1556 B; leanSpec PROD_CONFIG: 2536 B
