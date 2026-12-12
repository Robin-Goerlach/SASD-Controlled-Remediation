# H05 — APT-Cache-Wartung, 0.31.0 (Preflight-Kandidat)

[Englisches Original](../APT-CACHE-MAINTENANCE.md). Historische Entwicklungsdokumentation; keine neue Ausführungsfreigabe.

Dieser Meilenstein implementiert eine richtliniengebundene lesende Vorprüfung, keine privilegierte Bereinigung. Das historische APT-Playbook wurde durch einen sicheren Kandidaten mit deaktiviertem Apply ersetzt: selbst natives Ansible außerhalb des Check-Modus scheitert an seiner Assertion. Keine sudoers-Regel, Paketinstallation, Cachelöschung oder Produktivbereitstellung aktiviert. 0.31.1 ergänzt eigenständigen root-seitigen Check-only-Helper; siehe [APT-TARGET-HELPER](APT-TARGET-HELPER.md).

## Ablauf

    playbookctl show maintain/filesystem/apt-cache-cleanup --source-root .
    playbookctl policy-validate --source-root .
    playbookctl policy-check maintain/filesystem/apt-cache-cleanup lab01 \
        -i /absolute/private/hosts.yml --source-root .
    playbookctl precheck maintain/filesystem/apt-cache-cleanup lab01 \
        -i /absolute/private/hosts.yml --source-root . --confirm-precheck --format json

Beispiele nur für separat bestätigtes entbehrliches Laborziel. APT-Playbook-SHA-256 ändert sich in 0.31.0; alte Richtlinienberechtigung muss Validierung verfehlen und darf nicht automatisch aktualisiert werden. Administrator prüft neue Datei und stellt Berechtigung bei Eignung explizit neu aus. Siehe [MAINTENANCE-POLICY](../MAINTENANCE-POLICY.md). Toolbox erzeugt keine Richtlinie. precheck verlangt aktiven Inventory-Host in sasd_targets, lokale Richtlinienübereinstimmung, explizites Flag und bestehenden autorisierten non-root-SSH-Zugriff mit striktem known_hosts-Check. Kein Apply-Befehl vorhanden.

Probe nutzt festen nativen Ansible-Ad-hoc-Befehl, Ziel-Python-Standardbibliothek und apt-config. Liest /etc/os-release, /proc/self/mountinfo, statvfs und begrenzte Cacheverzeichnismetadaten. apt-config liest effektive non-root-Konfiguration mit minimaler Umgebung; exakt zurückgegebene Zuweisung wird verglichen, nie als Shell ausgewertet. Konfigurierter Pfad abweichend von /var/cache/apt/archives blockiert Kandidat. Anfangs nur Debian 12/13 und ext4-/XFS-Root-Mounts unterstützt. RAID/LVM darunter grundsätzlich möglich, aber Laborverifikation nötig. Btrfs, Overlay, Derivate, alternative Mounts und nicht standardmäßige Cachekonfiguration absichtlich nicht geeignet. Gleiches st_dev allein reicht nicht: Vorfahren-, Cache- und verschachtelte Mountziele (auch Bind-Mounts) werden abgelehnt; sowohl Root-VFS- als auch Superblockflags müssen rw zeigen. Verzeichnisse root-eigen und nicht gruppen-/weltbeschreibbar, keine Symlinks. Namespace und vertrauenswürdiger Kernel bleiben Annahmen.

Nichtrekursive Inspektion zählt nur sichtbare einfach verlinkte root-eigene reguläre .deb-Dateien auf Root-Gerät ohne Gruppen-/Welt-Schreibrecht. lock und partial ausgeschlossen, andere unerwartete Einträge blockieren. Berichtet Anzahl und allokierte Bytes (st_blocks * 512), keine Namen oder Inhalte. Maximal 4096 Einträge, 512 KiB mountinfo, 16 KiB os-release, 4 KiB apt-config-Ausgabe; fester äußerer Remote-Timeout 20 Sekunden, Controller-Timeout 30 (Standard, konfigurierbar 1..120). Fehlende, verweigerte, übergroße oder fehlerhafte Nachweise scheitern oder bleiben unknown. partial absichtlich nicht traversiert (normalerweise privat für _apt); Inhalte und Paketmanager-Nebenläufigkeit nicht geprüft. Mount-/Dateisystembeobachtung nicht atomar, kann sich ändern. Non-root-apt-config-Ergebnis stellt root-seitig wirksame Konfiguration oder Rechte nicht fest.

## Ergebnisbedeutungen

| decision | Bedeutung | exit |
| --- | --- | --- |
| candidate | Beobachtete verfügbare Root-Bytes <= Richtlinientrigger, kompatibler sichtbarer Pfad/Mount, Pakete beobachtet | 0/planned |
| not_needed | Beobachtete freie Bytes oberhalb Trigger, kompatibler Pfad/Mount | 0/not_needed |
| blocked | Inkompatible oder unsichere Beobachtung | 7/blocked |
| no_visible_reclaimable_packages | Keine allokierten obersten Paketbytes beobachtet | 7/blocked |
| unknown | Nicht unterstützt/nicht verfügbar oder Probefehler | 5 oder Backendfehler |

Beide erfolgreichen Beobachtungen sind keine Autorisierung oder Verifikation. Exakten Host, Richtlinie und Playbook-SHA-256, execution_mode, Status und Entscheidung prüfen, nicht nur Exitcode. approval_granted, preconditions_verified, privileges_verified und execution_enabled bleiben false; verification_passed null. Keine Zielaktion folgt. Allokierte Bytes nicht garantiert freigebbar: offene Dateien, Nebenläufigkeit, Sharing und Dateisystemverhalten beeinflussen Ergebnis. Separater reiner Nachbedingungsklassifikator vorbereitet und unit-getestet, nicht als Nachweis ausgeführter Wartung aufgerufen. Unabhängige Nachmessung über vorhandenes verifyctl filesystem mit exaktem Richtlinienminimum und Root-Mount. Keine Kausalität allein aus veränderten freien Bytes.

## Zielseitiger Privilegienentwurf und verbleibende Implementierung

Kein generisches Ansible become, beliebige Befehlsausführung, Python-Interpreter oder unbeschränkte apt-get-sudo-Regel. Zukünftige Zielkomponente muss fester, root-eigener, separat installierter operationsspezifischer Helper ohne beliebige Befehls-/Pfad-/Konfigurationsargumente sein, mit vertrauenswürdiger an Wartungskonto gebundener Zielrichtlinie, lokaler Zeitgültigkeit/Schwellen und unabhängiger lokaler Durchsetzung. Nur auf entbehrlicher VM an Konsole installieren und prüfen, bevor eng begrenzter Aufruf dem Controller bereitgestellt wird. Diese Version liefert keine Helper-Installation oder Rechtegewährung.

Historischer Entwurf: Helper muss relevante Beobachtungen unter tatsächlicher effektiver Identität mit bereinigter Umgebung und vertrauenswürdiger APT-Konfiguration wiederholen. Unsichere Cacheeinträge einschließlich partial-Inhalten ablehnen, exakte Mountidentität prüfen, dedizierte Wartungssperre erwerben, native APT-Sperren respektieren (nie abschalten oder Sperrdateien entfernen), Trigger unmittelbar vor Aktion prüfen und ausschließlich feste native apt-get clean-Operation verwenden. APT clean entfernt gecachte Downloads in archives und partial, keine installierten Pakete; Offline-Neuinstallation kann beeinträchtigt werden. APT-Hooks und effektive Verzeichnisüberschreibungen ausdrücklich prüfen. Kein autoremove, update, upgrade, Paketinstallation/-entfernung, erzwungenes Sperrlöschen, Loglöschen oder beliebiges Aufräumen. Keine reale Ausführung vor Implementierung/Abnahme von root-Helper und Richtlinie. Controller muss Berechtigung an tatsächlich verifizierten SSH-Hostkey (nicht nur IP) binden, Richtlinie vor Dispatch erneut lesen und Fehler, unklaren Abschluss, unabhängige Verifikation getrennt erfassen. Kein Retry, Scheduler oder Monitoring-Entscheidungsengine.

## Laborabnahme vor Aktivierung von Apply

- Debian-12-Wegwerf-VM, ext4 oder XFS, gewöhnliches autorisiertes Konto.
- Keine Richtlinie, alten Digest, falschen Host/UID/Key, ungültige/abgelaufene Berechtigung, fehlendes apt-config, umgeleitetes archives, nicht root-eigenen Cache, Symlink, Same-device-Bind-Mount und verschachtelten Mount testen.
- Precheck mit nativem df und apt-config an Konsole vergleichen; oberhalb/unterhalb/gleich Trigger, leeren Cache, fehlerhafte Ausgabe testen.
- Nach Implementierung separaten Helpers reale native Sperrkonkurrenz, root-Konfiguration und partial-Inhalte, Rechteverweigerung, konkurrierende Anforderung, Unterbrechung, erfolgreiche/ungenügende Bereinigung testen.
- Installierte Pakete, Paketdatenbank, Logs, Backups und fremde Daten bewahren. Verfügbare Root-Bytes unabhängig mit verifyctl prüfen und Paketzustand vorher/nachher vergleichen. Exakten Commit, Richtlinie, Helper-Version, Beobachtungen und Reviewer dokumentieren.
- Auf Debian 13 wiederholen; Raspberry Pi nur nach eigener ausdrücklicher Genehmigung und Review. Keine Produktiv-Fehlerinjektion.

Referenz: https://manpages.debian.org/bookworm/apt/apt-get.8.en.html
Referenz: https://manpages.debian.org/bookworm/apt/apt-config.8.en.html

0.31.1 implementiert zielseitige Prüfung, nicht tatsächliche Bereinigung. Separate standardmäßig verweigernde root-Richtlinie, lokale Kontoprüfung, native Sperrprüfungen und leeres partial. Remote-Precheck des Controllers bleibt unprivilegiert; root-Helper-Aufruf absichtlich noch nicht exponiert.

0.31.2 ergänzt verpflichtendes Controller-SSH-Hostkey-Pinning und Richtlinienrevalidierung für precheck. Richtlinie an Controllerkonsole prüfen und auf Schema 2 migrieren. Siehe [MAINTENANCE-SSH-TRUST](../MAINTENANCE-SSH-TRUST.md). Tatsächlicher privilegierter Dispatch und Apply deaktiviert.

0.31.4 ersetzt den früher vorgeschlagenen apt-get clean-Entwurf durch engeren Archive-only-unlink-Kandidaten unter gehaltenen nativen Sperren. Siehe [APT-CLEANUP-CANDIDATE](APT-CLEANUP-CANDIDATE.md) für tatsächliche Implementierung, unabhängige gepinnte Nachprüfung und Freigabeschranke. Kein Apply-Einstieg aktiviert.
