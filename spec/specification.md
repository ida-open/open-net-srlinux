# Spezifikation — Open NET SR Linux Adapter

**Bezug zum Lastenheft:** Diese Spezifikation präzisiert die in
`spec/lastenheft.md` formulierten Anforderungen (`LH-*`-IDs). Bei
Konflikt gewinnt das Lastenheft — präzisieren ja, erweitern nie.

**Rolle:** Technik-Stratum — fortschreibbar ohne Change Request; eine ADR darf
sie schärfen, das Lastenheft nicht. Regeln: Baseline-Regelwerk
`modul-03-spec.md` §Ziel-Form: Spezifikation.

---

## 1. Algorithmen und Datenflüsse

<!--
Regeln dieser Sektion: Tatsächlicher Code gehört in `src/`, nicht hierher.
ID-Schema `<PREFIX>-FA-<NN>.<Buchstabe>` für Verfeinerungen einzelner
Lastenheft-IDs (Baseline-Regelwerk `grundlagen-source-precedence.md`
§ID-Schema als Klammer). Was **keine** einzelne Lastenheft-ID verfeinert,
trägt eine `SPEC-<NNN>` — siehe §2 bis §7.
-->

Noch keine Festlegungen.

## 2. Datenstrukturen und Schemas

<!--
Regeln dieser Sektion: Jede Struktur trägt eine `SPEC-<NNN>` — eine Adresse,
keine Anforderung (Baseline-Regelwerk `grundlagen-source-precedence.md`
§ID-Schema als Klammer). Gezählt wird fortlaufend je Datei, nicht je Sektion
(Baseline-Regelwerk `grundlagen-source-precedence.md` §Vergabe).
-->

Noch keine Festlegungen.

## 3. Defaults und Konstanten

<!--
Regeln dieser Sektion: Die ADR, die einen Wert festlegt, deklariert das
aufwärts in ihrem `Schärft:`-Feld — kein ADR-Rückzeiger hier
(Baseline-Regelwerk `grundlagen-referenz-richtung.md` §Referenz-Richtung (SDP)).
-->

Noch keine Festlegungen.

## 4. Fehler-Codes und Logging-Felder

<!--
Regeln dieser Sektion: Der Fehler-Code ist ein Laufzeit-Symbol, die
`SPEC-<NNN>` benennt die *Festlegung* darüber — beide stehen nebeneinander
(Baseline-Regelwerk `grundlagen-source-precedence.md` §ID-Schema als Klammer).
-->

Noch keine Festlegungen.

## 5. Metriken und Tracing-Felder

<!--
Regeln dieser Sektion: verbindliche OTel-Felder pro Span
(Baseline-Regelwerk `modul-15-observability.md`).
-->

Noch keine Festlegungen.

## 6. Externe Verträge

| ID | System | Version | Vertrag |
|---|---|---|---|
| `SPEC-001` | SR Linux | gemessen: 26.3.3 und 26.7.2, je als Container mit der Plattform 7220 IXR-D3L | Gerätemodelle der Version; gemessenes Verhalten unten |
| `SPEC-002` | gNMI, gNSI Pathz, gNSI Authz | `openconfig/gnmi` und `openconfig/gnsi`, Commits im Dockerfile der Messumgebung `tools/messung/srlinux/` | Protokolldateien dieser Repositories |

**Gemessenes Geräteverhalten.** Die folgenden Aussagen beschreiben, was das Gerät tut, nicht was der Adapter tun soll.
Welche Änderungen er schreiben darf, regelt LH-RB-06. Soweit nichts anderes dabeisteht, verhalten sich beide Versionen
gleich. Verfahren, Rohausgaben und Grenzen hält der Messbericht vom 2026-12-24 fest. Nicht gemessen sind echte Hardware,
andere Plattformen und Konten über RADIUS oder TACACS. Für jede weitere Version und Plattform wird das Verhalten neu gemessen,
bevor der Adapter sich darauf stützt.

Im Folgenden ist *Regel der Rolle* ein Eintrag unter `system configuration role`, *Policy* die aktive Policy von gNSI
Pathz und *Entwurf* ein Eintrag unter `system configuration candidate`.

**Leserecht**

| ID | Gerät tut |
|---|---|
| `SPEC-003` | Was eine Regel der Rolle verbietet, fehlt in Listen über gNMI und NETCONF ohne Fehler und ohne Hinweis, ebenso ein einzelnes Feld. Einzeln gelesen liefert NETCONF nichts wie bei einem fehlenden Eintrag, gNMI mit `type config` ein leeres Objekt. Über NETCONF lassen sich auch die Regeln der eigenen Rolle so verbergen. |
| `SPEC-004` | Ist `use-exclusively` wahr und eine Policy aktiv, gilt für gNMI, NETCONF und CLI allein die Policy; die Regeln der Rolle wirken nicht. Ist der Wert falsch oder keine Policy aktiv, wirken die Regeln der Rolle. Ab Werk ist der Wert wahr; nicht gesetzt erscheint er mit `type all`, mit `type config` bleibt die Antwort leer. |
| `SPEC-005` | `Pathz.Get` liefert die aktive Policy vollständig oder einen Fehler. Regeln der Rolle und der Policy kürzen die Antwort nicht. Ohne den Dienst `gnsi` in der Rolle antwortet das Gerät mit `PERMISSION_DENIED`. |
| `SPEC-006` | Wurde die Policy vor und nach einem Lesen über gNMI mit demselben, erlaubenden Stand gelesen, fehlte in rund 1300 Läufen je Art des Wechsels und Version kein Eintrag, während Policy oder `use-exclusively` ständig wechselten. |
| `SPEC-007` | Ohne eigene Policy von gNSI Authz darf jedes Konto mit dem Dienst `gnsi` die Pathz-Policy selbst ersetzen. |
| `SPEC-008` | Eine Regel der Policy zum Schreiben erlaubt auch das Lesen. Stehen für denselben Pfad eine Regel zum Lesen und eine zum Schreiben, ist Schreiben nicht erlaubt. |

**Schreiben über NETCONF und gNMI**

| ID | Gerät tut |
|---|---|
| `SPEC-009` | Über NETCONF füllen alle Konten denselben Entwurf. Sind Entwurf und laufende Konfiguration gesperrt, weist das Gerät fremdes Schreiben ab; ein Ersetzen oder Entfernen der Policy gelingt trotzdem. |
| `SPEC-010` | Verliert das Konto unter diesen Sperren das Recht an einem Eintrag seines Entwurfs, scheitert das Verwerfen. Der Entwurf überlebt Freigabe der Sperren und Trennung, und der nächste Commit eines beliebigen Kontos macht ihn wirksam. |
| `SPEC-011` | Das Löschen eines ganzen Filters mit einem verborgenen Eintrag nimmt NETCONF ohne Fehler an; der Commit entfernt auch den verborgenen Eintrag. Scheitert das Verwerfen, gilt `SPEC-010`. |
| `SPEC-012` | Ein Set über gNMI wirkt ganz oder gar nicht und übernimmt keine offenen Änderungen anderer. Bricht die Verbindung während des Sets ab, kann es gewirkt haben oder nicht. |
| `SPEC-013` | Ein Set, das einen Filter löscht, den ein anderes Interface noch verwendet, weist das Gerät ganz ab, auch wenn diese Verwendung vor dem Konto verborgen ist. |
| `SPEC-014` | Auf der gemessenen Plattform trägt ein Subinterface je Richtung höchstens einen IPv4-Filter; einen zweiten weist das Gerät ab. Laut Gerätemodell gilt das für 7220 und 7250 IXR. |

**Schreiben über die CLI**

| ID | Gerät tut |
|---|---|
| `SPEC-015` | `enter candidate private exclusive name <Name>` öffnet einen Entwurf, der privat und exklusiv zugleich ist. Solange er offen ist, weist das Gerät jeden anderen Commit ab: gNMI, NETCONF, JSON-RPC und CLI, auch vom selben Konto. Ein weiterer nicht exklusiver Entwurf lässt sich füllen, aber nicht übernehmen. Lesen über gNMI und `Pathz.Get` bleiben möglich. |
| `SPEC-016` | Endet die Sitzung ohne Commit, bleibt der Entwurf liegen. Ein anderes Konto kann ihn weder öffnen noch übernehmen. Öffnet das eigene Konto ihn wieder, übernimmt sein nächster Commit auch den Rest. |
| `SPEC-017` | Das Gerät führt höchstens zehn Entwürfe (`max-candidates`, ab Werk 10). Ist die Zahl erreicht, scheitern neue Entwürfe jedes Kontos und Schreiben über gNMI. |
| `SPEC-018` | `discard stay` verwirft den Entwurf und behält Sitzung und Sperre ohne Lücke. Die Bestätigung lautet `All changes have been discarded. Starting new transaction.` oder bei leerem Entwurf `Nothing to discard. Starting new transaction.` |
| `SPEC-019` | Darf das Konto einen Teil des Rests nicht lesen oder nicht schreiben, weist das Gerät das Verwerfen ab, und der ganze Rest bleibt. Die Antwort enthält `No authorization to execute command:`, bei 26.7.2 zusätzlich `Error: Discard failed`. `diff` zeigt den verborgenen Teil nicht an. |
| `SPEC-020` | Ohne Terminal endet die Sitzung nach einem Fehler. Mit Terminal lebt sie weiter, und ein Commit nach abgewiesenem Verwerfen macht den verborgenen Rest wirksam. |
| `SPEC-021` | Ohne Terminal führt das Gerät Befehle sofort aus, hält ihre Ausgabe aber zurück, bis genug Text angefallen ist oder die Eingabe endet. Mit Terminal und `environment cli-engine type basic` kommt jede Antwort sofort und endet mit dem Prompt. |
| `SPEC-022` | Mit Terminal fragt das Gerät beim Öffnen eines nicht leeren Entwurfs `Are you sure? (y/[n])`. Ohne Terminal öffnet es ihn ohne Rückfrage. |

**Ende von Sperre und Rest**

| ID | Gerät tut |
|---|---|
| `SPEC-023` | Reißt das Netz ab oder steht der Prozess des Clients, bleibt die exklusive Sperre bestehen und hält jedes Schreiben auf, auch über gNMI. Mit den Werkseinstellungen war sie ohne Terminal nach 18 Minuten noch da. |
| `SPEC-024` | Mit `system ssh-server <Name> timeout` endet die Sperre in beiden Fällen von selbst, nach etwa dem Vierfachen des Werts: 39 bis 40 s bei 10 s, 241 s bei 60 s. Ab Werk ist der Wert 0 und damit aus. Bei stehender Verbindung wirkt er nicht. |
| `SPEC-025` | Für eine Verbindung gilt der Wert bei ihrem Aufbau; eine spätere Änderung wirkt auf sie nicht. Verbindungen, die begannen, nachdem gNMI den neuen Wert zeigte, hatten nie den alten. Bis etwa zwei Sekunden nach einer Änderung weist das Gerät neue Verbindungen ab. |
| `SPEC-026` | `tools system configuration session <Kennung> clear` beendet eine fremde Sitzung und gibt die Sperre sofort frei. Der Befehl braucht ein eigenes Recht. |
| `SPEC-027` | `system configuration idle-timeout` löscht einen Entwurf, den niemand offen hat und den niemand mehr öffnet, auch wenn das Konto einen Teil davon nicht lesen darf. Ab Werk sind es 10080 Minuten. Gemessen: weg nach 102 bis 109 s bei 1 Minute, nach 622 und 628 s bei 10 Minuten. Am Gerät ändert das Löschen nichts. Ein Entwurf in offener Sitzung blieb bei 1 Minute über 150 s erhalten. |
| `SPEC-028` | Ein neuer Wert für `idle-timeout` gilt auch für einen Rest, der schon liegt. Liegt er bereits länger als der neue Wert, ist er nach höchstens 3 s weg. |
| `SPEC-029` | Öffnet das Konto den Entwurf, beginnt die Frist neu, auch wenn das Verwerfen abgewiesen wird. Bei 1 Minute Frist und einem Versuch alle 20 s lag der Rest nach 5 Minuten noch; ohne weitere Versuche war er nach 62 bis 104 s weg. |
| `SPEC-030` | `tools system configuration candidate <Name> clear` entfernt genau diesen Entwurf, ohne ihn zu übernehmen; andere Entwürfe bleiben. Ist er in einer Sitzung offen, endet auch sie. Der Befehl braucht ein eigenes Recht. |

## 7. Festlegungen der Harness-Werkzeuge

<!--
Regeln dieser Sektion: was ein Gate, ein Prüfer, ein Hook prüft und wie er an
seinen Randformen entscheidet. Setzt das Werkzeug genau eine Anforderung durch,
steht die Festlegung als deren Verfeinerung in §1, nicht hier. Eine Randform, die nach `Accepted` der Gate-ADR
auftaucht, wird dort fortgeschrieben, wo die Festlegung des Werkzeugs steht; womit das Werkzeug selbst gedeckt ist,
steht nicht hier, sondern bei ihm (Baseline-Regelwerk
`grundlagen-referenz-richtung.md` §Spec-Straten).
-->

Noch keine Festlegungen.

## 8. Historie

<!--
Regeln dieser Sektion: **kein ADR- und kein Slice-Verweis.** Die Decken-Regel
gilt für alle drei Spec-Straten, auch hier — welche ADR eine Festlegung
schärft, deklariert die ADR aufwärts in ihrem `Schärft:`-Feld
(Baseline-Regelwerk `modul-03-spec.md` §Ziel-Form: Spezifikation).
-->

| Datum | Änderung |
|---|---|
| 2026-12-24 | Initial: gemessenes Geräteverhalten |
