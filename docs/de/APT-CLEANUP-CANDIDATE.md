# H05 APT-Archivbereinigungskandidat — 0.31.4

[Englisches Original](../APT-CLEANUP-CANDIDATE.md). Historische Entwicklungsdokumentation; keine neue Ausführungsfreigabe.

Tatsächlicher Dateientfernungsalgorithmus und unabhängige gepinnte Nachprüfung sind interne Komponenten. Diese Version exponiert absichtlich keinen Apply-Befehl, installiert keinen privilegierten Helper und autorisiert keine reale Cacheentfernung. Vorhandener installierter Check-only-Helper bleibt 0.31.3; Bytes/Digest unverändert. Controller-Toolbox-Version 0.31.4. Neuer Kandidat wird vom eigenständigen root-Check-Helper nicht importiert. APPLY_ENABLED ist eine im Code auf false gesetzte Freigabeschranke, keine Konfigurationsoption. Nicht auf laufendem System ändern.

## Bewusst engerer Entwurf

Statt apt-get clean aufzurufen entfernt der Kandidat nur einzeln geprüfte standardmäßige .deb-Archive auf oberster Ebene mittels verzeichnisrelativem unlink. Dadurch wird kein privilegierter APT-Bereinigungsbefehl gestartet, keine Konfigurationshooks aufgerufen und keine native Sperre vor Start eines separaten Bereinigungsprozesses freigegeben. Nicht identisch mit nativem APT clean. Partial-Dateien, Sperrdateien und unerwartete Einträge werden nicht entfernt. Bestehender Blocker für nicht leeres partial bleibt. Offline-Neuinstallation kann für entfernte Downloads verloren gehen.

Zukünftige Orchestrierung fest auf /var/cache/apt/archives auf unterstütztem beschreibbaren ext4-/XFS-Root-Dateisystem von Debian 12/13 begrenzt. Liest Zielberechtigung, gleicht tatsächliches vorgesehenes Konto ab, schneidet Controller-/Zielschwellen, beobachtet Layout, prüft native Sperren und hält alle vier vorhandenen nativen Record Locks während Kandidatenoperation. Archivsperre serialisiert kooperierende Instanzen des Kandidaten. Keine Garantie gegen Software, die Sperren ignoriert, oder privilegierte Konfigurationsänderungen.

Vor Entfernung vollständiges nichtrekursives Archivverzeichnis unter vertrauenswürdigem Verzeichnisdeskriptor scannen. Es muss reguläre native Sperrdatei, partial-Verzeichnis und nur konventionell ASCII-benannte root-eigene, einfach verlinkte, nicht gruppen-/weltbeschreibbare reguläre .deb-Dateien auf Root-Gerät enthalten. Symlinks, Hardlinks, Unterverzeichnisse, unerwartete Dateien und mehr als 4096 Einträge blockieren Plan. Beobachtete Paketanzahl und allokierte Bytes müssen Plan entsprechen. Inode und Metadatenfingerabdruck jeder ausgewählten Datei unmittelbar vor unlink relativ zu demselben Verzeichnisdeskriptor erneut prüfen. Guard prüft aktuelle Root-/Cacheidentität und Mountlayout, Zielrichtlinienbytes/-gültigkeit, leeres partial und monotone normale 30-Sekunden-Frist während Bereinigungsschleife. Kein atomares Kernel-Check-and-unlink; vertrauenswürdiges Verzeichniseigentum und kooperierende Paketsperren notwendige Annahmen. Privilegierter Akteur oder ununterbrechbares Kernelwarten außerhalb Garantie.

Größte allokierte Dateien zuerst wählen; bei gemessenem erforderlichem Freispeicherminimum stoppen. Wenn Trigger vor Beginn nicht mehr erfüllt, keine Entfernung. Kein beliebiger Pfad/Befehl, Rekursion, Wildcards, Paketinstallation/-entfernung, Loglöschung oder Retry. Keine Dateinamenausgabe. Fehlgeschlagener/unterbrochener Syscall ergibt unknown, wenn eine Entfernung versucht wurde; bestätigte Anzahl und allokierte Bytes getrennt. Diese Bytes sind keine garantierte Speicherfreigabe. Kein Rollback entfernter Cachedateien; fehlgeschlagene Antwort beweist keine Änderungslosigkeit.

## Unabhängige Beobachtung

Zukünftiger Runner kann apt_postcheck.run separat über denselben gepinnten Hostkey aufrufen, mit unprivilegiertem festem df-Aufruf für exakten Root-Mount. Verwendet verifyctl.filesystem_bytes wieder und verlangt kombiniertes Minimum. Fehlende/fehlerhafte Ergebnisse und stderr-Warnungen bestehen nie. Positive gemessene Bedingung unterscheidet sich von Nachweis, dass Bereinigung abgeschlossen war oder Verbesserung verursachte. Interner Klassifikator erhält unbekannte Operationsergebnisse auch bei später erfüllter Schwelle. Keine Komponente als Apply- oder Postcheck-CLI dieser Version exponiert.

## Tests und Freigabeabnahme

CI nutzt tatsächliches unlink nur bei temporären Fixture-Dateien, ohne sudo oder Remote-Verbindungen. Tests für zielbasiertes Stoppen, keinen Bedarf, unerwartete Einträge, geänderten Inode/Metadaten, Fehler nach bestätigter Entfernung, keine Verbesserung, fehlgeschlagene unabhängige Nachprüfung. Eigentumssubstitution im Test auf entbehrliche Fixtures begrenzt. Kein Produktivcache berührt. Tatsächliche APT-Sperrpfadkompatibilität, Konfigurationsvertrauen, root-Richtlinie/Aufruferintegration und natives Debian-Dateisystemverhalten bleiben nicht abgenommen.

Vor realem Apply-Einstieg:
- vorhandene SSH- und exakte sudo-Check-only-Laborschranken abschließen;
- native APT-Konfiguration/Sperrpfade und Paketmanager-Nebenläufigkeit prüfen, Kandidat in geprüften Standalone-Helper integrieren, ohne beliebige Controller-Argumente oder Vertrauensausweitung;
- exakten vertrauenswürdigen Request-/Effektivbeschränkungsvertrag entwerfen, beide Berechtigungen vor Dispatch erneut lesen und Zielrichtlinie durchsetzen;
- auf entbehrlichen Debian-12-, danach Debian-13-VMs native Konkurrenz, Cacheeigentum, echte .deb-Fixtures, partial-/Sperrerhalt, unveränderte installierte Pakete, Unterbrechung und geringe/keine Freigabe verifizieren;
- Root-Freispeicher unabhängig mit gepinntem df-Pfad und verifyctl prüfen, exakte Versionen, Richtliniendigests und Nachweise erfassen;
- unknown-/Teilresultatsemantik, keinen automatischen Retry erhalten; ausdrückliche administrative Abnahme vor Freigabe.

Keine Bereitstellung, Produktivberechtigung, Monitoring-Planung oder automatische Recovery-Entscheidung.

0.31.5 kombiniert Bereitschaftskette und ergänzt strikte Abschlussnachweisvalidierung. Siehe [APT-WORKFLOW-ACCEPTANCE](APT-WORKFLOW-ACCEPTANCE.md). Kein Apply-Einstieg oder integrierter privilegierter Änderungshelper freigegeben.
