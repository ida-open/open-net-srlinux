# Review-Report: messungen-srlinux, vierter Lauf — 2026-12-25

**Review-Art:** Plan und Code — Nachprüfung der Befunde F-42 bis F-51 und der dafür geänderten Texte gegen Rohausgaben,
übriges Lastenheft und Hard Rules.

**Gegenstand:** `git diff eaad925..2af95fb`, ein Commit, ohne den darin abgelegten dritten Report

**Skill:** `.harness/skills/reviewer.md` @ `1369f5e` ·
**Modell:** claude-opus-5-6 · **Datum:** 2026-12-25

> **Zitier-Form.** Dieser Report friert ein; was er zitiert, bewegt sich weiter. Deshalb: **Kennung, nicht
> Adresse** — `slice-<Kennung>` statt seines Lifecycle-Pfads, `make <target>` statt eines Links auf die
> Sensor-Datei, eine Baseline-Stelle als **Tag + Pfad in Inline-Code** statt als Link (`v<X.Y.Z>` ·
> `regelwerk/<datei>.md` §<Abschnitt>). Ein `pfad`-Feld auf den **geprüften Gegenstand** ist davon nicht
> betroffen — es zitiert den Stand des Laufs und darf ihn festhalten.

**Eingangs-Kontext** (die Verträge, gegen die geprüft wurde):

- Auftrag: Stand von F-42 bis F-50, neue Fehler, vor allem LH-RB-03 mit LH-RB-05, LH-RB-06, LH-QA-05 und §1 sowie
  `SPEC-030`, `SPEC-031`, `SPEC-032` und `SPEC-036`; Verdikt zum Merge
- `spec/lastenheft.md`, Status Draft; `spec/specification.md` §6
- dritter Report vom 2026-12-25 zu diesem Branch (F-42 bis F-51)
- `AGENTS.md` (Hard Rules); aktive ADRs und Slices: keine vorhanden

Kein SR-Linux-Container wurde gestartet; keine Messung ist wiederholt. Rohausgaben unter
`docs/messungen/2026-12-24-srlinux/` sind unten allein mit ihrem Dateinamen genannt.

---

## Stand der Befunde F-42 bis F-51

| ID | Stand | Beleg |
|---|---|---|
| F-42 | behoben | LH-RB-03: Die Nachweise laufen an den Testinstanzen mit einer nicht veröffentlichten Adapterversion, die die Version zusätzlich zulässt; kein Schalter, nichts vor 26.7.3. Offen im Detail: F-52 |
| F-43 | behoben | LH-RB-03 und LH-RB-05 gelten je Plattform, der Satz zum Container steht auch in LH-RB-05, Negativtests für die Plattform sind genannt. Offen im Detail: F-53 |
| F-44 | behoben | `SPEC-030` trennt aktive und fehlende Policy; deckt sich mit `e12` („ohne“) und `e16` |
| F-45 | behoben | `SPEC-031` nennt zwei eigene Entwürfe und was nicht gemessen ist |
| F-46 | behoben | `SPEC-032` begrenzt die Aussage zur fremden Sitzung und sagt vom fremden Entwurf nur, dass er bestehen blieb |
| F-47 | teilweise | Zeit und „ein Lauf“ sind berichtigt. Offen: beendeter Client und fremder Entwurf, F-54 |
| F-48 | teilweise | Der Bericht sagt, dass das Skript die Spalte nicht ausgibt. Der Zusatz zu `vsitz` stimmt nicht: F-55 |
| F-49 | behoben | `SPEC-002` nennt beide Commits, gleich dem `Dockerfile`; der Verweis auf den Bericht ist fort |
| F-50 | behoben | Sitzung und Parameter sind aus `e13.py` entfernt, kein Rest verwendet sie |
| F-51 | ohne Änderung | wie vorgeschlagen |

## Findings

Jedes Finding folgt dem **§Output-Schema des Reviewer-Skills**; bei Abweichung gilt der Skill bzw. dessen Quelle
`v7.2.0` · `regelwerk/modul-10-review-harness.md` §Ziel-Form: Reviewer-Skill. Die Vorschläge verlangt der Auftrag; sie
stehen getrennt im nächsten Abschnitt.

| ID | Kategorie | Befund | Quelle | Pfad | Verifizierbar | Klasse |
|---|---|---|---|---|---|---|
| F-52 | LOW | LH-RB-05 verlangt die Nachweise je Adapterversion, LH-RB-03 lässt sie mit einer Adapterversion laufen, die nie veröffentlicht wird. Ob sie für die veröffentlichte Version gelten oder mit ihr zu wiederholen sind, steht nirgends. Erfüllbar ist beides, denn nach dem ersten Nachweis darf die veröffentlichte Version dort laufen. | LH-RB-03, LH-RB-05 | `spec/lastenheft.md` · „die genau diese zusätzlich zulässt und nicht veröffentlicht wird“ gegen „Je Adapterversion, unterstützter“ | nein | Anforderungen passen nicht zusammen |
| F-53 | LOW | Der Adapter prüft die Plattform, die das Gerät nennt. Der Container nennt als Chassis `7220 IXR-D3L`, also den Namen eines Hardware-Modells. Ob der Container als eigene Plattform zählt, sagt LH-RB-03 nicht. Ein Hardware-Gerät dieses Modells bestünde so die Prüfung des Adapters nach einem Nachweis allein im Container; es hielte nur die Freigabe des Ziels nach LH-RB-05 auf, die den Containerlauf ausdrücklich nicht gelten lässt. | LH-RB-03, LH-RB-05 | `spec/lastenheft.md` · „Nennt das Gerät eine andere Version oder Plattform“; `e11` · „Chassis Type“ | nein | Begriff nicht bestimmt |
| F-54 | LOW | `SPEC-036` sagt „auch bei Netzabbruch“ binnen etwa anderthalb Sekunden frei, also auch bei beendetem Client. Dort ist keine Zeit gemessen, nur dass eine neue exklusive Sitzung nach mindestens 2 s gelang. „Fremde Entwürfe … blieben unverändert“ schließt weiter den Lauf mit Abriss vor `clear` ein, in dem kein fremder Entwurf lag. | LH-QA-06 | `spec/specification.md` · „auch bei Netzabbruch binnen etwa anderthalb Sekunden“ | nein | Messaussage geht über die Messung hinaus |
| F-55 | LOW | Der Bericht sagt, die Sitzung `vsitz` von `v` sei im Lauf `e13.matrix` offen gewesen. Offen war nur der SSH-Client: `fresh()` löscht zu Beginn jedes Falls alle Entwürfe außer `rest10`, also auch `vsitz`, und beendet damit nach `SPEC-030` die Sitzung am Gerät. | LH-QA-05 „Reproduzierbare“ | `docs/messungen/2026-12-24-srlinux.md` · „die in diesem Lauf offen war“ | nein | Bericht passt nicht zur Rohausgabe |
| F-56 | INFO | LH-QA-06 verlangt, unterstützte Versionen zu dokumentieren, nicht die Plattformen, nach denen LH-RB-03 jetzt unterscheidet. | LH-QA-06, LH-RB-03 | `spec/lastenheft.md` · „Bindung, Rechte, unterstützte Versionen, Grenzen“ | nein | Bestehende Anforderung nicht nachgezogen |
| F-57 | LOW | Eine neue Prosazeile hat 121 Zeichen. | Auftrag, Zeilenlänge | `spec/lastenheft.md`:354 · „laufen an den Testinstanzen nach LH-RB-05 mit einer Adapterversion,“ | nein | Zeilenlänge |

## Vorschläge zu den Findings

| ID | Vorschlag |
|---|---|
| F-52 | In LH-RB-03 anfügen: „Vor der Freigabe eines Ziels werden sie mit der veröffentlichten Adapterversion wiederholt“ |
| F-53 | In LH-RB-03 anfügen: „Ein Container zählt als eigene Plattform, auch wenn er den Namen eines Hardware-Modells nennt“; ein Merkmal dafür liefert `e11`: Der Container nennt als Teilenummer `Sim Part No.`, oder die Unterscheidung ausdrücklich der Freigabe nach LH-RB-05 überlassen |
| F-54 | „Kam `clear` am Gerät an, war es nach einem Netzabbruch binnen etwa anderthalb Sekunden wieder frei; nach beendetem Client gelang eine neue exklusive Sitzung nach 2 s“; den Satz zu fremden Entwürfen auf Läufe beschränken, in denen `clear` gesendet wurde |
| F-55 | Ersetzen durch: „und startet den SSH-Client von `v` nicht, der in diesem Lauf offen war; dessen Sitzung am Gerät endete schon mit dem Aufräumen vor dem ersten Fall“ |
| F-56 | „unterstützte Versionen und Plattformen“ |
| F-57 | Absatz neu umbrechen |

## Negativbefunde

| Bereich | Ergebnis |
|---|---|
| LH-RB-03 gegen LH-RB-05 „Testinstanzen“: Die Ausnahme hängt an der Adapterversion, nicht am Ort; „wie an jedem anderen Ziel“ bleibt wahr | geprüft, ohne Befund außer F-52 und F-53 |
| LH-RB-03 gegen LH-RB-06: Eine unveröffentlichte Adapterversion kann die neue Version zulassen und zugleich den Anlageweg enthalten, den der Test in LH-RB-05 braucht | geprüft, ohne Befund |
| LH-RB-03 gegen LH-QA-05 und §1: Container nach LH-QA-05, Hardware am Testgerät nach LH-RB-06 | geprüft, ohne Befund |
| `SPEC-030`, `SPEC-031`, `SPEC-032` gegen `e12`, `e13.matrix`, `e15`, `e16` | geprüft, ohne Befund |
| `e13.py` nach der Änderung | gelesen, nicht ausgeführt; ohne Befund |
| Verweise der Spec nach außen, Zustand statt Historie, Suppression, Commit-Message, Zeilenlänge der Prosa | geprüft, ohne Befund außer F-57 |
| Geheimnisse im neuen Commit | geprüft, ohne Befund |
| `make gates` | grün: 5 von 5 Pflicht-Werkzeugen, Baseline v7.2.0 mit 58 Dateien, d-check ohne Befund |

**Nicht geprüft:** Verhalten am Gerät; der BLF-Vertrag im Wortlaut; ob echte Hardware ihre Plattform anders nennt als
der Container; ob das Testpasswort aus dem dritten Report anderswo verwendet wird.

## Summary

| Kategorie | Anzahl |
|---|---|
| HIGH | 0 |
| MEDIUM | 0 |
| LOW | 5 |
| INFO | 1 |

**Finding-Klassen dieses Laufs:** Anforderungen passen nicht zusammen · Begriff nicht bestimmt · Messaussage geht über
die Messung hinaus · Bericht passt nicht zur Rohausgabe · Bestehende Anforderung nicht nachgezogen ·
Zeilenlänge

## Verdikt

**Merge-blockierend:** nein — kein HIGH, kein MEDIUM. Die drei MEDIUM des dritten Laufs sind behoben. Die fünf LOW
sind kleine Textänderungen und können vor oder nach dem Merge folgen.

**Übergabe:** Findings gehen an den Verfasser der Änderung. Dieser Report ist ein **Lauf-Beleg** und ersetzt keine
Verifikation (Modul 11).
