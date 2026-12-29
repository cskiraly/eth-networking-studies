#!/bin/bash
# build.sh OUT: builds the simulation with simnet v0.0.7 and simnet-fifo.patch, which adds a plain queue to its links
set -e
out=$(realpath "$1"); cd "$(dirname "$0")"; t=$(mktemp -d)
cp -r "$(go list -m -f '{{.Dir}}' github.com/marcopolo/simnet)" "$t/simnet"; chmod -R u+w "$t/simnet"
patch -s -d "$t/simnet" -p1 < simnet-fifo.patch
cp go.mod go.sum "$t"; go mod edit -replace "github.com/marcopolo/simnet=$t/simnet" "$t/go.mod"
CGO_ENABLED=0 go test -c -trimpath -buildvcs=false -modfile="$t/go.mod" -o "$out" .
echo "built $out"; rm -r "$t"
