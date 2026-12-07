package main

import (
	"crypto/rand"
	"fmt"

	"github.com/golang/snappy"
)

// Count, over random 2,548-byte inputs with one planted 4-byte repeat, how often the
// encoded length exceeds the single-literal size (n + 5).
func main() {
	const n = 2548
	worst, over := 0, 0
	for trial := 0; trial < 2000; trial++ {
		b := make([]byte, n)
		_, _ = rand.Read(b)
		// plant a repeat of an earlier 4-byte run at a varying position
		src := 100 + trial%1000
		dst := 1200 + trial%1300
		copy(b[dst:dst+4], b[src:src+4])
		d := len(snappy.Encode(nil, b)) - n
		if d > 5 {
			over++
		}
		if d > worst {
			worst = d
		}
	}
	fmt.Println("planted repeats: worst", worst, "over +5 in", over, "of 2000")
	worst, over = 0, 0
	for trial := 0; trial < 20000; trial++ {
		b := make([]byte, n)
		_, _ = rand.Read(b)
		d := len(snappy.Encode(nil, b)) - n
		if d > 5 {
			over++
		}
		if d > worst {
			worst = d
		}
	}
	fmt.Println("pure random: worst", worst, "over +5 in", over, "of 20000")
}
