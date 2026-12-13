# SASD Controlled Remediation

[English original](README.md) | Deutsch

**Nachweisgestützte, richtliniengesteuerte Wiederherstellung von Linux-Systemen.**

> SCR soll nicht einfach einen Fehler erkennen und etwas ausführen. SCR soll feststellen, ob eine konkrete Maßnahme gerechtfertigt und zulässig ist, sie kontrolliert durchführen und anschließend unabhängig überprüfen, ob sie tatsächlich geholfen hat.

SASD Controlled Remediation (SCR) ist ein Forschungs- und Entwicklungsprojekt zur sicheren, nachvollziehbaren und eng begrenzten Behebung betrieblicher Störungen auf Linux-Systemen. Es schließt die Lücke zwischen dem Erkennen eines Problems und der Durchführung einer begründeten Korrekturmaßnahme.

Das Projekt richtet sich an Systemadministratoren, Infrastrukturentwickler und Betreiber kleiner oder heterogener Linux-Umgebungen, die wiederkehrende Wiederherstellungsarbeiten verringern möchten, ohne die administrative Kontrolle abzugeben.

> **Entwicklungsstand: experimentell — geprüfte Entwicklungsbaseline; native Abnahme ausstehend.**
>
> Dieses Repository ist die neue Heimat der in der SASD Ansible Operations Toolbox entwickelten Forschung zur kontrollierten Störungsbehebung. Ausgewählter Snapshot und Kompatibilitätsabhängigkeiten sind im [Entwicklungsbaseline-Review](docs/de/DEVELOPMENT-BASELINE-REVIEW.md) dokumentiert. Der ursprüngliche Prototyp enthält umfangreiche ausschließlich prüfende und im Labor simulierte Komponenten, jedoch keinen für den produktiven Einsatz freigegebenen nativen Wiederherstellungspfad. Die folgenden Beschreibungen unterscheiden den übernommenen Prototyp vom angestrebten Produkt. Nicht als produktives Selbstheilungssystem einsetzen.

## Inhaltsverzeichnis

- [Entwicklungsdokumentation](#entwicklungsdokumentation)
- [Motivation](#motivation)
- [Projektziele](#projektziele)
- [Projektumfang und Abgrenzung](#projektumfang-und-abgrenzung)
- [Entwurfsgrundsätze](#entwurfsgrundsätze)
- [Architektur](#architektur)
- [Ablauf der Störungsbehebung](#ablauf-der-störungsbehebung)
- [Sicherheits- und Vertrauensmodell](#sicherheits--und-vertrauensmodell)
- [Erste Störungsszenarien](#erste-störungsszenarien)
- [Anschauliche Betriebsbeispiele](#anschauliche-betriebsbeispiele)
- [Plattform- und Bereitstellungsstrategie](#plattform--und-bereitstellungsstrategie)
- [Entwicklungsstand und Herkunft](#entwicklungsstand-und-herkunft)
- [Entwicklungsfahrplan](#entwicklungsfahrplan)
- [Tests und Abnahme](#tests-und-abnahme)
- [Einstieg](#einstieg)
- [Mitwirkung](#mitwirkung)
- [Verwandte Projekte](#verwandte-projekte)
- [Lizenz](#lizenz)

## Entwicklungsdokumentation

Die folgenden Grundlagendokumente legen fest, wie SCR extrahiert, entwickelt und abgenommen wird. Es handelt sich um Entwurfs- und Arbeitsanweisungen, nicht um Nachweise bereits implementierter Funktionen.

| Dokument | Zweck |
| --- | --- |
| [AGENTS.md](AGENTS.md) / [Deutsch](docs/de/AGENTS.md) | Verbindlicher Entwicklungsrahmen, Sicherheitsgrenzen, Tests und Übergabe |
| [Architektur](docs/ARCHITECTURE.md) | Systemgrenzen, Komponentenverantwortung, Ablauf und übernommener Entwurf |
| [Anforderungen](docs/REQUIREMENTS.md) | Nachverfolgbare funktionale, Sicherheits- und nichtfunktionale Anforderungen mit Abnahmekriterien |
| [Extraktionsplan](docs/EXTRACTION-PLAN.md) | Fixierter Quellstand, Kandidateninventar, Manifestprüfung, reproduzierbarer Import und Codex-Übergabe |
| [Roadmap](docs/ROADMAP.md) | Meilensteine, konkrete Arbeitspakete, Szenariofreigaben, offene Entscheidungen und Übergabe |
| [Sicherheitsrichtlinie](SECURITY.md) | Bedrohungsmodell, Meldungen, Datenverarbeitung, Berechtigungs- und Freigaberegeln |

**Aktuelle Entwicklungsaufgabe:** Experimentellen lokalen H05-Controller für Review konsolidieren; anschließend separat genehmigte Bookworm-Laborprüfung vorbereiten. Siehe [M3-Kandidatenreview](docs/de/M3-LOCAL-CANDIDATE-REVIEW.md). Keine native Aktion oder privilegierte Installation. Die ursprüngliche Ansible Toolbox bleibt unabhängig.

Zum Übersetzungsumfang siehe [deutsche Dokumentation](docs/de/README.md).

## Motivation

Monitoring-Systeme können ein volles Dateisystem, einen nicht verfügbaren Dienst oder einen unerwarteten Ressourcenzustand erkennen. Werkzeuge zur Konfigurationsverwaltung und Administration können Korrekturbefehle ausführen. Keiner dieser Umstände allein belegt, dass eine bestimmte Korrekturmaßnahme zum Zeitpunkt ihrer Anforderung angemessen ist.

Ein Dienst kann inaktiv sein, weil ein Administrator ihn absichtlich gestoppt hat. Ein Paketcache kann die letzten verfügbaren Kopien von Software für eine Offline-Wiederherstellung enthalten. Ein Prozess, der eine gelöschte Logdatei offen hält, kann Teil einer Vorfalluntersuchung sein. Ein Befehl kann erfolgreich zurückkehren, während das ursprüngliche Problem weiterhin besteht.

Unkontrollierte Wiederherstellung kann daher einen zweiten Vorfall verursachen, Wartungsarbeiten beeinträchtigen, Beweismittel vernichten oder eine wirkungslose Maßnahme wiederholt ausführen.

SCR untersucht, wie eine Wiederherstellungsanforderung durch ausdrücklich festgelegte administrative Absicht, aktuelle zielseitige Nachweise, begrenzte Rechte, dauerhafte Versuchsdokumentation und unabhängige Überprüfung des resultierenden Zustands eingegrenzt werden kann.

Die zentrale Frage ist nicht einfach **„Kann dieser Befehl ausgeführt werden?“**, sondern:

> **Ist genau diese Korrekturmaßnahme auf genau diesem System begründet, zulässig und ausreichend begrenzt, und welche Nachweise stützen ihr Ergebnis?**

## Projektziele

Das angestrebte Produkt ist ein modulares Framework zur Störungsbehebung, mit dem ein Administrator oder ein externes Automatisierungssystem:

- eine ausdrücklich unterstützte Wiederherstellungsoperation für ein bekanntes Problem identifizieren kann;
- Identität des Ziels und geltende administrative Richtlinie feststellen kann;
- betriebliche Voraussetzungen und administrative Sperren prüfen kann, bevor eine Änderung erwogen wird;
- die Ausführung auf eine geprüfte Aktion mit typisierten, begrenzten Parametern beschränken kann;
- überlappende oder unkontrolliert wiederholte Versuche innerhalb eines definierten Bereichs verhindern kann;
- ausschließlich die ausdrücklich genehmigte Änderung mit minimal erforderlichen Rechten ausführen kann;
- nach einem Versuch den erwarteten Funktions- oder Ressourcenzustand unabhängig beobachten kann;
- aussagekräftige Ergebnisse einschließlich Teilfortschritt, Unsicherheit und erforderlicher menschlicher Intervention aufzeichnen kann;
- vorhandene Administrations- und Monitoring-Werkzeuge einbinden kann, ohne sie ersetzen zu müssen.

Das erste Ziel ist nicht maximale Szenarioabdeckung, sondern ein praktisch nützlicher, reproduzierbarer und nachweislich begrenzter Ende-zu-Ende-Ablauf auf einem entbehrlichen Linux-System. Weitere Szenarien sollen bewährte Bausteine wiederverwenden, anstatt das Framework vor dem Nachweis seiner grundlegenden Nutzbarkeit auszuweiten.

## Projektumfang und Abgrenzung

SCR ist die **Schicht für kontrollierte Wiederherstellung**, keine allgemeine Administrationssuite.

| Verantwortung | Zuständige Komponente |
| --- | --- |
| Störungen erkennen und Alarme erzeugen | Externes Monitoring |
| Inventory verwalten und allgemeine Diagnosen erfassen | SASD Ansible Operations Toolbox oder anderes Administrationswerkzeug |
| Einzeln aufrufbare Ansible-Playbooks bereitstellen | SASD Ansible Operations Toolbox |
| Begrenzte Wiederherstellungsanforderung und geltende Richtlinie bewerten | SCR |
| Zielseitige Beschränkungen und minimale Rechte durchsetzen | SCR gemeinsam mit dem Betriebssystem |
| Genehmigte, unterstützte Operation durchführen | Geprüfter Ausführungsadapter oder Ziel-Helper |
| Nachbedingungen beobachten und Versuch dokumentieren | SCR und unabhängige Prüfwerkzeuge |
| Aufgaben planen, Ereignisse weiterleiten und geschäftliche Prioritäten festlegen | Externe Systeme oder Administratoren |
| Infrastruktur provisionieren und Serverrollen verwalten | Infrastruktur- und Konfigurationsmanagementprojekte |

Die ursprüngliche Ansible Toolbox muss eigenständig nutzbar bleiben. SCR soll stabile Schnittstellen verwenden, wo dies sinnvoll ist, darf aber keine zwingende Abhängigkeit gewöhnlicher Diagnosebefehle oder Playbooks werden.

### Nichtziele

SCR soll weder Monitoring-Plattform, Metrikdatenbank, Alarmmanager oder Scheduler sein noch Ansible, systemd, native Paketmanager oder Konfigurationsmanagement ersetzen. Es ist keine allgemeine Remote-Shell, kein Dienst zur beliebigen Befehlsausführung und keine unbeschränkte sudo-Schnittstelle. Es bestimmt nicht autonom administrative Ziele und ist keine automatische Disaster-Recovery- oder Security-Incident-Response-Plattform. Es garantiert weder die Behebbarkeit jeder Störung noch einen Kausalitätsnachweis durch eine erfolgreiche Nachprüfung.

Ein dauerhaft laufender Agent, flottenweite Änderungen, ein verteilter Koordinationsdienst und ein generischer Event-Router liegen außerhalb des anfänglichen Umfangs. Neue Abhängigkeiten oder Ausführungsmechanismen benötigen einen konkreten, begründeten Anwendungsfall.

## Entwurfsgrundsätze

| Grundsatz | Bedeutung |
| --- | --- |
| Administrative Absicht zuerst | Ein technischer Zustand ist nicht zwangsläufig eine Störung. Sollzustand und erlaubte Aktion müssen ausdrücklich festgelegt sein. |
| Fail closed | Fehlende, veraltete, widersprüchliche oder nicht unterstützte Nachweise können keine Änderung autorisieren. |
| Minimale Rechte | Nur exakt die für eine genehmigte Operation nötige Fähigkeit gewähren. |
| Beobachtung und Autorität trennen | Alarm, Diagnoseergebnis oder erfolgreiche Vorprüfung gewähren keine Berechtigung. |
| Expliziter Operationsumfang | Ein Ziel, eine geprüfte Operation und deren erlaubter Ressourcenbereich. |
| Begrenzte Ausführung | Zeit, Ausgabe, Ressourcendurchlauf und Anzahl der Versuche begrenzen. |
| Nachweise erhalten | Unnötige Änderungen an Logs, Daten, Backups, Integritätsnachweisen und Wiederherstellungsmaterial vermeiden. |
| Unabhängige Verifikation | Erwartetes Ergebnis getrennt vom Rückgabecode der Korrektur prüfen. |
| Keine stillen Wiederholungen | Unklare oder fehlgeschlagene Versuche erfordern eine ausdrückliche Entscheidung; Strategiewechsel dürfen verbrauchte Budgets nicht umgehen. |
| Modularität und minimale Abhängigkeiten | Vorhandene Linux-Mittel und kleine testbare Komponenten wiederverwenden, sofern ausreichend. |
| Praktische Validierung | Implementierung, Simulation, reale Abnahme und Freigabe unterscheiden. |

## Architektur

Das folgende Diagramm beschreibt die angestrebte Architektur. Es ist ein Entwurfsüberblick, keine Behauptung, dass jede Integration bereits verfügbar ist.

~~~mermaid
flowchart TD
    M[Externes Monitoring] --> R[Explizite Wiederherstellungsanforderung]
    A[Administrator] --> R
    R --> C[SCR-Controller]
    P[Administrative Controller-Richtlinie] --> C
    D[Externe Diagnosen und Inventory] --> C
    C --> E[Nachweis- und Eignungsprüfung]
    E --> B[Zielseitige Sicherheitsgrenze]
    T[Zielrichtlinie und administrative Sperren] --> B
    B --> L[Begrenzte Sperre und Versuchsdokumentation]
    L --> X[Geprüfter Operationsadapter]
    X --> H[Linux-Zielressource]
    H --> V[Unabhängige Beobachtung der Nachbedingungen]
    V --> O[Strukturiertes Ergebnis und Versuchsprotokoll]
    O --> A
    O --> M
~~~

Alle fehlgeschlagenen oder unklaren Voraussetzungen beenden oder unterbrechen den Ablauf, anstatt einen alternativen Ausführungsweg zu öffnen. Keine Stufe darf eine frühere positive Beobachtung als dauerhafte Autorisierung behandeln.

### Controller

Der Controller soll Operationskennung, typisierte Beschränkungen, Zielidentität, Geltung der Richtlinie, Ausführungsgrenzen und Ergebnisvertrag validieren. Er koordiniert Beobachtungen und nur bei einem separat freigegebenen Szenario die entsprechende begrenzte Ausführungsanforderung.

### Zielseitige Sicherheitsgrenze

Ein Ziel darf den Aussagen des Controllers nicht blind vertrauen. Der übernommene Entwurf enthält unabhängige lokale Richtlinien, Prüfung der Aufruferidentität, vertrauenswürdigen Dateizugriff, kurzlebige Berechtigungen und operationsspezifische delegierte Helper.

Ausgewählte Check-only-Helper sind als reproduzierbare Python-Bundles konzipiert, die an administrativ kontrollierten Pfaden installiert werden. Ein zukünftiger verändernder Helper muss ausdrücklich geprüft und über einen vertrauenswürdigen Prozess installiert werden. Ein durch Benutzer beschreibbarer Quellcode-Checkout darf nicht als root ausgeführt werden.

### Operationsadapter

Ein Adapter implementiert oder ruft eine geprüfte native Operation auf. Ansible kann Transport und Ausführung bereitstellen, ist aber nicht selbst die Autorisierungsgrenze. Native Paketmanager und systemd bleiben für ihre Betriebssystemsemantik verantwortlich.

Adapter müssen unterstützte Provider-Versionen, erwartete Eingaben, betroffene Ressourcen, mögliche Seiteneffekte, native Nebenläufigkeitsanforderungen, Zeitgrenzen und Nachbedingungen dokumentieren. Nicht unterstützte Kombinationen werden abgelehnt. Kein Rückgriff auf weiterreichende Befehle.

### Nachweise und Verifikation

Nachweise werden für ein konkretes Ziel, eine Operation und ein Zeitfenster gesammelt. Das Ergebnismodell unterscheidet beobachtete Tatsachen von abgeleiteter Eignung und tatsächlich verifizierten Ergebnissen. Rückgabecode, Digest oder laufender Prozess sind nützliche Nachweise, jedoch kein vollständiger Beleg für Autorisierung oder Reparatur.

### Versuchsdokumentation

Der Prototyp enthält kooperative Sperren und dauerhafte Reservierungs- und Abschlussdatensätze für ausgewählte Szenarien. Sie sollen doppelte SCR-Operationen verhindern und Nachweise bei unterbrochener Ausführung bewahren.

Die anfänglichen One-shot-Laborprofile füllen ihr Versuchsbudget absichtlich nicht automatisch wieder auf, auch nach positivem Ergebnis nicht. Sie sind noch kein allgemeines Wiederholungs- oder Cooldown-Framework.

## Ablauf der Störungsbehebung

Eine zukünftig freigegebene Operation soll diese Schritte durchlaufen:

| Stufe | Erforderliches Verhalten |
| --- | --- |
| 1. Anfordern | Explizite Operation und Ziel akzeptieren, keinen beliebigen Befehlstext. |
| 2. Identifizieren | Ziel- und Ausführungsidentität auflösen und verifizieren. |
| 3. Beobachten | Aktuelle, begrenzte Nachweise des Problems erfassen. |
| 4. Autorisieren | Controller- und unabhängige Zielbeschränkungen schneiden; Sperren und ausdrückliche Genehmigung respektieren. |
| 5. Koordinieren | Relevante kooperative Sperre erwerben und Versuchsbudget feststellen. |
| 6. Vorbereiten | Geeigneten Ausgangszustand erfassen und Versuch vor Änderung dauerhaft reservieren. |
| 7. Erneut validieren | Gültigkeit relevanter Richtlinien, Ziel-, Ressourcen- und Operationsannahmen erneut prüfen. |
| 8. Ausführen | Exakt geprüfte Aktion nur durchführen, wenn sie für diese Umgebung freigegeben ist. |
| 9. Verifizieren | Erwartete Nachbedingungen und Zustand geschützter Ressourcen unabhängig beobachten. |
| 10. Dokumentieren | Ergebnis aufzeichnen und strukturiert zurückgeben; Unsicherheit eskalieren statt still wiederholen. |

Reihenfolge und Atomarität einzelner Prüfungen sind je Operation festzulegen. Native Sperren und externe Administratoraktionen erfordern zusätzliche Koordination über eine kooperative SCR-Sperre hinaus.

Der übernommene Prototyp enthält interne Probeläufe für Teile dieses Ablaufs. Sie verwenden ersetzte Aktionen und synthetische Nachweise und belegen keine Produktionsreife nativer Operationen.

### Ergebnissemantik

| Beispielkennung | Interpretation |
| --- | --- |
| `review_candidate_only` | Ausgewählte Voraussetzungen rechtfertigen möglicherweise weitere Prüfung. Keine Autorisierung. |
| `administrative_block` | Administrative Absicht, Sperre oder deren Gültigkeit verhindert Fortschritt. |
| `blocked` | Erforderliche Bedingungen nicht erfüllt oder Operation nicht freigegeben. |
| `selected_conditions_observed` | Festgelegte Nachbedingungen beobachtet; nicht zwingend kausale Reparatur oder vollständige Integritätsprüfung. |
| `unknown` | Nachweise unzureichend oder widersprüchlich; menschliche Prüfung erforderlich. |
| `not_dispatched` | Dokumentierter Versuch erreichte seinen vorgesehenen Ausführungsschritt nicht. |

Dies sind Kennungen aus dem Quellprototyp, keine endgültige öffentliche API. Das neue Repository wird einen versionierten Ergebnisvertrag definieren und dokumentieren. Unsicherheit darf nicht zur Vereinfachung der Integration in Erfolg umgedeutet werden.

## Sicherheits- und Vertrauensmodell

SCR behandelt eine Wiederherstellungsanforderung als nicht vertrauenswürdig, bis Identität, Umfang, administrative Beschränkungen und Nachweise festgestellt sind. Der Entwurf setzt vertrauenswürdige Betriebssystemkomponenten, die administrative Richtlinieninstanz und installierte Helper-Artefakte innerhalb der definierten Vertrauensgrenze voraus.

Das Modell soll versehentliche und bösartige Anforderungen, veraltete Monitoring-Informationen, falsche Zielauswahl, übermäßige Rechte, unerwartete Dateisystemlayouts, doppelte Versuche, konkurrierende Wiederherstellungsaktionen und unterbrochene Ausführung adressieren. Es behauptet keine Widerstandsfähigkeit gegen vollständig kompromittierte root-Konten, Kernel oder Hypervisoren.

### Administrative Richtlinien und Sperren

Der übernommene Entwurf zur Dienstaktivierung unterscheidet drei gewünschte Laufzeitzustände: `running` (Dienst soll laufen), `stopped` (absichtlich gestoppt) und `on-demand` (Aktivierung durch legitimen Bedarfsmechanismus).

Der Sollzustand running erlaubt nicht automatisch einen Start. Zielseitig werden auch die Einstufung eines vorherigen Stopps und eine unabhängige administrative Sperre berücksichtigt.

| Sperrmodus | Bedeutung |
| --- | --- |
| `clear` | Ausdrückliche, aktuelle, geprüfte Freigabe liegt vor. Andere Schranken gelten weiter. |
| `maintenance` | Geplante administrative Wartung läuft. |
| `intentional-stop` | Administrator hat den Dienst absichtlich gestoppt. |
| `security-isolation` | Ressource aus Sicherheitsgründen isoliert. |
| `manual-recovery` | Wiederherstellung wird manuell durchgeführt. |

Fehlende, fehlerhafte oder abgelaufene Freigaben autorisieren keine Aktion. Eine nicht freigebende Sperre verschwindet nicht automatisch nach Ablauf ihres Prüfzeitfensters. Eine erneute ausdrückliche Prüfung ist erforderlich. Dieser Mechanismus ist gegenwärtig für ausgewählte Labordienstszenarien entwickelt, nicht als universelle Durchsetzung für alle Linux-Ressourcen.

### Identität und Rechte

Geplante Schutzmaßnahmen bauen auf expliziter Zielauswahl, SSH-Hostkey-Pinning, unabhängiger lokaler Kontoprüfung, administrativ kontrollierten Richtlinien, festen Helper-Einstiegspunkten und exakten Operationsargumenten auf. Der Controller darf sich keine zusätzlichen Zielrechte gewähren.

Allgemeine Shell-Durchleitung, beliebige Pfade oder Unit-Namen in privilegierten Helpern, unbegrenztes passwortloses sudo und implizite Rechteerhöhung bei Diagnosen sind ausgeschlossen. Reproduzierbare Helper-Digests unterstützen die Identifikation erwarteter Artefakte; sie sind keine digitalen Signaturen und keine vollständige Host-Attestierung.

### Nebenläufigkeit und dauerhafte Datensätze

Der gemeinsame Dienstoperationsprototyp koordiniert ausgewählte ausgefallene und inaktive Dienste über eine gemeinsame kooperative Sperre und ein One-shot-Budget. Der RPM-Prototyp teilt ein Versuchsbudget zwischen DNF und Zypper.

Teildatensätze, unterbrochene Schreibvorgänge oder unklarer Abschluss dürfen das Versuchsbudget nicht still wiederherstellen. Reales Stromausfallverhalten und Interaktion mit nativen Paketmanager-Sperren, systemd-Jobs und Administratoraktionen bleiben Abnahmeanforderungen. Alter H14-Code darf nicht zur Umgehung der gemeinsamen Grenze dienen.

### Nachweisschutz und Grenzen

Lesende Prüfungen sollen unnötige Zugriffe auf Nutzdaten und private Ausgaben vermeiden. Dateisystemoperationen müssen Mountgrenzen, symbolische Links, Eigentümer, Dateiidentität, Hardlinks und TOCTOU-Risiken berücksichtigen. Ausgewählte Metadatenvergleiche sind keine kryptografischen Integritätsbeweise.

Logs, Benutzerdaten, Backups, Datenbanken und Wiederherstellungsartefakte sind nicht allein wegen knappen Speicherplatzes entbehrlich. Automatische Integritätsbaseline-Rücksetzungen, generisches Loglöschen oder beliebiges Beenden von Prozessen gehören nicht zum ersten Umfang.

Eine kooperative Frist garantiert nicht die Unterbrechbarkeit sämtlicher Kernel-I/O. Native Sperren und unabhängig administrierte Ressourcen können sich nach Beobachtung ändern. Diese Grenzen müssen Freigabeentscheidungen und Ergebnisberichte berücksichtigen.

## Erste Störungsszenarien

Die Tabelle beschreibt den zu übernehmenden beziehungsweise vorläufig übernommenen Quellprototyp, keine installierte, freigegebene Funktion.

| Szenario | Übernommene Entwicklung | Ausstehende Anforderungen |
| --- | --- | --- |
| APT-Downloadcache (H05) | Zielrichtlinie, Check-only-Helper, auf Paketarchive begrenzter Bereinigungskandidat, unabhängige Dateisystemnachprüfung und Fixture-Probelauf | Native Integration, exakte Sperr- und Umfangsprüfung, reale Debian-Abnahme |
| Dedizierter Scratch-Workspace (H06) | Begrenzter Bereinigungskandidat, Producer-Lebenszyklus, kooperative Sperre und Check-only-Bereitschaft | Producer-Integration, reale Zielabnahme und freigegebenes natives Apply |
| Ausgefallener systemd-Dienst (H14) | Exaktes synthetisches Dienstprofil, Manager-/Abhängigkeitsprüfung, Endpunktprüfungen, Versuchsdokumentation und geschlossene native Freigabeschranke | Integration der gemeinsamen Grenze, reale systemd- und Funktionsabnahme |
| Gelöschte offene Logdatei (H15) | Exaktes synthetisches Reopen-Profil, ausgewählte Halterbeobachtungen, begrenzte Nachprüfung, One-shot-Buchung und Probelauf | Native Reopen-Abnahme, Nachweisschutz und Betriebsfreigabe |
| DNF4-Paketcache | Ausgewählte Cache-/Konfigurationsbeobachtung, Check-only-Sperrnachweise, paketbezogene Strategie und Nachprüfung geschützter Metadaten | Erwerb nativer Sperren, wirksame Root-/Repository-Konfiguration, reale Rocky-Abnahme |
| Zypper-Paketcache | Ausgewählte Konfigurations-/Layoutprüfung, Aufbewahrung, Sperrnachweise und paketbezogene Nachprüfung | Wirksame libzypp-Einstellungen, native Sperren, Dateisystem-/DB-Layout und reale Leap-Abnahme |
| Inaktiver systemd-Dienst | Expliziter Sollzustand, administrative Sperren, ausgewählte Graph-/Bedingungsprüfung, gemeinsame Versuchsbuchung und Funktionsnachprüfung | Vollständige Integration und reale Laborabnahme |

Kein Szenario ist gegenwärtig für produktive Änderungen freigegeben. Quellprototypen bleiben wertvolle Forschungsartefakte, auch wenn ihre konservativen Annahmen verbreitete Konfigurationen ausschließen.

### Zukünftige Erweiterungen

Nach ersten abgenommenen Abläufen kann das Framework um eng begrenzte Dienst-Reloads, Ressourcenengpässe, anwendungsspezifische Wiederherstellung, Netzwerkdienste und speicherbezogene Wartung erweitert werden. Erforderlich sind ein konkreter Anwendungsfall, geprüfte Ressourcengrenzen, angemessene Rechte und unabhängig testbare Nachbedingungen.

Risikoreiche Operationen wie entfernte Routing-/Firewalländerungen, Dateisystemreparaturen, RAID-/LVM-Umbau, Löschen von Datenbankdaten oder erzwungene Neustarts sind keine impliziten Fähigkeiten. Sie erfordern gesonderten Entwurf und ausdrückliche Genehmigung oder bleiben manuell.

## Anschauliche Betriebsbeispiele

Dies sind konzeptionelle Beispiele, keine ausführbaren Befehle.

### Beispiel 1: Volles Root-Dateisystem

Ein Monitoring meldet geringen freien Speicher. Die Diagnose deutet auf einen großen Paketdownloadcache. Eine vorgeschlagene Korrektur muss zunächst feststellen, dass der Cache auf dem betroffenen Dateisystem liegt, wiederbeschaffbare Paketdownloads enthält und keiner Aufbewahrungs- oder Vorfallsperre unterliegt. Native Sperren und der exakte Bereinigungsumfang müssen geklärt werden.

Eine unabhängig gemessene Zunahme freien Speichers und Verringerung ausgewählter Cachedateien kann eine positive Beobachtung stützen. Ändern sich geschützte Metadaten, sind Pakete nicht wiederbeschaffbar, ist das Ziellayout unbekannt oder fehlt der erforderliche freie Speicher, muss der Ablauf die Einschränkung melden, statt die Bereinigung auszuweiten.

### Beispiel 2: Inaktiver Webdienst

Ein Monitoring beobachtet einen inaktiven Dienst. Der Sollzustand ist running, aber der Administrator hat eine Wartungssperre gesetzt. Die richtige Reaktion ist das Blockieren der Anforderung, auch nach Ablauf des Wartungsfensters.

Nach einer ausdrücklichen geprüften Freigabe und Erfüllung aller übrigen Schranken könnte eine zukünftig unterstützte Aktivierung versucht werden. Die Verifikation müsste eine neu laufende Instanz von einem veralteten oder fremden Prozess unterscheiden und den erwarteten Funktionsendpunkt über mehrere Stichproben beobachten.

### Beispiel 3: Fehlgeschlagener Wiederherstellungsversuch

Eine Korrektur wird unterbrochen, nachdem ihre Reservierung geschrieben wurde. Die nächste Anforderung darf nicht annehmen, dass nichts geschehen ist. Der dauerhafte Datensatz kann eine teilweise ausgeführte oder unklare Aktion repräsentieren. Vor einem neuen Versuch nach einer abgenommenen Richtlinie ist menschliche Prüfung erforderlich.

## Plattform- und Bereitstellungsstrategie

Zielplattform ist Linux. Python ist die Hauptsprache des übernommenen Prototyps; sein Controllerpaket deklariert Python ab 3.9 und PyYAML 6.x. Einzelne Ziel-Helper und native Provider haben eigene Kompatibilitätsanforderungen. Endgültige Paketierung und Abhängigkeiten werden bei der Extraktion festgelegt.

| Plattform | Angestrebte Validierungsreihenfolge und Fokus |
| --- | --- |
| Debian 12 Bookworm | Primäre Referenz und erste reale Maschinenabnahme |
| Debian 13 | Regression und Kompatibilität |
| Rocky Linux 8, 9 und 10 | Versionsspezifische Prüfung von DNF, Python und RPM-Layout |
| openSUSE Leap 15.6 und 16.0 | Versionsspezifische Prüfung von Zypper/libzypp und Dateisystemlayout |
| Raspberry Pi / ARM Linux | Ressourcenschonende Validierung auf unterstützter Hardware und Betriebssystemen |

Die Versionen stammen aus dem übernommenen Testplan, sind weder Supportgarantie noch Empfehlung für veraltete Distributionen. Herstellerlebenszyklus und Kompatibilität sind vor Einsatz zu prüfen. DNF5, alternative RPM-Datenbank-Aliase, Btrfs/Subvolumes, separate Mounts und andere providerspezifische Layouts erfordern ausdrückliche Prüfung.

Die Architektur soll kleinere Systeme unterstützen und unnötige dauerhaft laufende Dienste vermeiden. Für das MVP sind weder verpflichtendes Kubernetes noch zentrale Datenbank oder Message-Broker vorgesehen. Bereitstellung von Controller und privilegierten Helpern wird erst nach Validierung von Paketierung, Abhängigkeiten und Sicherheitsgrenzen dokumentiert.

## Entwicklungsstand und Herkunft

SCR entstand im [SASD Multi-Purpose Linux Server](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server), genauer in dessen Ansible Operations Toolbox. Diese entwickelte sich von Inventory, Ad-hoc-Werkzeugen und einzeln aufrufbaren Playbooks zum Forschungsprototyp für kontrollierte Wiederherstellung. Dieses Repository erhält die eigenständige Produktentwicklung, während die ursprüngliche Toolbox ihre Playbook-Entwicklung unabhängig fortsetzt.

| Quellreferenz | Wert |
| --- | --- |
| Quellbranch | `feature/ansible-operations-toolbox` |
| Stabilisierte Quellversion | `0.36.5` (Upstream-Version, keine SCR-Freigabe) |
| Eingefrorener Quellcommit | [cfbd2274ced3f23b44df0934cb0fc9e0363080d2](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/commit/cfbd2274ced3f23b44df0934cb0fc9e0363080d2) |
| Ursprüngliche Umfangsentscheidung | [aaf377e019269fb50cc4716478d80d42eef205bc](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/commit/aaf377e019269fb50cc4716478d80d42eef205bc) |
| Quell-CI | Sechs erfolgreiche Workflow-Läufe (Push und Pull Request) |
| Reale Maschinenabnahme | Ausstehend |
| SCR-Extraktion | Vorläufig auf Importbranch; Manifest- und Paritätsprüfung noch nicht vollständig abgeschlossen |
| Produktivfreigabe | Nicht verfügbar |

Die gesamte ursprüngliche Toolbox umfasst 103 Python-Quelldateien, 66 Testdateien, 26 primäre Administrations-CLIs, 201 Diagnosebefehlsnamen und 31 registrierte Playbooks. Dies sind Upstream-Zahlen, keine SCR-Funktions- oder Größenangaben. Nur relevante Wiederherstellungsimplementierungen und nötige Abhängigkeiten, Tests, Fixtures und Dokumentation gehören zum aktiven Produkt.

Die Quelle bleibt historisch erhalten. Die Extraktion muss kanonische Zuständigkeit feststellen, Herkunft dokumentieren, Lizenzhinweise erhalten, gemeinsame Imports prüfen und langfristig zwei unabhängig gepflegte Kopien vermeiden. Daraus folgt keine Quelllöschung oder Entfernung von Sicherheitsprüfungen.

Relevante Dokumente: [ursprüngliche Umfangsentscheidung](docs/reference/upstream-scope-reset/docs/ORIGINAL-SCOPE-RETURN.md.txt), [Entwicklungsstand](docs/DEVELOPMENT-STATUS.md), [gemeinsame Dienstoperationsgrenze](docs/SERVICE-OPERATION-BOUNDARY.md), [gemeinsame Nachprüfung](docs/SERVICE-OPERATION-POSTCHECK.md), [RPM-Freigabeschranke](docs/RPM-CACHE-RELEASE-GATE.md). Das unabhängige historische Archiv ist in [PROVENANCE.md](docs/PROVENANCE.md) beschrieben.

## Entwicklungsfahrplan

Die Roadmap bevorzugt früh nutzbare Inkremente statt eines unbegrenzt wachsenden Forschungsprototyps. Sie ist eine Arbeitsreihenfolge, kein Veröffentlichungskalender.

| Meilenstein | Ergebnis | Abnahmeschranke |
| --- | --- | --- |
| M0 – Projektgrundlagen | Umfang, README und Lizenz | Klare Produktgrenzen und ehrlicher Status |
| M1 – Extraktionsanalyse | Datei-/Abhängigkeitsmanifest, Zuständigkeit, Herkunft, Prüfung vertraulicher Inhalte | Geprüfter Importplan ohne Verlust relevanter Arbeit |
| M2 – Reproduzierbarer Import | Relevante Module, Tests, Fixtures, Dokumentation und unabhängiger Build/CI | Reproduzierbare Tests, erhaltene Sicherheitsgrenzen, dokumentierte Abhängigkeiten |
| M3 – Lesendes MVP | Installierbarer Controller und gewählter Check-only-Ablauf auf Bookworm | Reale SSH-/Identitäts-/Rechteprüfung, Negativfälle, dokumentierte Installation |
| M4 – Erste kontrollierte Operation | Eine eng begrenzte, ausdrücklich genehmigte Wartungsoperation nach Vorprüfung | Reale Wegwerf-VM-Ausführung, unabhängige Verifikation, geschützte Ressourcen, Fehlerabnahme |
| M5 – Gemeinsame Wiederherstellungsverträge | Stabile Richtlinien-, Operations-, Versuchs- und Ergebnisschnittstellen; gemeinsame Dienstintegration | Keine Umgehung oder Regression; geprüfte Fehler-/Unterbrechungsbehandlung |
| M6 – Providererweiterung | Weitere abgenommene Szenarien und Distributionsprofile | Native Sperr-, Konfigurations- und Kompatibilitätsnachweise je Provider |
| M7 – Externe Integration | Dokumentierte Adapter für Administrationswerkzeuge und Monitoring-Aufrufer | Explizite Vertrauens-/Autoritätsgrenze und versionierte Kompatibilität |

APT-Downloadcache oder synthetischer Labordienst sind Kandidaten für die erste kontrollierte Operation. Die Auswahl folgt der tatsächlichen Abhängigkeits- und Sicherheitsprüfung. Kein zielverändernder Vorgang wird allein durch seine Erwähnung freigegeben.

## Tests und Abnahme

Vier Nachweisarten sind getrennt zu behandeln:

1. **Implementierung:** Code und Dokumentation existieren.
2. **Automatisierte Regression:** Unit-, Integrations-, Syntax- und Negativtests bestehen in CI.
3. **Zielabnahme:** Verhalten wird auf einem entbehrlichen System mit tatsächlichen OS-/Provider-Versionen und Rechten beobachtet.
4. **Freigabe:** Konkrete Operation, Umgebung, Restrisiken und Bereitstellungsanweisungen wurden geprüft.

Automatisierte Tests sollen Richtlinienabweichung, alte Nachweise, nicht unterstützte Plattformen, falsche Zielidentität, fehlerhafte Berichte, unerwartete Rechte, veränderte Helper-Artefakte, Sperrkonkurrenz, teilweise geschriebene Zustände, Uhränderungen, Zeitüberschreitung, unerwartete Ressourcenänderungen und unerfüllte Nachbedingungen abdecken.

Labortests müssen tatsächliches Paketmanager-/systemd-Verhalten, native Nebenläufigkeitsgrenzen, Unterbrechung und Recovery, unabhängige Ergebnismessungen, Nachweiserhalt und gegebenenfalls Rollback oder manuelle Wiederherstellung umfassen.

Jeder Abnahmedatensatz nennt exakten Commit, Umgebung, Operationsprofil, erwartetes und beobachtetes Verhalten, Nachweisreferenz und verbleibende Grenzen. Simulation und erfolgreiche CI ersetzen diese Arbeit nicht.

## Einstieg

Die geprüfte Importbaseline liegt auf main; dieser M3-Kandidat ergänzt genau einen experimentellen lokalen Befehl `scr`. Siehe [Importbericht](docs/IMPORT-REPORT.md), [Herkunft](docs/PROVENANCE.md) und [CLI-Leitfaden](docs/de/M3-SCR-CLI.md). Keine freigegebene Produktivinstallation oder Remote-/Apply-Kommandos.

Für die Mitwirkung kann das Repository lesend bezogen werden:

~~~sh
git clone https://github.com/Robin-Goerlach/SASD-Controlled-Remediation.git
cd SASD-Controlled-Remediation
~~~

Für lokale Entwicklung geprüfte Kandidatenrevision auswählen, Wheel in separater nichtprivilegierter virtueller Umgebung bauen/installieren (deklarierte Python-Untergrenze 3.9; CI-Referenz 3.12). Geprüften Checkout für Katalog/Helper-Ressourcen behalten. Einstieg: `scr --help` und `scr doctor --source-root /absolute/reviewed/checkout`. Grenzen siehe [Doctor](docs/de/M3-SCR-DOCTOR.md).

Vor Codeänderungen README, [Lizenz](LICENSE) und fixierte Upstream-Dokumentation prüfen. Die geprüfte Entwicklungsbaseline bestand 339 Regressionstests, 31 Katalog-/YAML-Prüfungen, Artefaktparität, 75 unprivilegierte Verweigerungsfälle und isolierte Paketprüfungen. Siehe [Baseline-Review](docs/DEVELOPMENT-BASELINE-REVIEW.md) für genaue Grenzen.

Keine privilegierten Helper aus beschreibbarem Checkout installieren, weitreichende sudo-Rechte gewähren oder experimentellen Wiederherstellungscode auf Produktivsystemen ausführen. Jede zukünftige Zielinstallation und Änderung benötigt operationsspezifische dokumentierte Abnahme und Autorisierung.

## Mitwirkung

Beiträge sollen klein, prüfbar und an ein konkretes Betriebsproblem gebunden sein. Betroffene Komponente, Vertrauensgrenze, erwartete Voraussetzungen, mögliche Seiteneffekte, Ergebnisvertrag und Negativtests beschreiben. Geprüfte Primitive wiederverwenden, statt ein paralleles Framework zu schaffen.

Code lesbar, Abhängigkeiten begründet, Schnittstellen explizit und sicherheitskritisches Verhalten dokumentiert halten. Beobachtung, Eignungsentscheidung, Autorisierung und verifiziertes Ergebnis unterscheiden. Keine Freigabeschranke für eine Demonstration abschwächen.

Gewöhnliche Fehler und Funktionsvorschläge über [GitHub Issues](https://github.com/Robin-Goerlach/SASD-Controlled-Remediation/issues) melden. Keine Zugangsdaten, privaten Inventare, sensiblen Rohdiagnosen oder realen Vorfallnachweise veröffentlichen. Bei Sicherheitsproblemen [SECURITY.md](SECURITY.md) beachten und den Maintainer vor Veröffentlichung von Exploit-Details privat kontaktieren; ein dedizierter Meldekanal ist noch einzurichten.

## Verwandte Projekte

- [SASD Multi-Purpose Linux Server](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server) – Infrastrukturprovisionierung und ursprüngliche einzeln aufrufbare Ansible Operations Toolbox.
- [Automating Unix SysAdmin](https://github.com/Robin-Goerlach/Automating_Unix_SysAdmin) – historische Forschung zur Unix-Administration und zu Monitoring-Technologien.

SCR ergänzt diese Projekte, statt sie zu ersetzen. Moderne Wiederherstellungslogik soll nicht im historischen Forschungsumfeld dupliziert oder Voraussetzung der gewöhnlichen Administration Toolbox werden.

## Lizenz

Dieses Repository steht unter der [MIT-Lizenz](LICENSE).

Copyright (c) 2026 Robin Goerlach (SASD-GmbH).

Die Software wird ohne Gewähr bereitgestellt. Die Lizenz ist keine Betriebsfreigabe, Sicherheitszertifizierung oder Garantie der Eignung für Produktivsysteme.

---

**Störung erkennen. Administrative Absicht feststellen. Maßnahme begrenzen. Ergebnis verifizieren. Nachweise erhalten.**

## Experimenteller lokaler Kommandozeileneinstieg

Der Entwicklungsbranch installiert genau einen neuen Befehl, `scr`. Siehe [CLI-Leitfaden](docs/de/M3-SCR-CLI.md). Keine Remote-/Apply-Befehle; historische Toolbox-Kommandos bleiben ausgeschlossen.
