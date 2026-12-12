# Historische SCR-Vollständigkeitsprüfung — Upstream 0.30 bis 0.36.5

[Englisches Original](../HISTORY-REVIEW-0.30.md)

Datum: 2026-12-12. M1.2 / M1.4 / M2.3; NFR-03, NFR-06, SEC-05. Der Eigentümer bat um historische Vollständigkeitsprüfung und Sicherung fehlender relevanter Arbeit zur Vermeidung von Doppelentwicklungen. Keine endgültige M1.5-/M2.5-Genehmigung.

## Nachweise und Grenzen

- Der [Tree vor 0.30](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/tree/3a70eff1cd7e1da69f56f2c1f5f1d73254248162/ansible-toolbox) ist unmittelbarer Vorgänger des ersten [0.30.0-Richtliniencommits](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/commit/86721ab8169a9ae0f7d6f45225a341bf4cb71fab); letzterer deklariert 0.30.0 im Paketinitializer.
- [Eingefroren 0.36.5](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/tree/cfbd2274ced3f23b44df0934cb0fc9e0363080d2/ansible-toolbox) und [Umfangsreset-HEAD](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/commit/aaf377e019269fb50cc4716478d80d42eef205bc) mit [SCR vor Audit](https://github.com/Robin-Goerlach/SASD-Controlled-Remediation/commit/949da3b214f671dfd9a5f93b50741c8ab19e9d2c) verglichen. GitHub Compare meldet 45 Commits und 163 geänderte Pfade; unabhängiger Treevergleich stimmt überein. Alle 46 rekursiven Trees (Vorgänger plus 45 Commits) ungekürzt. Kein dort sichtbarer Dateipfad fehlt im eingefrorenen Quellbaum. Historische Zwischenrevisionen einzelner Dateien nicht alle repliziert; Upstream-Git bleibt dafür kanonisch.
- 158 von 163 Pfaden bereits byte- und modusidentisch an normalen SCR-Pfaden. Fünf Ausnahmen byteidentisch als nicht ausführbare Referenzkopien gesichert. Sieben spätere Umfangsreset-Dokumentationsänderungen ebenso. Alle 15 neuen Referenzblobs vor Verschieben des SCR-Branches mit ursprünglichen Git-Blob-IDs verglichen. Historischer Shelltest absichtlich nicht ausführbar gespeichert; Originalmodus dokumentiert.
- Vorherige [SCR-CI 48997490612](https://github.com/Robin-Goerlach/SASD-Controlled-Remediation/actions/runs/48997490612) erfolgreich einschließlich Helper-Parität und beider Jobs. Lauf vor diesem Dokumentationsinkrement.
- Maschinenlesbare Pfaddatensätze, exakte Commitliste und Referenzherkunft: [history-review-0.30.json](../history-review-0.30.json). Ergänzt vorläufiges Extraktionsmanifest, ändert es nicht.

## Fünf Ausnahmen und Entscheidungen

| Originaldatei | Warum erhalten | SCR-Behandlung |
| --- | --- | --- |
| README.md | Historische Operations-/CLI-Verträge und 0.36.5-Abgrenzungsvorschlag | Originalreferenz; SCR-README nicht überschreiben |
| docs/PLAYBOOK-DEVELOPMENT.md | Szenariozuordnung, früherer Entwurf und Schranken | Originalreferenz |
| docs/PRODUCT-BOUNDARY-PROPOSAL.md | Begründung und offene Extraktionsentscheidungen | Originalreferenz, durch spätere Umfangsentscheidung ersetzt |
| pyproject.toml | Ursprüngliche 26 CLI-Werkzeuge, Aliase, Paketierungs-/Abhängigkeitsvertrag | Originalreferenz; Upstream-Console-Scripts nicht installieren |
| src/sasd_admin/tool_catalog.py | 21 hinzugefügte/2 entfernte Zeilen seit Vorgänger: Richtlinien-/Checkmetadaten, Host-/Inventory-Anforderungen, temporäre Sperrseiteneffekte und playbook-precheck-v1-Ergebnisvertrag | Originalreferenz; kein duplizierter aktiver Katalog |

Letzte Ausnahme ist substanzieller wiederverwendbarer Code, nicht nur Dokumentation. Importiert vollständige Upstream-CLI-Registry einschließlich fehlender diskctl, systemctl_tools, pkgctl, backupctl, secctl, hwctl, vmctl, containerctl, dhcpctl, webctl und cgroupctl. Blindes Installieren würde allgemeine Toolbox in SCR ziehen. Exakte Metadaten und parsergetriebenen Entwurf bei Auswahl SCR-spezifischer Befehlsschnittstelle wiederverwenden; keinen zweiten allgemeinen Werkzeugkatalog erstellen oder exponieren. Vor Anpassung erhaltene playbookctl/playbook_catalog prüfen. Alte Metadaten sind kein erschöpfender Autorisierungs- oder aktueller Bereitschaftsvertrag.

## Zusätzlich erhaltenes Testwissen

Historische tests/test_preview.py (201 Diagnose-/Verifikationsoperationen, gemockte Ausführung/Netzwerk), tests/test_sasdctl.py (Katalogcoverage und deklarierte Parameterverträge) und tests/check_install.sh (Upstream-Installation/Einstiege) liegen wortgetreu unter [reference/upstream-0.36.5](../reference/upstream-0.36.5). Drei Dateien sind älter als Prüfzeitraum und nicht Teil der 163 Pfade. Absichtlich NICHT als SCR-Tests entdeckt oder ausgeführt: sie erwarten vollständige Upstream-CLI-Suite. Anwendbare Assertions für erhaltene Module und SCR-Paketierung später fokussiert extrahieren, Coverage-Unterschiede erfassen. Vorhandensein nicht als Ausführung behaupten.

## Verbleibende Grenzen

Aktives vorläufiges 230-Dateien-Manifest, Laufzeitmodule, Fixtures, CI-Konfiguration, Paket und native Schranken durch Audit unverändert. Historische Referenzen mit .txt, keine aktiven Einstiegspunkte oder Testpfade. Kein Eingriff in Quelle oder main. Einfache Secret-Musterprüfung ohne Treffer in Referenzen; kein vollständiges Datenschutz-/Drittanbieteraudit. Kein Zielkontakt, Helper-Aufruf, Rechteänderung oder native Abnahme. Keine Behauptung, semantisches Verhalten aller 45 Commits oder transitive dynamische/Ressourcenclosure geprüft zu haben. X03/X05/X06/X11 und Eigentümerreview offen; erhaltene Tests und Helper-Parität müssen weiter bestehen. Upstream bleibt maßgeblich für allgemeine Diagnosen und eigenständig aufrufbare Playbooks.

Vor jeder Funktionsimplementierung bestehende SCR-Quellen/Tests, danach Audit und ursprüngliches Extraktionsmanifest, danach historische Referenz oder fixierte Upstream-Quelle durchsuchen. Anwendbare Implementierungen anpassen/wiederverwenden, nicht neu schreiben. Kanonischen Eigentümer explizit halten und bewusste Abweichungen dokumentieren.
