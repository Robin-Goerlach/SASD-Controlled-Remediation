# Zuständigkeit temporär mitgeführter Abhängigkeiten

Datum: 12.12.2026. Baseline `275bcde138668246026d1a852ab997e4b19453fd`. Das [Manifest](../extraction-manifest.json) enthält unverändert 342 Quelleinträge und deren Klassifikationen. Alle 82 temporär mitgeführten Dateien erhalten eine konkrete Zuständigkeitsgruppe und Ablösebegründung; kein Laufzeitcode und keine Klassifikation geändert.

| Gruppe | Dateien |
| --- | ---: |
| Historische CLI | 5 |
| Diagnosekatalog | 25 |
| Historischer Vertrag | 3 |
| Controller-Vertrag | 8 |
| Beobachtung und Verifikation | 26 |
| Inventory | 2 |
| Namensraum | 1 |
| Transport und Vertrauensgrenze | 11 |
| Kompatibilitätstest | 1 |

Ursprüngliche Toolbox bleibt kanonischer Eigentümer. Exakte Quellidentität bis zu einer ausdrücklich geprüften und regressionstesteten Ablösung bewahren. Allgemeines Inventory, Diagnosen, CLI-Katalog und eigenständige Playbooks sind keine SCR-Produktfunktionen. 24 Diagnose-YAMLs bleiben ausschließlich für den bestehenden Katalogvertrag; sieben Wartungs-YAMLs sind SCR-Forschungskandidaten mit gesperrter nativer Ausführung. Ausgeschlossene allgemeine Werkzeuge nicht zurückholen. SCR-CLI/Registry sowie enge Beobachtungs-/Transportgrenzen sind eigene Arbeitspakete, kein Anlass zur Neuentwicklung sämtlicher Upstream-Module.

## X04 — tatsächliche Verweigerungsnachweise

[CI 49015195755](https://github.com/Robin-Goerlach/SASD-Controlled-Remediation/actions/runs/49015195755) vollständig erfolgreich, beide Jobs. Tatsächliches nicht installiertes Helper-Skript und fünf Zipapps lokal unter ausdrücklich nicht privilegierter realer/effektiver UID mit isoliertem Python gebaut und geprüft. Alle 66 ungültigen Argumentfälle lieferten exakten blocked-Envelope und Exit 3; alle neun exakten Check-Argumentfälle erwartete Privilegverweigerung und Exit 7. Bool-/Null-Typen und fehlende Verifikation/Genehmigung/Änderung geprüft. Kein Ziel, sudo, gültiger privilegierter Check, Installation oder native Aktion. 339 Regressionstests und 31 Katalog-/YAML-Prüfungen ebenfalls bestanden. Damit ist die fehlende automatisierte Artefaktverweigerungsprüfung abgeschlossen; native Kompatibilität und Rechtekonfiguration erfordern weiterhin gesonderte Profilabnahme.

Eigentümer genehmigt Merge bei technischer Bereitschaft und anschließendes Löschen des Importbranches. Historie per Merge-Commit (nicht Squash) erhalten, Eltern-/Tree-Identität, main und dessen CI prüfen; Archiv niemals mergen oder löschen. Automatisches Löschen des Head-Branches war bei Prüfung deaktiviert; verbundene Schnittstelle bietet keine Branch-Löschaktion. Löschen nur als erfolgt melden, wenn verifiziert. Endgültige Manifestbereitschaft noch nicht behauptet: Restreview X03/X05/X06/X11 abschließen oder ausdrücklich späterer Profilabnahme zuordnen, ohne Sicherheitsgrenzen abzuschwächen.