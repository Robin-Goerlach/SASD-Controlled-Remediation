# SCR-Entwicklungsfahrplan und Übergaberegister

[Englisches Original](../ROADMAP.md)

Status: geprüfte experimentelle Entwicklungsbaseline; siehe [abschließendes technisches Review](DEVELOPMENT-BASELINE-REVIEW.md). Erster Merge benötigt grüne Kandidaten-CI; M3 beginnt nach verifiziertem Merge. Alle nativen Abnahmeschranken geschlossen. Roadmap ist geordneter Arbeitsplan, kein Kalender, Freigabeversprechen oder Implementierungsnachweis. Sie folgt [README](../../README.de.md), [Anforderungen](REQUIREMENTS.md), [Architektur](ARCHITECTURE.md) und [Extraktionsplan](../EXTRACTION-PLAN.md). Exakte Nachweise und Anforderungs-IDs statt Prozentfortschritt verwenden.

## 1. Aktueller Stand

| Tatsache | Status |
| --- | --- |
| Neues Repository und ursprüngliche MIT-Lizenz | Vorhanden |
| Englische Produkt-README | Vorhanden |
| Grundlagendokumente | M0 vorbereitet; Maintainerreview ausstehend |
| Upstream-Quelle | 0.36.5 bei cfbd2274ced3f23b44df0934cb0fc9e0363080d2 |
| Upstream-Umfangsentscheidung | aaf377e019269fb50cc4716478d80d42eef205bc |
| Upstream-CI | Beide Quell-/Umfangscommits 6/6 bestanden |
| Tatsächlicher SCR-Import, Paket und unabhängige CI | 230 Quelldateien verifiziert; erste CI 2/2 Jobs bestanden |
| Tatsächliche Zielabnahme | Nicht durchgeführt |
| Native Änderung und Produktivfreigabe | Nicht verfügbar |
| Nächste konkrete Arbeit | CI des ersten Merge-Kandidaten prüfen; dann lokaler H05 Bookworm Check-only-Vertrag M3 |

Quelle enthält sieben Wartungskandidaten; kein natives Apply freigegeben. Quell-CI ist weder SCR-CI noch Laborabnahmenachweis. Quelle erhalten und gewöhnliche Playbook-Entwicklung unabhängig fortführen lassen.

## 2. Entwicklungsdisziplin

Kleinen realen Ablauf gegenüber weiteren simulierten Szenarien bevorzugen. Keine abstrakten Schnittstellen oder Provider ohne konkreten Meilensteinbedarf. Implementierung, CI, Zielabnahme und Freigabe trennen. Status: not started, in progress, implemented-unverified, CI passed, target accepted, release approved, blocked, deferred. Meilenstein erst bei Nachweis aller anwendbaren Abschlusskriterien abschließen; Blocker wird nicht still zu erledigt. Dokumentationsmeilenstein erfordert keinen vorgetäuschten Code.

Erster Änderungskandidat H05 APT-Downloadcache oder exakter synthetischer H14-Dienst, nicht beide parallel. Auswahl nach M2-Abhängigkeits-, nativer Semantik-, Labor- und Risikoprüfung. Bei Dienstwahl gemeinsame H14-/Aktivierungs-Sperr-/Versuchsintegration Voraussetzung jeder Änderung, keine optionale spätere Bereinigung. M5 stabilisiert gemeinsame Verträge für weitere Profile. Ohne genehmigtes Labor bleiben M3/M4 blockiert; sichere Dokumentation und unprivilegierte Regression möglich.

## 3. Meilensteine und Arbeitspakete

### M0 — Projektgrundlagen

| ID | Ergebnis | Abschlussnachweis |
| --- | --- | --- |
| M0.1 | Repository, README, MIT-Lizenz | Exakte Dateien und Quell-/Lizenzreferenzen geprüft |
| M0.2 | Sechs Grundlagendokumente und verlinkte Lesereihenfolge | Dokumentübergreifende Konsistenz, expliziter Umfang und offene Entscheidungen |
| M0.3 | Maintainerreview | Umfang, Roadmap und Sicherheitsprozess geprüft; Entscheidungen dokumentiert |

Kein Quellimport, Paketrelease, native Aktion oder Laboraufbau.

### M1 — Extraktionsanalyse

| ID | Ergebnis | Anforderungen / Abschlussnachweis |
| --- | --- | --- |
| M1.1 | Fixierte Quelle, Tree und Lizenz verifizieren | NFR-03, SEC-05; vollständiges Pfad-/Modus-/Hashinventar |
| M1.2 | Statische/dynamische Imports, Zuständigkeit und Laufzeit-/Testgraph | NFR-03/06; alle relevanten Dateien/Symbole klassifizieren |
| M1.3 | Helper-/Fixture-/Katalogvertrag und historische Schranken | SEC-02/07; exakte Bundles, Artefaktidentitäten und Abhängigkeiten |
| M1.4 | Maschinenlesbares Manifest, Risiko-/Lizenzreview, Layoutvorschlag | SEC-05, NFR-03; offene Blocker und X01–X12-Plan |
| M1.5 | Eigentümerreview der Manifestrevision | Explizit akzeptierter Umfang und Closure; keine offenen erforderlichen Import-/Sicherheitsprobleme |

Verfahren in EXTRACTION-PLAN.md. M1 nur Analyse. Kein Import vor M1.5-Review (vorläufige Übernahme separat autorisierte Ausnahme gemäß AGENTS). Vorgesehener Branch feature/import-remediation-baseline.

### M2 — Reproduzierbarer Import

| ID | Ergebnis | Anforderungen / Abschlussnachweis |
| --- | --- | --- |
| M2.1 | Selektiver Quellsnapshot und ursprüngliche Hinweise | NFR-03, SEC-05; genehmigtes Manifest, Herkunft, Hashes/Modi |
| M2.2 | Minimale Kompatibilitätsanpassungen und Paketierung | NFR-03/04/06; isolierter Import/Installation; Abhängigkeits-/Einstiegspunktinventar |
| M2.3 | Relevante Quellregression und deterministische Artefaktprüfungen | SEC-02/07; X02–X08, tatsächliche Tests/Skips und Abweichungen |
| M2.4 | Unabhängige CI und Dokumentation | SEC-05, NFR-09; X09–X12, dokumentierte unveränderte Quelle |
| M2.5 | Review von Importbericht und Bereitschaft | Alle anwendbaren X-Prüfungen bestanden oder explizit blockiert; keine geschwächte Schranke; Eigentümerreview vor Main-Merge |

PROVENANCE.md, IMPORT-REPORT.md und tatsächliche CI-Nachweise liefern. Codeimport autorisiert keine Helper-Installation. Alte CLI und direkte Playbook-Nutzbarkeit erhalten; gemeinsame temporäre Abhängigkeiten mit Zuständigkeit und Ablöseplan.

### M3 — Lesendes MVP (Bookworm)

| ID | Ergebnis | Anforderungen / Abschlussnachweis |
| --- | --- | --- |
| M3.1 | Erstes Szenario und exaktes Kompatibilitätsprofil wählen | FR-08, SC-05 oder SC-14; tatsächlicher Provider, Voraussetzungen und Risikoreview |
| M3.2 | Versionierter lesender Request/Result und lokale Preview | FR-01/03/04/18; strikte Eingaben, kein Dispatch aus Preview |
| M3.3 | Zielidentität und unabhängige Controller-/Zielrichtlinie | FR-02/05/06, SEC-01/03; falscher Schlüssel/Konto/Richtlinie als Negativfälle |
| M3.4 | Reproduzierbare Check-only-Helper-Paketierung und Betreiberleitfaden | SEC-02/07, NFR-04/08; exaktes Artefakt, Argumente, Rechte, Erhalt bei Deinstallation |
| M3.5 | Genehmigte Wegwerf-VM und realer Check-only-Ablauf | FR-04/08, NFR-01/02/05; reales SSH, delegierte Rechte, begrenzte Beobachtung, dokumentierte Seiteneffekte |
| M3.6 | Lesender Abnahmedatensatz | NFR-09; positive und negative reale Fälle, Freigabeschranken verweigern Änderung weiterhin |

Kein allgemeines Interpreter-sudo oder Produktivinstallation. Check-only-Sperren/native Metadaten-Seiteneffekte vor Labornutzung bestätigen. Kein Remote-Erfolg nur aus lokalen Tests. Ungeeigneten Kandidaten begründen und nach Review anderen wählen, statt Rechte auszuweiten.

### M4 — Erste kontrollierte Operation

| ID | Ergebnis | Anforderungen / Abschlussnachweis |
| --- | --- | --- |
| M4.1 | Exaktes Operationsprofil und unabhängiges Review | FR-07/08/13, SEC-04/06, anwendbare SC; erlaubter/geschützter Umfang, Aufbewahrung/Absicht, native Seiteneffekte |
| M4.2 | Natives Sperr- und administratives Koordinationsprotokoll | FR-09/12, SEC-06; native Akteurtests, Sperrreihenfolge und Autoritätsrevalidierung |
| M4.3 | Dauerhaftes Reserve-/Dispatch-/Abschluss- und Unsicherheitsmodell | FR-10/11/15/16/17, NFR-07; Fehler, unterbrochene Schreibvorgänge, Neustart und verbrauchtes Budget |
| M4.4 | Unabhängige Nachprüfung und explizite Abschlussbuchung | FR-14/15/16/18; Umfang, Identität, unerfüllte und unbekannte Fälle |
| M4.5 | Geprüfte vertrauenswürdige native Paketierung und äußere Frist | FR-13, SEC-02/03/07, NFR-01; exaktes Artefakt/Einstieg, genehmigte Zielrechte, keine beliebige Ausführung |
| M4.6 | Explizit autorisierte Wegwerf-VM-Änderung und Fehlerabnahme | Anwendbare FR/SEC/NFR/SC; erwartetes/beobachtetes Vorher/Nachher, Negativfälle, Recovery, keine unautorisierten Seiteneffekte |
| M4.7 | Profilspezifische Freigabeentscheidung | Maintainer prüft Nachweise, Restrisiko, Installation/Rollback/Upgrade und Umfang; keine pauschale Produktivfreigabe |

Nativer Adapterentwurf oder interne Simulation ist keine abgenommene Operation. Änderung braucht separat autorisierten Laborumfang und geprüfte Implementierung; kein Flag zum Umgehen von deny-Schranken setzen. Alle anderen Szenarien blockiert. Kein automatischer Produktivrollout.

### M5 — Gemeinsame Wiederherstellungsverträge

| ID | Ergebnis | Abschlussnachweis |
| --- | --- | --- |
| M5.1 | Stabile Operations-, Richtlinien-, Nachweis- und Ergebnisverträge | FR-19; Kompatibilitätstests und dokumentierte Schnittstellenentscheidungen |
| M5.2 | Gemeinsame Dienstoperationsintegration und administratives Sperrenprotokoll | SC-14/SC-SA, FR-07/09/11/12; kein Legacy-Fallback, szenarioübergreifende Versuche und Widerrufstests |
| M5.3 | Expliziter Betreiber-Recovery- und Zustandsentwicklungsentwurf | FR-16/17, NFR-07; No-refund-Semantik, Migration, Rollback und Stromausfallverhalten prüfen |
| M5.4 | Temporäre Abhängigkeitsduplikation durch geprüfte Grenze abbauen | NFR-06; kanonischer Eigentümer, keine Rückabhängigkeit; Paritätstests |
| M5.5 | Weiteres Profilreview | Jeweils ein Profil; alle anwendbaren M4-Schranken wiederholen |

Bei H14 als M4-Kandidat anwendbaren M5.2-Teil vor M4.6 abschließen; M5 verschiebt keine Sicherheitsvoraussetzung. Kein Resetmechanismus oder allgemeine Retry-Richtlinie durch Beschreibung autorisiert.

### M6 — Szenario- und Plattformausbau

| ID | Ergebnis | Abschlussnachweis |
| --- | --- | --- |
| M6.1 | Debian-13-Regression | Exakter Provider/Interpreter, reale Check-only- und anwendbare abgenommene Operationstests |
| M6.2 | H06 Producer-/Workspace-Abnahme | SC-06; tatsächlicher kooperierender Producer und Ausschluss externer Bereinigung |
| M6.3 | H15 Log-Reopen-Abnahme | SC-15; exakte Fixture, Halter-/Nachweisreview, native Operation und Fehlerabnahme |
| M6.4 | DNF-Kandidat | SC-RD; tatsächliche Version, effektive Konfiguration, native Sperren, Paket-/Schutzbereich |
| M6.5 | Zypper-Kandidat | SC-RZ; tatsächliches libzypp, Vorrang, Aufbewahrung, Layout und native Sperren |
| M6.6 | ARM/Pi und Ressourcenbeschränkungen | NFR-10; tatsächliche unterstützte Hardware und gemessenes Ressourcenprofil |
| M6.7 | Weitere reale Anwendungsfälle | Bedarf belegt, expliziter Umfang und vollständige M4-Schranke je Profil |

Rocky 8/9/10 und Leap 15.6/16.0 sind übernommene Validierungskandidaten, keine Supportzusage; Herstellerlebenszyklus vor Test/Übernahme prüfen. Nicht unterstützte native Kombinationen blockiert. Dateisystem nicht ändern, Sicherheit nicht deaktivieren, Produktivkonfiguration nicht anpassen, nur um Laborannahme zu erfüllen.

### M7 — Externe Integration

| ID | Ergebnis | Abschlussnachweis |
| --- | --- | --- |
| M7.1 | Versionierter externer Request-/Result-Adapter | FR-20; keine Aufrufer-Rechteausweitung oder Rohbefehle |
| M7.2 | Ansible-/Diagnose-Integrationskompatibilität | Alte Toolbox unabhängig; fixierte geprüfte Schnittstellen, keine doppelte Zuständigkeit |
| M7.3 | Externe Monitoring-Demonstration | Externe Planung; exakt autorisierte Einzelzielanforderung, Unsicherheit und manuelle Eskalation erhalten |
| M7.4 | Dokumentation und unterstützte Profilmatrix | Reproduzierbare Einrichtung; Freigabe- und Supportumfang explizit |

Kein ständig laufender Monitoring-Agent, Flottenorchestrator, Event-Router oder Scheduler erforderlich. Erweiterung braucht neue eigentümergenehmigte Umfangsentscheidung.

## 4. Übernommenes Szenariofreigaberegister

Alle Zeilen Quellprototypen auf Feature-Branch; keine native Operation freigegeben. Detaillierte Originalfreigabedokumente, Abnahmematrizen und eingefrorene Artefakte im geprüften Import erhalten. Register verhindert Verlust bekannter offener Arbeit.

| Szenario | Quelldokumentation | Bekannte offene Schranke |
| --- | --- | --- |
| H05 APT | APT-WORKFLOW-ACCEPTANCE, APT-CLEANUP-CANDIDATE | Reales Bookworm SSH/sudo, native Sperre/Umfang, vertrauenswürdige Paketierung und Apply-Integration, unabhängiges Ergebnis; Offline-Aufbewahrungsreview |
| H06 Scratch | SCRATCH-WORKFLOW-ACCEPTANCE, SCRATCH-PRODUCER-API | Tatsächlicher kooperierender Producer, Ausschluss externer Bereinigung, native Abnahme, Apply-Integration |
| H14 ausgefallener Dienst | SERVICE-RECOVERY-RELEASE-GATE, SERVICE-OPERATION-BOUNDARY | Reales systemd/SSH/Rechtenachweis, effektiver Manager/Graph, Vorfallabsicht, vertrauenswürdige native Paketierung, gemeinsame Sperr-/Versuchsgrenze, Frist, Absturz/Nebenläufigkeit und Funktionsabnahme |
| H15 gelöschtes offenes Log | DELETED-OPEN-LOG-RELEASE-GATE | Reale Fixture/proc-Sichtbarkeit, Nachweiseinstufung, natives Reopen und versuchsgebundene Integration, äußere Frist und Absturz/Nebenläufigkeit |
| DNF | RPM-CACHE-RELEASE-GATE, DNF-CACHE-CONFIGURATION | Wirksame native Root-/CLI-/Repo-Einstellungen und unterstützte DNF-Version, tatsächliche Sperrdauer, paketbezogene Effekte, Schutzbereich, reale Rocky-Abnahme |
| Zypper | RPM-CACHE-RELEASE-GATE, ZYPPER-CACHE-CONFIGURATION | Tatsächliches libzypp/Konfigurationsvorrang, Repo/Aufbewahrung, native Sperren, abgenommenes Cache-/RPM-DB-/Dateisystemlayout, reale Leap-Abnahme |
| Inaktiver Dienst | SERVICE-ACTIVATION-INTENT, SERVICE-ACTIVATION-GRAPH, SERVICE-OPERATION-POSTCHECK | Tatsächliche systemd-Ausgabe/Bedingungen, gemeinsame Sperrsemantik, vollständige gemeinsame Integration und unabhängige VM-Nachprüfung |

H14-Legacy-Probelauf und Check-only-Artefakt setzen neue persistente Dienstreservierung oder Sperre nicht durch. Nicht als Fallback exponieren; beide zukünftigen Startpfade müssen gemeinsame Grenze betreten. H15-, RPM- und Dienstbuchung getrennte Domänen. RPM-Markerbeobachtung ist kein nativer Erwerb. Ausgewählte Graphen sind keine vollständige systemd-Transaktionssimulation. Check-only-Helper-Versionen beim Import nicht versehentlich ändern. Keine aktuelle Produktivoperation, allgemeiner Providersupport oder kontinuierliche Verfügbarkeitsverifikation ableiten.

## 5. Abnahmecheckliste und Testmatrix

[REQUIREMENTS](REQUIREMENTS.md)-IDs, X01–X12 im Extraktionsplan und Quellszenariomatrizen verwenden. Je abgenommenem Profil tatsächliche Nachweise am richtigen Meilenstein erfassen.

| ID | Szenarioübergreifender Test | Erwartetes Ergebnis |
| --- | --- | --- |
| T01 | Ungültiges Ziel, ID, Schema, Parameter, Hostkey | Vor unautorisiertem Dispatch verweigert |
| T02 | Fehlende/abgelaufene/geänderte Berechtigung, Sperre oder Identität | Verweigert; keine stille Freigabe |
| T03 | Manipulierter Helper, falsches Konto/Argument, unsicherer Pfad/Modus | Verweigert, kein Privileg-Fallback |
| T04 | Nicht unterstütztes OS/Provider/Konfiguration/Layout oder fehlende Voraussetzung | unknown/blocked, keine breitere Operation |
| T05 | Timeout, übergroße/fehlerhafte Ausgabe oder widersprüchlicher Status | unknown oder dokumentierter Fehler, kein falscher Erfolg |
| T06 | Konkurrierender nativer Akteur/kooperative Sperre | Korrekte native/Koordinationsablehnung; keine angenommene Sperre |
| T07 | Alte Baseline, Neustart, Uhr-/Ressourcenidentitätsänderung | Verweigert oder unknown; Reservierung erhalten |
| T08 | Teilschreiben, voller Datenträger, fsync-Fehler, Unterbrechung/Stromausfall | Kein automatischer Retry/Refund; unklarer Zustand erhalten |
| T09 | Widerruf oder Kandidatenwechsel nach Reservierung | Keine weitere unautorisierte Aktion; konservativ buchen |
| T10 | Exakte autorisierte Operation und ausgewählte Nachbedingung | Nur dokumentierter Umfang ändert sich; unabhängige Nachweise |
| T11 | Unerfüllte Funktion/Speicherplatz, unvollständiges/fehlendes Ergebnis, geschützte Änderung | Keine positive Verifikation oder Kausalbehauptung |
| T12 | Legacy-Historie, Strategiewechsel, doppelte Anforderung | Kein Zusatzbudget oder Legacy-Bypass |
| T13 | Installation/Upgrade/Deinstallation und Rollback | Nachweise/Zustand erhalten; korrektes Artefakt/Rechte |
| T14 | Originaltoolbox-Kompatibilität und externer Aufrufermissbrauch | Direkte Playbooks unabhängig; Aufrufer kann keine Autorität gewähren |

T10 native Änderung und andere reale Zieltests erfordern explizit genehmigtes Labor und Operation; Standard-CI nur synthetisch. Bis beobachtet als nicht ausgeführt markieren. Exakte erwartete/beobachtete Bedingungen, relevante Logs oder private Nachweisreferenzen, Versionen, Umgebung und Reviewer erfassen. Bei Fehlern tatsächliches Ergebnis und Recovery-Schritte dokumentieren, kein Bestehen erzwingen.

## 6. Entscheidungsregister (offen bis Review)

| ID | Entscheidung | Erforderlich bis |
| --- | --- | --- |
| D01 | Exakter Manifestumfang und kanonische Zuständigkeit gemeinsamer Module | M1.5 |
| D02 | Snapshot vs. gefilterte Historie; sensible Inhalte und Hinweise | M1.5 |
| D03 | Paket-/Namespace-/CLI-Namen, Version und Abhängigkeitsuntergrenze | M2.2 |
| D04 | Helper-Byteparität und Kompatibilitätsrichtlinie | M2.3 |
| D05 | H05 vs H14 erster Ablauf und reale Laborverfügbarkeit | M3.1 |
| D06 | Versionierte Request-/Result-API und Kompatibilität | M3.2/M5.1 |
| D07 | Vertrauenswürdige Bereitstellung, exakte Rechte; Artefaktauthentizitätsmodell | M3.4/M4.5 |
| D08 | Native Sperren, Sperraktualisierungsprotokoll und externe Akteurskoordination | M4.2, vor relevantem Dispatch |
| D09 | Zustandsrecovery/-migration, verbrauchtes Budget und Rollback | M4.3/M5.3 |
| D10 | Äußere Frist und unklare entfernte/native Terminierung | M4.5 |
| D11 | Profilspezifische Freigabekriterien, Plattform und Restrisiko | M4.7/M6 |
| D12 | Langfristiger Ersatz gemeinsamer Abhängigkeiten und Integration | M5.4/M7 |
| D13 | Privater Sicherheitsmeldekanal und Offenlegungsprozess | Vor Betriebsfreigabe |

Je Entscheidung Datum, Status, Alternativen, Auswahl, Grund, betroffene Anforderungen, Kompatibilitäts-/Sicherheitsfolgen und Reviewnachweis erfassen. Keine implizite Entscheidung durch Beispiel.

## 7. Übergabevorlage

Am Ende jedes Arbeitspakets bereinigten Statusdatensatz ergänzen/aktualisieren. Ein anderer Agent oder Mensch muss ohne Chatverlauf fortsetzen können. Die englischen Feldnamen sind als Vorlage beibehalten:

~~~text
Milestone / work package:
Repository, branch, exact HEAD:
Pinned source and manifest revision:
Owner-approved scope:
Changed files / requirement IDs:
Decisions resolved (IDs, reason, evidence):
Tests actually run (commands, versions, pass/fail/skip):
CI URLs / observed status:
Actual lab evidence level and authorization (private reference only):
Open blockers / risks / NOT RUN cases:
Unchanged release gates:
Next exact task and required inputs:
~~~

Für Abnahme zusätzlich Operations-/Profilversion, OS/Kernel, Architektur, Python/nativer Provider, Helper-Digest, erwartete/beobachtete Ergebnisse, private Nachweisreferenz, Reviewdatum und Reviewer. Keine Geheimnisse, Hostdetails oder privaten Rohdaten in Git.

## 8. Anweisung für nächste Sitzung

[DEVELOPMENT-BASELINE-REVIEW](DEVELOPMENT-BASELINE-REVIEW.md) lesen, PR #1 und main verifizieren. M3 erst nach verifiziertem erstem Merge. H05 als ersten Check-only-Kandidaten wählen; expliziten lokalen Request/Result und Preview mit vorhandener Validierung entwickeln, kein neues Framework. Keine native Operation oder Zielkontakt. Frühere Importinkremente unten sind historische Nachweise.

## 12.12.2026 — Inkrement der Importvalidierung

Siehe [HELPER-IMPORT-CLOSURE.md](HELPER-IMPORT-CLOSURE.md) für beobachtete grüne CI und zusätzliche Standalone-Helper-/Wheel-Ressourcenprüfungen. Bei diesem Inkrement blieb PR #1 Entwurf bis verbleibendes Manifestreview einschließlich Symbol-/Dynamik-/nativer Ressourcenabdeckung, ausgeschlossener Testabdeckung, X05/X06 und X11. Eigentümer wünscht ersten Merge; Wunsch ist kein Nachweis bestandener offener technischer Prüfungen. Keine native Freigabe oder Zielkontakt. Historische Archivquellbäume bleiben eingefroren.

## Historischer Importprüfstand

Siehe [IMPORT-READINESS-REVIEW.md](IMPORT-READINESS-REVIEW.md) für aktualisierte CI mit 339 Tests, wiederhergestellte Preview-/Installationsverträge, explizite Symbolprüfung, Ressourcen-/Inhaltsinventar und verbleibende X01–X12-Prüfungen. Bei diesem historischen Review war das Manifest noch vorgeschlagen; abschließendes Entwicklungsbaseline-Review ersetzt diesen Status.

## M3.1/M3.2 — erstes lokales H05-Inkrement

PR #1 gemergt als `b1a3979549074fbd6df889c1f9753dc13943a986`; [main-CI 49016642881](https://github.com/Robin-Goerlach/SASD-Controlled-Remediation/actions/runs/49016642881) bestanden. Archiv unverändert. Erster Kandidat H05 Bookworm, ausschließlich lokale Vorschau; siehe [M3-H05-LOCAL-PREVIEW](M3-H05-LOCAL-PREVIEW.md). Neuer Branch feature/m3-h05-local-preview. FR-01/03/04/18 initialer versionierter Request/Result implementiert, keine Richtlinien-/Ziel-/native Genehmigung. CI des Inkrements beobachten. Reale M3-Zielabnahme und alle M4-Schranken offen.

## M3.3 — lokale Controller-Richtlinieneignung

[Lokale Preview-CI 49017063750](https://github.com/Robin-Goerlach/SASD-Controlled-Remediation/actions/runs/49017063750) bestanden (345 Tests). Expliziter lokaler Richtlinienmodus, exakte beantragte/administrative Schwellen, Revalidierung und acht Positiv-/Negativtestmethoden ergänzt. Siehe [M3-H05-LOCAL-POLICY](M3-H05-LOCAL-POLICY.md). Kein Zielrichtlinien-/Identitätsnachweis oder Dispatch; reale Zielabnahme gesperrt. Neue CI beobachten.

## M3.3 — lokale Transportvorbereitung mit Pinning

CI 49018582672 mit 353 Tests und installiertem Richtlinienvertrag bestanden. Explizite lokale Transportvorbereitung nutzt vorhandenen Builder, prüft Einzelzielkonfiguration, entfernt temporäre Dateien vor erneuter Richtlinienprüfung; siehe [M3-H05-TRANSPORT-PREVIEW](M3-H05-TRANSPORT-PREVIEW.md). Reale Zielidentität und Zielrichtlinie unverifiziert. Neue CI beobachten.

## M3.3 — Offline-H05-Berichtsprüfung

CI 49023460311 mit 360 Regressionen und installierter Transportvorschau bestanden. Interne Offline-Zielbericht-/separate Baseline-Prüfung mit vorhandenen Decodern ohne Übernahme von Live-Vertrauensflags ergänzt; siehe [M3-H05-OFFLINE-EVIDENCE](M3-H05-OFFLINE-EVIDENCE.md). Keine neue CLI oder native Ausführung; reale Zielrichtlinien-/Identitätsabnahme NICHT AUSGEFÜHRT. Neue CI beobachten.

## M3.2/M3.3 — strikter lokaler Ergebnisvertrag

CI 49024284756 mit 367 Regressionen und installierter Offline-H05-Berichtsprüfung bestanden. Strikter lokaler v1-Decoder, CLI-Ausgabeprüfung, expliziter 15-Zustandsvertrag, fehlende Ausgabe verweigert; siehe [M3-LOCAL-RESULT-CONTRACT](M3-LOCAL-RESULT-CONTRACT.md). Reale Zielabnahme bleibt gesperrt; neue CI beobachten. Nächste Arbeit M3.4 exaktes Bookworm-Profil und Betreiberübergabe.

## M3.4 — H05-Bookworm-Laborprüfarchiv

CI 49024733622 mit 374 Regressionstests und installiertem Ergebnisvertrag bestanden. Deterministisches unprivilegiertes Prüfarchiv, vorgeschlagenes amd64/ext4-Profil, Artefakt-/Autoritätsgrenzen und Betreiberabnahmeübergabe ergänzt; siehe [M3-H05-BOOKWORM-LAB](M3-H05-BOOKWORM-LAB.md). Keine reale Installation, Laborzielprüfung, native Prüfung oder Release. Neue CI beobachten.

## M3.4 — einheitlicher lokaler SCR-Einstieg

CI 49028940204 bestanden. Ein neuer Entwicklungskonsoleneinstieg scr, vier rein lokale Unterbefehle, exakte Wheel-Metadaten und installierter Befehls-/Deinstallationstest; siehe [M3-SCR-CLI](M3-SCR-CLI.md). Null-Entry-Point-Baseline nur für scr abgelöst. Neue CI beobachten; keine Zielabnahme. Nächste Arbeit lokale Voraussetzungenprüfung.

## M3.4 — lokale Voraussetzungenprüfung

CI 49029531602 mit 388 Regressionstests und installierter CLI bestanden. scr doctor mit optionaler H05-Ressourcen-/fester Richtlinienprüfung ohne Programmstart oder Zielbereitschaftsbehauptung ergänzt; siehe [M3-SCR-DOCTOR](M3-SCR-DOCTOR.md). Neue CI beobachten; danach Branch konsolidieren und prüfen.

## M3.4 — Review lokaler Kandidat

CI 49081999977 mit 394 Regressionen und installiertem Doctor bestanden. 12-Commit-Differenz zu main geprüft, README abgeglichen, rekursive/Metadatenfehler abgesichert und Negativtests ergänzt. Siehe [M3-LOCAL-CANDIDATE-REVIEW](M3-LOCAL-CANDIDATE-REVIEW.md). Neue CI vor Eigentümerfreigabe zum Merge prüfen; native Laborgates offen.

## M3.5.1 — interner Laborkontext

PR #2 als 4b1950bc403bb8930d3555e86564c07e59aa1a6f gemergt (exakter Kandidatendateibaum); Kandidaten-CI 49087007439 mit 396 Regressionen bestanden. Neuer Branch feature/m3-h05-lab-check. Explizite Ziel-/Check-only-Bestätigung, begrenzter Timeout, privater revalidierter lokaler Kontext ohne Workflow-Dispatch; siehe [M3-H05-LAB-CONTEXT](M3-H05-LAB-CONTEXT.md). Neue CI beobachten; reale VM/native Abnahme offen.
