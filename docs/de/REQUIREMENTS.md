# SCR-Anforderungsspezifikation

[Englisches Original](../REQUIREMENTS.md)

Status: erste Entwicklungsbaseline zur Prüfung. Anforderungen beschreiben das angestrebte Produkt und verbindliche Extraktionsbeschränkungen, zertifizieren weder die aktuelle Implementierung noch autorisieren sie Ausführung. Ursprüngliche Freigabeschranken bleiben bindend. Anforderungs-IDs sind stabil; Änderungen durch dokumentierte Revision statt stiller Bedeutungsänderung.

## 1. Beteiligte und Umfang

Primäre Anwender: Linux-Administratoren und Infrastrukturentwickler, die wiederholbare begrenzte Wiederherstellung benötigen; sekundäre Anwender: externe Monitoring-/Automatisierungsaufrufer, die dokumentierte Ergebnisse konsumieren. Maintainer benötigen reproduzierbaren Code, Tests, Herkunft und klare Freigabegrenzen. Administratoren behalten Autorität über Sollzustand, Rechte, Sperren und Recovery. Betreiber benötigen nützliche Ergebnisse auch ohne sichere Aktion.

SCR verantwortet kontrollierte Störungsbehebung, nicht Inventory-CRUD, allgemeine Diagnosen, Playbook-Bibliotheken, Monitoring, Ereignisplanung oder Serverprovisionierung. Erstes Produkt adressiert ein System pro Anforderung. Kleinster nützlicher Lieferumfang ist ein abgenommener lesender Ende-zu-Ende-Ablauf unter Bookworm, gefolgt von genau einem abgenommenen Änderungsprofil auf entbehrlicher VM. Produktivfreigabe separat.

Prioritäten: MUST = verbindliche Freigabe- oder Importschranke zum Meilenstein; SHOULD = bevorzugtes Ziel, Abweichung dokumentieren; LATER = ausdrücklich außerhalb des ersten Meilensteins. Verifikationsnachweis aufzeichnen, nicht aus Existenz der Anforderung ableiten.

## 2. Funktionale Anforderungen

| ID | Priorität / Meilenstein | Anforderung | Abnahmenachweis |
| --- | --- | --- | --- |
| FR-01 | MUST M3 | Genau eine registrierte Operation und explizites Ziel je Anforderung akzeptieren; nicht unterstützte IDs, mehrdeutige Ziele und beliebige Befehle ablehnen. | Gültige Anforderung; unbekannte ID, mehrere Hosts und injizierte Argumente vor Dispatch abgelehnt. |
| FR-02 | MUST M3 | Ziel auflösen und Transport an unabhängig verifizierte Identität binden; übernommene SSH-Pin-Semantik erhalten. | Richtiger Schlüssel im Labor erfolgreich; falscher, fehlender, geänderter oder gewöhnlich vertrauenswürdiger, aber nicht gepinnter Schlüssel blockiert. |
| FR-03 | MUST M3 | Typisierte Parameter, Pflichtfelder, Grenzen und Schemaversion vor nativem Aufruf validieren. | Fehlende/zusätzliche/doppelte Schlüssel, falscher Typ einschließlich bool-as-int und übergroße Eingaben abgelehnt. |
| FR-04 | MUST M3 | Explizit angeforderte begrenzte Beobachtung ohne Korrektur unterstützen. Preview, Beobachtung und Zielkontakt-Nachweis trennen. | Preview ruft keinen Transport auf; Check-only-Pfad mit dokumentierten Seiteneffekten ohne Apply. |
| FR-05 | MUST M3 | Aktuelle vertrauenswürdige Controller-Richtlinie gegen exakte Identität, Operation, Parameter und Gültigkeitsfenster bewerten. | Ablauf, falsches Konto/Host/Operation, veränderte Richtlinie/Inventory blockieren. |
| FR-06 | MUST M3 | Unabhängige Zielrichtlinie und delegierte lokale Identität durchsetzen; Beschränkungen schneiden statt ausweiten. | Falsche Zielberechtigung/Konto/UID, ungültige Datei, nicht passende Schwellenwerte und manipulierter Bericht abgelehnt. |
| FR-07 | MUST M4/M5 Dienst | Explizite Laufzeitabsicht, vorherige Stoppeinstufung und administrative Sperren auf relevanten Dienstpfaden respektieren. | running/stopped/on-demand, non-clear/abgelaufen/fehlend/nicht passend clear, Widerruf nach Reservierung getestet; H14 umgeht gemeinsame Grenze nicht. |
| FR-08 | MUST M3 | Unterstütztes OS, Provider, Konfiguration und Ressourcenprofil vor positiver Eignung bewerten; unbekannte Kombination blockiert. | Negativtests für falschen Provider/Version/Layout, fehlende Voraussetzung, geänderte Konfiguration und nicht unterstützte Funktion. |
| FR-09 | MUST M4 | Operationen anhand geprüfter Szenario- und nativer Sperrdauer koordinieren. Fehlende Sperrhinweise nicht als erworbenen Exklusivzugriff interpretieren. | Tatsächlich konkurrierende native Akteure und kooperative Sperrkonkurrenz auf Wegwerf-VM getestet; Sperrreihenfolge dokumentiert. |
| FR-10 | MUST M4 | Aktuelle unabhängige Baseline erfassen und soweit anwendbar an Ziel, Ressource, Profil und Versuch binden. | Veraltete, falsche Boot-/Namespace-/Identität oder geänderter Kandidat abgelehnt; kein Dispatch. |
| FR-11 | MUST M4 | Dauerhaften Versuch vor Änderung reservieren; unklare Teilschreibvorgänge erhalten und verbrauchtes Budget durchsetzen. | Konkurrierende Reservierung, existierender/fehlerhafter Datensatz, voller Datenträger/fsync-Fehler, Neustart und Strategiewechsel erlauben keinen zweiten Dispatch. |
| FR-12 | MUST M4 | Relevante Autorisierung, Sperre, Identität, Freigabestatus und Nachweise unmittelbar vor Dispatch und bei Bedarf währenddessen erneut validieren. | Widerruf oder Kandidatenwechsel nach Reservierung blockiert Dispatch; Versuch bleibt erhalten. |
| FR-13 | MUST M4 | Nur explizit geprüfte, freigegebene native Operation mit minimalen Rechten innerhalb Ressourcen-/Zeitgrenze ausführen. | Exaktes Artefakt/Argument und Umfang abgenommen; falsches Argument, breiteres sudo, nicht unterstützter Provider abgelehnt; kein Fallback. |
| FR-14 | MUST M4 | Szenariospezifische Funktions-/Ressourcennachbedingungen und geschützten Ressourcenzustand unabhängig bewerten. | Kein positives Ergebnis bei fehlender Baseline, geänderter Identität, fehlgeschlagener Funktion, unvollständigen Runden oder Schutzbereichsverletzung. |
| FR-15 | MUST M4 | Nicht ausgeführt, möglicherweise ausgeführt, Bedingung nicht erfüllt, ausgewählte Beobachtung und unknown unterscheiden. Fehlenden Aktionsnachweis nie zu verifizierter Reparatur machen. | Transportverlust, fehlenden Abschluss, Parsefehler, positive Messung nach unbekanntem Dispatch injizieren; Unsicherheit erhalten. |
| FR-16 | MUST M4 | Ergebnis an exakte Reservierung und akzeptierte Uhr-/Boot-Semantik binden; Buchungsfehler erstattet Budget nie. | Falsches Token/Szenario/Boot oder rückwärts laufende Uhr abgelehnt; unknown-Buchung nach Widerruf soweit anwendbar unterstützt. |
| FR-17 | MUST M4 | Dokumentierte manuelle Eskalation und Wiederherstellung für blockierte/unklare Operationen. Keine automatischen Wiederholungen oder Zustandsresets. | Unterbrechung hinterlässt wiederherstellbare private Nachweise und Betreiberanweisungen; kein zweiter Dispatch. |
| FR-18 | MUST M3 | Begrenzte versionierte strukturierte Nachweise mit dokumentiertem Status und Exit-Verhalten zurückgeben; beobachtet von verifiziert trennen. | Strikte Decoder-Tests für unbekanntes Schema, widersprüchlichen Status/Exit, ungültige Flags und fehlende Ausgabe. |
| FR-19 | SHOULD M5 | Nach Parität stabile gemeinsame Richtlinien-/Nachweis-/Operations-/Ergebnisverträge etablieren, kein Rewrite beim Import. | Kompatibilitätstests und dokumentierte Schnittstellenentscheidungen; keine allgemeine Engine ohne Anwendungsfall. |
| FR-20 | SHOULD M7 | Expliziten Adapter für externe Aufrufer bereitstellen, ohne zusätzliche Autorität oder SCR als Pflicht für direkte Playbooks. | Externe Anforderung kann Zielberechtigungen/Schranken nicht überschreiben; Originaltoolbox bleibt unabhängig installierbar. |

Keine FR berechtigt zur Ausführung realer Operationen. Für M4 sind nur anwendbare Anforderungen des gewählten Profils zu implementieren und abzunehmen; andere Profile bleiben explizit blockiert. Gemeinsame Dienstintegration vor Dienständerung erforderlich, auch wenn H14 M4-Kandidat ist.

## 3. Sicherheits- und nichtfunktionale Anforderungen

| ID | Priorität / Meilenstein | Anforderung | Abnahmenachweis |
| --- | --- | --- | --- |
| SEC-01 | MUST alle | Fail closed bei fehlenden, alten, widersprüchlichen, nicht unterstützten oder nicht vertrauenswürdigen Nachweisen. Keine benutzergelieferten Freigabe-Booleans. | Negativtest je Vertrauensgrenze; fehlender Nachweis wird keine positive Autorisierung. |
| SEC-02 | MUST M2/M3 | Native deny-only-Schranken erhalten; kein öffentlicher Simulationscallback, beliebiger Befehl/Pfad oder generischer privilegierter Interpreter. | Registry, CLI, Bundle und Helper-Argumente prüfen; nicht unterstütztes Apply scheitert. |
| SEC-03 | MUST M3 | Exakte administrativ kontrollierte Zielartefakte, vertrauenswürdige Pfad-/Dateiidentität, root-only-Richtlinie/Zustand wo festgelegt, verifiziertes Konto und isolierte Ausführung. | Falsche Rechte, Symlink, Hardlink, veränderter Digest, Umgebung und Aufrufer testen; reale Laboreigentümerprüfung. |
| SEC-04 | MUST M4 | Logs/Nachweise, Benutzerdaten, Backups, Datenbank-/Wiederherstellungsmaterial, Integritätsbaselines und unbeteiligte Ressourcen schützen. | Profilspezifische Vorher-/Nachher-Nachweise und Aufbewahrungs-/Recovery-Entscheidung; keine breite Löschung. |
| SEC-05 | MUST alle | Keine Geheimnisse, privaten Inventare oder realen Diagnosenachweise in Git, öffentlichen Berichten oder CI. | Inhalts-/Historienprüfung, synthetische Fixtures, bereinigte Fehler und Ausgabetests. |
| SEC-06 | MUST M4 | Native Nebenläufigkeit, Rennen, externe Administratoren und OS-Vertrauensgrenzen ausdrücklich berücksichtigen. | Bedrohungsreview, Identitätsprüfung vor/nach, native Akteurtests; Exklusivität nicht überbehaupten. |
| SEC-07 | MUST M2/M3 | Helper-Artefakte reproduzieren und prüfen, eingefrorene Quellen/Versionsidentität erhalten, erwarteten Digest verifizieren. | Wiederholte unabhängige Builds, Bytevergleiche, abweichendes Artefakt abgelehnt; Unterschiede separat genehmigt. |
| NFR-01 | MUST M3 | Subprozesszeit, Ausgabe, Parsing, Traversierung und Nachweisalter je Profil begrenzen; Kernel-/Remote-Timeout-Grenzen dokumentieren. | Übergroße, Timeout-, zu tiefe, alte und fehlerhafte Fälle; tatsächliche Grenzen erfasst. |
| NFR-02 | SHOULD M3 | Ressourcen- und Abhängigkeitskosten minimieren; keine verpflichtenden persistenten Dienste, Datenbank oder Broker. | Abhängigkeitsinventar und gemessene Baseline auf Referenz-VM; kein erfundenes Performanceziel. |
| NFR-03 | MUST M2 | Verhalten und Herkunft ausgewählten importierten Codes vor Architekturänderungen bewahren. | Manifest-Hashes, relevante Upstream-Testvergleiche, dokumentierte Abweichungen und unabhängige CI. |
| NFR-04 | MUST M3 | Controller isoliert installieren/deinstallieren; unterstützte Python-/Provider-Versionen und exakte Werkzeuge dokumentieren. | Saubere venv-Installation/Deinstallation und Einstiegspunkt-Tests; nicht unterstützte Versionen gemeldet, nicht still akzeptiert. |
| NFR-05 | MUST M4 | Explizites Freigabeprofil je Distribution/Provider/Layout/Architektur; native Semantik vor Freigabe beobachten. | Wegwerf-VM-Ergebnisse mit exakten Versionen und akzeptierten Restrisiken. |
| NFR-06 | MUST M2+ | Modulare Architektur, klare Verträge, fokussierte Kommentare, reproduzierbare Tests; keine unbegründeten Abhängigkeiten oder doppelter kanonischer Code. | Importgraph, Invarianten-Testcoverage und dokumentierte Entscheidungen prüfen. |
| NFR-07 | MUST M4 | Dauerhafte Buchung mit konservativer Absturzsemantik; Speicher-/Snapshotgrenzen dokumentieren. | Fehlerinjektion und Wegwerf-VM-Unterbrechungs-/Stromausfalltests; Teilzustand blockiert. |
| NFR-08 | MUST M3 | Installation, Voraussetzungen, Rechte, Seiteneffekte, Fehlercodes und Recovery entsprechend tatsächlich freigegebener Fähigkeit dokumentieren. | Anderer Betreiber kann genehmigten Check-only-Ablauf reproduzieren; keine unausgesprochene Voraussetzung. |
| NFR-09 | MUST alle | Implementierung, CI, Zielabnahme und Freigabe unterscheiden. | Status/Bericht nennt exakte Ref, Umgebung, ausgeführte/übersprungene Tests, offene Schranken. |
| NFR-10 | SHOULD M6 | Ressourcenschonender Betrieb auf unterstützten ARM-/Pi-Systemen und älteren Linux-Hosts. | Gemessene CPU/RAM/Zeit/I/O und Providergrenzen auf realer Hardware; Profil bis Nachweis nicht unterstützt. |

Upstream-Controller spezifiziert Python >=3.9 und PyYAML >=6,<7; Upstream-CI Python 3.12 und ansible-core >=2.19,<2.22. Quellfakten, keine endgültigen SCR-Abhängigkeiten. M1 bestimmt notwendige Closure, M2/M3 prüfen tatsächliche kompatible Versionsmatrix. Ziel-Helper können andere Interpretervoraussetzungen haben.

## 4. Szenarioanforderungen und Ausschlüsse

| ID | Szenario | Erforderliches ausgewähltes Verhalten | Nicht ableiten oder durchführen |
| --- | --- | --- | --- |
| SC-05 | H05 APT | Exakter Archivbereich, unabhängige Baseline verfügbarer Bytes, tatsächliche native Sperre und Nachprüfung, Offline-Recovery-Review | Installierte Pakete, Paket-DB, beliebige Caches oder Metadaten löschen |
| SC-06 | H06 Scratch | Kooperierender Producer-Vertrag und ausgewiesener entbehrlicher Workspace; aktive/fremde/unsichere Einträge ablehnen, unabhängig messen | Allgemeine /tmp- oder /var/tmp-Bereinigung, aktive Handles schließen oder nur Alter verwenden |
| SC-14 | H14 ausgefallener Dienst | Exaktes synthetisches Profil, unabhängige Berechtigungen, gemeinsame Sperr-/Versuchsgrenze, wirksamer Manager-/Graphreview und neue Instanz-/Funktionsnachweise | Generischer Restart, Enable/Disable, Abhängigkeiten starten, damit Checks bestehen |
| SC-15 | H15 Log-Reopen | Explizite synthetische Fixture und Einstufung alter Referenz, geprüfter Reopen-Mechanismus, Ersatzdatei- und ausgewählte Halterbeobachtungen | Reale Logs löschen, beliebiger Signaldispatcher, alle Referenzen oder kausale Speicherfreigabe garantieren |
| SC-RD | DNF-Paketcache | Exakte DNF-Version/wirksamer Root und Repository-Einstellungen, Aufbewahrung/native Sperre, Paketbereich, geschützte Metadaten und Ressourcenzustand | Fehlenden Marker als Sperre behandeln oder Metadaten-/Datenbankbereinigung einschließen |
| SC-RZ | Zypper-Paketcache | Tatsächlicher libzypp-Konfigurationsvorrang, Aufbewahrung/native Sperre, Paketbereich und abgenommenes Layout | Statischer Parser beweise effektive Konfiguration; Btrfs oder RPM-DB-Aliase zum Bestehen ändern |
| SC-SA | Inaktiver Dienst | Explizite running-Absicht, geprüfte Restart-Einstufung, gültiger clear hold, exakter inaktiver Zustand, geprüfte Abhängigkeiten/Bedingungen; gemeinsame Dienstnachprüfung | Absichtlich gestoppten oder on-demand-Dienst starten; Boot-Konfiguration ändern |

Alle Szenarioanforderungen sind bedingt durch Auswahl und gesonderte Freigabe. Exakte H-Kennungen bleiben erhalten; keine neuen erfinden. Andere Szenarien, generische APIs, Planung, flottenweite Änderungen, Speicherreparaturen, Firewalländerungen, generische Logbereinigung, beliebige Prozessbeendigung, automatische Sicherheitsisolation und KI-gesteuerte Entscheidungen liegen außerhalb des ersten Produktumfangs.

## 5. Daten- und Schnittstellenbeschränkungen

Zukünftige Request-, Ergebnis- und lokale Zustandsschemata müssen Version, Pflicht-/optionale Felder, Typ/Einheiten, Beschränkungen, Uhrquelle, Kompatibilität, Datenschutz und Fehlerverhalten festlegen. Quellschemata beim Import erhalten. Keine neuen öffentlichen Statusbedeutungen vor Schnittstellenreview. Dokumentieren, ob changed=false keine beabsichtigte oder beobachtete Änderung meint; nicht mit fehlenden Seiteneffekten gleichsetzen. Private Versuchs-IDs und Richtlinienreferenzen sind keine öffentlichen Autorisierungstoken.

Ergebnis muss native Rückgabecodes gegebenenfalls getrennt vom interpretierten Status erhalten. Ausgewählte Bedingungen, verifiziertes Ergebnis, Reparaturzuschreibung, Dispatch-Zustand und Genehmigung sind verschieden. Kein positives Verifikationsflag bei unvollständigem Nachweis. Fehlende Ausgabe ist unknown, kein erfolgreicher No-op. Nur minimal für Buchung nötigen Zustand persistieren; lokale Aufbewahrung und kontrollierter Reset sind zukünftige Entwurfsentscheidungen, keine automatischen Funktionen.

## 6. Abnahmedatensatz und Nachverfolgbarkeit

Je Anforderung oder Szenario erfassen:
- ID, Test-ID, exakter Commit und Artefakt-Digests, Umgebung, Voraussetzungen;
- erwartetes und tatsächliches Ergebnis einschließlich Negativfällen;
- Ebene (Unit/Fixture, CI, entbehrliches Ziel, Freigabereview);
- bestanden/fehlgeschlagen/nicht ausgeführt/nicht anwendbar mit Begründung;
- bereinigte Nachweisreferenz, Reviewer, Datum, Grenzen und Restrisiko.

Arbeitspaket-IDs in [ROADMAP](../ROADMAP.md) zur Verknüpfung von Anforderungen, Implementierung und Tests verwenden. Bestandener Test schließt keine Anforderung außerhalb seiner Nachweisebene. Keine native Freigabe bei offenem anwendbarem MUST. Reine Dokumentationsanforderungen ohne Codeausführung prüfbar. Reale Labornachweise außerhalb des öffentlichen Repositorys halten.

## 7. Explizite offene Entscheidungen

M1: tatsächlicher Importsatz, Zuständigkeit gemischter Module, Drittanbieterhinweise, Kompatibilitäts- und Lizenzprüfung. M2: Paketname/Version, minimale Abhängigkeitsclosure, Artefaktidentität und Testparität. M3: exakter öffentlicher Check-only-Vertrag und unterstützte Controller-/Zielversionen. M4: einen Kandidaten wählen, native Nebenläufigkeit und Fristdurchsetzung, vertrauenswürdige Paketierung, Betreiberentscheidung und Freigabeverfahren. M5: gemeinsame Dienstkoordination und Sperraktualisierungsprotokoll, Zustandslebenszyklus, versionierte gemeinsame Verträge. M6/M7: weitere Plattformprofile und externe Adapter. Keine Entscheidung gilt durch Beschreibung in Architektur als getroffen.
