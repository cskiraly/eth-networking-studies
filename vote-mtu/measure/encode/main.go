// Command encode builds sample votes of each type as SSZ, compresses them with the snappy
// encoder Prysm pins (upstream and a research build alike), and frames them as the gossip layer does, with go-libp2p-pubsub's own
// protobuf types (and go-waggle's for the Waggle column). It prints one row per sample and
// layer so that budget.py can read the measured sizes.
//
// Every container here is one of the specifications' fixed-size SSZ containers, so its
// encoding is its fields' little-endian bytes in order (lean's Signature keeps three offsets
// inside it, written out). Roots are random bytes, and so are signatures and VRF branches except
// in the real_* rows (REAL_DIR below); the other fields take values of the size a live network has.
package main

import (
	"crypto/rand"
	"encoding/binary"
	"encoding/hex"
	"fmt"
	mrand "math/rand/v2"
	"os"
	"path/filepath"
	"strings"

	"github.com/golang/snappy"
	pubsubpb "github.com/libp2p/go-libp2p-pubsub/pb"
	wagglepb "github.com/sukunrt/go-waggle/pb"
	"google.golang.org/protobuf/proto"
)

type enc struct{ b []byte }

func (e *enc) u64(v uint64) { e.b = binary.LittleEndian.AppendUint64(e.b, v) }
func (e *enc) u32(v uint32) { e.b = binary.LittleEndian.AppendUint32(e.b, v) }
func (e *enc) u8(v uint8)   { e.b = append(e.b, v) }
func (e *enc) rnd(n int) {
	x := make([]byte, n)
	_, _ = rand.Read(x)
	e.b = append(e.b, x...)
}
func (e *enc) raw(x []byte) { e.b = append(e.b, x...) }

// koala appends n KoalaBear field elements, each a uniform value below p = 2^31 - 2^24 + 1,
// as 4-byte little-endian words (leanSpec's P_BYTES).
func (e *enc) koala(n int, r *mrand.Rand) {
	const p = 0x7F000001
	for range n {
		e.u32(uint32(r.Uint64N(p)))
	}
}

func root() []byte { x := make([]byte, 32); _, _ = rand.Read(x); return x }

const mainnetSlot = 15_818_400 // about 2026-12-07 on mainnet (genesis 2020-12-01, 7,200 slots a day)

// phase0AttestationData: slot, index, beacon_block_root, source (epoch, root), target (epoch, root).
func phase0AttestationData(e *enc, slot, index uint64, head, target []byte) {
	e.u64(slot)
	e.u64(index)
	e.raw(head)
	e.u64(slot/32 - 1)
	e.raw(root())
	e.u64(slot / 32)
	e.raw(target)
}

// randSig is n random bytes in a signature's place, the first four a random uint32 (an XMSS leaf
// index, or BLS bytes).
func randSig(r *mrand.Rand, n int) []byte {
	e := &enc{}
	e.u32(r.Uint32())
	e.rnd(n - 4)
	return e.b
}

// singleAttestation: committee_index, attester_index, data, signature (Electra and pq).
func singleAttestation(r *mrand.Rand, committees uint64, dataIndex uint64, sig []byte, targetIsHead bool) []byte {
	e := &enc{}
	slot := uint64(mainnetSlot) + r.Uint64N(32)
	e.u64(r.Uint64N(committees))
	e.u64(r.Uint64N(2_200_000))
	head := root()
	target := root()
	if targetIsHead {
		target = head
	}
	phase0AttestationData(e, slot, dataIndex, head, target)
	e.raw(sig)
	return e.b
}

// payloadAttestationMessage: validator_index, data (beacon_block_root, slot, payload_present,
// blob_data_available), signature.
func payloadAttestationMessage(r *mrand.Rand, sig []byte) []byte {
	e := &enc{}
	e.u64(r.Uint64N(2_200_000))
	e.raw(root())
	e.u64(uint64(mainnetSlot) + r.Uint64N(32))
	e.u8(1)
	e.u8(1)
	e.raw(sig)
	return e.b
}

// eip8453SingleAttestation: committee_index, attester_index, data (target (height, root),
// timeout, finality (height, root)), signature, round.
func eip8453SingleAttestation(r *mrand.Rand, sig []byte) []byte {
	e := &enc{}
	e.u64(r.Uint64N(2048))
	e.u64(r.Uint64N(2_200_000))
	h := 60_000 + r.Uint64N(1000)
	e.u64(h)
	e.raw(root())
	e.u8(0)
	e.u64(h - 1)
	e.raw(root())
	e.raw(sig)
	e.u64(uint64(mainnetSlot) / 8)
	return e.b
}

// headVoteMessage: validator_index, data (slot, beacon_block_root, payload_status), signature,
// and on the pq branch's EIP-8453 a proof (a VRFProof: VRF_TREE_DEPTH + 1 = 32 Bytes32). The
// older pq-dc branch (bde2349e1e) has no proof: its head voters are a public committee.
func headVoteMessage(r *mrand.Rand, sig, proof []byte) []byte {
	e := &enc{}
	e.u64(r.Uint64N(2_200_000))
	e.u64(uint64(mainnetSlot) + r.Uint64N(32))
	e.raw(root())
	e.u8(2)
	e.raw(sig)
	e.raw(proof) // nil on pq-dc
	return e.b
}

// leanSignedAttestation: validator_index, data (slot, head, target, source: each (root, slot)),
// then the Signature inline: leanSpec's Signature declares a fixed size (fixed_size() in
// containers.py), and its SSZ library (ssz-specs v0.1.0, ssz_base.py is_fixed_size) then treats it
// as fixed, so the parent writes no offset for it. Inside it: offset(path), rho (7 field elements),
// offset(hashes), then path = HashTreeOpening (offset(siblings), 32 digests of 8 field elements),
// then hashes (46 digests).
func leanSignedAttestation(r *mrand.Rand) []byte {
	e := &enc{}
	slot := uint64(40_000) + r.Uint64N(1000)
	e.u64(r.Uint64N(4096))
	e.u64(slot)
	for i := range 3 {
		e.raw(root())
		e.u64(slot - uint64(i))
	}
	const pathLen = 4 + 32*32
	e.u32(4 + 28 + 4)                   // offset of path within Signature
	e.koala(7, r)                       // rho
	e.u32(uint32(4 + 28 + 4 + pathLen)) // offset of hashes
	e.u32(4)                            // offset of siblings within HashTreeOpening
	e.koala(32*8, r)
	e.koala(46*8, r)
	return e.b
}

func forkDigest() string { x := make([]byte, 4); _, _ = rand.Read(x); return hex.EncodeToString(x) }

// rpcLen is the length of one gossipsub RPC carrying one published message, as
// go-libp2p-pubsub frames it on the stream: the uvarint length prefix, then the RPC. The
// Message has data and topic only, as Ethereum's StrictNoSign policy requires (no from,
// seqno, signature or key).
func rpcLen(data []byte, topic string) (msgLen, rpcLen, framed int) {
	m := &pubsubpb.Message{Data: data, Topic: &topic}
	rpc := &pubsubpb.RPC{Publish: []*pubsubpb.Message{m}}
	b, err := proto.Marshal(rpc)
	if err != nil {
		panic(err)
	}
	var pre [binary.MaxVarintLen64]byte
	return proto.Size(m), len(b), binary.PutUvarint(pre[:], uint64(len(b))) + len(b)
}

// waggleLen frames one vote as go-waggle's attestation simulation does: an ObjectPieces
// message whose objectID is a 32-byte hash of the vote data and whose pieces are the data
// followed by a 4-byte vote id and the signature, after a uvarint length (the topic travels
// once, when the topic stream opens).
func waggleLen(data, piece []byte) int {
	id := root()
	pieces := append([]byte{}, data...)
	pieces = binary.LittleEndian.AppendUint32(pieces, 7)
	pieces = append(pieces, piece...)
	m := &wagglepb.ObjectPieces{ObjectID: id, Pieces: pieces}
	b, err := proto.Marshal(m)
	if err != nil {
		panic(err)
	}
	var pre [binary.MaxVarintLen64]byte
	return binary.PutUvarint(pre[:], uint64(len(b))) + len(b)
}

type sample struct {
	kind, topic string
	ssz         []byte
	dataLen     int // the vote's bytes other than the signature (and VRF proof)
	sigLen      int
}

func main() {
	// An argument keeps only the kinds that start with it, so that a kind added later can be
	// measured without redrawing the rows already measured.
	only := ""
	if len(os.Args) > 1 {
		only = os.Args[1]
	}
	// REAL_DIR names a directory with real leanXMSS signatures (xmss-sigs.bin, 1,556 B each) and
	// VRF proofs (vrf-proofs.bin, 1,024 B each) that measure/realsig.py made with py-lean-pq; the
	// real_* rows then carry them in place of random bytes.
	var realSigs, realProofs []byte
	if d := os.Getenv("REAL_DIR"); d != "" {
		var err error
		if realSigs, err = os.ReadFile(filepath.Join(d, "xmss-sigs.bin")); err != nil {
			panic(err)
		}
		if realProofs, err = os.ReadFile(filepath.Join(d, "vrf-proofs.bin")); err != nil {
			panic(err)
		}
	}
	n := 200
	r := mrand.New(mrand.NewPCG(1, 2))
	fmt.Println("kind\tsample\tssz\tsnappy\tsnappy_minus_ssz\tmsg_pb\trpc_pb\trpc_framed\ttopic_len\twaggle_framed")
	for i := range n {
		fd := forkDigest()
		var ss []sample
		sub := r.Uint64N(64)
		ss = append(ss, sample{"mainnet_single_attestation", fmt.Sprintf("/eth2/%s/beacon_attestation_%d/ssz_snappy", fd, sub),
			singleAttestation(r, 64, 0, randSig(r, 96), i%32 == 0), 144, 96})
		type sigSrc struct {
			prefix string
			sig    []byte
			proof  []byte
		}
		var srcs []sigSrc
		for _, sig := range []int{2404, 1556} {
			srcs = append(srcs, sigSrc{"", randSig(r, sig), randSig(r, 32*32)})
		}
		if realSigs != nil {
			const sigLen, proofLen = 1556, 32 * 32
			if len(realSigs) < (i+1)*sigLen || len(realProofs) < (i+1)*proofLen {
				fmt.Fprintln(os.Stderr, "REAL_DIR holds fewer than 200 signatures or proofs")
				os.Exit(1)
			}
			srcs = append(srcs, sigSrc{"real_", realSigs[i*sigLen : (i+1)*sigLen], realProofs[i*proofLen : (i+1)*proofLen]})
		}
		for _, src := range srcs {
			sig := len(src.sig)
			sub := r.Uint64N(16)
			ss = append(ss, sample{fmt.Sprintf("%spq_single_attestation_%d", src.prefix, sig), fmt.Sprintf("/eth2/%s/beacon_attestation_%d/ssz_snappy", fd, sub),
				singleAttestation(r, 16, r.Uint64N(2), src.sig, i%32 == 0), 144, sig})
			ss = append(ss, sample{fmt.Sprintf("%spq_payload_attestation_message_%d", src.prefix, sig), fmt.Sprintf("/eth2/%s/payload_attestation_message/ssz_snappy", fd),
				payloadAttestationMessage(r, src.sig), 50, sig})
			ss = append(ss, sample{fmt.Sprintf("%seip8453_single_attestation_%d", src.prefix, sig), fmt.Sprintf("/eth2/%s/attestation_%d/ssz_snappy", fd, sub),
				eip8453SingleAttestation(r, src.sig), 105, sig})
			ss = append(ss, sample{fmt.Sprintf("%seip8453_head_vote_message_%d", src.prefix, sig), fmt.Sprintf("/eth2/%s/head_vote/ssz_snappy", fd),
				headVoteMessage(r, src.sig, src.proof), 49 + 1024, sig})
			ss = append(ss, sample{fmt.Sprintf("%spqdc_head_vote_message_%d", src.prefix, sig), fmt.Sprintf("/eth2/%s/head_vote/ssz_snappy", fd),
				headVoteMessage(r, src.sig, nil), 49, sig})
		}
		ss = append(ss, sample{"lean_signed_attestation", fmt.Sprintf("/leanconsensus/%s/attestation_%d/ssz_snappy", fd, r.Uint64N(4)),
			leanSignedAttestation(r), 136, 2536})
		for _, s := range ss {
			if !strings.HasPrefix(s.kind, only) {
				continue
			}
			if len(s.ssz) != s.dataLen+s.sigLen {
				fmt.Fprintf(os.Stderr, "%s: ssz %d != %d + %d\n", s.kind, len(s.ssz), s.dataLen, s.sigLen)
				os.Exit(1)
			}
			c := snappy.Encode(nil, s.ssz)
			ml, rl, rf := rpcLen(c, s.topic)
			w := waggleLen(s.ssz[:s.dataLen], s.ssz[s.dataLen:])
			fmt.Printf("%s\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\n", s.kind, i, len(s.ssz), len(c), len(c)-len(s.ssz), ml, rl, rf, len(s.topic), w)
		}
	}
}
