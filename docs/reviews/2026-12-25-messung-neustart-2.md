# Review-Report: messung-neustart, zweiter Lauf — 2026-12-25

**Review-Art:** Plan und Code — Nachprüfung von F-58 bis F-67, LH-RB-07 gegen den Vertrag der BLF-Provisionierung und
das übrige Lastenheft, neue Messaussagen gegen Rohausgaben, READMEs und Skripte gegen Hard Rules.

**Gegenstand:** `git diff main..neustart-veroeffentlichung`, ein Commit (`467e9e8`)

**Skill:** `.harness/skills/reviewer.md` @ `1369f5e` ·
**Modell:** claude-opus-5-6 · **Datum:** 2026-12-25

> **Zitier-Form.** Dieser Report friert ein; was er zitiert, bewegt sich weiter. Deshalb: **Kennung, nicht
> Adresse** — `slice-<Kennung>` statt seines Lifecycle-Pfads, `make <target>` statt eines Links auf die
> Sensor-Datei, eine Baseline-Stelle als **Tag + Pfad in Inline-Code** statt als Link (`v<X.Y.Z>` ·
> `regelwerk/<datei>.md` §<Abschnitt>). Ein `pfad`-Feld auf den **geprüften Gegenstand** ist davon nicht
> betroffen — es zitiert den Stand des Laufs und darf ihn festhalten.

**Eingangs-Kontext** (die Verträge, gegen die geprüft wurde):

- Vertrag der BLF-Provisionierung, `main` von open-iam @ `9d7410635`: „Dauerhaft gespeicherter Stand“
  (Connector-Vertrag, Nr. 1), „Dauerhaft“ (Auftrag, Nr. 4), `PTC-CT-37` und die Entscheidung 0230 dazu
- `spec/lastenheft.md`, vor allem LH-FA-02, LH-FA-06, LH-FA-10, LH-QA-01, LH-RB-03 bis LH-RB-07
- `spec/specification.md` §6, `SPEC-037` bis `SPEC-043`
- erster Report vom 2026-12-25 zu dieser Messung (F-58 bis F-67)
- `AGENTS.md` (Hard Rules); aktive ADRs und Slices: keine vorhanden

Kein SR-Linux-Container wurde gestartet; keine Messung ist wiederholt.

---

## Stand der Befunde F-58 bis F-67

| ID | Stand | Beleg |
|---|---|---|
| F-58 | behoben | READMEs: `enter candidate private`, `diff` vor `commit save`, Abbruch mit `discard now`; `e17.betreiber` zeigt den Unterschied zum Entwurf `default`, `SPEC-043` hält ihn fest |
| F-59 | behoben | Die ganze Policy wird verglichen, in allen sechs Läufen gleich; `k` darf 59 vorher und nachher nicht schreiben. Ohne Policy ließe die Rolle das zu, die Prüfung kann also fehlschlagen |
| F-60 | behoben | `e17.betreiber`: Die Änderung stammt vom Konto `v` und ist nach dem Einschalten gespeichert |
| F-61 | behoben | Vorspann vor `SPEC-037` nennt Art des Neustarts, Läufe und Grenzen; `SPEC-042` spricht vom liegen gebliebenen Entwurf |
| F-62 | behoben | Bericht nennt Einhängepunkt und Meldung, `SPEC-038` die nicht ersetzbare Datei |
| F-63 | behoben | Vergleichen steht zuerst; verborgene Einträge, Speicherfehler und Stromausfall sind genannt |
| F-64 | behoben | `da()` endet bei anderer Adresse und nach 120 s mit Fehler |
| F-65 | behoben | `harness/README.md` verlinkt beide Berichte |
| F-66 | behoben | `start.sh` meldet den Fall und endet mit Fehler |
| F-67 | behoben | LH-RB-07, Punkt „Kein eigenes Speichern“ |

## Findings

Jedes Finding folgt dem **§Output-Schema des Reviewer-Skills**; bei Abweichung gilt der Skill bzw. dessen Quelle
`v7.2.0` · `regelwerk/modul-10-review-harness.md` §Ziel-Form: Reviewer-Skill. Die Vorschläge verlangt der Auftrag; sie
stehen getrennt im nächsten Abschnitt.

| ID | Kategorie | Befund | Quelle | Pfad | Verifizierbar | Klasse |
|---|---|---|---|---|---|---|
| F-68 | MEDIUM | Fehlt der Beleg nur für den gespeicherten Stand, gibt es zwei Lesarten. Nach „gilt LH-RB-05 ebenso“ wäre das Betroffene nicht lesbar, und der Adapter änderte nichts; nach „sonst `UNDETERMINED`“ bleibt das Ergebnis, und der Entzug läuft. Szenario: Dem Konto fehlt das Leserecht nur am gespeicherten Stand, der Adapter meldet nach der ersten Lesart „nicht lesbar“, und auch der nächste Entzug bleibt liegen. Die Entscheidung 0230 verwirft genau dieses Ergebnis aus diesem Grund. | LH-RB-05, LH-RB-07 | `spec/lastenheft.md` · „Für dieses Lesen gilt“ gegen „sonst `UNDETERMINED`“ | nein | Anforderungen passen nicht zusammen |
| F-69 | MEDIUM | LH-RB-07 macht NETCONF zum zweiten Zugang, und von seiner Antwort hängt ab, ob ein Entzug als erledigt gilt. LH-FA-02 regelt die Authentisierung nur für gNMI, LH-QA-01 nur TLS, LH-RB-03 nennt nur gNMI; an SR Linux läuft NETCONF über SSH. Szenario: Der Adapter prüft den Hostschlüssel nicht, eine fremde Gegenstelle liefert einen passenden gespeicherten Stand, der Adapter nennt `PERSISTED`, und nach einem Neustart ist der Zugriff wieder offen. | LH-FA-02, LH-QA-01, LH-RB-03 | `spec/lastenheft.md` · „über NETCONF nur lesend“ | nein | Bedrohung an neuer Schnittstelle ohne Ausgang |
| F-70 | LOW | Der Vertrag verlangt die Angabe auch, wenn eine Regel fehlt. LH-RB-07 spricht nur vom „Gezeigten“; ausgerechnet der Entzug, nach dem nichts mehr zu zeigen ist, steht nicht ausdrücklich da. | LH-RB-07, LH-FA-06 | `spec/lastenheft.md` · „Gezeigte einen Neustart des Geräts übersteht“ | nein | Kernfall nicht ausdrücklich genannt |
| F-71 | LOW | `PTC-CT-37` gilt für jede Operation samt Anlage. Die Anlage ist nach LH-RB-06 noch nicht zugelassen, LH-RB-03 verlangt den Nachweis aber schon für die Unterstützung einer Version. LH-RB-05 regelt das für seinen Test, LH-RB-07 nicht. | LH-RB-03, LH-RB-06 | `spec/lastenheft.md` · „für jede Ressourcenklasse bestanden. Dabei gilt:“ | nein | Anforderungen passen nicht zusammen |
| F-72 | INFO | Die Anleitung endet mit `commit save`, ohne Kontrolle, ob der gespeicherte Stand danach übereinstimmt. War `auto-save` schon an, ist `diff` leer, und die Anleitung nennt keinen nächsten Schritt. | LH-QA-06 | `README.de.md` · „folgt `commit save`“; `README.md` · „continue with `commit save`“ | nein | Anleitung unvollständig |

## Vorschläge zu den Findings

| ID | Vorschlag |
|---|---|
| F-68 | In LH-RB-07 „Beleg“ ergänzen: „Fehlt allein der Beleg für den gespeicherten Stand, lautet die Angabe `UNDETERMINED`; das übrige Ergebnis des Lesens bleibt bestehen, und Aufträge laufen“ |
| F-69 | In LH-RB-03 NETCONF als zweite, nur lesende Schnittstelle nennen; in LH-FA-02 Zugangsdaten dafür über den Secret-Port; in LH-QA-01 Prüfung des Hostschlüssels gegen den in der Zielbindung hinterlegten, mit Negativtest für eine fremde Gegenstelle |
| F-70 | „Der Adapter nennt bei jedem Lesen einer Regel, auch wenn sie fehlt, und bei jeder Regel einer Bestandsaufnahme, ob dasselbe Lesen nach einem Neustart dasselbe zeigte“ |
| F-71 | Im Nachweis ergänzen: „für jede Operation, die LH-RB-06 zulässt; für eine weitere, bevor sie zugelassen wird“ |
| F-72 | Als letzten Schritt `diff startup` wiederholen: Die Ausgabe muss leer sein. Für leeres `diff` sagen, dass `auto-save` schon an ist und derselbe Schritt gilt |

## Negativbefunde

| Bereich | Ergebnis |
|---|---|
| LH-RB-07 gegen den Vertrag: drei Werte, laufender Stand in den übrigen Angaben, Beleg nicht aus Antwort oder Einstellung, Schreiben ohne dauerhaftes Speichern, kein Speichern für andere | geprüft, ohne Befund außer F-68 und F-70 |
| LH-RB-07 gegen `PTC-CT-37` (c) und (d): beide Läufe, Zurücksetzen von außen, bis zum nächsten Speichern nie `PERSISTED`, gemessene Version im Nachweis | geprüft, ohne Befund |
| LH-RB-07 gegen LH-RB-04 (kein Schreibrecht unter `/tools`), LH-RB-06 (kein Schreiben über NETCONF), LH-FA-06 und LH-FA-10 | geprüft, ohne Befund |
| `SPEC-037` bis `SPEC-043` und Messbericht gegen alle neun Rohausgaben | Aussagen, Zahlen und Reichweite gedeckt, ohne Befund |
| `README.de.md` gegen `README.md`; Befehlsfolge gegen `e17.betreiber` | inhaltlich gleich, Folge gemessen; ohne Befund außer F-72 |
| `e17.py`, `start.sh` | gelesen, nicht ausgeführt; ohne Befund |
| Verweise der Spec nach außen, Zustand statt Historie, Suppression, Kommentar-Klassen, Commit-Message, Zeilenlänge der neuen Prosa | geprüft, ohne Befund |
| Geheimnisse und persönliche Daten im Commit | geprüft, ohne Befund |
| `make gates` (vor Anlage dieses Reports) | grün: 5 von 5 Pflicht-Werkzeugen, Baseline v7.2.0 mit 58 Dateien, d-check ohne Befund |

**Nicht geprüft:** Verhalten am Gerät; ob der gespeicherte Stand auch über gNMI lesbar ist; ob das Leserecht am
gespeicherten Stand über NETCONF unter wechselnden Rechten belegbar ist (gemessen ist das in `SPEC-006` nur für gNMI);
Wirkung am Verkehr; `PTC-CT-37` (e) bis (g) am Gerät.

## Summary

| Kategorie | Anzahl |
|---|---|
| HIGH | 0 |
| MEDIUM | 2 |
| LOW | 2 |
| INFO | 1 |

**Finding-Klassen dieses Laufs:** Anforderungen passen nicht zusammen · Bedrohung an neuer Schnittstelle ohne Ausgang ·
Kernfall nicht ausdrücklich genannt · Anleitung unvollständig

## Verdikt

**Merge-blockierend:** ja — wegen F-68 und F-69. Beide sind Textänderungen im Lastenheft ohne neue Messung. Messung,
Geräteverhalten, READMEs und Skripte sind aus Sicht dieses Reviews fertig.

**Übergabe:** Findings gehen an den Verfasser der Änderung. Dieser Report ist ein **Lauf-Beleg** und ersetzt keine
Verifikation (Modul 11).
