#!/bin/bash
# netconf-leserecht.sh <version>  - Wegwerf-Container, Messung Leserecht ueber NETCONF und gNMI
VER=$1; . ./bilder.sh; N=messung-nl-${VER//./-}; W=${MESSUNG_ARBEIT:-/arbeit}/nl-$VER; mkdir -p $W; cd $W
docker ps -a --format '{{.Names}}' | grep -qx $N && { echo EXISTIERT; exit 1; }
trap "docker stop -t 2 $N >/dev/null; rm -rf $W" EXIT
[ -f id ] || ssh-keygen -q -t ecdsa -b 256 -N '' -C test -f id; K=$(cat id.pub)
docker run -d --rm --privileged --memory 5g --cpus 4 --name $N --tmpfs /run $BILD sudo bash -c /opt/srlinux/bin/sr_linux >/dev/null || exit 1
for i in $(seq 1 45); do docker exec -u root $N sr_cli "info from running / acl" 2>/dev/null | grep -q acl-filter && break; sleep 2; done
docker exec -u root $N sr_cli "show version" | grep -i 'software version'
IP=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $N)
cfg(){ printf 'enter candidate\n%s\ncommit now\n' "$1" | docker exec -u root -i $N sr_cli 2>&1 | grep -v '^$' | tail -${2:-3}; sleep 1; }
rpc(){ local u=$1; shift; { echo '<hello xmlns="urn:ietf:params:xml:ns:netconf:base:1.0"><capabilities><capability>urn:ietf:params:netconf:base:1.0</capability></capabilities></hello>]]>]]>'; sleep .5
 local n=1; for b in "$@"; do echo "<rpc message-id=\"$n\" xmlns=\"urn:ietf:params:xml:ns:netconf:base:1.0\">$b</rpc>]]>]]>"; n=$((n+1)); sleep .7; done; sleep 1; } |
 timeout 30 ssh -F /dev/null -i id -o IdentitiesOnly=yes -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR -o ConnectTimeout=5 -o BatchMode=yes -s $u@$IP netconf 2>&1; }
one(){ sed -n '/<rpc-reply/,$p' | tr '\n' ' ' | sed 's/]]>]]>/\n/g' | tr -s ' ' | sed 's/<ok\/>/ok/g; s/<rpc-reply[^>]*message-id="\([0-9]*\)"[^>]*>/[\1] /; s/<\/rpc-reply>//; s/<\([a-z-]*\)[^>]*>\([^<]*\)<\/\1>/\1=\2;/g; s/<[^>]*>//g' | tr -s ' ' | grep -v '^ *$' | sed "s/\(password\|ssh-key\)=[^;]*/\1=<entfernt>/g" | cut -c1-${1:-500}; }
A='xmlns="urn:nokia.com:srlinux:acl:acl"'; S='xmlns="urn:nokia.com:srlinux:general:system"'; NC='xmlns:nc="urn:ietf:params:xml:ns:netconf:base:1.0"'
get(){ echo "<get-config><source><running/></source><filter type=\"subtree\">$1</filter></get-config>"; }
L=$(get "<acl $A><acl-filter><name>t1</name><type>ipv4</type></acl-filter></acl>")
E10=$(get "<acl $A><acl-filter><name>t1</name><type>ipv4</type><entry><sequence-id>10</sequence-id></entry></acl-filter></acl>")
E41=$(get "<acl $A><acl-filter><name>t1</name><type>ipv4</type><entry><sequence-id>41</sequence-id></entry></acl-filter></acl>")
T3=$(get "<acl $A><acl-filter><name>t3</name><type>ipv4</type></acl-filter></acl>")
ROLE=$(get "<system $S><configuration xmlns=\"urn:nokia.com:srlinux:general:configuration\"/></system>"); SYS=$(get "<system $S/>")
ed(){ echo "<edit-config><target><candidate/></target><default-operation>none</default-operation><config><acl $A><acl-filter><name>t1</name><type>ipv4</type><entry $NC nc:operation=\"$1\"><sequence-id>$2</sequence-id>$3</entry></acl-filter></acl></config></edit-config>"; }
O='services [ cli netconf gnmi ] netconf allowed-operations [ get-config get edit-config validate lock unlock discard-changes close-session ]'
echo "## setup"; cfg "/ system ssh-server mgmt admin-state enable network-instance mgmt
/ system netconf-server mgmt admin-state enable ssh-server mgmt
/ system aaa authorization role reader $O
/ system aaa authorization role full $O
/ system aaa authentication user reader password Reader-Test-1! role [ reader ] ssh-key [ \"$K\" ]
/ system aaa authentication user full password Reader-Test-1! role [ full ] ssh-key [ \"$K\" ]
/ system aaa authentication user susp password Reader-Test-1! superuser true role [ reader ] ssh-key [ \"$K\" ]
/ system configuration role full rule \"/\" action write
/ system configuration role reader rule \"/\" action write
/ acl acl-filter t1 type ipv4 entry 10 description hidden action accept
/ acl acl-filter t1 type ipv4 entry 20 match ipv4 dscp-set [ 10 ]
/ acl acl-filter t1 type ipv4 entry 20 description visible action drop
/ acl acl-filter t3 type ipv4 entry 10 description filterhidden action accept"
echo "## Grundlauf ohne Verbot (Liste t1)"; for u in full reader; do echo "$u: $(rpc $u "$L" | one)"; done
cfg "/ system configuration role reader rule \"acl acl-filter * type * entry 10\" action deny
/ system configuration role reader rule \"acl acl-filter * type * entry 30\" action deny
/ system configuration role reader rule \"acl acl-filter * type * entry 20 match ipv4 dscp-set\" action deny
/ system configuration role reader rule \"acl acl-filter t3 type ipv4\" action deny"
echo "## NETCONF mit Verbot"
for u in full reader susp; do i=0; for q in "$L" "$E10" "$E41" "$T3"; do i=$((i+1)); echo "$u $(echo 'liste einzeln10 fehlend41 filter_t3' | cut -d' ' -f$i): $(rpc $u "$q" | one)"; done; done
echo "## NETCONF Faehigkeiten"; rpc reader "$E41" | grep -o 'capability>[^<]*' | grep -v 'module=' | sort -u; rpc reader "$E41" | grep -o 'capability>[^<]*' | grep -i 'nacm\|authoriz'
echo "## eigene Rollenregeln"; echo "sichtbar: $(rpc reader "$SYS" | grep -c 'path-reference')"
echo "## Entwurf (ohne Commit)"; T='<description>probe</description>'
for u in full reader; do for c in "create 10 $T" "create 30 $T" "create 40 $T" "delete 10" "delete 30" "delete 40"; do echo "$u $c: $(rpc $u "$(ed $c)" '<discard-changes/>' | one 260 | tr '\n' '|')"; done; done
echo "reader ganzer Filter delete: $(rpc reader "<edit-config><target><candidate/></target><default-operation>none</default-operation><config><acl $A><acl-filter $NC nc:operation=\"delete\"><name>t1</name><type>ipv4</type></acl-filter></acl></config></edit-config>" '<validate><source><candidate/></source></validate>' '<discard-changes/>' | one 400 | tr '\n' '|')"
echo "voll verwerfen: $(rpc full '<discard-changes/>' | one)"
echo "## gNMI"; E='/acl/acl-filter[name=t1][type=ipv4]/entry'
g(){ local u=$1 l=$2; shift 2; echo "$u $l: $(timeout 25 docker run --rm $GNMIC -a $IP:57400 -u $u -p Reader-Test-1! --skip-verify --timeout 10s get "$@" 2>&1 | grep -v 'timestamp\|"time"\|"source"' | tr -s ' \n' ' ' | cut -c1-520)"; }
for u in full reader; do
g $u liste -e json_ietf --type config --path "$E"
g $u einzeln10 -e json_ietf --type config --path "$E[sequence-id=10]"
g $u fehlend41 -e json_ietf --type config --path "$E[sequence-id=41]"
g $u fehlend_verboten30 -e json_ietf --type config --path "$E[sequence-id=30]"
g $u feld20dscp -e json_ietf --type config --path "$E[sequence-id=20]/match/ipv4/dscp-set"
g $u filter_t3 -e json_ietf --type config --path "/acl/acl-filter[name=t3][type=ipv4]"
g $u all10 -e json_ietf --type all --path "$E[sequence-id=10]"
done
echo "## eigene Rollenregeln verboten"; cfg '/ system configuration role reader rule "system configuration role *" action deny'
echo "sichtbar: $(rpc reader "$SYS" | grep -c 'path-reference')"; rpc reader "$SYS" | grep -i -c 'rpc-error'
g reader eigeneRolle -e json_ietf --type config --path "/system/configuration/role[name=reader]"
echo "## eigene Rollenliste verboten"; cfg '/ system configuration role reader rule "system aaa authentication user * role" action deny'
AA='xmlns="urn:nokia.com:srlinux:aaa:aaa"'; echo "susp: $(rpc susp "$(get "<system $S><aaa $AA><authentication><user><username>susp</username></user></authentication></aaa></system>")" | one)"
echo "## Modelle"; docker exec -u root $N bash -c 'cd /opt/srlinux/models && find . -name "*.yang" | sort | xargs md5sum' > modelle.md5; docker exec -u root $N bash -c 'cd /opt/srlinux/models && tar cf - $(find . -name "*aaa*.yang" -o -name "*configuration*.yang" -o -name "*netconf*.yang" -o -name "*gnmi*.yang" -o -name "*grpc*.yang" -o -name "*acm*.yang")' > modelle.tar; wc -l < modelle.md5
echo FERTIG
