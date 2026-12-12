# SCR-Softwarearchitektur

[Englisches Original](../ARCHITECTURE.md)

Status: Zielarchitektur und Übersicht der übernommenen Baseline, keine implementierte SCR-Laufzeit. Normative Anforderungen stehen in [REQUIREMENTS](REQUIREMENTS.md), der [Extraktionsplan](../EXTRACTION-PLAN.md) regelt den Import, [SECURITY](SECURITY.md) die Bedrohungsgrenzen. Architekturvorschläge dürfen nach Abhängigkeitsanalyse revidiert werden, aber übernommene Freigabeschranken nicht schwächen.

## 1. Systemkontext und Verantwortlichkeiten

SCR überführt eine Anforderung für bekannte Korrektur in einen ausdrücklich begrenzten, beobachteten und dokumentierten Versuch. Es entscheidet nicht, welche Störungen eine Aktion verdienen, verwaltet kein Inventory, provisioniert keine Server und ersetzt weder Ansible noch Monitoring. Mensch oder externer Aufrufer wählt die Anforderung; unabhängige administrative Autorität begrenzt sie. Das OS bleibt maßgeblich für native Operationssemantik.

~~~mermaid
flowchart LR
    MON[Monitoring oder Betreiber] --> REQ[Typisierte Anforderung]
    INV[Externes Inventory und Diagnosen] --> C
    REQ --> C[Controller]
    CP[Controller-Richtlinie] --> C
    C --> TR[Authentifizierter Transport]
    TR --> U[Unprivilegierte Beobachtung]
    TR --> H[Fester delegierter Helper]
    TP[Zielberechtigung und Sperre] --> H
    H --> S[Zieloperationskoordinator]
    S --> L[Lokale Sperre und dauerhafte Datensätze]
    S --> N[Freigegebener nativer Adapter]
    N --> OS[Linux-Ressource]
    OS --> V[Unabhängige Verifikation]
    V --> S
    S --> R[Begrenztes Ergebnis]
    U --> R
    R --> C
    C --> MON
~~~

Pfeile sind Daten-/Kontrollabhängigkeiten, keine existierenden Remote-APIs. Beobachtung und Anforderung sind von privilegierter Änderung getrennt. Quellprototyp enthält Check-only-Delegaten und interne Probeläufe, nicht den vollständigen nativen Dispatch-Pfad des Zielentwurfs.

| Grenze | Verantwortung | Verbot |
| --- | --- | --- |
| Aufrufer | Ziel/Operation wählen, begrenzten Kontext liefern | Rechte gewähren oder Verifikationserfolg erklären |
| Controller | Ziel auflösen, typisierte Anforderung validieren, aktuelle Beschränkungen bewerten, Transport koordinieren | Zielrichtlinie durch eigene Autorität ersetzen |
| Transportadapter | Zielidentität pinnen, feste geprüfte Operationen ausführen, Ausgabe und Dauer begrenzen | Rohe Shell akzeptieren oder Hostprüfung still lockern |
| Zielrichtlinienleser | Lokale Identität, aktuelle Berechtigung/Sperre und exakte Aktion prüfen | Richtlinie schreiben oder Sperre automatisch aufheben |
| Koordinator | Szenariosperre, Reservierung, erneute Validierung und Ergebnisbuchung verantworten | Nicht registrierte Befehle ausführen oder still wiederholen |
| Nativer Adapter | Eine providerspezifische Operation innerhalb geprüfter nativer Nebenläufigkeitsgrenze implementieren | Umfang ausweiten oder fremde Konfiguration verändern |
| Verifier | Unabhängigen Zustand/Funktion und Bedingungen geschützter Ressourcen messen | Rückgabecode oder Aufruferbericht als Beweis behandeln |
| Administrativer Betreiber | Richtlinie, Bereitstellung, Sperren, Recovery und Freigabe genehmigen | Autorität an nicht vertrauenswürdige Anforderungsfelder delegieren |

## 2. Logische Komponenten und Abhängigkeitsrichtung

Ein modularer Monolith mit kleinen separat paketierten Ziel-Helpern ist der erste Entwurf. Keine Microservices, Message-Broker, zentrale Datenbank oder verteilter Koordinator erforderlich. Namen sind logische Komponenten, keine verbindlichen Paketpfade.

| Komponente | Hauptverträge | Übernommene Suchwurzeln |
| --- | --- | --- |
| Domäne und Validierung | Operationsprofil, typisierte Beschränkungen, Ergebnis, Invariantenfehler | service_model, maintenance_policy, apt_preflight |
| Controller und externe Ports | Inventory-Adapter, Anforderungsvalidierung, Richtlinie und Transport | playbookctl, remote, host_pin, inventory, playbook_catalog |
| Vertrauensprimitive | Begrenztes Parsing, vertrauenswürdiger Verzeichnis-/Dateizugriff, lokale Konto-/Uhrnachweise | apt_target, service_target |
| Zielkoordination | Szenariosperre, dauerhafte Reservierung, Ergebnisbuchung | one_shot_ledger, service_operation, service_target, log_reopen_attempt, rpm_cache_attempt |
| Provider-/Szenariologik | Eignung, ausgewählte native Konfiguration und Umfang, Strategie | apt_*, scratch_*, service_*, log_reopen*, rpm_cache_* |
| Verifikation | Unabhängige Messungen, Instanzidentität, Vergleiche geschützter Ressourcen | apt_postcheck, service_endpoint, service_postcheck, service_operation_postcheck, log_reopen_postcheck, rpm_cache_postcheck, verifyctl |
| Paketierung | Deterministische Check-only-Artefakte, exakter installierter Befehlsvertrag | *_bundle, *_helper, *_privileged |
| Labor | Synthetische Fixtures und private Abnahmenachweise | lab/, examples/, tests/, Szenariodokumentation |

Suchwurzeln sind kein Transfermanifest. Module können Rollen kombinieren; nicht sofort teilen oder umbenennen. Reine Entscheidungslogik soll von typisierten Nachweisen statt OS-Befehlen abhängen. Controller-Orchestrierung nutzt explizite Adapter. Ziel-Helper-Closure muss Controller-Planung, Monitoring und beliebige externe Callbacks ausschließen. Niedrige gemeinsame Vertrauens- und Uhrprimitive dürfen keine hochrangige Szenario-Orchestrierung importieren. Paketstrukturänderungen folgen der Importparität, nicht umgekehrt.

### Bereitstellungsansichten

- Entwicklung: unprivilegierter Checkout, temporäre Fixtures, synthetische Beobachtungen und Testschnittstellen. Nichts gegen Produktion.
- Check-only-Labor: installierter Controller, unabhängig genehmigtes entbehrliches Ziel, authentifizierter Transport, separat geprüfter Check-only-Helper und administrativ kontrollierte Richtlinie. Keine native Änderungsberechtigung.
- Zukünftig abgenommene Operation: spezifischer freigegebener Adapter und Zielartefakt, exakte Rechtevorschrift, genehmigtes Ressourcenprofil und unabhängige Verifikation. Andere Szenarien bleiben blockiert.

Controller kann auf separatem System laufen; kein persistenter Agent im ersten Entwurf erforderlich. Lokale oder SSH-Alternativen zu Ansible sind zukünftige Entwurfsentscheidungen, keine aktuellen Supportzusagen.

## 3. Anforderungen, Nachweise und Autorität

Zukünftige Operationsregistry soll unveränderliche Operationsidentität/Profilversion, unterstützten Provider/Version/Layout, erlaubte Parametertypen/-bereiche, feste Adapteridentität, Privilegmodus, betroffene/geschützte Ressourcen, Grenzen und Freigabestatus deklarieren. Keine dynamische Befehlsbildung aus Alarmen, beliebige Plugin-Auswahl oder benutzergelieferte Executables. Registry-Daten sind vertrauenswürdiger Code/Konfiguration, kein Ersatz für Zielautorisierung.

Anforderung identifiziert ein Ziel, eine Operation/ein Profil, gewünschte Beschränkungen und Korrelations-ID. Sie kann auf geprüfte Berechtigung verweisen, aber keine eigene Genehmigung, vertrauenswürdige Beobachtung oder Abschlussdatensatz liefern. Keine öffentliche externe Ausführungsschnittstelle finalisiert.

Zielidentität bindet exakte Inventory-Identität, aufgelöste Adresse/Port, SSH-Konto und unabhängig verifizierten Hostkey für übernommenen SSH-Transport; lokale Aufruferidentität separat prüfen. Identität und Controller-Berechtigung vor jedem Probe/Dispatch und danach, wo Szenario erforderlich, erneut prüfen. Transportstart nicht mit bestätigtem Kontakt gleichsetzen.

Nachweisdatensätze benötigen Umfang, Beobachtungszeit, Collector-/Profilversion und Frischebedingungen. Privilegierte Dateipfade, rohe Prozess-/Socketidentitäten, Richtlinienreferenzen und native Rohdaten bleiben privat, außer ein expliziter Vertrag erlaubt minimalen bereinigten Wert. Digest beobachteter Bytes identifiziert Daten, zertifiziert weder Vertrauen noch Authentizität.

### Schnittmenge der Richtlinien

Effektive Entscheidung ist Schnittmenge aus Freigabeeignung, Controller-Autorisierung, Zielautorisierung, administrativer Absicht, aktuellen Nachweisen, Ressourcenidentität und Koordinationszustand. Keine Vereinigung von Rechten. Bei übernommenen Speicherplatzschwellen ist der maximale Triggerwert der strengere (kleinste) erlaubte Wert, das erforderliche Minimum der strengere (größte). Szenariospezifische Regel, kein generischer Merge-Algorithmus. Widersprüchliche Grenzen blockieren.

Controller kann eigene Zielberechtigungen nicht erzeugen. Zieldateien müssen vertrauenswürdig, begrenzt und strikt geparst sein. Administrative Sperren und absichtliche Stoppeinstufung haben Vorrang vor Dienststartanforderung. Kein automatischer Sperrenschreiber, Aufhebung bei Ablauf oder implizites Recht durch systemd enablement. Reviewreferenzen sind Identifikatoren, keine Bearer-Token. Gültigkeit gegen UTC-Wanduhr; monotone und bootbezogene Zeit stützen Dauer und Versuchsidentität, nicht Autorisierung anstelle der Wanduhrgültigkeit.

## 4. Lebenszyklus und Zustandsautomat

~~~mermaid
stateDiagram-v2
    [*] --> Requested
    Requested --> Observed: Exaktes Ziel und begrenzte Probes
    Observed --> NoAction: Keine Maßnahme nötig
    Observed --> Blocked: Voraussetzung nicht unterstützt oder fehlgeschlagen
    Observed --> Candidate: Ausgewählte Bereitschaft
    Candidate --> Blocked: Keine aktuelle Freigabe oder Autorität
    Candidate --> Locked: Genehmigtes Profil und Sperre
    Locked --> Blocked: Alte Nachweise oder verbrauchtes Budget
    Locked --> Reserved: Dauerhafter Versuchsdatensatz
    Reserved --> NotDispatched: Letzte Revalidierung fehlgeschlagen
    Reserved --> Dispatch: Geprüfter nativer Pfad freigegeben
    Dispatch --> Observing: Unabhängige Nachprüfung
    Dispatch --> Unknown: Unterbrochen oder unklar
    Observing --> SelectedObserved: Ausgewählte Bedingungen erfüllt
    Observing --> Unknown: Unvollständige oder widersprüchliche Nachweise
    Observing --> ConditionNotMet: Funktions- oder Ressourcenbedingung nicht erfüllt
    NotDispatched --> Accounted
    Unknown --> Accounted
    SelectedObserved --> Accounted
    ConditionNotMet --> Accounted
~~~

Konzeptioneller zukünftiger Zustandsautomat. Historische Klassifikatoren haben andere Namen und werden dadurch nicht geändert. Alle nativen Änderungsschranken sind geschlossen. Tatsächliche Reihenfolge von Baseline und Reservierung variiert: unabhängigen Ausgangszustand erfassen, vor jeder Aktion dauerhaft reservieren, versuchsgebundene Baseline bedarfsgerecht aktualisieren/gegenprüfen. Fehlgeschlagene Reservierung kann Teildatensatz hinterlassen, nicht als kein Versuch deuten. Fehlgeschlagener Abschluss kann unklare Reservierung hinterlassen, auch wenn kein Ergebnis zurückgegeben wird.

### Fehlersemantik und Ergebnisvertrag

Transport, Ausführung und Verifikation trennen:
- lokal geplant, Ziel nicht kontaktiert, Beobachtung abgeschlossen;
- autorisierter Kandidat gegenüber tatsächlich freigegebener Aktion;
- Aktion nicht dispatched, möglicherweise dispatched, als abgeschlossen gemeldet;
- Bedingung beobachtet, nicht erfüllt oder unknown;
- Buchung abgeschlossen oder unklar.

Externes Ergebnis darf keine lokale Reservierung begründen oder Dispatch erlauben. Pflichtfelder/Typen, doppelte Schlüssel, Größe, Operations-/Zielbindung und Konsistenz strikt dekodieren. Unerwartete sicherheitsrelevante Felder nicht ignorieren; unbekannte Schemaversionen ablehnen. Unknown ist eigenständiges Ergebnis. Positive gemessene Nachbedingung darf fehlenden Aktionsbericht nicht zu verifizierter Reparatur machen.

Für M1/M2 Upstream-Schemata und Exit-Bedeutungen erhalten. Zukünftiger öffentlicher SCR-Envelope (Entwurf offen): Schemaversion, Anforderungsidentität, Operation/Profil, sichere Zielreferenz, Zeitstempel/Dauer, Entscheidung, Änderungs-/Dispatch-Nachweis, Verifikationszustand, Blocker und Buchungszustand dokumentieren. Explizite Dreiwertigkeit, wenn fehlender Nachweis von false abweicht; kein gefälschtes Ergebnis nach Absturz. Keine privaten Versuchstoken exponieren. Prozess-Exitstatus und Bericht müssen übereinstimmen, aber keiner belegt Hostgesundheit.

## 5. Koordination, Persistenz und Uhren

| Domäne | Quellmodell | Grenze |
| --- | --- | --- |
| APT | Ausgewählte native Sperrprüfungen und interner Bereinigungskandidat | Check-Sperrdauer ist keine zukünftige Apply-Reservierung |
| Scratch | Dedizierte kooperative Producer-Workspace-Sperre | Nicht kooperierende Schreiber und externe Bereinigung ausschließen |
| H14 legacy | Ledger pro Unit und Cooldown, bestehendes service-recovery flock | Verbraucht neue Sperr-/Reservierungsregeln nicht |
| Gemeinsamer Dienst | Gleiches H14 flock; neue gemeinsame One-shot-Reservierung/Abschluss | Beide zukünftigen Startpfade müssen es verwenden; nicht leere Legacy-Historie blockiert |
| H15 | Separates festes Log-Reopen-Verzeichnis und One-shot-Ledger | Koordiniert weder natives systemd noch andere Domänen |
| RPM | Gemeinsames DNF-/Zypper-One-shot-Ledger | Ausgewählte Marker sind keine erworbenen nativen Sperren |

Nicht in eine generische globale Sperre verschmelzen oder verteilte Koordination beim Import hinzufügen. Sperrreihenfolge und native Operationsdauer vor neuen kombinierten Operationen dokumentieren. Sperre schützt nur kooperierende Akteure mit gleicher Inode-/Zustandsgrenze. Externe Paketmanager, systemd und Administratoren durch geprüfte native und betriebliche Protokolle behandeln.

Übernommene One-shot-Datensätze werden exklusiv erstellt, mit vertrauenswürdiger Verzeichnis-/Dateiidentitätsprüfung, Datei- und Verzeichnis-fsync, separatem Abschluss und ohne automatische Rückerstattung. Teildatensätze erhalten. Originalpfade/-schemata beim Import erhalten; künftige Migration braucht explizite Kompatibilitäts- und Recovery-Entscheidung. Keine Bereinigung historischer Datensätze oder Schemareset durch Installer. Fehlendes erforderliches Verzeichnis oder Sperre ist keine implizite Erlaubnis zur root-Erstellung.

UTC-Wanduhr für Berechtigungsfenster, monotone Uhr für Fristen, Boot-ID und bootrelative Uhr wo übernommene Buchung verlangt. Rückwärtsuhren, Bootwechsel, bei Bedarf Namespace-Gleichheit, maximales Nachweisalter und Identitätsänderung prüfen. Fristen kooperativ, außer abgenommener äußerer Mechanismus beweist stärkere Grenzen; keine harte Präemption von Kernel-I/O behaupten.

## 6. Szenariospezifische Profile und Verifikation

Exakte Quelldokumentation und Fixture-Verträge bewahren. Architekturübersicht; Szenariofreigaberegister in ROADMAP und übernommene Quelldokumente sind spezifischer.

| Szenario | Zentrale Umfangsgrenze | Unabhängiger Nachweis |
| --- | --- | --- |
| H05 APT | Nur Downloadarchive; keine Paketentfernung/Metadatenbereinigung | Verfügbare Root-Bytes, Bereinigungsbericht, Umfang und geschützter Zustand |
| H06 Scratch | Nur explizit entbehrlicher kooperierender Workspace | Unabhängige Dateisystembaseline und geeignete verworfene Einträge; fremde Dateien erhalten |
| H14 ausgefallener Dienst | Exakte synthetische sasd-recovery-lab.service, kein allgemeiner Restart | Neue Invocation, ausgewählter Listener und feste HTTP-Bedingung |
| H15 Log-Reopen | Exaktes synthetisches Log/Fixture; keine reale Loglöschung | Alte ausgewählte Referenzen fehlen, verlinkter Ersatz, synthetische Nutzdaten und Freispeichernachweis |
| RPM DNF/Zypper | Ausgewählter Paketcachebereich; wirksame native Einstellungen und Sperren offen | Paketteilmenge/Allokation, geschützte Metadaten, gleiches Dateisystem und Schwellenwert |
| Inaktiver Dienst | Explizite running-Absicht, clear hold, sauber inaktiver Kandidat | Gemeinsame Dienstbaseline und Nachprüfung; keine Bootkonfigurationsänderung |

Gemeinsame Dienstnachprüfung übernimmt 30 Sekunden Baselinebudget, 120 Sekunden Altersgrenze, 120 Sekunden Beobachtungsbudget, drei Runden und fünf Sekunden Mindestintervalle. Prüft gleiche neue Invocation und ausgewählten Loopback-Listener vor und nach festem HTTP-Request. Ausgewählter Funktionsnachweis, kein exklusives Eigentum, kontinuierliche Verfügbarkeit oder kausale Zuschreibung. H15 und RPM verwenden andere begrenzte Zwei-Runden-Profile; Parameter nicht ohne Review normalisieren. Quelle maßgeblich für exakte Grenzen und providerspezifische Entscheidungen. Allgemeine Ressourcen-/Abhängigkeitsgesundheit unbewiesen.

## 7. Sicherheit, Paketierung und Betrieb

Bedrohungsmodell und Meldehinweise: [SECURITY](SECURITY.md). Controller-Wheels und Standalone-Helper isoliert unprivilegiert bauen. Historische Bundle-Bytes reproduzieren; enthaltene Dateien, Modus, Version, Interpreterisolation und Pfad prüfen. Namespace-/Paketinitialisierungsänderungen können Helper-Digest oder relative Imports verändern. Installierte Helper-Identität von Controller-Version trennen. Quellartefakt nicht automatisch für privilegierte Installation geeignet.

Synthetische deny-by-default-Beispiele; reale Richtlinie, Hostinventory, Zielaufzeichnungen und Logs privat halten. Zukünftige Installationsdokumentation muss Voraussetzungen, Eigentum/Rechte, Upgrade/Deinstallation, Versionskompatibilität und Rollback festlegen. Deinstallation darf Nachweise nicht verwerfen oder verbrauchte Budgets zurücksetzen. Keine automatische Provisionierung beim Import.

Standardtests: statische Imports, reine Entscheidungen, Transportdecoder-Ablehnung, temporärer Zustand/Dateisystem, Artefaktbuild und venv-Installation. Native Abnahme verlangt explizite Laboridentität und genehmigten Umfang. Keine Produktionsziele aus CI, keine CI-Geheimnisse für Zielzugriff. [REQUIREMENTS](REQUIREMENTS.md) und [ROADMAP](../ROADMAP.md) für Traceability und Schranken.

## 8. Vorgeschlagene physische Struktur und zurückgestellte Entscheidungen

Erster Import soll Quellmodulpfade soweit für Parität nötig erhalten. Mögliche langfristige Struktur:

~~~text
src/                 Controller, Verträge, Providerlogik
                     und separat baubare Ziel-Helper-Quellen
tests/               Unit-, Fixture-, Kompatibilitäts- und Negativfälle
lab/                 synthetische Fixtures und Abnahmevorlagen
docs/                Architektur, Anforderungen, Herkunft und Freigaben
examples/            inerte ausdrücklich nicht autorisierende Beispiele
.github/workflows/   isolierte CI
~~~

Das Diagramm behauptet keine Existenz dieser Pfade. Endgültige Namen von Paket/CLI, API-/Schemaversionierung, Abhängigkeitszuständigkeit, Versuchslebenszyklus, Sperraktualisierungsprotokoll, globale/native Nebenläufigkeit, Freigabeartefaktintegrität und Betreiber-Recovery bleiben offene Entscheidungen. In Roadmap-Übergabe verfolgen und vor abhängigem Meilenstein prüfen. Kleinen funktionierenden Bookworm-Ablauf gegenüber spekulativer Architekturentwicklung bevorzugen.

## 9. Quellreferenzen

Fixierter Upstream: [Entwicklungsstand](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/blob/cfbd2274ced3f23b44df0934cb0fc9e0363080d2/ansible-toolbox/docs/DEVELOPMENT-STATUS.md), [Dienstoperationsgrenze](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/blob/cfbd2274ced3f23b44df0934cb0fc9e0363080d2/ansible-toolbox/docs/SERVICE-OPERATION-BOUNDARY.md), [Dienstnachprüfung](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/blob/cfbd2274ced3f23b44df0934cb0fc9e0363080d2/ansible-toolbox/docs/SERVICE-OPERATION-POSTCHECK.md) und [RPM-Schranke](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/blob/cfbd2274ced3f23b44df0934cb0fc9e0363080d2/ansible-toolbox/docs/RPM-CACHE-RELEASE-GATE.md). Weitere Szenariodokumente im Extraktionsplan.
