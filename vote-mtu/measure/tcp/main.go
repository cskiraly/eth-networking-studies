// Command tcp publishes votes of given sizes between two go-libp2p hosts over TCP with Noise and yamux on the
// loopback, with gossipsub framed as Ethereum frames it (StrictNoSign, no author), so that a capture of the
// loopback shows the TCP segments that carry each vote and the IDONTWANT ahead of it. It is the TCP twin of
// ../quic. go-libp2p v0.48.0 is the pin of a research build of Prysm, which replaces go-libp2p-pubsub v0.17.0
// with a fork (third_party/go-libp2p-pubsub). Upstream Prysm's develop (e8a4d5eb82) pins go-libp2p
// v0.51.0 and go-libp2p-pubsub v0.19.0 with no replace. This program uses v0.18.0; all of them have the same
// 1,024 B IDONTWANT threshold (mtu-budget.md sections 6.2 and 7.2).
//
// Usage: [ADDR=/ip4/127.0.0.1/tcp/0] [REPEAT=n] [GAP_MS=1500] tcp <size> [<size> ...]
// (sizes of the snappy-compressed payload; each size is published REPEAT times, one vote at a time).
// capture.sh runs it inside a container whose loopback MTU is 1,500 B, with tcpdump on the loopback.
package main

import (
	"context"
	"crypto/rand"
	"crypto/sha256"
	"fmt"
	"os"
	"strconv"
	"time"

	"github.com/libp2p/go-libp2p"
	pubsub "github.com/libp2p/go-libp2p-pubsub"
	pb "github.com/libp2p/go-libp2p-pubsub/pb"
	"github.com/libp2p/go-libp2p/core/host"
	"github.com/libp2p/go-libp2p/core/peer"
	yamux "github.com/libp2p/go-libp2p/p2p/muxer/yamux"
	noise "github.com/libp2p/go-libp2p/p2p/security/noise"
	tcp "github.com/libp2p/go-libp2p/p2p/transport/tcp"
)

const topic = "/eth2/0a1b2c3d/beacon_attestation_7/ssz_snappy"

func envInt(name string, def int) int {
	v := os.Getenv(name)
	if v == "" {
		return def
	}
	n, err := strconv.Atoi(v)
	if err != nil {
		panic(err)
	}
	return n
}

func newHost(addr string) host.Host {
	h, err := libp2p.New(
		libp2p.ListenAddrStrings(addr),
		libp2p.Transport(tcp.NewTCPTransport),
		libp2p.Security(noise.ID, noise.New),
		libp2p.Muxer(yamux.ID, yamux.DefaultTransport),
	)
	if err != nil {
		panic(err)
	}
	return h
}

func msgID(m *pb.Message) string {
	h := sha256.Sum256(m.Data)
	return string(h[:20])
}

func main() {
	ctx := context.Background()
	addr := os.Getenv("ADDR")
	if addr == "" {
		addr = "/ip4/127.0.0.1/tcp/0"
	}
	repeat := envInt("REPEAT", 1)
	gap := time.Duration(envInt("GAP_MS", 1500)) * time.Millisecond
	h1, h2 := newHost(addr), newHost(addr)
	opts := []pubsub.Option{
		pubsub.WithMessageSignaturePolicy(pubsub.StrictNoSign),
		pubsub.WithNoAuthor(),
		pubsub.WithMessageIdFn(msgID),
	}
	ps1, err := pubsub.NewGossipSub(ctx, h1, opts...)
	if err != nil {
		panic(err)
	}
	ps2, err := pubsub.NewGossipSub(ctx, h2, opts...)
	if err != nil {
		panic(err)
	}
	if err := h2.Connect(ctx, peer.AddrInfo{ID: h1.ID(), Addrs: h1.Addrs()}); err != nil {
		panic(err)
	}
	t1, _ := ps1.Join(topic)
	t2, _ := ps2.Join(topic)
	s1, _ := t1.Subscribe()
	s2, _ := t2.Subscribe()
	go func() {
		for {
			if _, err := s1.Next(ctx); err != nil {
				return
			}
		}
	}()
	got := make(chan int, 16)
	go func() {
		for {
			m, err := s2.Next(ctx)
			if err != nil {
				return
			}
			got <- len(m.Data)
		}
	}()
	// Let the mesh form and the heartbeats' first exchanges pass before the first vote.
	deadline := time.Now().Add(10 * time.Second)
	for len(t1.ListPeers()) == 0 && time.Now().Before(deadline) {
		time.Sleep(50 * time.Millisecond)
	}
	time.Sleep(3 * time.Second)
	fmt.Printf("h1 %s %v\nh2 %s %v\n", h1.ID(), h1.Addrs(), h2.ID(), h2.Addrs())
	for _, a := range os.Args[1:] {
		n, err := strconv.Atoi(a)
		if err != nil {
			panic(err)
		}
		for i := 0; i < repeat; i++ {
			data := make([]byte, n)
			_, _ = rand.Read(data)
			fmt.Printf("publish %d at %.6f\n", n, float64(time.Now().UnixNano())/1e9)
			if err := t1.Publish(ctx, data); err != nil {
				panic(err)
			}
			select {
			case l := <-got:
				fmt.Printf("received %d\n", l)
			case <-time.After(5 * time.Second):
				fmt.Println("not received")
			}
			time.Sleep(gap)
		}
	}
	_ = h2.Close()
	_ = h1.Close()
}
