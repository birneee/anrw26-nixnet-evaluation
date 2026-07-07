#!/usr/bin/env bash
set -euo pipefail

N=${N:-100}

tmpdir=$(mktemp -d)
cp /etc/hosts "$tmpdir/hosts"
ip link add br0 type bridge
ip link set br0 up
trap 'ip link del br0; rm -rf "$tmpdir"' EXIT

# generate topology with N nodes connected to a bridge
{
  echo "name: nodes"
  echo "mgmt:"
  echo "  ipv4-subnet: 172.20.0.0/16"
  echo "topology:"
  echo "  nodes:"
  echo "    br0:"
  echo "      kind: bridge"
  for i in $(seq 1 "$N"); do
    echo "    node$i:"
    echo "      kind: linux"
    echo "      image: nicolaka/netshoot"
    echo "      exec:"
    echo "        - ip addr add 10.0.$((i/256)).$((i%256))/16 dev eth1"
  done
  echo "  links:"
  for i in $(seq 1 "$N"); do
    echo "    - endpoints: [\"node$i:eth1\", \"br0:node$i\"]"
  done
} > "$tmpdir/topology.yml"

unshare --mount -- bash <<EOF
mount --bind "$tmpdir/hosts" /etc/hosts
cd "$tmpdir"
trap 'containerlab destroy --topo topology.yml --cleanup' EXIT
containerlab deploy --topo topology.yml --reconfigure
EOF
