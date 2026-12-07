// Command quic publishes votes of given sizes between two go-libp2p hosts over QUIC on the
// loopback, with gossipsub framed as Ethereum frames it (StrictNoSign, no author), and leaves
// quic-go's qlog of both connections in $QLOGDIR. qlogpkts.py then reads the packets that
// carried each vote. go-libp2p v0.48.0 and quic-go v0.59.0 are the pins of a research build of Prysm;
// upstream Prysm's develop (e8a4d5eb82) pins v0.51.0 and v0.64.1, which keep the values the
// note reads (mtu-budget.md section 7.1).
//
// Usage: QLOGDIR=<dir> [IDW_THRESHOLD=<bytes>] quic <size> [<size> ...]   (sizes of the snappy-compressed payload)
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
	quic "github.com/libp2p/go-libp2p/p2p/transport/quic"
)

const topic = "/eth2/0a1b2c3d/beacon_attestation_7/ssz_snappy"

func newHost() host.Host {
	h, err := libp2p.New(
		libp2p.ListenAddrStrings("/ip4/127.0.0.1/udp/0/quic-v1"),
		libp2p.Transport(quic.NewTransport),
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
	h1, h2 := newHost(), newHost()
	opts := []pubsub.Option{
		pubsub.WithMessageSignaturePolicy(pubsub.StrictNoSign),
		pubsub.WithNoAuthor(),
		pubsub.WithMessageIdFn(msgID),
	}
	// IDW_THRESHOLD raises go-libp2p-pubsub's IDONTWANT threshold (default 1,024 B of data).
	if v := os.Getenv("IDW_THRESHOLD"); v != "" {
		n, err := strconv.Atoi(v)
		if err != nil {
			panic(err)
		}
		params := pubsub.DefaultGossipSubParams()
		params.IDontWantMessageThreshold = n
		opts = append(opts, pubsub.WithGossipSubParams(params))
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
	// Let the mesh form and path MTU discovery settle before the first vote.
	deadline := time.Now().Add(10 * time.Second)
	for len(t1.ListPeers()) == 0 && time.Now().Before(deadline) {
		time.Sleep(50 * time.Millisecond)
	}
	time.Sleep(3 * time.Second)
	for _, a := range os.Args[1:] {
		n, err := strconv.Atoi(a)
		if err != nil {
			panic(err)
		}
		data := make([]byte, n)
		_, _ = rand.Read(data)
		fmt.Printf("publish %d at %s\n", n, time.Now().Format(time.RFC3339Nano))
		if err := t1.Publish(ctx, data); err != nil {
			panic(err)
		}
		select {
		case l := <-got:
			fmt.Printf("received %d\n", l)
		case <-time.After(5 * time.Second):
			fmt.Println("not received")
		}
		time.Sleep(1500 * time.Millisecond)
	}
	fmt.Printf("h1 %s\nh2 %s\n", h1.ID(), h2.ID())
	_ = h2.Close()
	_ = h1.Close()
}
