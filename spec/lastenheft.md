# Lastenheft — Open NET SR Linux Adapter

**Version:** 0.1.0

**Status:** Draft

**Datum:** 2026-12-18

<!--
**Version:** 0.1.0 (`Major.Minor.Patch`). Ab `Accepted` ist der Bump der
Fußabdruck des Change Requests; **welche Stelle** steigt, deklariert dein Repo
in `harness/conventions.md`.
-->

<!--
**Status:** Draft | In Review | Accepted — gilt dem **Dokument**, nicht der
einzelnen Anforderung. Vor `Accepted` frei änderbar, ohne Change Request, ohne
Historie-Zeile; ab `Accepted` ist jede Änderung eine Vertragsänderung.
-->

## 1. Zweck und Geltungsbereich

Open NET SR Linux Adapter ist eine unabhängig veröffentlichbare Bibliothek zur Provisionierung
genehmigter Kommunikationsregeln auf Nokia SR Linux. Open NET bestimmt Sollzustand, Freigaben,
Übernahme und Verifikation; der Adapter setzt ausschließlich die freigegebene Zielvorgabe um und
implementiert den produktunabhängigen Zielvertrag des Open-Net-Frameworks (LH-FA-13 des
Open-Net-Lastenhefts). Keine eigene Runtime, keine eigene Datenbank, keine Änderungen am Kern.

Der Adapter adressiert SR Linux **als Netzwerk-Zielsystem** über dessen gNMI-Schnittstelle
(Candidate-Konfiguration, JSON-IETF-Kodierung). Er verwaltet erlaubende Zugriffsregeln (ACL- und
Traffic-Filter-Regeln) samt ihrer Anwendungsorte im freigegebenen Verwaltungsbereich. Routing,
NAT, Load Balancing und allgemeine Geräteverwaltung sind nicht Gegenstand.

Voraussetzung für jeden Einsatz ist ein belegtes Leserecht (LH-RB-05). Bis dafür ein Weg nachgewiesen ist,
wird der Adapter für kein SR-Linux-Ziel freigegeben. Welche Änderungen er schreiben darf, regelt LH-RB-06; bis zu einer
weiteren Zulassung ist das allein der Entzug einzelner eigener Einträge.

Bezugsgrundlage: <https://github.com/ida-open/open-net> (LH-FA-06, LH-FA-07, LH-FA-08, LH-FA-09,
LH-FA-13 des Open-Net-Lastenhefts; die Port-Verträge der BLF-Provisionierung). 

**Geltungsbereich im Ziel:**

- Ein SR-Linux-System (Gerät oder Container-Instanz) je Zielbindung; der Verwaltungsbereich (Network-Instanz
  und Interfaces) ist Bestandteil der Bindung.
- Ein Gerät ist kein Open-NET-Mandant; die Mandanten der Open-NET-Installation gehören zu deren
  Datenhaltung, welchen ein Auftrag meint, trägt der Aufruf.
- Physisches Löschen von Konfiguration außerhalb des verwalteten Regelumfangs ist nicht
  vorgesehen.

## 2. Stakeholder

| Stakeholder            | Erwartung                                             |
| ---------------------- | ----------------------------------------------------- |
| Maintainer             | Unabhängige Releases                                  |
| Netzwerkbetrieb        | Kontrollierte Änderungen und Schutz des Fremdbestands |
| Informationssicherheit | Least Privilege, Entzug, Funktionstrennung            |
| Open-NET-Integratoren  | Stabile Ports, unabhängige Bibliothek                 |
| Auditoren              | Nachvollziehbare Zielzustände                         |

## 3. Funktionale Anforderungen

<!--
Regeln dieser Sektion: ID-Schema `LH-FA-<NN>`. Jede Anforderung trägt drei
Pfade — Happy · Boundary · Negative — plus Out-of-Scope. Eine Anforderung,
deren Bedarf ersatzlos entfällt, wird nicht gelöscht, sondern trägt den
Vermerk *zurückgezogen* im Titel; die Nummer bleibt vergeben.
-->

### LH-FA-01 — Einbindung als Netzwerk-Ziel

**Beschreibung:** Der Adapter implementiert den öffentlichen Zielvertrag des Open-Net-Frameworks
ohne Änderungen am Kern; das Framework stellt das Testkit und den simulierten Netzwerk-Zieladapter
als Nachweisgegenstand, der Adapter das produktkonforme Gegenstück.

**Akzeptanzkriterien:**

- **Happy Path:** Gegeben: Eine kompatible Komposition. Wenn: ein Ziel registriert wird. Dann: ist
  der Zieltyp `srlinux` verfügbar.
- **Boundary:** Gegeben: Mehrere Zielbindungen auf verschiedene SR-Linux-Systeme. Wenn: Aufträge
  ausgeführt werden. Dann: bleiben Sitzungen und Candidate-Konfigurationen getrennt.
- **Negative:** Gegeben: Eine inkompatible gNMI- oder SR-Linux-Version. Wenn: die Bindung geprüft
  wird. Dann: wird der Adapter nicht freigegeben.

**Out-of-Scope:** Kernänderungen; geräteübergreifende Aufträge.

### LH-FA-02 — Betreiberbindung, Gerät und Zugang

**Beschreibung:** Zugriffe erfolgen ausschließlich über freigegebene Gegenstellen und delegierte
technische Rechte. Die Zielbindung nennt Geräteadresse, Verwaltungsbereich, technische
Identität und den Hostschlüssel für SSH; die Authentisierung an der gNMI-Schnittstelle erfolgt mit
Client-Zertifikat (mTLS) oder mit Zugangsdaten, an der NETCONF-Schnittstelle mit einem Schlüssel;
sämtliche Zugangsdaten und Zertifikate kommen ausschließlich über den Secret-Port,
nie aus Quelltext oder Repository.

**Akzeptanzkriterien:**

- **Happy Path:** Gegeben: Eine gültige Bindung. Wenn: ein Auftrag ausgeführt wird. Dann: wird nur
  das gebundene System im gebundenen Verwaltungsbereich angesprochen.
- **Boundary:** Gegeben: Ein Wechsel des Verwaltungsbereichs im Ziel. Wenn: derselbe Auftrag erneut
  läuft. Dann: bleibt die Zuordnung über die stabile Kennung erhalten.
- **Negative:** Gegeben: Ungültige Zugangsdaten oder abgelaufenes Client-Zertifikat. Wenn: ein
  Schreiben verlangt wird. Dann: werden keine Änderungen durchgeführt.

**Out-of-Scope:** Verwaltung der SR-Linux-Administratoren; Systemkonfiguration des Geräts.

### LH-FA-03 — Abbildungsprüfung

**Beschreibung:** Nicht unterstützte Selektoren, Aktionen und Anwendungsorte werden vor Ausführung
abgelehnt; eine Vorgabe wird nie abgeschwächt, um ausführbar zu werden (LH-FA-07 des
Open-Net-Lastenhefts).

**Akzeptanzkriterien:**

- **Happy Path:** Gegeben: Eine unterstützte Regelvorgabe. Wenn: die Abbildungsprüfung des
  Zielvertrags aufgerufen wird. Dann: wird sie ohne Netzwerk geprüft.
- **Boundary:** Gegeben: Ein Grenzfall. Wenn: der Vertrag ausgeführt wird. Dann: bleiben fehlende
  optionale Angaben unverändert.
- **Negative:** Gegeben: Ein nicht unterstützter Selektor oder eine nicht unterstützte Aktion.
  Wenn: die Vorgabe geprüft wird. Dann: wird sie mit Feldpfad abgewiesen.

**Out-of-Scope:** beliebige gNMI-Pfade; Stateful-Firewall-Funktionen, die SR Linux nicht anbietet.

### LH-FA-04 — Istzustand und Regelidentifikation

**Beschreibung:** Verwaltete Regeln werden eindeutig identifiziert; Wiederverwendung von Namen
oder Match-Ausdrücken darf keine fremden Regeln übernehmen. Stabile Kennung ist der
Konfigurationspfad der Regel im Verwaltungsbereich.

**Akzeptanzkriterien:**

- **Happy Path:** Gegeben: Eine verwaltete Regel. Wenn: der Istzustand gelesen wird. Dann: werden
  Kennungen, Zustand und Differenzen geliefert.
- **Boundary:** Gegeben: Eine umbenannte Regel. Wenn: der Vorab-Abgleich läuft. Dann: wird sie über
  die stabile Kennung erkannt.
- **Negative:** Gegeben: Mehrdeutige Treffer im Vorab-Abgleich. Wenn: geschrieben werden soll.
  Dann: findet kein Schreiben statt.

**Out-of-Scope:** automatische Übernahmeentscheidung.

### LH-FA-05 — Regelanlage und -pflege

**Beschreibung:** Der Adapter legt erlaubende ACL- und Traffic-Filter-Regeln gemäß Auftrag an
und setzt die freigegebenen Match-Selektoren und Aktionen.

**Akzeptanzkriterien:**

- **Happy Path:** Gegeben: Ein freigegebener Anlageauftrag. Wenn: er ausgeführt wird. Dann:
  entsteht genau die verlangte Regel im gebundenen Verwaltungsbereich.
- **Boundary:** Gegeben: Ein erneuter Auftrag für dieselbe Regel. Wenn: er erneut ausgeführt wird.
  Dann: entsteht keine zweite Regel.
- **Negative:** Gegeben: Ein fehlender Eigentumsnachweis. Wenn: eine fremde Regel betroffen wäre.
  Dann: verhindert der Adapter die Änderung.

**Out-of-Scope:** Stateful-Regeln, Anwendungsfälle jenseits erlaubender Zugriffsregeln; QoS.

### LH-FA-06 — Entzug und Verbindungsverhalten

**Beschreibung:** Der Adapter entfernt verwaltete Regeln gemäß Auftrag. Der Entzug wirkt auf
nachfolgende Pakete; eine Zusage über die Beendigung bestehender Verbindungen wird nicht
ausgesprochen, sondern das Verhalten des Ziels im Anwendungsfall ausgewiesen (LH-FA-07 des
Open-Net-Lastenhefts).

**Akzeptanzkriterien:**

- **Happy Path:** Gegeben: Eine verwaltete Regel. Wenn: ihr Entzug verlangt wird. Dann: wird sie
  entfernt und der Zielzustand gelesen.
- **Boundary:** Gegeben: Eine bereits entfernte Regel. Wenn: derselbe Auftrag wiederholt wird.
  Dann: erfolgt kein unnötiger Schreibzugriff.
- **Negative:** Gegeben: Eine fremde oder geschützte Regel. Wenn: ihr Entzug verlangt wird. Dann:
  wird sie nicht verändert.

**Out-of-Scope:** aktives Beenden bestehender Verbindungen; Flush von Zuständen außerhalb des
verwalteten Regelumfangs.

### LH-FA-07 — Anwendungsorte

**Beschreibung:** Verwaltete Regeln werden an freigegebenen Anwendungsorten (Interfaces,
Subinterfaces, Netzwerk-Instanzen) gebunden und abgeglichen; die Bindung an einen Anwendungsort
ist Teil der Regelvorgabe und der Positivliste.

**Akzeptanzkriterien:**

- **Happy Path:** Gegeben: Ein freigegebener Anwendungsort. Wenn: eine Regel gebunden wird. Dann:
  ist die Bindung eingerichtet und lesbar.
- **Boundary:** Gegeben: Ein nicht verwalteter Anwendungsort. Wenn: der Abgleich läuft. Dann:
  bleibt er unverändert.
- **Negative:** Gegeben: Ein nicht freigegebener oder fremder Anwendungsort. Wenn: eine Bindung
  verlangt wird. Dann: wird der Auftrag abgewiesen.

**Out-of-Scope:** Anlage und Konfiguration von Interfaces und Netzwerk-Instanzen selbst.

### LH-FA-08 — Isolations- und Semantiknachweis

**Beschreibung:** Der Adapter weist je Ziel nach: Regelkombination, Rückverkehr und Wirkung
verwalteter Regeln; Fremde additive Regeln, die eine Isolationszusage beeinträchtigen, werden
erkannt und gemeldet, nicht stillschweigend ignoriert. Eine Default-Deny-Zusage gilt nur für
einen nachweislich isolierten Verwaltungsbereich.

**Akzeptanzkriterien:**

- **Happy Path:** Gegeben: Ein geeigneter Verwaltungsbereich. Wenn: die Semantik nachgewiesen
  wird. Dann: ist die verwaltete Regel eingerichtet und gelesen.
- **Boundary:** Gegeben: Eine fremde additive Regel erlaubt weiteren Verkehr. Wenn: die eigene
  Regel verifiziert wird. Dann: wird keine vollständige Isolation bestätigt.
- **Negative:** Gegeben: Eine Zielkonfiguration ohne nachgewiesene Durchsetzung. Wenn: der Bereich
  für eine Isolationszusage freigegeben werden soll. Dann: wird die Freigabe verweigert.

**Out-of-Scope:** aktive Erreichbarkeitstests als Teil der Konfigurationsverifikation.

### LH-FA-09 — Bestandsaufnahme und Drift

**Beschreibung:** Der Regelbestand im zugesagten Umfang wird vollständig, mit belegtem Leserecht (LH-RB-05) und ohne
Schreibzugriff erfasst; Abweichungen und verwaiste Regeln werden erkannt, fremde Regeln gemeldet
(LH-FA-08 und LH-FA-09 des Open-Net-Lastenhefts).

**Akzeptanzkriterien:**

- **Happy Path:** Gegeben: Mehrere verwaltete Regeln. Wenn: der Bestand aufgezogen wird. Dann:
  werden alle Regeln im Umfang geliefert.
- **Boundary:** Gegeben: Ein unvollständiger Inventarlauf. Wenn: er ausgewertet wird. Dann: werden
  fehlende Regeln nicht als entfernt gewertet.
- **Negative:** Gegeben: Eine abgeschnittene Antwort. Wenn: sie erkannt wird. Dann: wird sie nicht
  als vollständig ausgegeben.

**Out-of-Scope:** Inventarisierung nicht lesbarer Zielbereiche; Erfassung von Konfiguration
außerhalb des Regelumfangs.

### LH-FA-10 — Sichere Auftragsausführung

**Beschreibung:** Jeder Schreibschritt respektiert die Freigabe und Sperren der ApplySession. Der
Adapter nutzt die Candidate-Konfiguration und den Commit-Mechanismus von SR Linux als
Transaktionsklammer; über gNMI ist das ein einzelnes Set, das ganz oder gar nicht wirkt. Der Commit gilt erst mit
gelesenem Zielzustand als erfolgreich; ob er auch einen Neustart übersteht, sagt der Adapter nach LH-RB-07.

**Akzeptanzkriterien:**

- **Happy Path:** Gegeben: Ein freigegebener Auftrag. Wenn: ein Schreibschritt ansteht. Dann: wird
  die Sitzung vor dem Schreiben geprüft und erst geschrieben, wenn die erwartete Wirkung feststeht: über gNMI vor dem
  Senden des Sets, sonst vor dem Commit.
- **Boundary:** Gegeben: STOP nach Teilerfolg. Wenn: die Sitzung unterbrochen wird. Dann: werden
  keine weiteren Änderungen ausgeführt: über gNMI folgt kein weiteres Set, eine offene Candidate-Konfiguration wird
  verworfen.
- **Negative:** Gegeben: Ein unbekannter Ausgang (Timeout nach dem Commit). Wenn: er eintritt.
  Dann: führt er nicht zu blindem Wiederholen.

**Out-of-Scope:** eigene Auftragswarteschlange; systemübergreifende Atomarität über mehrere
Geräte.

### LH-FA-11 — Fehler und Schutzgrenzen

**Beschreibung:** Fehler werden vertragsgemäß klassifiziert; geschützte und fremde Regeln bleiben
unberührt. gNMI-Fehler und SR-Linux-Ablehnungen werden auf die Fehlercodes des Vertrags
abgebildet, ohne Secrets oder interne Angaben weiterzugeben; Teilwirkungen werden nicht als
vollständiger Erfolg gemeldet.

**Akzeptanzkriterien:**

- **Happy Path:** Gegeben: Ein gNMI-Fehler. Wenn: eine Antwort ausgewertet wird. Dann: wird ein
  bereinigter Vertragsfehler geliefert.
- **Boundary:** Gegeben: Ein fehlschlagender Commit nach Teilschritten. Wenn: er gemeldet wird.
  Dann: wird keine Wirkung des nicht übernommenen Zustands als Erfolg gemeldet.
- **Negative:** Gegeben: Ein Timeout nach dem Schreiben. Wenn: es eintritt. Dann: wird es als
  unbekannter Ausgang behandelt.

**Out-of-Scope:** eigene Freigabe- oder Lebenszykluslogik.

### LH-FA-12 — Eigentumsnachweis

**Beschreibung:** Der Adapter kennzeichnet verwaltete Regeln über ein festes Kennzeichnungsfeld
im Regelobjekt (Kandidaten: das von SR Linux vorgesehene Beschreibungs- oder Metadatenfeld; die
Festlegung ist in der Specification zu pinnen), damit Eigentumsnachweis und freigegebener
Änderungsumfang getrennt geprüft werden können (LH-FA-08 des Open-Net-Lastenhefts).

**Akzeptanzkriterien:**

- **Happy Path:** Gegeben: Eine verwaltete Regel. Wenn: sie angelegt wird. Dann: trägt sie die
  Eigentums-Merkmale.
- **Boundary:** Gegeben: Eine Regel ohne Merkmale mit gleichem Namen. Wenn: der Vorab-Abgleich
  läuft. Dann: wird sie als fremd behandelt.
- **Negative:** Gegeben: Widersprüchliche oder fremde Merkmale. Wenn: sie gelesen werden. Dann:
  führt das Schreiben nicht zur Übernahme.

**Out-of-Scope:** beliebige, vom Kunden frei konfigurierbare Zusatzfelder im Ziel.

## 4. Nichtfunktionale Anforderungen und Randbedingungen

### LH-QA-01 — Sicherheit

**Anforderung:** TLS mit Hostprüfung (mTLS mit Client-Zertifikat); delegierte Rechte, keine
globalen Admin-Zugangsdaten. Über SSH spricht der Adapter nur mit einer Gegenstelle, deren Hostschlüssel zur
freigegebenen Bindung gehört; einen unbekannten oder geänderten Schlüssel nimmt er nie an. Verfahren und Prüfung
bestimmt der Vertrag der BLF-Provisionierung.

**Nachweis:** Negativtests für Zertifikat, fremde Gegenstelle und geschützte Objekte; für SSH Negativtests mit
unbekanntem und geändertem Hostschlüssel und der Vertragsfall `PTC-CT-30`.

### LH-QA-02 — Mandantentrennung

**Anforderung:** Keine gemeinsam genutzten Sitzungen oder personenbezogenen Logs.

**Nachweis:** Zwei Bindungen und Logprüfung.

### LH-QA-03 — Ressourcenlimits

**Anforderung:** Begrenzte Antwortgrößen, Laufzeiten, Regelbestände und Größe der
Candidate-Konfiguration; Gerätegrenzen werden respektiert und gemeldet.

**Nachweis:** Grenztests; konkrete Abnahmewerte vor Freigabe festlegen.

### LH-QA-04 — Vertragskompatibilität

**Anforderung:** Öffentliche API und Ziel-Port-Contract-Testkit von Open NET verwenden.

**Nachweis:** Alle anwendbaren Vertrags- und Isolationsfälle bestehen.

### LH-QA-05 — Reale Integrationstests

**Anforderung:** Reproduzierbare SR-Linux-Testinstanz mit synthetischer Konfiguration; Anlage,
Abgleich, Entzug, Drift und Wiederholung gegen die echte Instanz prüfen.

**Nachweis:** E2E-Lauf gegen gepinntes SR-Linux-Container-Image.

### LH-QA-06 — Dokumentation

**Anforderung:** Bindung, Rechte, unterstützte Versionen und Plattformen, Grenzen, Semantiknachweis und
Wiederanlauf dokumentieren, dazu die Einstellungen, die der Betreiber am Gerät setzt, darunter das dauerhafte Speichern
(`auto-save`).

**Nachweis:** Integration anhand Anleitung nachvollziehen.

### LH-QA-07 — Redaction und Bedrohungsregister

**Anforderung:** Kein Secret, Zertifikat oder interne Fehlermeldung des Ziels in Logs, Audit oder
Berichten; Eintrag im Bedrohungsregister der Netzwerk-Zielsysteme mit den Risiken von
Gerätezugangsdaten, Candidate-Konflikten, Fremdbestand und Drift durch externe Schreiber.

**Nachweis:** Log- und Auditprüfung; Register-Sicht.

### LH-RB-01 — Library-First

**Anforderung:** Keine eigene Runtime, Datenbank oder Kernänderung.

**Nachweis:** Abhängigkeitsprüfung.

### LH-RB-02 — Lizenz

**Anforderung:** MIT für eigenständigen Adapter vorgesehen; SR-Linux-Testimage separat betreiben.

**Nachweis:** Lizenzprüfung aller Abhängigkeiten und Testimages.

### LH-RB-03 — Schnittstelle

**Anforderung:** SR-Linux-gNMI-Schnittstelle (JSON-IETF, Candidate-Konfiguration, Commit) als
Kandidat; Zugangsdaten ausschließlich über den Secret-Port, nie aus Quelltext oder Repository. NETCONF über SSH dient
allein dem Lesen des gespeicherten Stands nach LH-RB-07.
Unterstützt werden nur SR-Linux-Versionen ab 26.7.3, und von diesen nur solche, für die die Nachweise nach LH-RB-05
und LH-RB-07 bestanden sind, je Plattform. Nennt das Gerät eine andere Version oder Plattform oder ist eine davon
nicht lesbar, führt der Adapter dort keinen Auftrag aus. Ein Container zählt als eigene Plattform, auch wenn er den
Namen eines Hardware-Modells nennt; kann der Adapter beides nicht unterscheiden, gilt die Plattform als nicht lesbar.

Diese Nachweise laufen für eine weitere Version oder Plattform an den Testinstanzen nach LH-RB-05 mit einer
Adapterversion, die genau diese zusätzlich zulässt und nicht veröffentlicht wird. Auch sie lässt keine Version vor
26.7.3 zu. Vor der Freigabe eines Ziels werden die Nachweise mit der veröffentlichten Adapterversion wiederholt. Einen
Schalter, der die Prüfung von Version oder Plattform in einer veröffentlichten Version abstellt, gibt es nicht.

**Nachweis:** API-Vertrag, unterstützte SR-Linux-Version und Plattform vor Freigabe bestätigen; Negativtest mit einer
älteren, einer neueren nicht nachgewiesenen und einer nicht lesbaren Version sowie mit einer nicht nachgewiesenen und
einer nicht lesbaren Plattform, auch mit Hardware, wenn nur der Container nachgewiesen ist.

### LH-RB-04 — Rechte im Ziel

**Anforderung:** Die technische Identität erhält nur minimal privilegierte Rechte für den
Verwaltungsbereich, dazu das Leserecht nach LH-RB-05; die Positivliste für Regeln, Anwendungsorte und
Aktionen ist Bestandteil der Zielbindung; überlappende unkoordinierte Schreibbereiche werden nicht freigegeben.
Die Identität darf weder die Regeln ändern, aus denen ihre eigenen Rechte entstehen, noch Sitzungen anderer beenden.
Unter `/tools` erhält sie kein Schreibrecht. Setzt ein nach LH-RB-06 zugelassener Weg das Entfernen des eigenen Entwurfs
voraus, erhält sie dort allein dieses Recht und nur für den Namen dieses Entwurfs.

**Nachweis:** Prüfung der erteilten Rechte gegen die Positivliste; Negativtest mit überhöhten
Rechten, auch unter `/tools`, und überlappenden Bindungen.

### LH-RB-05 — Belegtes Leserecht als Einsatzvoraussetzung

**Anforderung:** Der Adapter wird für ein Ziel nur freigegeben, wenn nachgewiesen ist, dass er bei jedem Lesen
erkennt, ob seine technische Identität alles lesen darf, wovon das Ergebnis abhängt. Ohne diese Freigabe führt
er dort keinen Auftrag aus, auch keinen Entzug, keine Bestandsaufnahme und keine Umgebungsabfrage.

- **Umfang:** Das Leserecht umfasst den ganzen Verwaltungsbereich, auch fremde Regeln darin, und die Zuordnung
  der Filter zu jedem Anwendungsort nach LH-FA-07, auch außerhalb des Verwaltungsbereichs. Für die
  Umgebungsabfrage und ihre eigene Identität umfasst es alles, woraus ihre Werte entstehen.
- **Beleg:** Was als Beleg genügt, bestimmt der Vertrag der BLF-Provisionierung („Belegtes Leserecht“). Der
  Beleg gilt nur für das Lesen, zu dem er gehört. Ein Konto mit Superuser-Rechten, die Sicht auf die Regeln der
  eigenen Rolle und eine Bestätigung des Betreibers genügen an SR Linux nicht.
- **Fehlt der Beleg bei einem Lesen:** Der Adapter meldet das Betroffene als nicht lesbar, nie als fehlend oder
  entfernt, einen Bestand nie als vollständig und die Umgebung nie mit Werten. Er legt nichts an und ändert
  nichts. Ein gezieltes Entfernen eigener Einträge sendet er nur, soweit der Vertrag das verlangt, und meldet es
  nie als erfolgreich.
- **Fehlt er nur für nicht deklarierte Inhalte:** Betrifft das fehlende Leserecht allein Inhalte, die die
  Ressourcenklasse nicht deklariert, bleibt das Ergebnis des Lesens bestehen, und Aufträge laufen, auch ein
  Entzug. Der Adapter meldet solche Inhalte als vorhanden, wenn er sie kennt, sonst als ungeklärt, nie als
  nicht vorhanden. Für Angaben, die Kennung, Eigentum (LH-FA-12), Anwendungsorte oder Aktivsein einer Regel
  belegen, gilt das nicht: Fehlt der Beleg dafür, gilt der vorige Punkt. Eine lesbar abgeschaltete Regel meldet
  der Adapter auch dann, wenn die Ressourcenklasse das Abschalten nicht deklariert.
- **Verborgene fremde Einträge:** Der Adapter löscht oder ersetzt nie einen ganzen Filter, sondern nur eigene
  Einträge und eigene Zuordnungen zu Anwendungsorten, auch mit Beleg.
- **Leserecht und minimale Rechte:** Das Leserecht in diesem Umfang gehört zu den Rechten nach LH-RB-04. Es
  erweitert das Schreibrecht nicht.
- **Testinstanzen:** Die Instanz nach LH-QA-05 und ein Testgerät nach LH-RB-06 brauchen keine Freigabe. Sie tragen nur
  synthetische Konfiguration und gehören zu keiner Open-NET-Installation. Der Adapter verhält sich dort wie an jedem
  anderen Ziel; einen Schalter, der die Prüfung des Belegs abstellt, gibt es nicht. LH-QA-05 ist deshalb erst
  erfüllbar, wenn ein Weg zum Beleg besteht, für die Anlage außerdem ein Weg nach LH-RB-06.
- **Grenze:** Für SR Linux ist kein Weg nachgewiesen. An SR Linux 26.3.3 und 26.7.2 (Container) fehlen verbotene
  Einträge in Listen und verbotene Felder über gNMI und über NETCONF ohne Fehler und ohne Hinweis. Über NETCONF
  verbirgt eine Regel der Rolle auch die Regeln dieser Rolle. Kandidat für den Beleg ist gNSI Pathz: Beide Versionen
  liefern die geltende Policy vollständig oder gar nicht, und mit passendem Beleg fehlte in den Messungen kein
  Eintrag. Der Nachweis nach dem nächsten Absatz steht aus, ebenso jede Messung an echter Hardware. Bis er
  vorliegt, wird der Adapter für kein SR-Linux-Ziel freigegeben.

**Nachweis:** Je Adapterversion, unterstützter SR-Linux-Version, Plattform und verwendeter Konfiguration sind die
folgenden Punkte bestanden. Ein Lauf im Container belegt keine Hardware.

- der Vertragsfall `PTC-CT-36` der BLF-Provisionierung für jede Ressourcenklasse, auch eine nur gelesene;
- ein Test, bei dem der Identität vor einer Anlage die Zuordnung des Filters zu einem Anwendungsort außerhalb des
  Verwaltungsbereichs verborgen ist: Der Adapter weist die Anlage ohne Schreiben ab, und zwar wegen des fehlenden
  Belegs. Solange LH-RB-06 keine Anlage zulässt, läuft der Test mit der Adapterversion für die Vertragsfälle;
- ein Test, bei dem der Identität der Umgebungsabfrage ein Wert verborgen ist: Sie meldet die Umgebung als nicht
  lesbar.

In jedem dieser Fälle sind der Identität in einem weiteren Lauf auch die Regeln der eigenen Rolle verborgen.

Den Vertragsfall verlangt die BLF-Provisionierung; ob auch die beiden Tests bestanden sind, prüft, wer den
Adapter einbindet.

### LH-RB-06 — Zugelassene Schreibwege

**Anforderung:** Der Adapter schreibt an SR Linux nur auf zugelassenen Wegen. Zugelassen ist allein der Entzug einzelner
eigener Einträge über gNMI. Ein zugelassener Weg ersetzt die Freigabe des Ziels nach LH-RB-05 nicht.

- **Anlage und Änderung:** Der Adapter lehnt sie ab, ohne zu schreiben. Das gilt auch für das Binden an Anwendungsorte
  und das Lösen davon. Was LH-FA-05, LH-FA-07, LH-FA-08 und LH-FA-12 über Anlegen, Ändern und Binden verlangen, gilt
  erst, wenn ein Weg dafür zugelassen ist.
- **Entzug:** Vor jedem Entzug liest der Adapter, an welchen Anwendungsorten der Filter verwendet wird. Wird er auch
  außerhalb des Verwaltungsbereichs verwendet, lehnt der Adapter ab, ohne zu schreiben. Fehlt der Beleg für dieses
  Lesen, gilt LH-RB-05, Punkt „Fehlt der Beleg bei einem Lesen“.
- **Entfernen, das Zugriff öffnet:** Es ist eine Erweiterung, kein Entzug; der Adapter lehnt es ab.
- **NETCONF:** Über NETCONF schreibt der Adapter nichts, auch keinen Entzug.
- **Ein Weg je Art von Einträgen:** Wird ein anderer Weg zugelassen, laufen darüber alle Änderungen dieser Art, auch
  Entzüge. Ist er versperrt, wartet der Auftrag; der Adapter weicht auf keinen zweiten Weg aus.
- **Zulassung eines weiteren Wegs:** Sie setzt voraus, dass der Vertrag der BLF-Provisionierung den Weg zulässt und
  dessen Vertragsfälle an jeder unterstützten SR-Linux-Version und Plattform bestanden sind. Ein Lauf im Container
  belegt keine Hardware.
- **Vertragsfälle vor der Zulassung:** Sie laufen an der Instanz nach LH-QA-05, für eine Hardware-Plattform an einem
  Testgerät dieser Plattform, das ebenfalls nur synthetische Konfiguration trägt und zu keiner Open-NET-Installation
  gehört. Die Adapterversion dafür enthält den Weg und wird nicht veröffentlicht. Einen Schalter, der ihn in einer
  veröffentlichten Version öffnet, gibt es nicht.

**Nachweis:** Tests, dass der Adapter

- eine Anlage, eine Änderung, ein Binden und ein Lösen ohne Schreiben ablehnt;
- einen Entzug ohne Schreiben ablehnt, wenn der Filter auch außerhalb des Verwaltungsbereichs verwendet wird;
- ein Entfernen ablehnt, das Zugriff öffnet;
- bei fehlendem Beleg für die Anwendungsorte des Filters keinen Entzug als erfolgreich meldet;
- nie über NETCONF schreibt.

### LH-RB-07 — Dauerhaft gespeicherter Stand

**Anforderung:** Der Adapter nennt bei jedem Lesen einer Regel, auch wenn sie fehlt, und bei jeder Regel einer
Bestandsaufnahme, ob dasselbe Lesen nach einem Neustart des Geräts dasselbe zeigte. Was ohne diesen
Beleg aus einem Auftrag wird, bestimmt der Vertrag der BLF-Provisionierung („Dauerhaft gespeicherter Stand“).

- **Angabe:** `PERSISTED`, wenn der gespeicherte Stand belegt mit dem Gezeigten übereinstimmt; `TRANSIENT`, wenn er
  davon abweicht; sonst `UNDETERMINED`. Alle übrigen Angaben nennen den laufenden Stand.
- **Beleg:** Der Adapter liest den gespeicherten Stand des Geräts, über NETCONF nur lesend. Für dieses Lesen gilt
  LH-RB-05 ebenso. Eine Antwort auf das Schreiben oder ein eingeschaltetes `auto-save` genügt nicht, weil beides nichts
  über frühere Änderungen und über spätere Änderungen am gespeicherten Stand sagt.
- **Fehlt allein dieser Beleg,** lautet die Angabe `UNDETERMINED`. Das übrige Ergebnis des Lesens bleibt bestehen, und
  Aufträge laufen; LH-RB-05, Punkt „Fehlt der Beleg bei einem Lesen“, gilt dafür nicht.
- **Schreiben ohne dauerhaftes Speichern:** Der Adapter führt einen Auftrag nach LH-RB-06 auch aus, wenn das Gerät nicht
  von selbst speichert. Ein Entzug wirkt so sofort.
- **Kein eigenes Speichern:** Der Adapter löst kein Speichern aus, weder mit einem eigenen Befehl noch mit einem Commit,
  der ausdrücklich speichert, und ändert `auto-save` nicht. Er würde sonst nicht gespeicherte Änderungen anderer
  mitspeichern. Speichert das Gerät nach dem Willen des Betreibers bei jedem Commit, ist das kein eigenes Speichern.
- **Betreiber:** Die Anleitung empfiehlt, den laufenden mit dem gespeicherten Stand zu vergleichen, Abweichungen zu
  klären und erst dann zu speichern und `auto-save` einzuschalten.

**Nachweis:** Der Vertragsfall `PTC-CT-37` der BLF-Provisionierung ist je Adapterversion, unterstützter
SR-Linux-Version, Plattform und verwendeter Konfiguration für jede Ressourcenklasse und jede Operation
bestanden, die LH-RB-06 zulässt; für eine weitere Operation, bevor sie zugelassen wird. Dabei gilt:

- Der Lauf „Speichern nachträglich eingeschaltet“ und der Lauf „nur ein Stand geändert“ werden beide geführt. Speichert
  das Gerät schon beim Einschalten, setzt der Test den gespeicherten Stand danach von außen zurück; bis zum nächsten
  Speichern nennt der Adapter nie `PERSISTED`. Der Nachweis nennt, wie die Abweichung entsteht und für welche Version
  gemessen ist, dass das Gerät beim Einschalten speichert.
- Im Container genügt ein harter Neustart. An einer Hardware-Plattform kommen ein Stromausfall und ein Neustart durch
  das Gerät selbst hinzu, bei zwei Steuerkarten auch deren Wechsel.
- Ein Test belegt, dass der Adapter kein Speichern auslöst.
- Ein Test entzieht der Identität allein das Lesen des gespeicherten Stands: Die Angabe lautet `UNDETERMINED`, und ein
  Entzug wird ausgeführt.

## 5. Globale Out-of-Scope-Punkte

Routing, NAT, Load Balancing, TLS-Terminierung, Gateway-Konfiguration (Open-Net-Grenzen),
Stateful-Firewall-Funktionen, Systemkonfiguration und Wartung des Geräts, Anlage und Konfiguration
von Interfaces und Netzwerk-Instanzen selbst, aktive Erreichbarkeitstests, Benutzeroberflächen,
physisches Löschen außerhalb des Regelumfangs, Quelladapter.

## 6. Glossar

- **SR Linux:** Nokia-Betriebssystem für Container-Netzwerke mit gNMI-Schnittstelle.
- **gNMI:** gRPC Network Management Interface; Set/Get auf Konfigurationspfaden.
- **Candidate-Konfiguration:** nicht übernommener Konfigurationszustand; Wirksamkeit erst mit
  Commit.
- **ACL / Traffic-Filter:** Regelwerk für erlaubende Zugriffsregeln in SR Linux.
- **Netzwerk-Instanz:** logischer Netzwerkkontext in SR Linux.
- **Verwaltungsbereich:** freigegebener Umfang der Zielbindung (Gerät, Instanz, Interfaces).
- **Positivliste:** Ausschließlich durch die Abbildung verwaltete Regeln und Anwendungsorte.

## 7. Historie

<!--
Ab Status `Accepted` ist jede Änderung an diesem Dokument eine Vertragsänderung;
sie entsteht nur aus einem Change Request. Fußabdruck pro angenommenem CR:
Version-Bump oben plus eine Zeile hier, mit dem CR unter „Verweis".
-->
