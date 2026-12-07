#!/bin/bash
# Capture the TCP segments of votes between two go-libp2p hosts (main.go, built static) inside a throwaway container
# whose loopback MTU is set to 1,500 B, so TCP segments the stream as on a 1,500-byte path (MSS 1,460, 1,448 B of
# data with Linux's 12-byte timestamp option). The container has its own network namespace and only NET_ADMIN (to set
# the MTU) and NET_RAW (for tcpdump); nothing on the host's network is touched. tcpdump comes from Alpine's packages.
# Output in <outdir>: run.txt (the program's publish times), lo.txt, cap.pcap and cap.txt (tcpdump -nn -tt).
# Usage: CGO_ENABLED=0 go build -buildvcs=false -o <bin> .   then   [REPEAT=5] bash capture.sh <bin> <outdir> <size>...
set -eu
BIN=$(realpath "$1"); OUT=$(realpath -m "$2"); shift 2
mkdir -p "$OUT"
docker run --rm --name "vote-mtu-tcpcap-$$" --cap-add NET_ADMIN --cap-add NET_RAW --cpuset-cpus 0-7 --memory 2g \
  --sysctl net.ipv6.conf.all.disable_ipv6=0 --sysctl net.ipv6.conf.lo.disable_ipv6=0 \
  -v "$BIN":/tcpvote:ro -v "$OUT":/out -e REPEAT="${REPEAT:-5}" -e ADDR="${ADDR:-}" -e OFFLOAD="${OFFLOAD:-off}" \
  -e HOSTID="$(id -u):$(id -g)" alpine:3.24 sh -c '
    apk add -q --no-cache tcpdump ethtool > /dev/null || exit 1
    ip link set lo mtu 1500 && ip link show lo | head -1 > /out/lo.txt
    # With TSO and GSO on (the loopback default), tcpdump sees a vote as one super-segment, cut only after the tap.
    ethtool -K lo tso "$OFFLOAD" gso "$OFFLOAD" && ethtool -k lo | grep -E "^(tcp-segmentation|generic-segmentation)-offload" >> /out/lo.txt
    tcpdump -i lo -nn -tt -U -w /out/cap.pcap tcp 2> /out/tcpdump.err & TD=$!
    sleep 1
    nice -n 10 /tcpvote "$@" > /out/run.txt 2>&1; RC=$?
    sleep 1; kill $TD; wait $TD
    tcpdump -nn -tt -r /out/cap.pcap > /out/cap.txt 2> /dev/null
    echo "rc=$RC" >> /out/run.txt
    chown -R "$HOSTID" /out' sh "$@"
