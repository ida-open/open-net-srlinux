# Review-Report: messungen-srlinux — 2026-12-24

**Review-Art:** Plan und Code — Lastenheft- und Spezifikationsänderung, Messbericht und Messskripte ohne Slice, geprüft
gegen die Rohausgaben, das übrige Lastenheft, die Verträge von Open NET und BLF und die Hard Rules.

**Gegenstand:** `git diff main...messungen-srlinux`, vier Commits bis `a09f3bd`

**Skill:** `.harness/skills/reviewer.md` @ `1369f5e` ·
**Modell:** claude-opus-5-6 · **Datum:** 2026-12-24

> **Zitier-Form.** Dieser Report friert ein; was er zitiert, bewegt sich weiter. Deshalb: **Kennung, nicht
> Adresse** — `slice-<Kennung>` statt seines Lifecycle-Pfads, `make <target>` statt eines Links auf die
> Sensor-Datei, eine Baseline-Stelle als **Tag + Pfad in Inline-Code** statt als Link (`v<X.Y.Z>` ·
> `regelwerk/<datei>.md` §<Abschnitt>). Ein `pfad`-Feld auf den **geprüften Gegenstand** ist davon nicht
> betroffen — es zitiert den Stand des Laufs und darf ihn festhalten.

**Eingangs-Kontext** (die Verträge, gegen die geprüft wurde):

- Auftrag: Deckung von `SPEC-003` bis `SPEC-030` und des Berichts durch die Rohausgaben beider Versionen, Widersprüche
  im Lastenheft, Hard Rules, Geheimnisse, Skriptfehler
- `spec/lastenheft.md` ganz, Status Draft; `spec/specification.md` §6
- BLF-Vertrag open-iam @ `bf42d2fe3`: ADR 0228, SPEC-678 Nr. 1 und Nr. 2, SPEC-682
- Open-NET-Spezifikation @ `39a2258`: „Entfernen, das Zugriff öffnet“, LH-FA-13
- Reports vom 2026-12-24 zu LH-RB-05 (F-1 bis F-14)
- `AGENTS.md` (Hard Rules); aktive ADRs und Slices in diesem Repo: keine vorhanden

Kein SR-Linux-Container wurde gestartet; keine Messung ist wiederholt. Rohausgaben unter
`docs/messungen/2026-12-24-srlinux/` sind unten allein mit ihrem Dateinamen genannt.

---

## Findings

Jedes Finding folgt dem **§Output-Schema des Reviewer-Skills**; bei Abweichung gilt der Skill bzw. dessen Quelle
`v7.2.0` · `regelwerk/modul-10-review-harness.md` §Ziel-Form: Reviewer-Skill. Die Vorschläge verlangt der Auftrag; sie
stehen getrennt im nächsten Abschnitt.

| ID | Kategorie | Befund | Quelle | Pfad | Verifizierbar | Klasse |
|---|---|---|---|---|---|---|
| F-15 | MEDIUM | `SPEC-004` nennt für `use-exclusively` falsch allein die Regeln der Rolle. Gemessen wirken dann Policy und Rolle zugleich: `s11`, beide Versionen, „Policy ohne acl, ux false“ zeigt über NETCONF und gNMI nichts, obwohl die Rolle 20 und 50 erlaubt; „Policy nur READ acl, ux false“ weist Schreiben ab, das die Rolle erlaubt. Szenario: Der Adapter prüft bei falschem Wert nur die Rolle und hält einen Bestand für vollständig, den die Policy gekürzt hat. | LH-RB-05 | `spec/specification.md`:86 · „Ist der Wert falsch oder keine Policy aktiv, wirken die Regeln der Rolle.“ | nein | Messaussage weicht von der Rohausgabe ab |
| F-16 | MEDIUM | `SPEC-025`: „hatten nie den alten“ stützt sich in `e8` auf eine angenommene Verbindung (26.7.2) und vier (26.3.3) von je 32, nur für den Wechsel 0 auf 10. „Bis etwa zwei Sekunden weist das Gerät neue Verbindungen ab“ ist nicht belegt: Abgewiesen wurde in `e6` und `e8` nur bis etwa 0,35 s, in `e6` bei 26.3.3 gar nicht; ab 0,2 s begonnene Verbindungen gelangen und waren nach 1,5 bis 2,1 s angemeldet (`e8`, `d56`). Szenario: Der Adapter hält jede angenommene Sitzung für eine mit neuem Wert, sie trägt noch 0, und nach einem Netzabbruch bleibt das Gerät gesperrt; diese Zeit muss der BLF-Vertrag ausdrücklich ausschließen. | BLF SPEC-678 Nr. 1, ADR 0228 „Grenze, nicht gemessen“ | `spec/specification.md`:122 · „hatten nie den alten. Bis etwa zwei Sekunden“ | nein | Messaussage geht über die Messung hinaus |
| F-17 | MEDIUM | `SPEC-006` nennt als Bedingung nur die gleiche Policy davor und danach und als Umfang rund 1300 Läufe. `s5.py` verlangt außerdem, dass `use-exclusively` davor und danach ausdrücklich wahr gelesen wird; diese Bedingung erfüllten je Art und Version nur 503 bis 888 Läufe. Szenario: Ein Beleg allein aus zweimal `Pathz.Get` gilt als gemessen, die Regeln der Rolle verbergen bei falschem Wert einen Eintrag, und der Bestand gilt als vollständig. | LH-RB-05 | `spec/specification.md`:88 · „mit demselben, erlaubenden Stand gelesen, fehlte in rund 1300 Läufen“ | nein | Messaussage geht über die Messung hinaus |
| F-18 | MEDIUM | `SPEC-011` sagt, der Commit entferne den verborgenen Eintrag. `s12b` zeigt das allein für den Commit von `v`, der alles lesen darf; ein eigener Commit des Kontos, das den Filter löscht, ist nirgends gemessen. In `netconf-leserecht` (Zeile 52, beide Versionen) steht für dasselbe Löschen ein Fehler. `one()` lässt erfolgreiche Antworten weg, sodass nicht erkennbar ist, ob das Löschen, die Prüfung oder das Verwerfen abgewiesen wurde; der Bericht erklärt es nicht. Szenario: Wer den Kernfall nachliest, findet zwei Rohausgaben, die sich zu widersprechen scheinen. | LH-RB-05, LH-RB-06 „NETCONF“ | `spec/specification.md`:98 · „der Commit entfernt auch den verborgenen Eintrag“; `tools/messung/srlinux/netconf-leserecht.sh`:14 und 48 | nein | Rohausgabe widerspricht oder lässt die Aussage offen |
| F-19 | MEDIUM | Die Versionen verhalten sich bei einem Konto mit `superuser true` und verbietender Rolle verschieden: 26.3.3 verbirgt Eintrag 10 und Filter `t3`, 26.7.2 zeigt beide (`netconf-leserecht`, „susp“). `SPEC-003` nennt keine Ausnahme, §6 sagt sonst gleiches Verhalten zu, der Bericht schweigt. Szenario: Wer den Versuch mit einem Superuser-Konto auf 26.7.2 macht, schließt auf vollständige Sicht und überträgt das auf 26.3.3, wo Einträge ohne Hinweis fehlen. | LH-RB-05 „Beleg“ | `spec/specification.md`:85 · „Was eine Regel der Rolle verbietet, fehlt in Listen“ | nein | Versionsunterschied nicht genannt |
| F-20 | MEDIUM | LH-RB-06 erklärt den Entzug über gNMI für freigegeben und verlangt für jede Freigabe bestandene Vertragsfälle, nicht allein im Container. Für den Entzug liegt keiner vor. Zudem ist nach §1 jedes Ziel eine Container-Instanz, und LH-QA-05 weist am Container-Image nach. Szenario: Der eine liest den Entzug als freigegeben ohne Vertragsfall, der andere hält ihn und jeden späteren Weg für nie freigebbar. | LH-RB-06, §1, LH-QA-05 | `spec/lastenheft.md`:413 · „Freigegeben ist allein der Entzug“ gegen :422 „Freigabe eines Wegs“ und :43 „(Container-Instanz)“ | nein | Anforderung widerspricht sich selbst |
| F-21 | MEDIUM | LH-RB-06 lehnt jede Anlage ab und nimmt Testinstanzen nicht aus; nach LH-RB-05 verhält sich der Adapter dort wie überall. Folgen: LH-QA-05 (Anlage, Abgleich) bleibt auch mit Beleg unerfüllbar, entgegen LH-RB-05. Die Vertragsfälle zur Freigabe eines Anlagewegs lassen sich nicht ausführen. Der Test in LH-RB-05 „weist die Anlage ohne Schreiben ab“ besteht immer. Szenario: Ein Adapter ohne jede Prüfung der Anwendungsorte besteht diesen Test, und der Nachweis gilt nach der Freigabe der Anlage weiter. | LH-RB-05, LH-RB-06, LH-QA-05 | `spec/lastenheft.md`:415 · „Der Adapter lehnt sie ab, ohne zu schreiben“ gegen :388 und :400 | nein | Nachweis deckt die Anforderung nicht |
| F-22 | MEDIUM | LH-RB-06 schränkt ausdrücklich nur LH-FA-05 ein. Ohne Freigabe einer Anlage sind auch die Happy Paths von LH-FA-07 (Bindung), LH-FA-08 (eingerichtete Regel) und LH-FA-12 (Kennzeichnung bei Anlage) nicht erfüllbar. Ob das Lösen eigener Zuordnungen, das LH-RB-05 zulässt, noch erlaubt ist, bleibt offen. LH-FA-10 verlangt Candidate und Commit als Klammer; der allein freigegebene Weg ist ein Set über gNMI, das ohne offenen Entwurf ganz oder gar nicht wirkt (`SPEC-012`). Szenario: Die Abnahme prüft LH-FA-07 und LH-FA-10 wörtlich und scheitert an einem Adapter, der LH-RB-06 einhält. | LH-FA-07, LH-FA-08, LH-FA-10, LH-FA-12, LH-RB-05 | `spec/lastenheft.md`:415 · „LH-FA-05 beschreibt den angestrebten Umfang“; :183, :231, :382 | nein | Bestehende Anforderung nicht nachgezogen |
| F-23 | MEDIUM | Der Punkt „Entzug“ verlangt das Lesen der Anwendungsorte, sagt aber nicht, was aus dem Ergebnis folgt: weder für einen Filter, der auch außerhalb des Verwaltungsbereichs verwendet wird, noch für einen fehlenden Beleg. Der BLF-Vertrag weist den ersten Fall ab (`FIELD_NOT_MANAGED`) und sendet im zweiten nichts, wenn die Klasse in `unguardedClasses` steht. Der Nachweis prüft nur, dass kein Erfolg gemeldet wird. Szenario: Der Adapter sendet den Entzug an einem Filter, der auch an einem fremden Interface hängt, ändert dort die Wirkung und besteht alle Tests. | LH-RB-06, LH-RB-05; BLF SPEC-678 Nr. 1 „Teile und Leserecht“ | `spec/lastenheft.md`:417 · „Vor jedem Entzug liest der Adapter mit Beleg“ | nein | Verhalten im Fehlerfall offen |
| F-24 | LOW | Weitere Aussagen gehen weiter als die Rohausgabe: `SPEC-001` und Bericht: Plattform D3L steht in keiner Rohausgabe. `SPEC-007` „jedes Konto“: gemessen allein `k` mit Schreibrecht der Rolle auf `/`. `SPEC-010` „eines beliebigen Kontos“: gemessen allein `v` über NETCONF; ein Set über gNMI übernimmt nach `SPEC-012` nichts. `SPEC-014` „je Richtung“: gemessen allein eingehend; das Modell lässt laut `run6` nur einen einzigen Filter zu, gleich ob MAC, IPv4 oder IPv6. `SPEC-026` „braucht ein eigenes Recht“: ohne Recht nur für den Befehl zum Entwurf versucht (`e9`), nicht für den zur Sitzung. `SPEC-027` „10080 Minuten“: in `e9` ein fester Text des Skripts, kein gelesener Wert. | LH-QA-06; Auftrag, Schwerpunkt 1 | `spec/specification.md`:69, 89, 97, 101, 123, 124 | nein | Messaussage geht über die Messung hinaus |
| F-25 | LOW | Mit Terminal endet die Sperre auch mit Werkseinstellung: 894 s (`c8.tty`), 975 s mit eigener Grenze 0 (`c8m.c`); mit `aaa authentication idle-timeout` 60 s nach 353 bis 357 s (`c8m.a`). `SPEC-023` und `SPEC-024` nennen allein den Fall ohne Terminal und den SSH-Wert, der Bericht nur die 894 s. | LH-QA-06 | `spec/specification.md`:120 · „war sie ohne Terminal nach 18 Minuten noch da“ | nein | Gemessenes Ergebnis nicht festgehalten |
| F-26 | LOW | Bericht, Skripte und Rohausgaben passen an vier Stellen nicht zusammen. Die Zeilen „Rest10 weg nach 628s“ und „622s“ in `e8`, einzige Quelle der 10-Minuten-Werte, erzeugt kein abgelegtes Skript. „Je Version eine Datei“ stimmt für `e2` (nur 26.7.2) und `e3` (nur 26.3.3) nicht. `c2j` (Anmeldung an JSON-RPC gescheitert, nach einer Zeile abgebrochen) und `c3.policy` (nach drei bzw. vier von sechs Fällen abgebrochen; „WIRKT SPAETER“ stammt vom eigenen Rest von `v`) fehlen unter den Hinweisen. Dass das Gerät in `e6` die meisten Verbindungen abwies, trifft nicht zu: dort 4 von 55 und 0 von 54. | LH-QA-05 „Reproduzierbare“ | `docs/messungen/2026-12-24-srlinux.md`:26, 66, 76, 83 | nein | Bericht passt nicht zur Rohausgabe |
| F-27 | LOW | Die Messumgebung ist nicht fest: `start.sh` zieht SR Linux nach Versions-Tag, `netconf-leserecht.sh` `gnmic:latest`; der Bericht nennt nur gekürzte Digests. `netconf-leserecht` bricht nach `make messung-start` mit „EXISTIERT“ ab und lässt sonst einen Container ohne `k` und `v` stehen, an dem `make messung-start` scheitert; der Bericht sagt das nicht. `make messung-ende` räumt die Ablage samt Schlüssel nicht auf, wenn der Container schon fort ist. | LH-QA-05 „gepinntes SR-Linux-Container-Image“ | `tools/messung/srlinux/start.sh` · „ghcr.io/nokia/srlinux:$VER“; `tools/messung/srlinux/netconf-leserecht.sh`:4 und 51; `repo.mk`:44 | nein | Messumgebung nicht reproduzierbar |
| F-28 | LOW | Eine Prosazeile ist länger als 120 Zeichen. | Auftrag, Schwerpunkt 3 | `spec/specification.md`:75 · „andere Plattformen und Konten über RADIUS oder TACACS“ | nein | Zeilenlänge |
| F-29 | LOW | `vcand` besteht nur aus einem Docstring, der ein Verhalten beschreibt, das die Funktion nicht hat; niemand ruft sie. | `AGENTS.md` §3.7 | `tools/messung/srlinux/s678.py`:117 · „def vcand(txt):“ | nein | Kommentar beschreibt Abwesendes |
| F-30 | INFO | Verliert das Konto unter der NETCONF-Sperre das Lese- oder Schreibrecht, gelingt sein Commit trotzdem und wirkt (`s14.1` bis `s14.3`, Fälle „commit“, beide Versionen). `SPEC-010` nennt nur das gescheiterte Verwerfen. | LH-RB-04 | `spec/specification.md`:97 | nein | Gemessenes Ergebnis nicht festgehalten |

## Vorschläge zu den Findings

| ID | Vorschlag |
|---|---|
| F-15 | Satz ersetzen: „Ist der Wert falsch, wirken Policy und Regeln der Rolle zugleich: Erlaubt ist nur, was beide erlauben. Ist keine Policy aktiv, wirken allein die Regeln der Rolle.“ |
| F-16 | Zahlen und Richtung in die Aussage nehmen („in `e8` 1 und 4 angenommene, Wechsel 0 auf 10“), den Satz zu zwei Sekunden durch die gemessenen Werte ersetzen, und `e8` mit späterem Beginn (bis 5 s) und Wechsel 10 auf 0 nachmessen |
| F-17 | „Wurden Policy und `use-exclusively` (`type config`, wahr) davor und danach gleich und erlaubend gelesen, fehlte in 503 bis 888 so belegten von je rund 1300 Läufen kein Eintrag“; die belegten Läufe auch in die Zahlentabelle |
| F-18 | „der nächste Commit, gemessen durch ein anderes Konto, entfernt auch den verborgenen Eintrag“, oder den eigenen Commit messen; `one()` je Antwort die Nummer und `ok` ausgeben lassen; einen Hinweis zu Zeile 52 in den Bericht |
| F-19 | In `SPEC-003` ergänzen: „Für ein Konto mit `superuser true` gilt das bei 26.3.3 ebenso, bei 26.7.2 nicht“; dieselbe Zeile in den Bericht |
| F-20 | „Vorgesehen ist allein der Entzug …; auch er ist erst nach dem letzten Punkt freigegeben“, und in §1 klären, ob Ziele auch Hardware sein können; sonst „nicht allein im Container“ streichen |
| F-21 | In LH-RB-06 regeln, dass an der Instanz nach LH-QA-05 ein noch nicht freigegebener Weg für die Vertragsfälle ausgeführt werden darf; den Anlagetest in LH-RB-05 an die Freigabe der Anlage binden |
| F-22 | Im Punkt „Anlage und Änderung“ LH-FA-07, LH-FA-08 und LH-FA-12 mitnennen, das Lösen eigener Zuordnungen ausdrücklich erlauben oder verbieten, und in LH-FA-10 das Set über gNMI als Transaktionsklammer zulassen |
| F-23 | Ergänzen: „Wird der Filter außerhalb des Verwaltungsbereichs verwendet, lehnt der Adapter ab. Fehlt der Beleg, gilt LH-RB-05 Punkt ‚Fehlt der Beleg bei einem Lesen‘“, je mit einem Test |
| F-24 | Jede Aussage auf das Gemessene einschränken oder die fehlende Ausgabe (`show version`, `max-candidates` und `idle-timeout` mit `type all`, ausgehender Filter) nachreichen |
| F-25 | Die drei Werte in Bericht und `SPEC-023` aufnehmen |
| F-26 | Das Warten auf `rest10` in `e8.py` aufnehmen, „je Version eine Datei, außer `e2` und `e3`“ schreiben, `c2j` und `c3.policy` unter die Hinweise, den Hinweis zu `e6` richtigstellen |
| F-27 | Images mit vollem Digest nennen, Voraussetzung und Aufräumen zu `netconf-leserecht` in den Bericht, `docker stop` mit vorangestelltem `-` |
| F-28 | Absatz neu umbrechen |
| F-29 | Funktion entfernen |
| F-30 | Den Satz in `SPEC-010` ergänzen |

## Negativbefunde

| Bereich | Ergebnis |
|---|---|
| `SPEC-005`, `SPEC-008`, `SPEC-009`, `SPEC-012`, `SPEC-013`, `SPEC-015` bis `SPEC-022`, `SPEC-028` bis `SPEC-030` gegen die Rohausgaben beider Versionen | geprüft, ohne Befund; der Text der Rückfrage (`SPEC-022`) steht nur für 26.3.3 in `e3` |
| Zahlentabelle des Berichts gegen `s5`, `e4`, `d55`, `c8`, `c8m`, `e8`, `d7a`, `e9`, `e9.versuche` | geprüft, ohne Befund außer F-26 |
| LH-RB-06 gegen ADR 0228 @ `bf42d2fe3`: ein Weg je Art, Warten auch für Entzüge, kein NETCONF, Schreiben ohne Sperre in einer Transaktion | geprüft, ohne Befund |
| LH-RB-06 „Entfernen, das Zugriff öffnet“ gegen Open NET (`absenceGrants`) | geprüft, ohne Befund; strenger, nicht im Widerspruch |
| LH-RB-04, neuer Satz, gegen `SPEC-007`, `SPEC-026` | geprüft, ohne Befund |
| Geheimnisse, persönliche Daten, lokale Pfade in Rohausgaben und Skripten | geprüft, ohne Befund; enthalten sind ein festes Testpasswort der Wegwerf-Container, interne Docker-Adressen und Container-Kennungen |
| Referenz-Richtung, ID-Schema, Commit-Messages, Suppression, Zustand statt Historie | geprüft, ohne Befund |
| `tools/harness/environment-inventory.txt`, `harness/README.md` §Sensors, Kommentare in `repo.mk` | geprüft, ohne Befund |
| `make gates` | grün: 5 von 5 Pflicht-Werkzeugen, Baseline v7.2.0 mit 58 Dateien, d-check ohne Befund |

## Summary

| Kategorie | Anzahl |
|---|---|
| HIGH | 0 |
| MEDIUM | 9 |
| LOW | 6 |
| INFO | 1 |

**Finding-Klassen dieses Laufs:** Messaussage weicht von der Rohausgabe ab · Messaussage geht über die Messung hinaus ·
Rohausgabe widerspricht oder lässt die Aussage offen · Versionsunterschied nicht genannt · Anforderung widerspricht sich
selbst · Nachweis deckt die Anforderung nicht · Bestehende Anforderung nicht nachgezogen · Verhalten im Fehlerfall offen
· Gemessenes Ergebnis nicht festgehalten · Bericht passt nicht zur Rohausgabe · Messumgebung nicht reproduzierbar ·
Zeilenlänge · Kommentar beschreibt Abwesendes

## Verdikt

**Merge-blockierend:** ja — neun MEDIUM. Fünf betreffen Aussagen in §6, auf die sich der Beleg des Leserechts oder das
Ende der Sperre stützen würde, vier die Reichweite von LH-RB-06.

**Übergabe:** Findings gehen an den Verfasser der Änderung. Dieser Report ist ein **Lauf-Beleg** und ersetzt keine
Verifikation (Modul 11).
