module votemtu/measure/encode

go 1.26.6

require (
	github.com/golang/snappy v1.0.1-0.20260716114414-9ae09f520e93
	github.com/libp2p/go-libp2p-pubsub v0.18.0
	github.com/sukunrt/go-waggle v0.0.0
	google.golang.org/protobuf v1.36.11
)

// go-waggle at 7c26a9dc20, in the public fork github.com/cskiraly/go-waggle (the module keeps sukunrt's path).
replace github.com/sukunrt/go-waggle => github.com/cskiraly/go-waggle v0.0.0-20261028121716-7c26a9dc20d1
