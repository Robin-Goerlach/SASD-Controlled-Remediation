# Extraktionsplan — Quellerhaltung und kontrollierter Import

[Englisches Original](../EXTRACTION-PLAN.md)

Status: vom Eigentümer autorisierte vorläufige Quellübernahme auf dem Importbranch. Siehe [Importbericht](IMPORT-REPORT.md) und [extraction-manifest.json](../extraction-manifest.json). 230-Dateien-Snapshot und erste unabhängige CI verifiziert; vollständiges Symbol-/Abhängigkeitsreview und endgültige Manifestfreigabe offen. Ursprüngliches Verfahren unten bleibt endgültige Reviewschranke; vorläufiger Transfer ist keine Genehmigung nativer Ausführung, Main-Merge oder Quelländerung. [AGENTS](AGENTS.md), [Architektur](ARCHITECTURE.md), [Anforderungen](REQUIREMENTS.md) und [Roadmap](ROADMAP.md) lesen.

## 1. Unveränderliche Quellreferenzen

| Gegenstand | Dokumentierter Wert |
| --- | --- |
| Quellrepository | https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server |
| Historischer Entwicklungsbranch | feature/ansible-operations-toolbox |
| Implementierungscommit | cfbd2274ced3f23b44df0934cb0fc9e0363080d2 |
| Quellversion | 0.36.5 (keine SCR-Version) |
| Teilbaum | ansible-toolbox/ |
| Umfangsentscheidung des Eigentümers | aaf377e019269fb50cc4716478d80d42eef205bc |
| Beobachtete Quell-CI | 6/6 für beide Commits erfolgreich |
| Ziel | https://github.com/Robin-Goerlach/SASD-Controlled-Remediation |
| Vorgeschlagener Importbranch | feature/import-remediation-baseline |
| Lizenz | MIT, ursprüngliches Copyright und Hinweise erhalten |

Fixierten Implementierungscommit für Code und historische Artefakte verwenden. Umfangsentscheidung für spätere Eigentümeranweisungen. Keinen beweglichen Branch als Importquelle. Am fixierten Implementierungscommit enthält der Git-Tree 342 versionierte Blobs unter ansible-toolbox/ (Quelle, Dokumente, Skripte, YAML, Tests). Analysemenge, keine Importanzahl. Root-LICENSE und relevante CI-Dateien liegen außerhalb des Teilbaums und erfordern Review. Altes Projekt bleibt lesend.

SCR wurde als öffentliches Repository mit ursprünglicher MIT-Lizenz und Projekt-README initialisiert. Keine Annahme privater Sichtbarkeit. Jede vorgesehene Ergänzung und erreichbar werdende Historie vor Veröffentlichung prüfen.

## 2. Zuständigkeit und Klassifikation

Altes Projekt bleibt kanonisch zuständig für Inventory, unabhängige Diagnose-/Verifikationsbefehle, Standalone-Ansible-Playbooks und Serverprovisionierung. SCR verantwortet kontrollierte Störungsbehebung, Szenariorichtlinien, administrative Sperren, begrenzte privilegierte Helper, Versuchsbuchung, geprüfte Operationskoordination und unabhängige Szenarionachbedingungen.

| Klassifikation | Bedeutung |
| --- | --- |
| stay | Altes Projekt bleibt zuständig; nicht nach SCR kopiert. |
| extract | Remediation-Quelle und erforderliche Assets mit Herkunft übertragen. |
| shared-interface | Explizite stabile Schnittstelle zu unabhängig verantworteter Komponente, keine doppelte Implementierung. |
| temporary-vendored-dependency | Minimal notwendige fixierte Kopie zur Parität; Eigentümer, Lizenz, Ablösepfad und Reviewfrist/Meilenstein dokumentieren. |
| reference-only | Historische Planung/Dokumentation über unveränderlichen Commit verlinkt; kein Codeimport. |
| unresolved | Gemischte Zuständigkeit, Kompatibilitäts-, Sicherheits-, Lizenz- oder Abhängigkeitsfrage; blockiert betroffene Closure-Freigabe. |

Keine Kategorie autorisiert automatisch Import. Gemischte Module können Symbolanalyse erfordern. Kein Wildcard-Dateiname oder Versions-/Datumsgrenzwert als endgültige Klassifikation. Alter Code bleibt auch nach Import erhalten; Quelllöschung, Branchumschreiben oder Stilllegung separate Eigentümerentscheidung. Keine Abhängigkeit gewöhnlicher alter Playbooks von SCR, keine zwei aktiven kanonischen Implementierungen.

## 3. Vorläufiges Datei- und Abhängigkeitsinventar

Tabelle beruht auf beobachtetem Quelltree und Dokumentation; Suchwurzeln, keine erschöpfende Closure. Pfade relativ zu ansible-toolbox/, sofern nicht angegeben.

| Gruppe | Kandidatenwurzeln | Erforderliche Prüfung |
| --- | --- | --- |
| Richtlinie und Zielvertrauen | src/sasd_admin/maintenance_policy.py, apt_target.py, host_pin.py, service_target.py | Gemeinsame Vertrauens-/Uhr-/Kontoprimitive von Szenariorichtlinie und Inventory-Integration trennen. |
| H05 APT | apt_cleanup.py, apt_postcheck.py, apt_preflight.py, apt_privileged.py, apt_workflow.py, apt_target.py | Tatsächlicher Bundle-Builder und eingebettete Eingaben, native Sperren, archivbegrenzte Löschfixture, Schnittmenge der Controller-/Zielschwellen. |
| H06 Scratch | scratch_bundle.py, scratch_cleanup.py, scratch_producer.py, scratch_target.py, scratch_workflow.py | Producer-API und tmpfiles-Beispiel, Workspace-Sperre, Fixture-Bereinigung, APT-Vertrauensabhängigkeit. |
| H14 ausgefallener Dienst | service_recovery.py, service_model.py, service_target.py, service_helper.py, service_bundle.py, service_privileged.py, service_apply.py, service_workflow.py, service_lab_gate.py, service_lab_review.py, service_native_review.py, service_graph.py, service_graph_review.py, service_endpoint.py, service_postcheck.py | Native deny-Schranke, exakte Fixture-Bytes, Legacy-Buchung, Graphgrenzen, HTTP-/Prozessnachweise. |
| Inaktiver und gemeinsamer Dienst | service_activation.py, service_activation_target.py, service_activation_helper.py, service_activation_bundle.py, service_activation_privileged.py, service_activation_review.py, service_operation.py, service_operation_postcheck.py | Pflichtsperre, H14-Berechtigungsschnitt, gemeinsames flock, Legacy-Historien-Schranke, neue Invocation-Verifikation; noch keine gemeinsame native Integration. |
| H15 Log-Reopen | log_reopen.py, log_reopen_probe.py, log_reopen_helper.py, log_reopen_bundle.py, log_reopen_privileged.py, log_reopen_holders.py, log_reopen_strategy.py, log_reopen_attempt.py, log_reopen_postcheck.py, log_reopen_integration.py | Exakte synthetische Fixture, deny-Schranke Signalstrategie, Haltergrenzen, Nachweisaufbewahrung, nur interner Callback. |
| RPM | rpm_cache_target.py, rpm_cache_preflight.py, rpm_cache_privileged.py, rpm_cache_helper.py, rpm_cache_bundle.py, rpm_cache_strategy.py, rpm_cache_attempt.py, rpm_cache_postcheck.py, rpm_cache_integration.py, rpm_lock_evidence.py | DNF/Zypper-Verhalten, geschützte Metadaten, ausgewählte Sperrhinweise vs. tatsächliche native Sperre, gemeinsames Providerbudget. |
| Gemeinsame Buchung | one_shot_ledger.py | H15/RPM/gemeinsamer Dienst; Speichersemantik und Schemawrapper erhalten. |
| Gemischter Controller/Transport | playbookctl.py, remote.py, playbook_catalog.py, playbook_review.py, playbook_runner.py, inventory.py, cli_common.py, preview.py, callbacks/ | Statische/dynamische Imports, exakte Registry, Ausgabe, Pinning, Richtlinienrevalidierung; keine gesamte CLI duplizieren. |
| Verifikation und Diagnosen | verifyctl.py, http_probe.py, relevante TLS-/Probe-/CLI-Abhängigkeiten | Minimale unabhängige Checks behalten; allgemeine Befehle bleiben alte Toolbox. |
| Paketmetadaten | pyproject.toml, src/sasd_admin/__init__.py, bin/, man/, completions/ | Tatsächliche Einstiegspunkte, Paketdaten, eingefrorene Helper-Init-Bytes; kein Massenimport allgemeiner CLI-Namen. |
| Registry und Verträge | catalog.json, schemas/single-host-v1.schema.json, relevante maintain YAML, inventory.example.yml | Erforderliche IDs/Hashes und exakte Verträge erhalten; gewöhnliche Playbooks bleiben Quelle. |
| Tests | tests/test_apt_*, test_scratch_*, test_service_*, test_log_reopen*, test_rpm_cache_*, test_dnf_cache_configuration.py, test_zypp_cache_configuration.py, test_maintenance_policy.py, test_host_pin.py, test_remote.py, test_playbookctl.py, test_verifyctl.py, check_catalog.py, check_install.sh, check.sh, lab_smoke.py | Tatsächliche Imports, gemeinsame Fixtures, harte Pfade/Anzahlen, Testhelper und Negativfälle; restliche Tests auf indirekte Coverage prüfen. |
| Laborassets | lab/h14/, lab/h15/, lab/rpm-cache/, lab/service-activation/ | Exakte Fixture-Bytes/-Modi, deny-by-default-Beispiele, Abnahmematrizen; kein realer Zustand. |
| Richtlinien-/Workspace-Beispiele | examples/apt-target-policy.example.json, maintenance-policy.example.json, scratch-target-policy.example.json, service-recovery-target-policy.example.json, sasd-remediation.tmpfiles.conf | Inerte/deny-only-Inhalte bestätigen und manuelle Vorbereitung dokumentieren; nie automatisch installieren. |
| CI und Lizenz | Root LICENSE, .github/workflows/inventory-cli.yml, ansible-toolbox.yml, test.yml | Tatsächliche Jobs, Abhängigkeiten, Rechte und quellweite Kopplung prüfen; nur relevante Checks für unabhängige CI anpassen. |

Weitere Dateien können erforderlich sein: transitive Imports, Helper-Archiveinstiege, Paketressourcen, native Befehlsdaten, über Path referenzierte Fixtures, dynamisch geladene Callbacks, installierte Skripte und Tests mit Testimports. Tatsächlichen Code prüfen, nicht nur Tabelle. Quellspezifische Tests und Dokumentation auch bei bewusst ausgeschlossenen öffentlichen Einstiegen erhalten oder Grund und gleichwertige Coverage dokumentieren.

### Dokumentation ausdrücklich erhalten oder referenzieren

- APT-CACHE-MAINTENANCE, APT-TARGET-HELPER, APT-DELEGATED-CHECK, APT-CLEANUP-CANDIDATE, APT-WORKFLOW-ACCEPTANCE.
- SCRATCH-MAINTENANCE, SCRATCH-PRODUCER-API, SCRATCH-WORKFLOW-ACCEPTANCE.
- SERVICE-RECOVERY, SERVICE-RECOVERY-TARGET, SERVICE-RECOVERY-HELPER, SERVICE-RECOVERY-MANAGER-REVIEW, SERVICE-RECOVERY-GRAPH, SERVICE-RECOVERY-POSTCHECK, SERVICE-RECOVERY-LAB, SERVICE-RECOVERY-RELEASE-GATE.
- SERVICE-ACTIVATION, SERVICE-ACTIVATION-INTENT, SERVICE-ACTIVATION-GRAPH, SERVICE-OPERATION-BOUNDARY, SERVICE-OPERATION-POSTCHECK.
- DELETED-OPEN-LOG und HELPER, HOLDERS, REOPEN, POSTCHECK, RELEASE-GATE.
- RPM-CACHE-MAINTENANCE, DNF-CACHE-CONFIGURATION, ZYPPER-CACHE-CONFIGURATION, RPM-CACHE-LOCKS, RPM-CACHE-POSTCHECK, RPM-CACHE-RELEASE-GATE.
- MAINTENANCE-POLICY, MAINTENANCE-SSH-TRUST, EXECUTOR-HARDENING, RESULT-CONTRACT, LAB-ACCEPTANCE, PLAYBOOKCTL, DEVELOPMENT-STATUS.

Alle Namen sind Markdown-Dateien im fixierten Quell-docs/. Jede Datei und relative Links prüfen. Historischen Status und alte Befehlsbeispiele als Herkunft bewahren, in SCR historisch kennzeichnen. Keinen alten gesperrten Befehl als neu unterstützte Schnittstelle darstellen. Vollständige G/H-Hitlisten fehlen im fixierten Teilbaum und sind für definierte Remediation-Szenarien nicht nötig. Fehlende Zuordnungen nicht erfinden.

## 4. M1-Analyseverfahren

Separaten unprivilegierten Worktree/Klon verwenden. Vor Quellbefehl Inhalte und Seiteneffekte prüfen; niemals Serverprovisionierungseinstiege oder codex-start gegen Host ausführen. Lesender Klon/Fetch und Git-Objektinspektion reichen für erste Analyse. Quell-SHA, Ziel-HEAD und sauberen Arbeitsbaum verifizieren. Befehls-/Werkzeugversionen und fehlenden Zugriff dokumentieren.

1. Vollständigen fixierten Teilbaum mit Pfad, Modus, Blob-ID, Typ und Größe auflisten. Relevante Root-Dateien/Referenzen prüfen. Symlinks, Submodule, Binärdateien, Archive, ausführbare Skripte prüfen; unbekannten Dateisystemlinks nicht folgen.
2. Statischen Python-Import-/Symbolgraph erstellen, einschließlich Imports in Funktionen und optionalen Imports. Dynamische Imports, Paketmetadaten, Laufzeitressourcensuche, Umgebungsannahmen, Subprozess-argv, Callbacks und installierte Pfade prüfen.
3. Test-/Fixture-Graph erstellen. Testimports, eingebettete Bytes/Modi, feste Ausgabeformate, erwartete Registryanzahlen und CLI-Aufrufpfade verfolgen. Bestandene Teilmenge darf Fehler ausgeschlossener Abhängigkeiten nicht verdecken.
4. Exakte Modulliste, eingefrorene Version und Init-Inhalte, Interpreterflags, Archivmetadaten, erwarteten Digest, Installationsort und Schema jedes Helper-Bundles identifizieren. Byteidentität beim Import prüfen. Kein Helper als root.
5. Szenariodokumente und Schranken inventarisieren, Anforderungen/Roadmap-IDs zuordnen. Daten-/Konfigurationsassets als inert, privat, sensibel oder ausführbar klassifizieren.
6. Zuständigkeit/Klassifikation je relevantem Pfad und Symbolen gemischter Dateien festlegen. Grund für Auslassung dokumentieren. Abhängigkeiten lösen oder Blocker kennzeichnen. Alte/neue Zuständigkeit vergleichen und Rückabhängigkeit vermeiden.
7. Copyright, Drittanbieterhinweise und Abhängigkeiten prüfen, einschließlich historischer Kopien bei Historienimport. Auf Geheimnisse, private Hosts, reale Richtlinien/Zustand und Rohbeweise prüfen; keine verdächtigen sensiblen Bytes in öffentlichen Berichten.
8. Manifest, Abhängigkeits-/Zuständigkeitsbericht, Ziel-Layout, Kompatibilitätsmatrix und offene Fragen erstellen. Nur Analyse auf vereinbartem Importbranch committen. Zum Review stoppen.

## 5. Manifest-Ergebnis und Format

M1 erzeugt docs/extraction-manifest.json und Reviewübersicht. Kein Platzhalter mit behaupteter Closure. Vorgeschlagenes Schema ist Dokumentationsvertrag; formales JSON-Schema optional bis Formatreview.

| Feld | Erforderliche Information |
| --- | --- |
| schema_version | Manifestformat, zunächst vorgeschlagen 1 |
| source | Repository-URL, exakter Commit und Teilbaum; separate Umfangs-SHA |
| destination | Repository, vorgeschlagener Importbranch und Analysebasis-SHA |
| analysis | Datum, Werkzeuge, Methode, untersuchte Dateianzahl, Grenzen |
| entries | Dateidatensätze mit nachstehenden Feldern |
| unresolved | Blocker, betroffene Einträge, erforderliche Entscheidung und Nachweise |
| review | proposed/reviewed/rejected, Reviewer und geprüfter Manifestcommit; keine erfundene Genehmigung |

Je Eintrag Quellpfad/-commit, Git-Blob-ID und/oder SHA-256 der Quellbytes, Git-Modus, Klassifikation, Symbolaufteilung falls nötig, Grund, Abhängigkeiten (Pfad/Symbol und Art), Tests/Fixtures/Dokumente, Zielpfad oder null, kanonischen Eigentümer, Lizenz-/Hinweiseinstufung, Status Prüfung sensibler Inhalte, Kompatibilitätsbeschränkungen, Anforderungs-/Schranken-IDs dokumentieren. Bei temporärer Mitführung fixierte Herkunft, Grund, Ablösevertrag und Meilenstein; bei unresolved Blocker. Bei transformierter Datei Quell- und spätere Zielhashes, Transformationsgrund und Testnachweis im Importbericht.

Manifestreview muss erforderliche Closure jeder Übernahme, Begründung relevanter Ausschlüsse, keine unbekannte Lizenz-/Vertraulichkeitsfrage oder offene erforderliche Abhängigkeit und vorhandenen Test-/Artefaktparitätsplan nachweisen. Menschlicher Maintainer prüft exakte Manifestrevision vor M2. Selbstdeklarierter Review-Boolean ist keine Genehmigung.

## 6. Historien- und Importstrategie

Empfohlen: selektiver Snapshotimport aus fixiertem Commit mit Dateiprovenienz und Originalhistorie im alten Repository. Gefilterter Historientransfer nur nach Review aller erreichbaren Objekte auf Umfang, Lizenz, sensible Inhalte und mit Nutzenbegründung. Kein Spiegeln oder Push unbeteiligter Quellhistorie an öffentliches Ziel.

M2 beginnt nach Genehmigung geprüftes Manifest (vorläufige Übernahme separat autorisierte Ausnahme). Beide Refs erneut prüfen. Genehmigte Quellbytes/-modi zuerst importieren, relative Pfade soweit nötig bewahren. Lizenzhinweise erhalten. Separate Commits für minimale Paket-/Pfadanpassung, CI und Dokumentation. Import nicht mit Verhaltensänderung oder breiter Umbenennung kombinieren. Kein automatischer Main-Merge, keine Quellschreibvorgänge oder Quellbereinigung.

Isolierte Entwicklungsumgebung und tatsächliche Controller-Closure prüfen (Quellpaket setuptools >=61, Python >=3.9, PyYAML >=6,<7; Quell-CI zusätzlich ansible-core >=2.19,<2.22 mit Python 3.12). Endgültige Paketierung kann nach Review abweichen. Nicht aus Metadaten jede Python-Version als kompatibel behaupten. Rocky-8-Interpretergrenzen, DNF4/DNF5, natives libzypp und ARM-Annahmen an späterer passender Schranke prüfen, nicht Import ausweiten.

Helper-Bytes einfrieren: Versionskonstanten, Modulreihenfolge, Archivmetadaten, Paket-Init, exakte Fixtures und Befehls-/Argumentschemata erhalten. Nicht erhältliche Byteparität als Blocker der Artefaktaustauschbarkeit dokumentieren. Neue Artefaktidentität unabhängig abnehmen. In M2 keinen installierten Helper ersetzen oder sudo gewähren.

## 7. Kompatibilitäts- und Testmatrix

| ID | Erforderlicher Baseline-/Zielnachweis |
| --- | --- |
| X01 | Exakter Quellcommit, Tree-Inventar, Quell-/Zielhashes und Modi, geprüfte Manifestabdeckung |
| X02 | Relevante Upstream-Unit-Tests isoliert; beobachtetes Bestehen/Fehlschlag/Skip und Quell-CI-Vergleich dokumentieren |
| X03 | Transitive statische/dynamische Imports und Standalone-Helper-Bundle-Closure |
| X04 | Wiederholte unabhängige Builds, erwarteter Digest/Version, Archivmember und deny-only-Argumente |
| X05 | Erhaltene Controller-/Zielrichtlinienschemata, exakte IDs, Konto/Pinning und Berichtdecoder-Kompatibilität |
| X06 | One-shot- und Legacy-Zustandsformate, Sperren, Uhren, Teildatensätze, kein Reset/Refund |
| X07 | Exakte Fixture-Bytes/-Modi, erhaltene YAML-/Katalog-IDs/-Hashes wo verwendet, kein neuer Apply-Pfad |
| X08 | Isolierter Wheel-/Install-/Uninstall-Vorgang, minimale Einstiege, keine Kollision mit installierter Originaltoolbox |
| X09 | Unabhängige CI mit temporären synthetischen Fixtures, minimalen Rechten, fixierten geprüften Actions, keine Zielgeheimnisse |
| X10 | Altes Repository durch SCR-Import unverändert; direkte lesende Playbooks und bestehende CLI-Verträge nicht von SCR abhängig |
| X11 | Quell-/Ziellizenz und Hinweise, Inhalts-/Historienscan, Datenschutz öffentlicher Ausgabe |
| X12 | Alle übernommenen Freigabeschranken geschlossen; reale VM-Fälle beim Import explizit nicht ausgeführt |

Upstream Inventory-CLI-Workflow nutzt Python 3.12 und `unittest discover -s ansible-toolbox/tests -p 'test_*.py'`, danach Installation und Bash-Completion-Checks. Upstream-Ansible-Syntaxworkflow führt tests/check.sh im angegebenen Ansible-Bereich aus. Beobachtete Upstream-Befehle, keine endgültigen SCR-Befehle. test.yml und referenzierte Skripte auf unbeteiligte Root-Infrastrukturtests prüfen; anwendbare Coverage statt gesamtem Root-Job erhalten. Parität nicht aus Upstream-CI-Zahl 6/6 ableiten.

Bei Testabhängigkeit von ausgeschlossenen allgemeinen Toolboxmodulen minimalen Kompatibilitätsbestandteil übernehmen, Test mit gleichwertigen Assertions anpassen oder als externen Kompatibilitätstest behalten. Grund dokumentieren. Keine still verworfenen Sicherheitsregressionen.

## 8. Erforderliche Ergebnisse und Stopppunkte

M1:
- geprüfter Kandidaten-/Zuständigkeits- und Abhängigkeitsgraphbericht;
- docs/extraction-manifest.json mit vollständigen Klassifikationen und Hashes;
- vorgeschlagenes Import-/Paketlayout und X01–X12-Testplan;
- offenes Entscheidungsregister und geprüfter Manifestcommit.

M2:
- genehmigte importierte Quelle und relevante Tests/Fixtures/Dokumente;
- docs/PROVENANCE.md (Quell-SHA, Zuordnung, Hashes, Hinweise, Änderungen);
- docs/IMPORT-REPORT.md (tatsächliche Anzahlen, Testbefehle, Ergebnisse, Skips, Abweichungen, Artefakt-Digests, offene Schranken, Zielcommit);
- minimale Paketierung und unabhängige CI;
- aktualisierter README-Status, Roadmap und nächste Übergabe.

Stoppen, wenn Quell-SHA nicht verfügbar, Manifest nicht genehmigt, erforderliche Abhängigkeit nicht auflösbar, private Inhalte/Lizenz unklar, Helper-Parität unerwartet verändert, relevante Tests regressieren oder Schranke geschwächt. Verifizierbares dokumentieren; keinen alternativen privilegierten Pfad improvisieren. Kein Labordeployment oder native Aktion in M1/M2. Nach Import nur genehmigte lesende M3-Arbeit.

## 9. Einsatzbereite Codex-Übergabe

Ursprünglicher M1-Prompt als historisches Verfahren. Nächste Sitzung vorläufiges Manifest prüfen/vervollständigen statt Transfer wiederholen; zuerst IMPORT-REPORT.md.

> Ausschließlich in Robin-Goerlach/SASD-Controlled-Remediation arbeiten. AGENTS.md und alle sechs Grundlagendokumente lesen. Nur M1 ausführen mit fixiertem Upstream-Commit cfbd2274ced3f23b44df0934cb0fc9e0363080d2 und Umfangsentscheidung aaf377e019269fb50cc4716478d80d42eef205bc. Tatsächlichen Git-Tree, Imports (auch dynamisch), Paketierung, Fixtures, Bundles, Testabhängigkeiten, Dokumente und CI prüfen. Tatsächliches Datei-/Symbolmanifest, Zuständigkeitskarte, Closure und X01–X12-Plan erzeugen. Quelle lesend und deny-Schranken erhalten. Analyse auf feature/import-remediation-baseline committen; zum Maintainerreview stoppen. Kein Quelltransfer, root, Zielzugriff oder neue Funktionen. Tatsächliche Nachweise und offene Abhängigkeiten berichten.

Nach Manifestreview M2-Prompt:

> Nur geprüfte Manifestrevision in genehmigten Entwicklungsbranch importieren. Quellbytes, Modi, Lizenz, Herkunft, Helper-Verträge und Freigabeschranken bewahren; Import und Anpassungen trennen. Relevante isolierte Tests und X01–X12-Prüfungen ausführen. Tatsächliche Ergebnisse, Abweichungen und Blocker in PROVENANCE.md und IMPORT-REPORT.md dokumentieren. Keine Quelländerung, realer Host, Rechteprovisionierung, native Änderung, Freigabe oder automatischer Main-Merge.

Dies sind begrenzte Arbeitsprompts, keine pauschale Autorisierung späterer Laborausführung. Ursprünglicher Ansible-Backlog läuft unabhängig im Quellprojekt.
