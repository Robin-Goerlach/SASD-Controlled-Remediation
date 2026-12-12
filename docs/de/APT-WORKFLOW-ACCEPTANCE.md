# APT-Ablauf und Laborübergabe — 0.31.5

[Englisches Original](../APT-WORKFLOW-ACCEPTANCE.md). Historische Entwicklungsdokumentation; keine neue Ausführungsfreigabe.

Der neue kombinierte Bereitschaftsbefehl integriert die vorhandenen Check-only-Komponenten auf Controller-Seite. Es gibt weiterhin keinen produktiven oder Labor-Remote-Apply-Endpunkt. Der tatsächliche Algorithmus zur Archiventfernung wird an entbehrlichen Fixture-Dateien getestet, nicht an einem nativ privilegierten APT-Cache. Der separat installierte Helper bleibt unverändert bei Version 0.31.3.

Aus ansible-toolbox/ auf einem autorisierten entbehrlichen Laborcontroller:

    playbookctl maintenance-check maintain/filesystem/apt-cache-cleanup lab01 \
        -i /absolute/private/hosts.yml --source-root . \
        --confirm-maintenance-check --format json

Erforderlich: geprüfter Checkout, passende root-eigene Controller-Richtlinie Schema 2, exakter aktiver Host in sasd_targets, korrekter gepinnter SSH-Schlüssel, passende Zielrichtlinie und separat abgenommene exakte Check-only-sudo-Regel. Kein Routinepolling: privilegierte Prüfungen halten vorübergehend native Paketmanager-Sperren. Keine Installation, Rechtegewährung oder Löschung.

Der Controller löst vor jedem Probe und nach letzter erfolgreicher Beobachtung das exakte Inventory-Ziel erneut auf und validiert die unveränderte Richtlinie erneut. Gemeinsames monotones Controller-Budget (Standard 120 Sekunden, 1..120). Native Subprozess- und entfernte Terminierungsgrenzen bleiben; Rundung einzelner Subprozessgrenzen kann nominales Budget geringfügig überschreiten. Stufen geordnet, keine Wiederholung. Fehler stoppt Kette. Unprivilegierte not_needed-Beobachtung überspringt weitere Prüfungen. Andernfalls liefert privilegierte Prüfung historischen Nachweis zu Richtlinie, Konto, installierter Helper-Version und nativen Sperren. Unabhängige gepinnte df-Beobachtung misst aktuell verfügbare Root-Bytes gegen kombinierte Richtlinie. Messwert unter Minimum ist für diese Baseline normaler Nachweis, kein Transportfehler. Liegt unabhängige Beobachtung oberhalb effektivem Trigger, keine Bereinigung nötig; widersprechen sich Beobachtungen über Bedarf, blockieren statt dispatch. Keine Beobachtung beweist zukünftigen Zustand.

Status planned / exit 0 / Entscheidung candidate_only bedeutet nur Bereitschaftsnachweis. not_needed ebenfalls exit 0; blocked/denied/error ungleich null. Ergebnisse enthalten Nachweise pro Stufe, effektive Beschränkungen sofern ermittelt, mutation_attempted=false, apply_enabled=false, approval_granted=false und verification_passed=null. Unabhängige Baseline behält eigene gemessene Bedingung, kein Recovery-Beweis. Keine persistente Autorisierung oder Sperrreservierung. Controller-seitiges Versuchsflag beweist keinen tatsächlichen SSH-Kontakt.

## Zukünftiger Abschlussvertrag

apt_workflow.completion validiert Bereinigungsbericht (Anzahlen, dreiwertiges changed, verfügbare Bytes vorher/nachher und konsistenter Status) zusammen mit unabhängigen gepinnten Messnachweisen. Wenn Apply dispatched wurde, Bericht aber fehlt, als None statt synthetischem No-change-Bericht darstellen. Ausreichende beobachtete Dateisystembedingung kann unbekannte Bereinigung nicht zu abgeschlossen hochstufen. Vertrag unterscheidet blocked, not_needed, no_improvement, insufficient_improvement, condition_verified und unknown. Unabhängiges condition_met und verifiziertes Operationsergebnis getrennt. Kein Kausalitätsnachweis. Abschlussfunktion internes Integrationsprimitiv; kein Remote-Mutationsaufruf in dieser Version. Alter Check-only-Helper importiert Bereinigungsmodul nicht. APPLY_ENABLED bleibt false.

## H05-Abnahmematrix für Codex/Betreiber

Exakten Commit, Controller-/Zielversionen, Modell/Dateisystem, geprüften Helper-SHA-256, Richtlinienhashes, genehmigten Laborumfang, erwartetes/beobachtetes Ergebnis, Exitstatus, Request-ID und pass/fail/not-run erfassen. Nachweise und Hostdetails außerhalb Git. Keine automatische Freigabe.

| Schranke | Test | Erwarteter Nachweis |
| --- | --- | --- |
| A01 | Debian-12-Wegwerf-VM, ext4 oder XFS, Konsole und Snapshot | Dokumentierte unabhängige Laboridentität |
| A02 | Controllerinstallation und Richtlinie, unabhängiger Zielschlüssel | Schema 2 gültig, falscher/fehlender/geänderter Schlüssel scheitert |
| A03 | Ziel-Helper und exakte sudo-Regel | Genehmigtes Konto erfolgreich, falsches Konto/Argument scheitert; keine breiteren Rechte |
| A04 | Abgelaufene Berechtigung, geänderte Richtlinie/Inventory | Stoppt vor nächster Beobachtung |
| A05 | Separater Cache/Bind-Mount, Symlink, unsicherer Eintrag | blocked; keine Löschung |
| A06 | Reale APT-/dpkg-Sperrkonkurrenz und nicht leeres partial | blocked; Sperrdateien erhalten |
| A07 | Genug Platz, unter/gleich Trigger, unterschiedliche Richtliniengrenzen | Korrekte Bereitschaft und effektive Grenzen |
| A08 | Gepinntes df nicht verfügbar oder fehlerhaft | Kein Bereitschaftserfolg |
| A09 | Ausreichende Root-Bedingung ohne Änderung | Nur Baseline-Nachweis, keine Recovery-Behauptung |
| A10 | Reale Fixture-Bereinigung und Abschlussvertrag | Am Ziel stoppen, lock/partial erhalten; unknown bleibt unknown |
| A11 | Geprüfte tatsächliche Apply-Integration | In 0.31.5 NICHT IMPLEMENTIERT; separate Code-/Reviewschranke |
| A12 | Native erfolgreiche/partielle/fehlgeschlagene Bereinigung und unabhängige Nachprüfung | NICHT AUSGEFÜHRT; benötigt A11 und explizite Laborgenehmigung |
| A13 | Installierten Paketzustand, Logs und fremde Daten vergleichen | Für natives Apply NICHT AUSGEFÜHRT |
| A14 | Anwendbare Schranken auf Debian 13 wiederholen | NICHT AUSGEFÜHRT |

CI-Fixture-Tests erfüllen reale SSH-, sudo-, Mount- oder native Paketmanager-Schranken nicht. Keine physische Root-Platte füllen oder Netzwerk-/Firewall-Einstellungen zur Vorfallsimulation ändern. Wegwerf-VM-Disk/Snapshot, passend begrenzte Cache-Fixtures und genehmigte Schwellenwerte verwenden. Exakte tatsächliche Apply-Anforderung/Rechtegrenze benötigt Review und Implementierung; nicht durch Editieren einer Freigabeschranke aktivieren. Nie unbeschränktes sudo oder allgemeine Python-Ausführung gewähren. Kein Produktivdeployment oder automatischer Retry.

H06-Scratch-Entwicklung kann nach historischer Planung parallel mit etablierten Bereitschafts-/Ergebnismustern laufen. H05 bleibt Implementierungskandidat, bis anwendbare A01–A14 geprüft und bestanden sind. Die aktuelle SCR-Roadmap hat Vorrang bei der Arbeitsreihenfolge.
