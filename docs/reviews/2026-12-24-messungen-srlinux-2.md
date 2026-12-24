# Review-Report: messungen-srlinux, zweiter Lauf — 2026-12-24

**Review-Art:** Plan und Code — Nachprüfung der Befunde F-15 bis F-30, dazu Prüfung der neuen Messungen `e10` bis `e15`,
der geänderten Spezifikation, des Lastenhefts und der Messskripte gegen Rohausgaben und Hard Rules.

**Gegenstand:** `git diff a09f3bd..messungen-srlinux`, drei Commits bis `3606e87`

**Skill:** `.harness/skills/reviewer.md` @ `1369f5e` ·
**Modell:** claude-opus-5-6 · **Datum:** 2026-12-24

> **Zitier-Form.** Dieser Report friert ein; was er zitiert, bewegt sich weiter. Deshalb: **Kennung, nicht
> Adresse** — `slice-<Kennung>` statt seines Lifecycle-Pfads, `make <target>` statt eines Links auf die
> Sensor-Datei, eine Baseline-Stelle als **Tag + Pfad in Inline-Code** statt als Link (`v<X.Y.Z>` ·
> `regelwerk/<datei>.md` §<Abschnitt>). Ein `pfad`-Feld auf den **geprüften Gegenstand** ist davon nicht
> betroffen — es zitiert den Stand des Laufs und darf ihn festhalten.

**Eingangs-Kontext** (die Verträge, gegen die geprüft wurde):

- Auftrag: Stand von F-15 bis F-30, Deckung der geänderten und neuen Aussagen durch die Rohausgaben, Aussagekraft der
  Skripte `e10` bis `e15` und `tlib`, Widersprüche in LH-RB-03, LH-RB-05, LH-RB-06 und LH-FA-10, Hard Rules
- Entscheidung des Auftraggebers: Mindestversion 26.7.3
- `spec/lastenheft.md`, Status Draft; `spec/specification.md` §6
- erster Report vom 2026-12-24 zu diesem Branch (F-15 bis F-30)
- `AGENTS.md` (Hard Rules); aktive ADRs und Slices in diesem Repo: keine vorhanden

Kein SR-Linux-Container wurde gestartet; keine Messung ist wiederholt. Der BLF-Vertrag wurde in diesem Lauf nicht erneut
gelesen. Rohausgaben unter `docs/messungen/2026-12-24-srlinux/` sind unten allein mit ihrem Dateinamen genannt.

---

## Stand der Befunde F-15 bis F-30

| ID | Behoben | Beleg |
|---|---|---|
| F-15 | ja | `SPEC-004`: „wirken Policy und Regeln der Rolle zugleich“; deckt sich mit `s11`, beide Versionen |
| F-16 | ja | `SPEC-025` nennt Zahl, Version und Zeitraum. `e10`: 40 und 41 angenommen, keine mit altem Wert; Beginn der abgewiesenen bis 0,25 s, in `e6` bis 0,35 s. Die Gegenprobe trägt: Alle angenommenen Verbindungen vor der Anzeige hatten in beiden Richtungen den alten Wert |
| F-17 | ja | `SPEC-006` nennt beide Bedingungen und 503 bis 888; Tabelle des Berichts gleich `s5` |
| F-18 | ja | `e11`, beide Versionen: eigener Commit gelingt, „Gerät danach []“; `netconf-leserecht.nummeriert`: `[1] ok`, `[2] ok`, `[3]` Fehler |
| F-19 | ja | `SPEC-003` und Hinweis im Bericht nennen den Unterschied; deckt sich mit „susp“ |
| F-20 | teilweise | Zulassung des Wegs und Freigabe des Ziels sind getrennt. Offen bleibt, wo Vertragsfälle für Hardware laufen: F-35 |
| F-21 | ja | LH-RB-05: Abweisung „wegen des fehlenden Belegs“, Test mit der Adapterversion für die Vertragsfälle; LH-RB-06 „Vertragsfälle vor der Zulassung“ |
| F-22 | teilweise | LH-FA-05, LH-FA-07, LH-FA-08 und LH-FA-12 sind genannt, das Lösen ist geregelt. In LH-FA-10 ist nur die Beschreibung angepasst: F-36 |
| F-23 | ja | LH-RB-06 „Entzug“: Ablehnung bei Verwendung außerhalb, Verweis auf LH-RB-05 bei fehlendem Beleg, Test für beides |
| F-24 | teilweise | `SPEC-001`, `SPEC-007`, `SPEC-010`, `SPEC-026`, `SPEC-027` sind belegt oder eingeschränkt. `SPEC-014` gilt weiter für beide Versionen, ausgehend ist nur 26.7.2 gemessen: F-37 |
| F-25 | teilweise | `SPEC-023` nennt 894 s, die Tabelle auch 975 s und die CLI-Grenze. In der letzten Zeile sind die Versionen vertauscht: F-40 |
| F-26 | ja | alle vier Stellen sind im Bericht erklärt; dieselbe Klasse neu bei `e13.abriss1`: F-38 |
| F-27 | ja | volle Digests in `bilder.sh`, eigener Containername und Aufräumen in `netconf-leserecht.sh`, `docker stop` mit `-` |
| F-28 | ja | Absatz umbrochen; neue zu lange Zeilen im Bericht: F-39 |
| F-29 | ja | `vcand` ist entfernt |
| F-30 | ja | `SPEC-010`: „ein eigener Commit gelingt weiter und wirkt“; für die CLI `SPEC-035` |

## Findings

Jedes Finding folgt dem **§Output-Schema des Reviewer-Skills**; bei Abweichung gilt der Skill bzw. dessen Quelle
`v7.2.0` · `regelwerk/modul-10-review-harness.md` §Ziel-Form: Reviewer-Skill. Die Vorschläge verlangt der Auftrag; sie
stehen getrennt im nächsten Abschnitt.

| ID | Kategorie | Befund | Quelle | Pfad | Verifizierbar | Klasse |
|---|---|---|---|---|---|---|
| F-31 | MEDIUM | `SPEC-032` sagt, fremde Sitzungen blieben unverändert. Die Prüfung in `e13.py` fragt nur, ob der SSH-Prozess von `v` noch läuft; der überlebt das Beenden der Gerätesitzung (`e9`, „waehrend offener Sitzung von K“: nach `Cleared session` antwortet dieselbe Verbindung weiter). Zudem löscht `fresh()` am Anfang jedes Falls alle Entwürfe, auch `vsitz`, und beendet damit nach `SPEC-030` diese Sitzung vor der Messung. `e13.matrix` meldet trotzdem in allen 18 Fällen „fremde Sitzung True“. Für fremde Entwürfe prüft die Matrix nur das Vorhandensein; den Inhalt prüfen allein `abriss` und `netz`. Szenario: `clear` beendet auch fremde Sitzungen, die Messung bemerkt es nicht, und der Verstoß gegen LH-RB-04 gilt als ausgeschlossen. | LH-RB-04 | `tools/messung/srlinux/e13.py` · „vs = sitzung.p.poll() is None“; `spec/specification.md` · „fremde Entwürfe und fremde Sitzungen blieben unverändert“ | nein | Prüfung kann nicht fehlschlagen |
| F-32 | MEDIUM | `SPEC-031`: „Eine Regel der Rolle auf denselben Befehl gab das Recht nicht.“ In beiden Läufen von `e12` war die Policy `P` aktiv, die `k` nichts unter `/tools` erlaubt. Bei wahrem `use-exclusively` wirkt die Rolle nicht, bei falschem gilt nur, was beide erlauben (`SPEC-004`); die Abweisung folgt also schon aus der Policy, auch bei `rolle-allein`. Die Rolle `kr` trägt zudem schon Schreibrecht auf `/` (`s12.py`). Ohne aktive Policy ist nichts gemessen. Szenario: Ein Gerät ohne aktive Policy gilt als sicher, weil Rollen das Recht angeblich nicht geben, und `k` löscht dort womöglich fremde Entwürfe und Sitzungen. | LH-RB-04, `SPEC-004` | `spec/specification.md` · „Eine Regel der Rolle auf denselben Befehl gab das Recht nicht“; `tools/messung/srlinux/e12.py` · „if ART == 'rolle-allein'“ | nein | Fall besteht aus einem anderen Grund |
| F-33 | MEDIUM | `SPEC-036`: „Sperre und Sitzung endeten in jedem Fall binnen weniger Sekunden, auch bei Netzabbruch.“ In `e13.netz` war der Rest in allen 12 Läufen weg, `clear` hatte das Gerät also immer erreicht. Der Fall, dass das Netz vorher abreißt, kam nicht vor; dann hält die Sperre nach `SPEC-023` und `SPEC-024` bei einem SSH-Wert von 10 s rund 40 s, mit Werkseinstellung 894 s oder länger. Dass die Läufe mit `ssh-server timeout` 10 s stattfanden, steht nicht dabei. „Der Rest liegt noch“ ist nur für den beendeten Client gemessen. Szenario: Der Connector rechnet nach einem Abbruch beim Aufräumen nach Sekunden mit freier Sperre, das Gerät bleibt gesperrt. | `SPEC-023`, `SPEC-024` | `spec/specification.md` · „endeten in jedem Fall binnen weniger Sekunden, auch bei Netzabbruch“ | nein | Messaussage geht über die Messung hinaus |
| F-34 | MEDIUM | LH-RB-03 weist nur ältere und nicht lesbare Versionen ab; „ab 26.7.3“ ist nach oben offen. Damit gilt jede künftige Version als unterstützt. LH-RB-05 und LH-RB-06 verlangen aber Nachweise je unterstützter Version, und `spec/specification.md` §6 eine neue Messung für jede weitere Version. Szenario: Das Gerät wird auf eine nie geprüfte neuere Version gehoben, der Adapter arbeitet weiter, obwohl der Beleg des Leserechts dort nicht nachgewiesen ist. | LH-RB-03, LH-RB-05, LH-RB-06 | `spec/lastenheft.md` · „Unterstützt werden nur SR-Linux-Versionen ab 26.7.3“ gegen „unterstützter SR-Linux-Version und verwendeter Konfiguration“ | nein | Anforderungen passen nicht zusammen |
| F-35 | MEDIUM | LH-RB-06 verlangt Vertragsfälle an jeder unterstützten Plattform und sagt, ein Lauf im Container belege keine Hardware. Der nächste Punkt lässt diese Fälle an der Instanz nach LH-QA-05 laufen, und die ist ein Container-Image; §1 nennt als Ziel weiter eine Container-Instanz. Szenario: Für ein Hardware-Ziel gilt entweder der Container-Lauf doch als Nachweis, oder ein Weg wird dort nie zulassbar. | LH-RB-06, LH-QA-05, §1 | `spec/lastenheft.md` · „Sie laufen an der Instanz nach LH-QA-05“ gegen „Ein Lauf im Container“ und „(Container-Instanz)“ | nein | Anforderung widerspricht sich selbst |
| F-36 | MEDIUM | LH-FA-10 lässt in der Beschreibung ein einzelnes Set über gNMI als Klammer zu. Die Kriterien blieben: „der Commit erst bei erwarteter Wirkung ausgeführt“ und „die Candidate-Konfiguration verworfen“. Ein Set hat weder einen getrennten Commit noch einen Entwurf, den der Adapter verwerfen könnte. Szenario: Die Abnahme prüft wörtlich und scheitert am einzigen zugelassenen Weg, oder die Prüfung der Wirkung vor dem Set entfällt unbemerkt. | LH-FA-10, LH-RB-06 | `spec/lastenheft.md` · „der Commit erst bei erwarteter Wirkung ausgeführt“ | nein | Bestehende Anforderung nicht nachgezogen |
| F-37 | LOW | Vier Aussagen gehen noch weiter als die Rohausgabe. `SPEC-014` „je Richtung“ ohne Versionsangabe: ausgehend ist bei 26.3.3 nach dem Bericht selbst nicht gemessen. `SPEC-031` „NETCONF … umgingen das nicht“: Der Versuch in `e15` endet mit `unknown-element`, belegt also keine Rechteprüfung; die Rolle führt `action` nicht unter den erlaubten Operationen, und eine Gegenprobe mit dem eigenen Namen fehlt. `SPEC-032` „auch nach abgewiesenem `discard stay`“: gemessen allein danach. `SPEC-034` „Eine Ablehnung endet mit“: gemessen an einer einzigen Ursache, dem fehlenden Filter. | LH-QA-06; Auftrag, Punkt 2 | `spec/specification.md` · `SPEC-014`, `SPEC-031`, `SPEC-032`, `SPEC-034` | nein | Messaussage geht über die Messung hinaus |
| F-38 | LOW | `e13.abriss1` hat ein anderes Ausgabeformat, als das abgelegte `e13.py` erzeugt („Abriss nach clear“, „Sitzung None“). Der Bericht sagt das nicht. Es ist die einzige Ausgabe, die nach beendetem Client die Sitzung zeigt. | LH-QA-05 „Reproduzierbare“ | `docs/messungen/2026-12-24-srlinux.md` · „`e13.abriss1`, `e13.abriss2`, `e13.netz`“ | nein | Bericht passt nicht zur Rohausgabe |
| F-39 | LOW | Sieben Prosazeilen des Berichts sind länger als 120 Zeichen: Zeilen 26, 94, 97, 99, 100, 101 und 104, mit 121 bis 129 Zeichen. | Auftrag, Punkt 4 | `docs/messungen/2026-12-24-srlinux.md` · „`e2` gibt es nur für 26.7.2, `e3` nur“ und folgende | nein | Zeilenlänge |
| F-40 | LOW | In der Zahlentabelle sind die Werte zur CLI-Grenze 60 s vertauscht: Der Bericht nennt 357 s für 26.7.2 und 353 s für 26.3.3; `c8m.a` zeigt 353 s für 26.7.2 und 357 s für 26.3.3. | LH-QA-06 | `docs/messungen/2026-12-24-srlinux.md` · „CLI-Grenze des Geräts 60 s, mit Terminal“ | nein | Bericht passt nicht zur Rohausgabe |
| F-41 | INFO | Der Ausdruck `'READ' and 'DENY'` ergibt immer `'DENY'`; das Ergebnis ist richtig, der erste Teil ohne Wirkung. | Maintainability | `tools/messung/srlinux/e13.py` · „'READ' and 'DENY'“ | nein | Wirkungsloser Ausdruck |

## Vorschläge zu den Findings

| ID | Vorschlag |
|---|---|
| F-31 | Sitzung von `v` nach `fresh()` öffnen, ihre Kennung vor und nach `clear` unter `system configuration session` lesen und den Inhalt des fremden Entwurfs vergleichen; bis dahin „fremde Sitzungen“ aus `SPEC-032` streichen |
| F-32 | Satz streichen oder ersetzen: „Solange eine Policy aktiv ist, die `/tools` nicht erlaubt, gibt eine Regel der Rolle das Recht nicht; ohne aktive Policy nicht gemessen“; besser den Fall ohne Policy nachmessen |
| F-33 | „Hatte das Gerät `clear` erhalten, endeten Sperre und Sitzung binnen weniger Sekunden, auch wenn das Netz danach abriss; sonst gelten `SPEC-023` und `SPEC-024`“; einen Lauf mit Abbruch vor dem Senden ergänzen |
| F-34 | „Unterstützt werden nur Versionen ab 26.7.3, für die die Nachweise nach LH-RB-05 bestanden sind; an jeder anderen führt der Adapter keinen Auftrag aus“, dazu ein Negativtest mit einer neueren, nicht nachgewiesenen Version |
| F-35 | Hardware vorerst ausdrücklich ausnehmen, oder „an der Instanz nach LH-QA-05, für Hardware an einem Testgerät dieser Plattform“ und §1 anpassen |
| F-36 | Kriterien ergänzen: Über gNMI prüft der Adapter die erwartete Wirkung vor dem Senden des Sets; nach STOP sendet er kein weiteres Set |
| F-37 | Je Aussage die Einschränkung ergänzen; bei NETCONF „ein Versuch über NETCONF wurde als unbekanntes Element abgewiesen“ |
| F-38 | Unter die Hinweise aufnehmen oder den Lauf mit dem abgelegten Skript wiederholen |
| F-39 | Zeilen neu umbrechen |
| F-40 | Die beiden Zellen tauschen |
| F-41 | Durch `'DENY'` ersetzen |

## Negativbefunde

| Bereich | Ergebnis |
|---|---|
| `SPEC-001`, `SPEC-003`, `SPEC-004`, `SPEC-006`, `SPEC-007`, `SPEC-010`, `SPEC-011`, `SPEC-023`, `SPEC-025`, `SPEC-026`, `SPEC-027` gegen die Rohausgaben | geprüft, ohne Befund |
| `SPEC-033`, `SPEC-035` und die Texte in `SPEC-034` gegen `e13.matrix` und `e14` | geprüft, ohne Befund |
| `SPEC-031`, enges Recht der Policy: `e12` und `e15` mit Gegenprobe des eigenen Namens; JSON-RPC nach Erteilen des Dienstes und gNMI unter `/tools` an der Rechteprüfung abgewiesen | geprüft, ohne Befund außer F-32 und F-37 |
| Neue Zeilen der Zahlentabelle und Hinweise des Berichts gegen `s5`, `c8`, `c8m`, `e6`, `e8`, `e10`, `e11` | geprüft, ohne Befund außer F-38 und F-40 |
| `e10.py`, `e11.py`, `e14.py`, `tlib.py`, `bilder.sh`, `fall.sh`, `start.sh`, `repo.mk` | gelesen, nicht ausgeführt; ohne Befund |
| Mindestversion 26.7.3 selbst; Aussage, dass sie noch nicht gemessen ist | geprüft, ohne Befund |
| LH-RB-04 gegen `SPEC-026` und `SPEC-031` | geprüft, ohne Befund |
| Geheimnisse, persönliche Daten, lokale Pfade in den hinzugefügten Zeilen | geprüft, ohne Befund; enthalten sind Container-Kennungen und MAC-Adressen der Wegwerf-Container |
| Commit-Messages, Suppression, Kommentare, Referenz-Richtung, erster Report unverändert | geprüft, ohne Befund |
| `make gates` | grün: 5 von 5 Pflicht-Werkzeugen, Baseline v7.2.0 mit 58 Dateien, d-check ohne Befund |

## Summary

| Kategorie | Anzahl |
|---|---|
| HIGH | 0 |
| MEDIUM | 6 |
| LOW | 4 |
| INFO | 1 |

**Finding-Klassen dieses Laufs:** Prüfung kann nicht fehlschlagen · Fall besteht aus einem anderen Grund · Messaussage
geht über die Messung hinaus · Anforderungen passen nicht zusammen · Anforderung widerspricht sich selbst · Bestehende
Anforderung nicht nachgezogen · Bericht passt nicht zur Rohausgabe · Zeilenlänge · Wirkungsloser Ausdruck

## Verdikt

**Merge-blockierend:** ja — sechs MEDIUM. Drei betreffen neue Aussagen zum Aufräumen (`SPEC-031`, `SPEC-032`,
`SPEC-036`), drei das Lastenheft. Von F-15 bis F-30 sind zwölf behoben und vier teilweise.

**Übergabe:** Findings gehen an den Verfasser der Änderung. Dieser Report ist ein **Lauf-Beleg** und ersetzt keine
Verifikation (Modul 11).
