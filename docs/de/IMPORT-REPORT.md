# Bericht zum vorläufigen Import

[Englisches Original](../IMPORT-REPORT.md)

Status: vorläufiger M1/M2-Snapshot auf `feature/import-remediation-baseline`; der Eigentümer genehmigte den vorläufigen Transfer, nicht Main-Merge oder native Aktion. Historischer Quellstand 0.36.5 unverändert. Quellidentischer Snapshot-Commit: `85f6cc7dd923f9dc6890c29cfc2139ef3f2cc124`.

## Verifizierte Quellübernahme

230 Quelldateien stimmen in Git-Blob-ID und Dateimodus mit dem fixierten Original überein. [extraction-manifest.json](../extraction-manifest.json) erfasst alle 342 Quellpfade einschließlich ausgeschlossener Dateien. Vorläufiges Inventar, kein vollständig geprüftes Abhängigkeits-/Zuständigkeitsmanifest.

| Klassifikation | Dateien |
| --- | ---: |
| extract – extrahieren | 148 |
| temporary-vendored-dependency – temporär mitgeführte Abhängigkeit | 82 |
| reference-only – nur Referenz | 7 |
| stay – verbleibt | 105 |

57 Kerndateien einschließlich historischer Paketinitialisierung. Weitere 33 Quellmodule sind fixierte Kompatibilitätsbestandteile (Transport, Inventory, Verifikation, Probes, Callbacks und Controller). Alle sieben Wartungs-YAMLs, 24 Diagnose-Kompatibilitäts-YAMLs und vollständiger Katalog bleiben für übernommene exakte Katalog-/Review-Tests erhalten. Keine zweite kanonische Playbook-Bibliothek. Diagnosesammlung nicht von SCR aus entwickeln oder veröffentlichen; Originalquelle ist zuständig.

Übernahme umfasst 42 ursprüngliche Unit-Testdateien, zwei Syntax-/Katalogtestskripte, 41 historische technische Dokumente, zehn Labordateien, sechs Beispiele, drei Skriptwrapper, zwei Manpages, ein Ergebnisschema und Beispielinventory. Quell-README, AGENTS, allgemeine Diagnosen, CLI-Paketierung und Root-Serverinfrastruktur sind keine importierten Produktkomponenten. Allgemeine Preview-Tests upstream umfassen 201 Befehle; gezielte Coverage erhaltener Vorschauen prüfen. Ursprüngliches check_install.sh erwartet alle 26 Einstiegspunkte und eignet sich nicht für SCR-Paketierung.

## Kompatibilität und Status

- Originalblob- und Modusidentität anhand Git-Trees verifiziert. Laufzeitquelle, Helper-Versionen und Fixture-Bytes unverändert.
- Relative und ausgewählte dynamische Importprüfung identifizierten enthaltene Kompatibilitätsmodule. Vollständige AST-/Symbol- und Nicht-Python-Ressourcenclosure offen; CI kann fehlende Abhängigkeiten zeigen.
- Einfache Secret-Musterprüfung kopierter Texte ist kein vollständiges Datenschutz-/Drittanbieterlizenzaudit. MIT-Hinweis identisch mit SCR LICENSE.
- Neue reine Entwicklungspaketierung verwendet vorläufig 0.1.0.dev0. Importierter Namensraum sasd_admin meldet weiter upstream 0.36.5; nicht neben alter Toolbox in derselben Umgebung installieren. Keine Console Scripts registriert.
- Unabhängige CI für übernommene Tests, Katalog-/YAML-Syntax und isolierten Wheel-Build, Installation, Import, Deinstallation. Kein reales Ziel, sudo-Installation oder native Änderung. Erste CI am Commit a245da9756cc0d6d3ca6b357231f94097d568367: beide Jobs erfolgreich, 337 unittest-Fälle OK (keine Skips gemeldet), Katalog 31 und YAML-Syntax bestanden; Wheel-Build, isolierte Installation/Import/Deinstallation bestanden. [Lauf 48985281752](https://github.com/Robin-Goerlach/SASD-Controlled-Remediation/actions/runs/48985281752). Fixierte Upstream-Actions warnten über Node.js-20-Abkündigung; Runner nutzte Node.js 24. Updates separat prüfen.
- X01 Dateiidentität beobachtet; X02 erhaltene Regression, X07 Katalog/Syntax, X08 isolierte Paketierung, X09 erste unabhängige CI positiv. Vollständige Closure/Artefaktparität und Review X03–X06 offen; X10 Quelle durch Transfer nicht beschrieben; X11 vollständige Prüfung offen; X12 native Schranken durch identische Quellen erhalten und übernommene Negativtests bestanden. Native Schranken geschlossen. Keine Laborabnahme.

## Nächste Arbeit (ursprünglicher Berichtsstand)

Manifestklassifikationen prüfen, dynamische/Symbol- und Ressourcenabhängigkeiten schließen, CI auswerten, nur Extraktionsdefekte in separaten Commits korrigieren. Deterministische Helper-Artefakte mit fixierter Quelle und exakt geprüften Builder-Eingaben vergleichen. Lizenz-/Datenschutzprüfung und Kompatibilitätstests vor Eigentümerreview abschließen. Keine Quelllöschung, neuen Recovery-Funktionen oder automatischer Merge. Ursprünglicher Ansible-Backlog unabhängig.

Zusätzliche Baseline-Integritäts-/Importprüfung tests/check_import.py in CI; erstes Ergebnis bestanden. Prüft Git-Blob-Hashes und Modi ohne Laufzeitimports sowie AST-Modulnamen einschließlich funktionslokaler Imports. Keine vollständige dynamische/Symbol-/Ressourcenanalyse.

## 2026-12-12 — M1.3 / M2.3 Artefaktparität

- Git-Trees erneut gelesen: SCR a1de99376e645e78400ea01b9264db5b2fe1b2f0, Quelle cfbd2274ced3f23b44df0934cb0fc9e0363080d2, Umfangs-HEAD aaf377e019269fb50cc4716478d80d42eef205bc. Alle 342 Manifestpfade und 230 importierten Blob-IDs/Modi stimmen überein; keine fehlenden Pfade. MIT-Blob ba0b0474209e8a8011d77515ae7cd125a9dba344 identisch. Upstream-Änderungen gegenüber fixierter Quelle sieben Dokumentationsdateien.
- Vorherige [CI 48985595083](https://github.com/Robin-Goerlach/SASD-Controlled-Remediation/actions/runs/48985595083) erfolgreich einschließlich expliziter Importprüfung. Nachweis vor neuem Paritätsskript.
- tests/check_helper_parity.py ergänzt (X04, NFR-03/06, SEC-02/07). Baut fünf fixe Zipapp-Profile jeweils zweimal aus verifiziertem SCR-Quellsnapshot und aktuellem Checkout mit frischen isolierten Interpretern. Prüft unabhängig Memberliste, eingefrorene Initialisierungs-/Einstiegsbytes, Quellmember-Inhalte, ZIP-Metadaten und Byteparität. H05-Standalone direkt verglichen. Nur SHA256-Ausgabe. DNF/Zypper teilen RPM-Bundle. CI lädt Historie für fixierten Snapshot, keinen externen beweglichen Branch.
- Lokale Syntaxkompilierung und drei synthetische Archivprüfungen (gültig, zusätzlicher Member, geänderter Member) bestanden laut ursprünglichem Bericht. Lokaler GitHub-Klon wegen fehlender DNS-/Netzwerkverfügbarkeit nicht möglich. Vollständige Parität und Regression des Inkrements aus neuer CI ablesen; beim ursprünglichen Commit noch nicht beobachtet. Snapshot-Parität, kein separat ausgeführter Upstream-Build oder Nachweis der Artefaktauthentizität, Laufzeitclosure, nativen Kompatibilität oder deny-only-Argumentsemantik. Negativtests weiter erforderlich.
- Keine importierten Quellen oder Schranken geändert. Keine Helper-Einstiege, Zielkontakte, sudo, Installationen, Änderungen oder Main-Merges. Keine Entscheidungen im Namen des Eigentümers genehmigt. X03 dynamische/Ressourcenclosure, X04 verbleibende Kompatibilität, X05/X06 Vertragscoverage, X11 detaillierte Lizenz-/Datenschutzprüfung und M1.5/M2.5 Eigentümerreview offen. Nächste Arbeit: CI prüfen, Standalone-Helper-Imports und erhaltene Ressourcenpfade vergleichen, ausgeschlossene Regressionen und verbleibende Defekte dokumentieren.

## 2026-12-12 — Historische Vollständigkeit

Helper-Paritäts-CI 48997490612 erfolgreich. Unabhängiger Vergleich mit unmittelbarem Vorgänger von 0.30 und allen 45 folgenden Commit-Trees: 163 geänderte Quellpfade, kein historischer Pfad im eingefrorenen Tree verloren. 158 bereits exakte aktive Kopien; fünf Ausnahmen, sieben Umfangsreset-Dokumente und drei ältere Testreferenzen als byteidentische nicht ausführbare Referenzen gesichert (15 insgesamt). [Historischer Bericht](../HISTORY-REVIEW-0.30.md) und [Pfadnachweise](../history-review-0.30.json). Keine Änderung am aktiven Manifest, kein Nachweis semantischer Closure, keine Laufzeitänderung oder native Berechtigung. Verbleibende Abhängigkeits-/Ressourcen- und Vertragscoverage prüfen, dann an Eigentümerschranke stoppen.
