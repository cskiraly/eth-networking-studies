// Two nodes with a slow link, one plain and one with Gossipsub-Plus, in a network of fast plain nodes that carries the
// traffic of orb-devnet-1: a block of 612 kB, a payload of 83 kB and 256 votes a slot.
// Settings: DOWN and UP (Mbps of the two nodes' links), SLOTS, SEED, FAST (number of fast nodes), SPREAD (mean in ms of an
// exponential delay before a fast node passes on or announces a block, drawn anew for every node and block; default 0),
// DELAYS (such a delay from a measured distribution instead: its quantiles in ms, evenly spaced from the smallest to the
// largest, separated by commas), FIFO (the two nodes' links have one plain queue that holds this many ms of traffic, like their
// routers on the devnet; default 0, FQ-CoDel), EVENTS=1 (prints every arrival, request and announcement of a block at the two nodes).
package slownode

import (
	"context"
	"crypto/sha256"
	"encoding/binary"
	"fmt"
	"math"
	"math/rand/v2"
	"os"
	"slices"
	"strconv"
	"strings"
	"sync"
	"testing"
	"testing/synctest"
	"time"

	pubsub "github.com/libp2p/go-libp2p-pubsub"
	pb "github.com/libp2p/go-libp2p-pubsub/pb"
	"github.com/libp2p/go-libp2p/core/peer"
	"github.com/libp2p/go-libp2p/x/simlibp2p"
	"github.com/marcopolo/simnet"
)

const slot = 12 * time.Second

func setting(name string, def int) int {
	if v, err := strconv.Atoi(os.Getenv(name)); err == nil {
		return v
	}
	return def
}

// delay turns u, uniform in (0, 1], into the delay of a fast node: from the quantiles if there are any, else exponential.
func delay(u float64, mean int, quantiles []float64) time.Duration {
	ms := -math.Log(u) * float64(mean)
	if n := len(quantiles); n > 1 {
		k := min(int(u*float64(n-1)), n-2)
		ms = quantiles[k] + (u*float64(n-1)-float64(k))*(quantiles[k+1]-quantiles[k])
	}
	return time.Duration(ms * float64(time.Millisecond))
}

// One-way latencies in ms between Europe, the US east and west coasts and Singapore.
var oneWay = [4][4]float64{{6, 40, 70, 85}, {40, 6, 33, 110}, {70, 33, 6, 85}, {85, 110, 85, 6}}

type copyOf struct {
	at    time.Time
	bytes int
}

// event is an arrival (A), a request (R) or an announcement (I) of a message.
type event struct {
	what byte
	at   time.Time
	peer peer.ID
}

// recorder keeps what one node received and requested.
type recorder struct {
	pubsub.RawTracer
	mu     sync.Mutex
	copies map[string][]copyOf
	asked  map[string]int
	events map[string][]event
}

func (r *recorder) add(m *pubsub.Message) {
	r.mu.Lock()
	defer r.mu.Unlock()
	r.copies[id(m.Message)] = append(r.copies[id(m.Message)], copyOf{time.Now(), len(m.Data)})
	r.events[id(m.Message)] = append(r.events[id(m.Message)], event{'A', time.Now(), m.ReceivedFrom})
}
func (r *recorder) ValidateMessage(m *pubsub.Message)  { r.add(m) }
func (r *recorder) DuplicateMessage(m *pubsub.Message) { r.add(m) }
func (r *recorder) RecvRPC(rpc *pubsub.RPC) {
	r.mu.Lock()
	defer r.mu.Unlock()
	for _, h := range rpc.GetControl().GetIhave() {
		for _, m := range h.GetMessageIDs() {
			r.events[m] = append(r.events[m], event{'I', time.Now(), rpc.From()})
		}
	}
}
func (r *recorder) SendRPC(rpc *pubsub.RPC, to peer.ID) {
	r.mu.Lock()
	defer r.mu.Unlock()
	for _, w := range rpc.GetControl().GetIwant() {
		for _, m := range w.GetMessageIDs() {
			r.asked[m]++
			r.events[m] = append(r.events[m], event{'R', time.Now(), to})
		}
	}
}

func id(m *pb.Message) string { h := sha256.Sum256(m.Data); return string(h[:20]) }

func params(plus bool) pubsub.GossipSubParams {
	p := pubsub.DefaultGossipSubParams()
	if plus {
		p = pubsub.GossipSubPlusParams()
	}
	p.D, p.Dlo, p.Dhi = 8, 6, 12 // as Prysm
	p.HeartbeatInterval, p.HistoryLength, p.HistoryGossip = 700*time.Millisecond, 6, 3
	return p
}

func TestDelay(t *testing.T) {
	q := []float64{100, 200, 1000}
	for u, want := range map[float64]float64{1e-12: 100, 0.25: 150, 0.5: 200, 0.75: 600, 1: 1000} {
		if got := delay(u, 0, q).Seconds() * 1000; math.Abs(got-want) > 0.01 {
			t.Errorf("u=%v: %v ms, not %v", u, got, want)
		}
	}
	if got := delay(math.Exp(-1), 500, nil); got.Round(time.Millisecond) != 500*time.Millisecond {
		t.Errorf("exponential: %v", got)
	}
}

func TestSlowNode(t *testing.T) {
	fast, slots, seed := setting("FAST", 51), setting("SLOTS", 4), setting("SEED", 1)
	down, up := setting("DOWN", 50), setting("UP", 25)
	spread, events := setting("SPREAD", 0), setting("EVENTS", 0) == 1
	fifo := time.Duration(setting("FIFO", 0)) * time.Millisecond
	var quantiles []float64
	for _, q := range strings.FieldsFunc(os.Getenv("DELAYS"), func(r rune) bool { return r == ',' }) {
		v, err := strconv.ParseFloat(q, 64)
		if err != nil {
			t.Fatal(err)
		}
		quantiles = append(quantiles, v)
	}
	synctest.Test(t, func(t *testing.T) {
		rng := rand.New(rand.NewPCG(uint64(seed), 7))
		region := map[string]int{}
		for i := range fast + 2 {
			r := rng.IntN(4)
			if i >= fast {
				r = 0 // the two nodes are in Europe
			}
			region[simnet.IntToPublicIPv4(i).String()] = r
		}
		at := func(a fmt.Stringer) int { h, _, _ := splitHost(a.String()); return region[h] }
		link := func(d, u int) simnet.NodeBiDiLinkSettings {
			return simnet.NodeBiDiLinkSettings{Downlink: simnet.LinkSettings{BitsPerSecond: d * simlibp2p.OneMbps}, Uplink: simnet.LinkSettings{BitsPerSecond: u * simlibp2p.OneMbps}}
		}
		slow := link(down, up)
		slow.Downlink.FIFO, slow.Uplink.FIFO = fifo, fifo
		net, meta, err := simlibp2p.SimpleLibp2pNetwork(
			[]simlibp2p.NodeLinkSettingsAndCount{{LinkSettings: link(1000, 1000), Count: fast}, {LinkSettings: slow, Count: 2}},
			func(p *simnet.Packet) time.Duration {
				return time.Duration(oneWay[at(p.From)][at(p.To)] * float64(time.Millisecond))
			}, simlibp2p.NetworkSettings{UseBlankHost: true})
		if err != nil {
			t.Fatal(err)
		}
		net.Start()
		ctx, cancel := context.WithCancel(context.Background())
		names := []string{"block", "payload", "vote"}
		topics := make([]map[string]*pubsub.Topic, len(meta.Nodes))
		recs := make([]*recorder, 2)
		plusAt := seed % 2 // which of the two nodes has the rules
		for i, h := range meta.Nodes {
			opts := []pubsub.Option{pubsub.WithMessageSignaturePolicy(pubsub.StrictNoSign), pubsub.WithNoAuthor(), pubsub.WithMessageIdFn(id),
				pubsub.WithMaxMessageSize(10 << 20), pubsub.WithPeerOutboundQueueSize(600), pubsub.WithValidateQueueSize(600),
				pubsub.WithGossipSubParams(params(i == fast+plusAt))}
			if i >= fast {
				recs[i-fast] = &recorder{RawTracer: noTrace{}, copies: map[string][]copyOf{}, asked: map[string]int{}, events: map[string][]event{}}
				opts = append(opts, pubsub.WithRawTracer(recs[i-fast]))
			}
			ps, err := pubsub.NewGossipSub(ctx, h, opts...)
			if err != nil {
				t.Fatal(err)
			}
			topics[i] = map[string]*pubsub.Topic{}
			for _, n := range names {
				check := map[string]time.Duration{"block": 30 * time.Millisecond, "payload": 10 * time.Millisecond, "vote": time.Millisecond}[n]
				if err := ps.RegisterTopicValidator(n, func(_ context.Context, _ peer.ID, m *pubsub.Message) bool {
					wait := check
					if n == "block" && i < fast && (spread > 0 || len(quantiles) > 1) {
						h := sha256.Sum256(append([]byte(id(m.Message)), byte(i), byte(i>>8)))
						wait += delay((float64(binary.LittleEndian.Uint64(h[:])>>11)+1)/(1<<53), spread, quantiles)
					}
					time.Sleep(wait)
					return true
				}); err != nil {
					t.Fatal(err)
				}
				if topics[i][n], err = ps.Join(n); err != nil {
					t.Fatal(err)
				}
				sub, err := topics[i][n].Subscribe(pubsub.WithBufferSize(4096))
				if err != nil {
					t.Fatal(err)
				}
				go func() {
					for {
						if _, err := sub.Next(ctx); err != nil {
							return
						}
					}
				}()
			}
		}
		var wg sync.WaitGroup
		for i := range meta.Nodes {
			for j := range i {
				wg.Add(1)
				go func() {
					defer wg.Done()
					time.Sleep(time.Duration(i*10) * time.Millisecond)
					if err := meta.Nodes[i].Connect(ctx, peer.AddrInfo{ID: meta.Nodes[j].ID(), Addrs: meta.Nodes[j].Addrs()}); err != nil {
						t.Error(err)
					}
				}()
			}
		}
		wg.Wait()
		time.Sleep(20 * time.Second)

		var peers [2][2]int // of the two nodes: connected, and in the block topic
		for k := range peers {
			peers[k] = [2]int{len(meta.Nodes[fast+k].Network().Peers()), len(topics[fast+k]["block"].ListPeers())}
		}

		type sent struct {
			id   string
			at   time.Time
			slot int
		}
		var mu sync.Mutex
		all := map[string][]sent{}
		publish := func(from int, topic string, size, s int) {
			data := make([]byte, size)
			mu.Lock()
			for k := 0; k+8 <= size; k += 8 {
				v := rng.Uint64()
				for b := range 8 {
					data[k+b] = byte(v >> (8 * b))
				}
			}
			all[topic] = append(all[topic], sent{id(&pb.Message{Data: data}), time.Now(), s})
			mu.Unlock()
			if err := topics[from][topic].Publish(ctx, data); err != nil {
				t.Error(err)
			}
		}
		for s := range slots {
			start := time.Now()
			mu.Lock()
			proposer, phase := rng.IntN(fast), time.Duration(rng.IntN(700))*time.Millisecond
			type vote struct {
				from int
				at   time.Duration
			}
			votes := make([]vote, 256)
			for i := range votes {
				votes[i] = vote{rng.IntN(fast), 3*time.Second + time.Duration(rng.IntN(300))*time.Millisecond}
			}
			mu.Unlock()
			time.Sleep(phase) // the heartbeats' phase differs from slot to slot
			publish(proposer, "block", 612_000, s)
			time.Sleep(400 * time.Millisecond)
			publish(proposer, "payload", 83_000, s)
			for _, v := range votes {
				go func() { time.Sleep(time.Until(start.Add(v.at))); publish(v.from, "vote", 2_400, s) }()
			}
			time.Sleep(time.Until(start.Add(slot)))
		}
		time.Sleep(5 * time.Second)

		for k, r := range recs {
			arm := "plain"
			if k == plusAt {
				arm = "plus"
			}
			fmt.Printf("PEERS %s: %d connected and %d in the block topic before the first slot, %d and %d at the end\n", arm, peers[k][0], peers[k][1],
				len(meta.Nodes[fast+k].Network().Peers()), len(topics[fast+k]["block"].ListPeers()))
			r.mu.Lock()
			for _, n := range names {
				var first []float64
				got, asked, bytes, missed := 0, 0, 0, 0
				for _, m := range all[n] {
					c := r.copies[m.id]
					if len(c) == 0 {
						missed++
						continue
					}
					first = append(first, c[0].at.Sub(m.at).Seconds()*1000)
					got += len(c)
					asked += r.asked[m.id]
					for _, x := range c {
						bytes += x.bytes
					}
					if n == "block" && events {
						for _, e := range r.events[m.id] {
							fmt.Printf("EV %s seed=%d slot=%d %c %.0f %s\n", arm, seed, m.slot, e.what, e.at.Sub(m.at).Seconds()*1000, e.peer.String()[len(e.peer.String())-6:])
						}
					}
					if n == "block" {
						fmt.Printf("SLOT down=%d up=%d seed=%d %s slot=%d first=%.0f copies=%d asked=%d\n", down, up, seed, arm, m.slot, first[len(first)-1], len(c), r.asked[m.id])
					}
				}
				slices.Sort(first)
				if len(first) == 0 {
					fmt.Printf("SUM down=%d up=%d seed=%d %s %-7s n=0 missed=%d\n", down, up, seed, arm, n, missed)
				} else {
					fmt.Printf("SUM down=%d up=%d seed=%d %s %-7s n=%d missed=%d first_p50=%.0f first_max=%.0f copies=%.2f asked=%.2f MB=%.2f\n", down, up, seed, arm, n,
						len(first), missed, first[len(first)/2], first[len(first)-1], float64(got)/float64(len(first)), float64(asked)/float64(len(first)), float64(bytes)/1e6)
				}
			}
			r.mu.Unlock()
		}
		cancel()
		for _, h := range meta.Nodes {
			h.Close()
		}
		net.Close()
	})
}
