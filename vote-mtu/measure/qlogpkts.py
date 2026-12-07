"""List the 1-RTT packets a quic-go qlog shows, one line each, with their frames.

Usage: python3 qlogpkts.py <file.sqlog> [--min-stream N]

By default it prints every sent 1-RTT packet and every MTU update. A positive N keeps only
the 1-RTT packets that carry a STREAM frame of at least N bytes, plus the MTU updates. The columns are the time (ms, qlog's relative time), the packet number,
the packet's length on the wire (the UDP payload when one packet fills the datagram), its
payload length as quic-go logs it (frames and AEAD tag), the difference (the short header:
first byte, connection id and packet number), and each frame with its length fields.
"""

import json
import sys


def main() -> None:
    path = sys.argv[1]
    min_stream = 0
    if "--min-stream" in sys.argv:
        min_stream = int(sys.argv[sys.argv.index("--min-stream") + 1])
    with open(path, "rb") as f:
        records = f.read().split(b"\x1e")
    for rec in records:
        rec = rec.strip()
        if not rec:
            continue
        ev = json.loads(rec)
        name = ev.get("name")
        data = ev.get("data", {})
        if name == "recovery:mtu_updated":
            print(f"{ev['time']:.6f} mtu_updated {data}")
            continue
        if name != "transport:packet_sent":
            continue
        hdr = data["header"]
        if hdr.get("packet_type") != "1RTT":
            continue
        frames = data.get("frames", [])
        streams = [fr for fr in frames if fr.get("frame_type") == "stream"]
        if not any(fr.get("length", 0) >= min_stream for fr in streams) and min_stream > 0:
            continue
        raw = data["raw"]
        desc = []
        for fr in frames:
            t = fr["frame_type"]
            if t == "stream":
                desc.append(f"stream(id={fr['stream_id']},off={fr.get('offset', 0)},len={fr['length']},fin={fr.get('fin', False)})")
            elif t == "ack":
                desc.append(f"ack({fr.get('acked_ranges')})")
            else:
                desc.append(t)
        print(
            f"{ev['time']:.6f} pn={hdr['packet_number']} dcil={hdr.get('dcil')} len={raw['length']} "
            f"payload={raw.get('payload_length')} diff={raw['length'] - raw.get('payload_length', 0)} "
            f"dgram={data.get('datagram_id')} {' '.join(desc)}"
        )


if __name__ == "__main__":
    main()
