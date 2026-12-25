# Review-Report: messungen-srlinux, dritter Lauf — 2026-12-25

**Review-Art:** Plan und Code — Nachprüfung der Befunde F-31 bis F-41, Prüfung der dafür geänderten Aussagen gegen
Rohausgaben, übriges Lastenheft und Hard Rules, dazu Suche nach Geheimnissen vor der Veröffentlichung.

**Gegenstand:** `git diff 3606e87..eaad925`, zwei Commits; für die Geheimnissuche `main..messungen-srlinux`, neun Commits

**Skill:** `.harness/skills/reviewer.md` @ `1369f5e` ·
**Modell:** claude-opus-5-6 · **Datum:** 2026-12-25

> **Zitier-Form.** Dieser Report friert ein; was er zitiert, bewegt sich weiter. Deshalb: **Kennung, nicht
> Adresse** — `slice-<Kennung>` statt seines Lifecycle-Pfads, `make <target>` statt eines Links auf die
> Sensor-Datei, eine Baseline-Stelle als **Tag + Pfad in Inline-Code** statt als Link (`v<X.Y.Z>` ·
> `regelwerk/<datei>.md` §<Abschnitt>). Ein `pfad`-Feld auf den **geprüften Gegenstand** ist davon nicht
> betroffen — es zitiert den Stand des Laufs und darf ihn festhalten.

**Eingangs-Kontext** (die Verträge, gegen die geprüft wurde):

- Auftrag: Stand von F-31 bis F-41, neue Fehler, Aussagekraft von `e13.py` und `e16.py`, Widersprüche in LH-RB-03,
  LH-RB-05, LH-RB-06 und LH-FA-10, Geheimnisse in jedem Commit, Hard Rules
- `spec/lastenheft.md`, Status Draft; `spec/specification.md` §6
- die beiden Reports vom 2026-12-24 zu diesem Branch (F-15 bis F-41)
- `AGENTS.md` (Hard Rules), `harness/README.md`, `harness/conventions.md`; aktive ADRs und Slices: keine vorhanden

Kein SR-Linux-Container wurde gestartet; keine Messung ist wiederholt. Rohausgaben unter
`docs/messungen/2026-12-24-srlinux/` sind unten allein mit ihrem Dateinamen genannt.

---

## Stand der Befunde F-31 bis F-41

| ID | Stand | Beleg |
|---|---|---|
| F-31 | behoben | `e16` liest die Sitzungskennungen am Gerät: die von `v` bleibt, die von `k` verschwindet, in drei Fällen. Der Commit von `v` danach steht als Eintrag 55 am Gerät, den `fresh()` vorher löscht. Umfang der Aussage: F-46 |
| F-32 | behoben | `e16` misst nach Entfernen der Policy: mit Schreibrecht auf `/` beide Namen, mit Verbot für `tools` keiner, mit Erlaubnis nur `netk`. Folgen: F-44, F-45 |
| F-33 | behoben | `e16`, Netz weg vor dem Senden: frei nach 40 s, `netk` liegt noch. `SPEC-036` trennt beide Fälle und nennt `ssh-server timeout` 10 s. Zeitangabe: F-47 |
| F-34 | behoben | LH-RB-03 verlangt je Version bestandene Nachweise, mit Negativtest für eine neuere Version. Dadurch neu: F-42 |
| F-35 | behoben | LH-RB-06 nennt ein Testgerät je Hardware-Plattform, LH-RB-05 nimmt es auf, §1 nennt Gerät oder Container-Instanz. Dadurch neu: F-43 |
| F-36 | behoben | LH-FA-10: erwartete Wirkung über gNMI vor dem Senden des Sets, nach STOP kein weiteres Set |
| F-37 | behoben | `SPEC-014`, `SPEC-031` (NETCONF mit eigenem Namen in `e16`: `unknown-element`), `SPEC-032` und `SPEC-034` nennen die Einschränkung |
| F-38 | behoben | `e13.abriss1` hat das Format, das `e13.py` ausgibt. Dieselbe Klasse neu bei `e13.matrix`: F-48 |
| F-39 | behoben | keine Prosazeile über 120 Zeichen in Bericht und Lastenheft |
| F-40 | behoben | 353 s und 356 s für 26.7.2, 357 s und 356 s für 26.3.3, gleich `c8m.a` |
| F-41 | behoben | `'DENY'` allein |

## Findings

Jedes Finding folgt dem **§Output-Schema des Reviewer-Skills**; bei Abweichung gilt der Skill bzw. dessen Quelle
`v7.2.0` · `regelwerk/modul-10-review-harness.md` §Ziel-Form: Reviewer-Skill. Die Vorschläge verlangt der Auftrag; sie
stehen getrennt im nächsten Abschnitt.

| ID | Kategorie | Befund | Quelle | Pfad | Verifizierbar | Klasse |
|---|---|---|---|---|---|---|
| F-42 | MEDIUM | LH-RB-03 lässt Aufträge nur an Versionen zu, für die die Nachweise nach LH-RB-05 schon bestanden sind. Diese Nachweise sind selbst Läufe des Adapters an dieser Version. Die Testinstanz ist in LH-RB-05 nur von der Freigabe des Ziels ausgenommen, nicht von der Versionsprüfung, und der Adapter verhält sich dort „wie an jedem anderen Ziel“. Szenario: An 26.7.3 lehnt der Adapter jeden Auftrag ab, `PTC-CT-36` kann dort nie bestehen, und keine Version wird je unterstützt; oder jemand baut den Schalter ein, den LH-RB-05 ausschließt. | LH-RB-03, LH-RB-05 | `spec/lastenheft.md` · „von diesen nur solche, für die die Nachweise nach LH-RB-05“ gegen „Der Adapter verhält sich dort wie an jedem“ | nein | Anforderungen passen nicht zusammen |
| F-43 | MEDIUM | §1 lässt jetzt Geräte als Ziel zu. Der Nachweis des Leserechts gilt aber je Adapterversion, SR-Linux-Version und Konfiguration, nicht je Plattform; auch LH-RB-03 unterscheidet nur Versionen. Dass ein Containerlauf keine Hardware belegt, steht allein in LH-RB-06 und nur für die Zulassung weiterer Schreibwege. Szenario: Die Nachweise bestehen an 26.7.3 im Container, ein Hardware-Ziel mit derselben Version wird freigegeben, und eine dort anders verborgene Regel fehlt im als vollständig gemeldeten Bestand. | LH-RB-05, LH-RB-03, §1 | `spec/lastenheft.md` · „Je Adapterversion, unterstützter SR-Linux-Version und verwendeter Konfiguration“ gegen „(Gerät oder Container-Instanz)“ | nein | Bestehende Anforderung nicht nachgezogen |
| F-44 | MEDIUM | `SPEC-030` sagt ohne Einschränkung, `clear` brauche ein eigenes Recht. `e16` zeigt das Gegenteil für ein Gerät ohne aktive Policy: Mit Schreibrecht der Rolle auf `/` gelang `clear` für beide Namen, ohne Regel für `tools`. `SPEC-031` nennt nur die Abgrenzung, nicht diesen Ausgangsfall. Szenario: Ein Betreiber ohne Policy gibt der Rolle Schreibrecht auf `/`, verlässt sich auf `SPEC-030`, und das Konto kann Entwürfe über seinen eigenen Namen hinaus löschen. | LH-RB-04 | `spec/specification.md` · „Der Befehl braucht ein eigenes Recht.“; `e16` · „Rolle mit Schreibrecht auf /“ | nein | Messaussage weicht von der Rohausgabe ab |
| F-45 | LOW | `SPEC-031`: Regeln der Rolle grenzten das Recht „ebenso“ ab. Ohne Policy sind nur `netk` und `netk2` gemessen, beides Entwürfe von `k`. Fremder Entwurf, fremde Sitzung, `default`, andere `tools`-Befehle und die Umgehungen aus `e15` sind dort nicht versucht. `zwei()` wertet zudem jede Antwort ohne `Cleared` als „nein“, auch einen anderen Fehler. | LH-QA-06, LH-RB-04 | `spec/specification.md` · „Ohne aktive Policy grenzen Regeln der Rolle es ebenso ab“; `tools/messung/srlinux/e16.py` · „def zwei():“ | nein | Messaussage geht über die Messung hinaus |
| F-46 | LOW | In `SPEC-032` bezieht sich „Gemessen für … ganz und teilweise verborgen, über Policy und Rolle, und für entzogenes Schreibrecht“ auch auf die fremde Sitzung. Diese hat `e16` nur für ganz verborgene Einträge über die Policy gemessen; die übrigen Fälle stammen aus `e13.matrix`, deren Spalte dazu nach dem Bericht nichts aussagt. | LH-QA-06 | `spec/specification.md` · „eine offene Sitzung eines anderen Kontos blieb bestehen“ | nein | Messaussage geht über die Messung hinaus |
| F-47 | LOW | `SPEC-036`: „binnen einer Sekunde wieder frei“. `e13.netz` zeigt in 11 von 12 Läufen „FREI nach 1s“, und `frei()` rundet auf ganze Sekunden, also bis knapp 1,5 s. Für den beendeten Client ist keine Zeit gemessen; `e13.py` wartet dort 2 s. Der Abriss vor `clear` ist ein einziger Lauf ohne fremden Entwurf, der Satz zu fremden Entwürfen und wirksamem Stand nimmt ihn nicht aus. | LH-QA-06 | `spec/specification.md` · „auch bei Netzabbruch binnen einer Sekunde wieder frei“; `tools/messung/srlinux/tlib.py` · „def frei(a, lim=110):“ | nein | Messaussage geht über die Messung hinaus |
| F-48 | LOW | `e13.matrix` enthält die Spalte „fremde Sitzung“, die das abgelegte `e13.py` nicht mehr ausgibt. Der Bericht erklärt die Spalte im Präsens („sie prüft nur den SSH-Client“), sagt aber nicht, dass das Skript sie nicht erzeugt. | LH-QA-05 „Reproduzierbare“ | `docs/messungen/2026-12-24-srlinux.md` · „Die Spalte „fremde Sitzung“ sagt nichts aus“ | nein | Bericht passt nicht zur Rohausgabe |
| F-49 | LOW | Die Spezifikation nennt zwei Artefakte außerhalb der Spec: das Verzeichnis der Messumgebung in `SPEC-002` und den Messbericht im Absatz davor zum Geräteverhalten. `.d-check.yml` hält fest, dass ein Spec-Stratum kein Artefakt außerhalb der Spec nennt; das Gate sieht nur Links. In `SPEC-002` hängt daran die Angabe der Version. Die Stellen sind älter als dieser Diff, gehen aber mit in den Merge. | `.d-check.yml`, Klasse `aussen`; Auftrag, Punkt 4 | `spec/specification.md` · „Commits im Dockerfile der Messumgebung“ und „hält der Messbericht vom 2026-12-24 fest“ | nein | Spec verweist nach außen |
| F-50 | INFO | In `e13.py` öffnet der Teil `matrix` weiter die Sitzung `x` und reicht sie als `sitzung` an `fall()`, das sie nicht mehr verwendet; `fresh()` löscht ihren Entwurf gleich zu Beginn. | Maintainability | `tools/messung/srlinux/e13.py` · „def fall(art, teil, c, n, sitzung):“ | nein | Wirkungsloser Code |
| F-51 | INFO | Der Bericht sagt, er werde nicht nachgezogen und eine neue Messung bekomme einen eigenen Bericht. `e16` und die ersetzte Ausgabe `e13.abriss1` sind in denselben Bericht gegangen. Vor dem Merge und am selben Tag bleibt das ohne Folge; der ersetzte Lauf (Rest lag noch bei 300 ms) ist durch `e13.abriss2` weiter belegt. | Maintainability | `docs/messungen/2026-12-24-srlinux.md` · „wird nicht nachgezogen“ | nein | Zeitdokument geändert |

## Vorschläge zu den Findings

| ID | Vorschlag |
|---|---|
| F-42 | In LH-RB-03 ergänzen: „Für die Nachweise selbst läuft an den Testinstanzen nach LH-RB-05 eine nicht veröffentlichte Adapterversion, die die zu prüfende Version ab 26.7.3 zulässt“; einen Schalter weiter ausschließen |
| F-43 | In LH-RB-05 „Je Adapterversion, unterstützter SR-Linux-Version, Plattform und verwendeter Konfiguration“; den Satz „Ein Lauf im Container belegt keine Hardware“ auch dort; LH-RB-03 „Versionen und Plattformen“ |
| F-44 | In `SPEC-030`: „Bei aktiver Policy braucht der Befehl ein eigenes Recht; ohne aktive Policy genügt Schreibrecht der Rolle auf `/`, dann für jeden versuchten Namen (`SPEC-031`)“ |
| F-45 | „Ohne aktive Policy erlaubten Regeln der Rolle `clear` für den eigenen Namen und wiesen einen zweiten eigenen ab: …; fremde Entwürfe, Sitzungen und Umgehungen sind so nicht gemessen“, oder die Fälle aus `e12` ohne Policy nachmessen |
| F-46 | Den Satz zur Sitzung hinter „Gemessen für …“ stellen, mit „gemessen für ganz verborgene Einträge über die Policy“ |
| F-47 | „nach einem Netzabbruch binnen etwa anderthalb Sekunden wieder frei, nach beendetem Client nach 2 s“; beim Abriss vor `clear` „ein Lauf“ ergänzen |
| F-48 | Hinweis ergänzen: „Das abgelegte Skript gibt sie nicht aus“, oder `matrix` mit dem abgelegten Skript wiederholen |
| F-49 | Die beiden Commits in `SPEC-002` ausschreiben; den Verweis auf den Bericht streichen, der Bericht zeigt schon auf §6 |
| F-50 | Sitzung und Parameter entfernen |
| F-51 | Keine Änderung nötig; ab dem Merge neue Messungen in einen eigenen Bericht |

## Geheimnissuche

Durchsucht ist `git log -p main..messungen-srlinux`, also jede hinzugefügte und entfernte Zeile aller neun Commits,
dazu die Commit-Angaben. Muster: private Schlüssel und Zertifikate, öffentliche SSH-Schlüssel, Passwort-Hashes, Tokens
bekannter Anbieter, lange Zufallsfolgen, Passwörter, E-Mail-Adressen, IP- und MAC-Adressen, lokale Pfade.

| Fund | Stelle | Bewertung |
|---|---|---|
| Echtes Geheimnis, Hash, Schlüssel, Token | keine | — |
| Festes Testpasswort im Klartext | `tools/messung/srlinux/nlib.py` · „PW =“; `tools/messung/srlinux/netconf-leserecht.sh`, drei Zeilen `aaa authentication user` und Funktion `g()`; seit `87ef29f` | gilt nur für Konten in Wegwerf-Containern; unbedenklich, solange es nirgends sonst verwendet wird. Das kann nur der Auftraggeber bestätigen |
| Interne Docker-Adressen, Container-Kennungen, MAC-Adressen und Platzhalter-Seriennummern | Rohausgaben | aus dem Simulator, ohne Personenbezug |
| Autor aller Commits | Commit-Angaben | GitHub-Name mit `noreply`-Adresse, wie auf `main` |
| Lange Hex-Folgen | `bilder.sh`, `Dockerfile`, Inventar | Image-Digests, Commits, Prüfsumme |

## Negativbefunde

| Bereich | Ergebnis |
|---|---|
| `e16.py`: Alle vier Teile können fehlschlagen. Sitzungen werden am Gerät gelesen; Freigabezeit und Rest trennen beide Fälle des Abrisses; die Rolle hat Gegenproben in beide Richtungen; NETCONF zeigt den verbliebenen Rest | geprüft, ohne Befund außer F-45. Die leeren Ausgaben von `diff` und `commit` in `e16` belegen nichts, der Eintrag am Gerät genügt |
| `e13.py`: `Rest weg`, `Gerät gleich`, Sitzung von `k` und Folgelauf können fehlschlagen; der Inhalt des fremden Entwurfs wird in `abriss` und `netz` verglichen, in `matrix` nur sein Vorhandensein | geprüft, ohne Befund außer F-48 und F-50 |
| `SPEC-014`, `SPEC-034`, NETCONF-Satz in `SPEC-031` gegen `e11`, `e14`, `e15`, `e16` | geprüft, ohne Befund |
| LH-FA-10 und LH-RB-06 untereinander und gegen LH-RB-05 | geprüft, ohne Befund |
| Bericht: Zahlentabelle zur CLI-Grenze, Fälle, Hinweise | geprüft, ohne Befund außer F-48 |
| Suppression, Kommentare, Commit-Messages mit `LH-*`, neue Targets in `harness/README.md`, Docker im Inventar | geprüft, ohne Befund |
| Texte beschreiben Zustand statt Historie | geprüft, ohne Befund |
| Vorige Reports | unverändert seit ihrem Commit |
| `make gates` vor Anlage dieses Reports | grün: 5 von 5 Pflicht-Werkzeugen, Baseline v7.2.0 mit 58 Dateien, d-check ohne Befund |

**Nicht geprüft:** Verhalten am Gerät; der BLF-Vertrag im Wortlaut (`PTC-CT-36`); ob das Remote öffentlich ist und
welche Regeln dort gelten; ob das Testpasswort anderswo verwendet wird; Rohausgaben und Skripte, die dieser Diff nicht
ändert, außer für die Geheimnissuche.

## Summary

| Kategorie | Anzahl |
|---|---|
| HIGH | 0 |
| MEDIUM | 3 |
| LOW | 5 |
| INFO | 2 |

**Finding-Klassen dieses Laufs:** Anforderungen passen nicht zusammen · Bestehende Anforderung nicht nachgezogen ·
Messaussage weicht von der Rohausgabe ab · Messaussage geht über die Messung hinaus · Bericht passt nicht zur
Rohausgabe · Spec verweist nach außen · Wirkungsloser Code · Zeitdokument geändert

## Verdikt

**Merge-blockierend:** ja — drei MEDIUM (F-42, F-43, F-44), alle mit Textänderungen in der Spec behebbar, ohne neue
Messung. F-31 bis F-41 sind behoben. Aus der Geheimnissuche spricht nichts gegen die Veröffentlichung.

**Übergabe:** Findings gehen an den Verfasser der Änderung. Dieser Report ist ein **Lauf-Beleg** und ersetzt keine
Verifikation (Modul 11).
