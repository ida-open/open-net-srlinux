# Open NET SR Linux Adapter

**Sprache:** [English](README.md)

## Was ist Open NET SR Linux Adapter?

Der Open NET SR Linux Adapter soll eine unabhängig veröffentlichbare Bibliothek
zur Provisionierung genehmigter Kommunikationsregeln auf Nokia SR Linux über
die gNMI-Schnittstelle mit Candidate-Konfiguration und JSON-IETF-Kodierung
werden. Open NET bestimmt Sollzustand, Freigaben, Übernahme und Verifikation;
der Adapter soll den produktunabhängigen Zielvertrag des Open-NET-Frameworks
implementieren, ohne eigene Runtime, eigene Datenbank oder Änderungen am Kern.
Er verwaltet erlaubende ACL- und Traffic-Filter-Regeln samt ihrer Anwendungsorte
in einer gebundenen Netzwerk-Instanz und an freigegebenen Interfaces; Routing,
NAT, Load Balancing und allgemeine Geräteverwaltung sind nicht Gegenstand.

## Was kann ich heute tun?

Regeln dieser Sektion: ehrlicher Ist-Stand — was **jetzt** läuft, nicht was
geplant ist. Keine Erfolgsmeldung ohne lauffähigen Beleg.

Aktueller Stand: Das Lastenheft ist als Draft vorhanden; Adapter-Code,
ausgefüllte Technik- und Architektursichten sowie ADRs fehlen noch. Vorhanden
sind die Harness-Kommandos:

- `make help` listet die vorhandenen Make-Targets.
- `make baseline-verify` prüft die vendored Baseline `v7.2.0` netzlos auf
  Integrität und Vollständigkeit.
- `make environment-check` prüft die deklarierten Host-Werkzeuge gegen
  `tools/harness/environment-inventory.txt`.
- `make docs-check-host` prüft Doku-Referenzen, sobald `d-check` durch
  `make dcheck-fetch` bereitgestellt wurde.

## Hinweis für Betreiber: Änderungen dauerhaft speichern

SR Linux speichert Änderungen ab Werk nicht dauerhaft. Nach einem Neustart gilt
wieder der zuletzt gespeicherte Stand: Ein entzogener Zugriff ist dann wieder
offen, auch wenn der Entzug vorher gewirkt hat. Schalten Sie deshalb am Gerät
`auto-save` ein. Das gilt für Entzüge von Hand ebenso wie für die eines Werkzeugs.

1. **Vergleichen:** `diff startup` zeigt, was läuft, aber nicht gespeichert ist.
   Führen Sie den Befehl mit einem Konto aus, das alles lesen darf; was es nicht
   lesen darf, fehlt ohne Hinweis.
2. **Klären:** Entscheiden Sie, was davon bleiben soll, auch bei Entzügen, die
   schon als erledigt gelten. Der nächste Schritt speichert alles, was läuft.
3. **Speichern und einschalten,** in einem privaten Entwurf:

   ```text
   enter candidate private
   set / system configuration auto-save true
   diff
   ```

   Zeigt `diff` allein `auto-save`, folgt `commit save`. Zeigt es mehr, brechen
   Sie mit `discard now` ab und klären Sie zuerst, woher das kommt. Zeigt es nichts,
   ist `auto-save` schon an. Ohne `private` kann der Commit fremde, noch nicht
   übernommene Änderungen wirksam machen.
4. **Prüfen:** `diff startup` zeigt danach nichts mehr an. Zeigt es noch etwas,
   klären Sie es und speichern mit `tools system configuration save`.

Danach speichert jeder Commit den ganzen laufenden Stand. Scheitert das Speichern,
weist das Gerät den Commit ab. Gemessen ist das an SR Linux 26.7.2 im Container,
nicht an Hardware und nicht bei Stromausfall; Einzelheiten nennt der
[Messbericht](docs/messungen/2026-12-25-srlinux-neustart.md).

## Warum Open NET SR Linux Adapter?

Open NET formuliert genehmigte Kommunikationsregeln; SR Linux setzt sie als
ACL- und Traffic-Filter-Regeln an Interfaces, Subinterfaces und
Netzwerk-Instanzen um. Dieser Adapter soll genau diese Anwendungsorte über
Candidate-Konfiguration und Commit verwalten, ohne Interfaces oder
Netzwerk-Instanzen selbst anzulegen. Fremde additive Regeln werden erkannt und
gemeldet; ohne nachgewiesene Durchsetzung wird keine Isolationszusage abgegeben.

## Kerngedanke

Open NET bleibt führend für Sollzustand, Freigaben und Verifikation; der Adapter
setzt ausschließlich die freigegebene Zielvorgabe um. Verwaltete Regeln sollen
über ein festes Kennzeichnungsfeld erkannt werden und sind über ihren
Konfigurationspfad im Verwaltungsbereich identifiziert; Namens- oder
Match-Gleichheit allein führt nicht zur Übernahme fremder Regeln.

## Was macht es vertrauenswürdig?

- **Prozess:** [`AGENTS.md`](AGENTS.md) (Hard Rules), [`harness/README.md`](harness/README.md) (Source Precedence, Gates).
- **Verträge:** [`spec/lastenheft.md`](spec/lastenheft.md) (`LH-*`-IDs mit Akzeptanzkriterien); die technischen und architektonischen Sichten liegen in [`spec/specification.md`](spec/specification.md) und [`spec/architecture.md`](spec/architecture.md).
- **Gates:** `make baseline-verify` (Baseline-Integrität), `make environment-check` (Host-Werkzeuge), `make docs-check-host` (Doku-Referenzen) und `make gates` (Gesamtlauf); die Targets und ihre Voraussetzungen zeigt `make help`.
- **Auditierbarkeit:** Entscheidungen in `docs/plan/adr/`, Planung in `docs/plan/planning/`.
