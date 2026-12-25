# Messbericht: Neustart von SR Linux 26.7.2 — 2026-12-25

**Bezug:** LH-FA-06, LH-FA-10, LH-RB-06 und LH-RB-07; das Ergebnis steht als Geräteverhalten in
[`spec/specification.md`](../../spec/specification.md) §6 (`SPEC-037` und folgende).

**Zweck:** Klären, ob Änderungen und Entzüge einen Neustart des Geräts überleben und ob ein Connector das belegen kann.

> **Zeitdokument.** Dieser Bericht hält die Messung zu ihrem Datum fest und wird nicht nachgezogen. Eine neue Messung
> bekommt einen eigenen Bericht.

## Aufbau

| Punkt | Stand |
|---|---|
| Gerät | `ghcr.io/nokia/srlinux` 26.7.2 als Wegwerf-Container, Digest in `tools/messung/srlinux/bilder.sh`; Plattform 7220 IXR-D3L |
| Konten | `k` für den Connector, `v` für einen Verwalter, dazu der lokale Admin im Container |
| Ausgangsstand | Einträge 20, 40 und 50 laufend und gespeichert |
| Neustart | Container hart beendet (`docker restart -t 0`) und neu gestartet |
| Speicherfehler | `config.json` als nur lesbarer Einhängepunkt; das Umbenennen auf diese Datei scheitert mit `Device or resource busy` |

## Fälle

`Argumente` gehören zu `make messung FALL=e17 ARGS="<Argumente>"`. Die Rohausgaben liegen in
`docs/messungen/2026-12-25-srlinux-neustart/`.

| Frage | Argumente | Rohausgabe |
|---|---|---|
| `auto-save` und gespeicherten Stand als `k` lesen | `lesen` | `e17.lesen` |
| Zeitpunkt des Speicherns, Recht zum Speichern | `speichern` | `e17.speichern` |
| Speichern scheitert | `fehler` | `e17.fehler` |
| Neustart, ohne zu speichern | `neustart ohne` | `e17.neustart.ohne` |
| Neustart mit `auto-save true` | `neustart auto` | `e17.neustart.auto` |
| Neustart nach `tools system configuration save` | `neustart gespeichert` | `e17.neustart.gespeichert` |
| Neustart ohne Pause nach der Antwort auf das Set, `auto-save true` | `neustart sofort,sofort,sofort` | `e17.neustart.sofort` |
| Einschalten von `auto-save`: Was wird mitgespeichert und mit übernommen? | `betreiber` | `e17.betreiber` |
| `auto-save` an, gespeicherter Stand durch Änderung der Datei zurückgesetzt | `abweichung` | `e17.abweichung` |

## Ergebnis

`k` löscht 50 und legt 51 über gNMI an, löscht 40 und legt 41 über die CLI an; im Fall „ohne Pause“ nur 50 und 51.

| Fall | Läufe | Laufend nach dem Neustart |
|---|---|---|
| nicht gespeichert | 1 | 20, 40, 50: Beide Entzüge sind zurückgenommen, beide Anlagen fort |
| `auto-save true` | 1 | 20, 41, 51: alles erhalten |
| danach gespeichert | 1 | 20, 41, 51: alles erhalten |
| `auto-save true`, ohne Pause | 3 | 20, 40, 51: alles erhalten |

In allen sechs Läufen lieferte `Pathz.Get` nach dem Neustart dieselbe Policy wie vorher, und `k` durfte den verbotenen
Eintrag 59 weiterhin nicht schreiben. `use-exclusively` war gespeichert und blieb wahr. Der liegen gebliebene Entwurf
von `v` war fort.

Beim Einschalten von `auto-save` speicherte das Gerät eine Änderung von `v` mit, die übernommen, aber nicht gespeichert
war, mit `commit save` und mit `commit now`. Eine Änderung, die `v` über NETCONF nur in den gemeinsamen Entwurf gelegt
hatte, wurde mit `enter candidate` wirksam und gespeichert, mit `enter candidate private` nicht.

Stand `auto-save` auf `true` und fehlte der Entzug nach einer Änderung der Datei im gespeicherten Stand, zeigte NETCONF
diese Abweichung; nach dem nächsten Speichern war sie fort.

## Nicht gemessen

- Echte Hardware, andere Plattformen und SR Linux ab 26.7.3.
- Stromausfall: Der Neustart beendet den Container, nicht den Rechner. Ob die Datei dann schon auf dem Datenträger
  liegt, zeigt er nicht.
- Neustart durch das Gerät selbst (`tools platform chassis reboot`), Upgrade, Wechsel der Steuerkarte und Rückkehr zu
  einem Checkpoint oder zur Rettungskonfiguration.
- Ein anderer Speicherfehler als dieser.
- Die Wirkung am Verkehr nach dem Neustart; gelesen wurde die Konfiguration.
