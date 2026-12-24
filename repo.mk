# repo.mk — die Make-Targets dieses Repos.
#
# Diese Datei gehoert dem Repo. Der Bootstrap legt sie an, wo sie fehlt, und
# schreibt sie danach nie wieder; harness/mk/ und das Root-Makefile dagegen
# schreibt jeder Lauf neu. Das Root-Makefile bindet sie nach den Fragmenten
# unter harness/mk/ ein (-include repo.mk); fehlt sie, laeuft make ohne sie.
#
# Ein eigenes Target steht hier wie in jedem Makefile. Ein eigenes Gate haengt
# sich an die Gate-Kette mit
#   GATE_CHECKS += <target>
# und laeuft dann in `make gates`, vor dem Gate-Nachweis. Jedes Target dieser
# Datei, Gate oder nicht, bekommt seine Zeile in harness/README.md, Abschnitt
# Sensors: das Doku-Gate (.d-check.yml, Modul targets) meldet ein Target ohne
# Zeile als gate-undocumented.
#
# Eine weitere Make-Datei, die diese Datei per include einbindet, liest das
# Doku-Gate nur im Wurzelverzeichnis (Glob "*.mk" in makefiles:). Grenze: liegt
# sie in einem Unterverzeichnis, laufen ihre Targets mit make, das Doku-Gate
# sieht sie nicht und meldet nichts.
#
# Eine Vorgabe fuer einen Marker der Fragmente (dort mit ?= belegt) steht hier
# mit einfachem = und gewinnt, weil diese Datei nach den Fragmenten gelesen wird.

# Messung am Gerät: SR Linux als Wegwerf-Container, Skripte in tools/messung/srlinux. Kein Gate.
# Die Messumgebung steuert Docker über den Socket des Rechners und hat damit dessen Docker-Rechte;
# sie ist nur für eigene Entwicklungsrechner bestimmt.
MESSUNG_BILD := open-net-srlinux-messung
MESSUNG_ABLAGE := open-net-srlinux-messung
MESSUNG_LAUF = docker run --rm --memory 1g -e GRENZE=$(GRENZE) -v /var/run/docker.sock:/var/run/docker.sock -v $(MESSUNG_ABLAGE):/arbeit $(MESSUNG_BILD)
VERSION ?= 26.7.2
GRENZE ?= 1500

.PHONY: messung-bild messung-start messung messung-ende
messung-bild: ## Messumgebung für SR Linux bauen
	docker build -q -t $(MESSUNG_BILD) tools/messung/srlinux

messung-start: messung-bild ## SR-Linux-Instanz starten (VERSION=26.7.2)
	$(MESSUNG_LAUF) bash start.sh $(VERSION)

messung: ## Messfall ausführen, je Gerät einer zur Zeit (VERSION=, FALL=, ARGS=, GRENZE= Sekunden)
	@test -n "$(FALL)" || { echo "FALL fehlt, siehe docs/messungen/"; exit 2; }
	$(subst docker run,docker run --init --name messung-lauf-$(subst .,-,$(VERSION)),$(MESSUNG_LAUF)) bash fall.sh $(VERSION) $(FALL) $(ARGS)

messung-ende: ## SR-Linux-Instanz und Ablage der Messung entfernen (VERSION=)
	-docker stop -t 2 messung-srl-$(subst .,-,$(VERSION))
	$(MESSUNG_LAUF) rm -rf /arbeit/$(VERSION)
