#!/usr/bin/env bash
set -euo pipefail

N=${N:-100}

ip link add br0 type bridge
ip link set br0 up

cleanup() {
  for i in $(seq 1 "$N"); do
    ip netns del "node$i" 2>/dev/null || true
  done
  ip link del br0 2>/dev/null || true
}
trap cleanup EXIT

for i in $(seq 1 "$N"); do
  ip netns add "node$i"
  ip link add "veth$i" type veth peer name eth1 netns "node$i"
  ip link set "veth$i" master br0
  ip link set "veth$i" up
  ip -n "node$i" addr add "10.0.$((i/256)).$((i%256))/16" dev eth1
  ip -n "node$i" link set eth1 up
done
