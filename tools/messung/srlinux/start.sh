#!/bin/bash
# Startet eine SR-Linux-Instanz als Wegwerf-Container und richtet die Konten k (Connector) und
# v (Verwalter) ein. Läuft in der Messumgebung. Aufruf: start.sh <version>
set -e
VER=$1
N=messung-srl-${VER//./-}
W=${MESSUNG_ARBEIT:-/arbeit}/$VER
mkdir -p "$W"
if docker ps -a --format '{{.Names}}' | grep -qx "$N"; then echo "$N besteht schon"; exit 1; fi
rm -f "$W/id" "$W/id.pub"
ssh-keygen -q -t ecdsa -b 256 -N '' -C messung -f "$W/id"
docker run -d --rm --privileged --memory 5g --cpus 4 --name "$N" --tmpfs /run \
  "ghcr.io/nokia/srlinux:$VER" sudo bash -c /opt/srlinux/bin/sr_linux >/dev/null
for _ in $(seq 1 60); do
  docker exec -u root "$N" sr_cli "info from running / acl" 2>/dev/null | grep -q acl-filter && break
  sleep 1
done
printf '%s\n' 'enter candidate' \
  '/ system ssh-server mgmt admin-state enable network-instance mgmt' \
  '/ system netconf-server mgmt admin-state enable ssh-server mgmt' \
  '/ acl acl-filter t1 type ipv4 entry 10 description hidden' \
  '/ acl acl-filter t1 type ipv4 entry 20 description visible' \
  'commit now' | docker exec -u root -i "$N" sr_cli 2>&1 | grep -v '^$' | tail -1
timeout 60 python s12.py "$N" "$VER"
