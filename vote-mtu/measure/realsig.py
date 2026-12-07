"""Sign random 32-byte messages with real leanXMSS keys (py-lean-pq), and make real VRF proofs, so that the
encoder can measure snappy on real signatures in place of random bytes.

Usage: python -I realsig.py <out dir> [n]

Writes <out dir>/xmss-sigs.bin (n signatures back to back), xmss-msgs.bin (the n messages), xmss-pubkey.bin,
vrf-proofs.bin (n proofs back to back) and prints the lengths, the leaf range, each check and the times. The key
is pruned to n leaves starting at a mainnet-like slot, so it builds in seconds; its public key is not the
specification's (leanVM lib.rs lines 6-8), and its signatures have the same layout and length.
"""

import os
import sys
import time

import py_lean_pq as pq

FIRST_LEAF = 15_818_400  # about the mainnet slot of 2026-12-07, as measure/encode uses


def main() -> None:
    out = sys.argv[1]
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 200
    os.makedirs(out, exist_ok=True)
    print("py-lean-pq", pq.__version__, "protocol", pq.PROTOCOL_VERSION)
    seed = bytes(range(32))
    last = FIRST_LEAF + n - 1

    t = time.monotonic()
    sk = pq.XmssSecretKey.from_seed_pruned(seed, FIRST_LEAF, last)
    print(f"xmss key over leaves {sk.leaf_indices}, built in {time.monotonic() - t:.2f} s, public key {len(sk.public_key)} B")

    sigs, msgs = [], []
    t = time.monotonic()
    for i in range(n):
        m = os.urandom(32)
        s = sk.sign(m, FIRST_LEAF + i)
        pq.xmss_verify(sk.public_key, m, s)
        sigs.append(s)
        msgs.append(m)
    dt = time.monotonic() - t
    lens = sorted({len(s) for s in sigs})
    print(f"{n} signatures, lengths {lens}, all verified, {dt:.2f} s ({dt / n * 1000:.1f} ms each)")
    idx = {int.from_bytes(s[:4], "little") for s in sigs}
    print(f"first 4 bytes read as a little-endian leaf index: {min(idx)}..{max(idx)} ({len(idx)} distinct)")

    t = time.monotonic()
    vk = pq.VrfKey.from_seed_pruned(seed, FIRST_LEAF, last + 1)
    proofs = [vk.proof(FIRST_LEAF + i) for i in range(n)]
    for i, p in enumerate(proofs):
        pq.vrf_verify(vk.root(), FIRST_LEAF + i, p)
    print(f"{n} VRF proofs, lengths {sorted({len(p) for p in proofs})}, all verified, {time.monotonic() - t:.2f} s")

    with open(os.path.join(out, "xmss-sigs.bin"), "wb") as f:
        f.write(b"".join(sigs))
    with open(os.path.join(out, "xmss-msgs.bin"), "wb") as f:
        f.write(b"".join(msgs))
    with open(os.path.join(out, "xmss-pubkey.bin"), "wb") as f:
        f.write(sk.public_key)
    with open(os.path.join(out, "vrf-proofs.bin"), "wb") as f:
        f.write(b"".join(proofs))


if __name__ == "__main__":
    main()
