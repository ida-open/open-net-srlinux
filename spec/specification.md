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
| `SPEC-001` | SR Linux | gemessen: 26.7.2 und 26.3.3, je als Container mit der Plattform 7220 IXR-D3L; unterstützt ab 26.7.3 (LH-RB-03) | Gerätemodelle der Version; gemessenes Verhalten unten |
| `SPEC-002` | gNMI, gNSI Pathz, gNSI Authz | gemessen mit `openconfig/gnmi` @ `a4e40e60426e5b30ce29fd8115809d2dbe47584f` und `openconfig/gnsi` @ `adf98e1f3d18b568efc1f787e3c63447c088b9d7` | Protokolldateien dieser Repositories |

**Gemessenes Geräteverhalten.** Die folgenden Aussagen beschreiben, was das Gerät tut, nicht was der Adapter tun soll.
Welche Änderungen er schreiben darf, regelt LH-RB-06. Soweit nichts anderes dabeisteht, verhalten sich beide Versionen
gleich. Nicht gemessen sind echte Hardware, andere Plattformen und Konten über RADIUS oder TACACS. Für jede weitere
Version und Plattform wird das Verhalten neu gemessen, bevor der Adapter sich darauf stützt, auch für 26.7.3 als älteste
unterstützte Version.

Im Folgenden ist *Regel der Rolle* ein Eintrag unter `system configuration role`, *Policy* die aktive Policy von gNSI
Pathz und *Entwurf* ein Eintrag unter `system configuration candidate`.

**Leserecht**

| ID | Gerät tut |
|---|---|
| `SPEC-003` | Was eine Regel der Rolle verbietet, fehlt in Listen über gNMI und NETCONF ohne Fehler und ohne Hinweis, ebenso ein einzelnes Feld. Einzeln gelesen liefert NETCONF nichts wie bei einem fehlenden Eintrag, gNMI mit `type config` ein leeres Objekt. Über NETCONF lassen sich auch die Regeln der eigenen Rolle so verbergen. Hat das Konto zusätzlich `superuser true`, gilt das über NETCONF bei 26.3.3 ebenso, bei 26.7.2 sieht es alles. |
| `SPEC-004` | Ist `use-exclusively` wahr und eine Policy aktiv, gilt für gNMI, NETCONF und CLI allein die Policy; die Regeln der Rolle wirken nicht. Ist der Wert falsch, wirken Policy und Regeln der Rolle zugleich: Erlaubt ist nur, was beide erlauben. Ist keine Policy aktiv, wirken allein die Regeln der Rolle. Ab Werk ist der Wert wahr; nicht gesetzt erscheint er mit `type all`, mit `type config` bleibt die Antwort leer. |
| `SPEC-005` | `Pathz.Get` liefert die aktive Policy vollständig oder einen Fehler. Regeln der Rolle und der Policy kürzen die Antwort nicht. Ohne den Dienst `gnsi` in der Rolle antwortet das Gerät mit `PERMISSION_DENIED`. |
| `SPEC-006` | Wurden die Policy und `use-exclusively` vor und nach einem Lesen über gNMI gleich gelesen, die Policy erlaubend und der Wert ausdrücklich wahr, fehlte kein Eintrag, während Policy oder `use-exclusively` ständig wechselten. So belegt waren je Art des Wechsels und Version 503 bis 888 von rund 1300 Läufen. |
| `SPEC-007` | Ohne eigene Policy von gNSI Authz konnte ein Konto mit dem Dienst `gnsi` und Schreibrecht der Rolle auf `/` die Pathz-Policy selbst ersetzen. |
| `SPEC-008` | Eine Regel der Policy zum Schreiben erlaubt auch das Lesen. Stehen für denselben Pfad eine Regel zum Lesen und eine zum Schreiben, ist Schreiben nicht erlaubt. |

**Schreiben über NETCONF und gNMI**

| ID | Gerät tut |
|---|---|
| `SPEC-009` | Über NETCONF füllen alle Konten denselben Entwurf. Sind Entwurf und laufende Konfiguration gesperrt, weist das Gerät fremdes Schreiben ab; ein Ersetzen oder Entfernen der Policy gelingt trotzdem. |
| `SPEC-010` | Verliert das Konto unter diesen Sperren das Recht an einem Eintrag seines Entwurfs, scheitert das Verwerfen; ein eigener Commit gelingt weiter und wirkt. Der Entwurf überlebt Freigabe der Sperren und Trennung, und der nächste NETCONF-Commit eines anderen Kontos macht ihn wirksam. |
| `SPEC-011` | Das Löschen eines ganzen Filters mit einem verborgenen Eintrag nimmt NETCONF ohne Fehler an; der Commit, auch der eigene, entfernt auch den verborgenen Eintrag. Scheitert das Verwerfen, gilt `SPEC-010`. |
| `SPEC-012` | Ein Set über gNMI wirkt ganz oder gar nicht und übernimmt keine offenen Änderungen anderer. Bricht die Verbindung während des Sets ab, kann es gewirkt haben oder nicht. |
| `SPEC-013` | Ein Set, das einen Filter löscht, den ein anderes Interface noch verwendet, weist das Gerät ganz ab, auch wenn diese Verwendung vor dem Konto verborgen ist. |
| `SPEC-014` | Auf der gemessenen Plattform trägt ein Subinterface je Richtung höchstens einen IPv4-Filter; einen zweiten weist das Gerät ab (eingehend an beiden Versionen, ausgehend an 26.7.2 gemessen). Laut Gerätemodell gilt das für 7220 und 7250 IXR. |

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
| `SPEC-023` | Reißt das Netz ab oder steht der Prozess des Clients, bleibt die exklusive Sperre bestehen und hält jedes Schreiben auf, auch über gNMI. Mit den Werkseinstellungen war sie nach einem Netzabbruch ohne Terminal nach 18 Minuten noch da, mit Terminal endete sie nach 894 s. |
| `SPEC-024` | Mit `system ssh-server <Name> timeout` endet die Sperre in beiden Fällen von selbst, nach etwa dem Vierfachen des Werts: 39 bis 40 s bei 10 s, 241 s bei 60 s. Ab Werk ist der Wert 0 und damit aus. Bei stehender Verbindung wirkt er nicht. |
| `SPEC-025` | Für eine Verbindung gilt der Wert bei ihrem Aufbau; eine spätere Änderung wirkt auf sie nicht. Beim Wechsel von 0 auf 10 und zurück hatte keine der 81 angenommenen Verbindungen den alten Wert, die nach der Anzeige des neuen über gNMI begannen (26.7.2, Beginn 0,3 bis rund 4 s danach). Abgewiesen wurden nur Verbindungen, die in den ersten 0,35 s nach der Anzeige begannen. |
| `SPEC-026` | `tools system configuration session <Kennung> clear` beendet eine fremde Sitzung und gibt die Sperre sofort frei. Ein Konto mit Schreibrecht der Policy auf `/system`, aber nicht auf `/tools`, wird abgewiesen. |
| `SPEC-027` | `system configuration idle-timeout` löscht einen Entwurf, den niemand offen hat und den niemand mehr öffnet, auch wenn das Konto einen Teil davon nicht lesen darf. Ab Werk sind es 10080 Minuten. Gemessen: weg nach 102 bis 109 s bei 1 Minute, nach 622 und 628 s bei 10 Minuten. Am Gerät ändert das Löschen nichts. Ein Entwurf in offener Sitzung blieb bei 1 Minute über 150 s erhalten. |
| `SPEC-028` | Ein neuer Wert für `idle-timeout` gilt auch für einen Rest, der schon liegt. Liegt er bereits länger als der neue Wert, ist er nach höchstens 3 s weg. |
| `SPEC-029` | Öffnet das Konto den Entwurf, beginnt die Frist neu, auch wenn das Verwerfen abgewiesen wird. Bei 1 Minute Frist und einem Versuch alle 20 s lag der Rest nach 5 Minuten noch; ohne weitere Versuche war er nach 62 bis 104 s weg. |
| `SPEC-030` | `tools system configuration candidate <Name> clear` entfernt genau diesen Entwurf, ohne ihn zu übernehmen; andere Entwürfe bleiben. Ist er in einer Sitzung offen, endet auch sie. Bei aktiver Policy braucht der Befehl ein eigenes Recht (`SPEC-031`). Ohne aktive Policy genügte Schreibrecht der Rolle auf `/`, und zwar für beide versuchten Namen (26.7.2). |
| `SPEC-031` | Eine Regel der Policy zum Schreiben auf `/tools/system/configuration/candidate[name=<Name>]` erlaubt dem Konto `clear` allein für den Entwurf dieses Namens (26.7.2). Abgewiesen wurden Namen mit gleichem Anfang oder Ende, `default`, ein fremder Entwurf, das Beenden einer fremden Sitzung und ein anderer `tools`-Befehl. Andere Schreibweisen, Platzhalter, Alias, Befehlshistorie, gNMI und JSON-RPC umgingen das nicht. Über NETCONF nahm das Gerät die versuchte `action` auch für den eigenen Namen nicht an (`unknown-element`). Listen erlaubter oder verbotener CLI-Befehle braucht das Recht nicht. Ist eine Policy ohne diese Regel aktiv, gibt eine Regel der Rolle das Recht nicht. Ohne aktive Policy ließ die Rolle `clear` nur für den einen von zwei eigenen Entwürfen zu, wenn sie `tools` verbietet und `tools system configuration candidate <Name>` zum Schreiben erlaubt; fremde Entwürfe, fremde Sitzungen und Umgehungen sind dafür nicht gemessen. |
| `SPEC-032` | `clear` für den eigenen Namen lässt sich in der Sitzung senden, die den Entwurf exklusiv hält, gemessen nach abgewiesenem `discard stay` (26.7.2). Die Antwort nennt `Cleared session '<Kennung>'` und `Cleared candidate '<Name>'`. Danach sind Rest, Sitzung und Sperre weg; der Prompt zeigt trotzdem weiter den Entwurf an. Der wirksame Stand blieb unverändert, und ein fremder Entwurf blieb bestehen. Gemessen für neue, geänderte und gelöschte Einträge, ganz und teilweise verborgen, über Policy und Rolle, und für entzogenes Schreibrecht. Eine offene Sitzung eines anderen Kontos blieb bestehen und konnte danach übernehmen; das ist nur für ganz über die Policy verborgene Einträge gemessen. |
| `SPEC-033` | In denselben Fällen erschien beim Öffnen stets die Rückfrage nach `SPEC-022` und nie `Nothing to discard`. |
| `SPEC-034` | Antworten auf `commit stay` (26.7.2): `All changes have been committed. Starting new transaction.`, bei leerem Entwurf `Nothing to commit. Starting new transaction.`; bei `commit now` endet beides mit `Leaving candidate mode.` Eine Ablehnung, gemessen an einem Verweis auf einen fehlenden Filter, endet mit `Error: Commit failed`; Sitzung und Entwurf bleiben. |
| `SPEC-035` | Wird dem Konto nach dem Füllen das Lese- oder Schreibrecht an einem Eintrag entzogen, gelingt sein `commit` trotzdem und wirkt (26.7.2). |
| `SPEC-036` | Endet die Verbindung kurz nach dem Senden von `clear`, ist der Rest weg oder liegt noch (26.7.2). War die Antwort mit `Cleared candidate` angekommen, war er immer weg. Kam `clear` am Gerät an, war es nach einem Netzabbruch binnen etwa anderthalb Sekunden wieder frei; wurde nur der Client beendet, gelang nach 2 s eine neue Sitzung. Riss das Netz vorher ab (ein Lauf), blieb der Rest liegen, und die Sperre endete erst nach `SPEC-024`, bei `ssh-server timeout` 10 s nach 40 s. Der wirksame Stand blieb unverändert, fremde Entwürfe ebenso, soweit `clear` gesendet war. Lag der Rest noch, wies das Gerät das nächste `discard stay` erneut ab. |

**Speichern und Neustart**

Gemessen an 26.7.2. *Neustart* heißt hier: Der Container wurde hart beendet und neu gestartet, je Fall ein Lauf, mit
`auto-save` ohne Pause nach der Antwort drei. Stromausfall und ein Neustart durch das Gerät selbst sind nicht gemessen.

| ID | Gerät tut |
|---|---|
| `SPEC-037` | Ein Commit wirkt sofort, steht aber nur dann im gespeicherten Stand, wenn gespeichert wird. Ohne Speichern nahm ein Neustart Anlagen und Entzüge zurück, über gNMI und über die CLI: Der entzogene Eintrag war wieder da. `system configuration auto-save` ist ab Werk `false`. |
| `SPEC-038` | Mit `auto-save true` war die Änderung bei der Antwort auf das Set schon gespeichert und überstand einen Neustart ohne Pause danach. Scheitert das Speichern, gemessen an einer Datei, die sich nicht ersetzen lässt, weist das Gerät Set und Commit ab, und der laufende Stand bleibt unverändert. Schon das Einschalten speichert den ganzen laufenden Stand, auch nicht gespeicherte Änderungen eines anderen Kontos. |
| `SPEC-039` | `auto-save` liest das Konto über gNMI mit `type all`. Bei verbotenem Lesen ist die Antwort leer; mit `type config` ist sie es auch, wenn der Wert nicht gesetzt ist. |
| `SPEC-040` | Den gespeicherten Stand liest das Konto über NETCONF aus `startup` und in der CLI mit `info from startup`; `diff startup` zeigt den Unterschied zum laufenden. Verbietet die Policy einen Eintrag, fehlt er auch dort ohne Hinweis. Ob der gespeicherte Stand abweicht, zeigt allein dieses Lesen: Wurde die Datei bei eingeschaltetem `auto-save` zurückgesetzt, blieb der Wert `true`. |
| `SPEC-041` | `tools system configuration save` speichert den ganzen laufenden Stand, auch nicht gespeicherte Änderungen anderer, und braucht bei aktiver Policy ein Schreibrecht auf `/tools/system/configuration/save`. |
| `SPEC-042` | Nach dem Neustart galt dieselbe Policy, auch ihre Verbote, ebenso das gespeicherte `use-exclusively`. Ein liegen gebliebener Entwurf war fort. |
| `SPEC-043` | `enter candidate` ohne Zusatz öffnet den gemeinsamen Entwurf `default`: Der Commit macht auch wirksam, was ein anderes Konto dort über NETCONF abgelegt und nicht übernommen hat. `enter candidate private` übernimmt das nicht. |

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
| 2026-12-25 | Geräteverhalten beim Speichern und beim Neustart |
