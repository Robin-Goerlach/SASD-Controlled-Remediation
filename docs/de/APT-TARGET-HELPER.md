# APT-Ziel-Helper — lokaler root-Sicherheitscheck, Apply deaktiviert

[Englisches Original](../APT-TARGET-HELPER.md). Historische Entwicklungsdokumentation; keine neue Ausführungsfreigabe.

Eigenständige zielseitige Python-Standardbibliothekskomponente, keine neue Controller-CLI oder automatische Installation. Vorhandener Controller-Precheck bettet nur gemeinsamen Beobachtungsabschnitt aus src/sasd_admin/apt_target.py ein. Separat geprüfte Zieldatei ergänzt lokalen root-seitigen Check. Kein Befehl dieser Version entfernt Pakete, löscht Cachedateien, ruft apt-get clean auf, erstellt native Sperrdateien oder installiert sudoers-Konfiguration.

## Lokale Konsolenvorbereitung (nur entbehrliche Debian-12/13-VM)

Exakten Quelltext der committeten Revision prüfen und SHA-256 erfassen. An VM-Konsole darf root-Administrator geprüfte Datei in privates root-eigenes Verzeichnis kopieren (z. B. /usr/local/libexec/sasd, kein Gruppen-/Welt-Schreibrecht), root-Eigentum Modus 0644. Alle Vorfahrenverzeichnisse und Python-Executable auf vertrauenswürdiges Eigentum prüfen. Nie benutzerbeschreibbaren Checkout oder benutzerkontrollierte virtuelle Umgebung als root ausführen. Kein automatischer Installer. Vorgesehener lokaler Aufruf der geprüften installierten Kopie:

    /usr/bin/python3 -I -S /usr/local/libexec/sasd/apt-cache-check.py --check

Kein sudo-Befehl für Monitoring-Konto. Noch nicht per sudo, SSH forced command oder Ansible become exponieren. Code prüft reale/effektive UID 0, isolierten Interpretermodus und keine site-Verarbeitung. Checks beweisen weder physische Konsolenpräsenz noch ursprüngliches Aufruferkonto; Laborbetreiber setzt Konsolenbeschränkung durch.

Zielrichtlinie getrennt von Controller-Richtlinie, ausschließlich lesend aus /etc/sasd-maintenance/apt-cache.json, Modus 0600, root-eigen, keine Links, keine gruppen-/weltbeschreibbaren Vorfahrenverzeichnisse. Keine Pfadüberschreibung oder Writer. Beispielrichtlinie grant=null, verweigert standardmäßig. Administrator kann feste Datei lokal prüfen und erstellen, keine bestehende Konfiguration überschreiben.

Anschauliche Struktur (keine einsetzbare Berechtigung):

    {
      "schema_version": 1,
      "grant": {
        "account": "ops",
        "uid": 1001,
        "not_before_utc": "2026-12-10T00:00:00Z",
        "expires_at_utc": "2026-12-11T00:00:00Z",
        "trigger_max_available_bytes": 1073741824,
        "required_min_available_bytes": 2147483648
      }
    }

Vorgesehenes non-root-Zielkonto und numerische UID müssen eindeutigem lokalem /etc/passwd-Eintrag entsprechen; _apt muss ebenfalls existieren. Nur lokale Dateikonten, keine LDAP-/NSS-Konten. root und _apt nicht Wartungskonto. Maximalgültigkeit 30 Tage, UTC [start,end), exakte Ganzzahlschwellen, nur Root-Mount. Richtlinie beweist weder aktuelle Aufruferidentität noch Remote-Autorisierung. Zukünftiger Dispatch muss tatsächliches Aufruferkonto und exakt genehmigten Host/Key binden, Controller-/Zielbeschränkungen schneiden; keine darf andere ausweiten. Kein Freigabetoken, Remote-Mutation oder wiederverwendbare Lease ausgegeben.

## Was Helper tatsächlich prüft

1. Root-seitige Richtlinien- und lokale Kontokonsistenz.
2. Effektiver Standard-APT-Cachepfad unter minimaler Umgebung, unterstütztes Debian, ext4/XFS, beschreibbarer Root-Mount, kein separater Cache-/Vorfahren-/Submount, erwartete root-eigene Verzeichniskette und keine unerwarteten sichtbaren Top-Level-Cacheeinträge. Wiederverwendung Controller-Preflight-Beobachtungslogik, keine Doppelimplementierung.
3. Debug::NoLocking fehlt oder explizit false; andere Werte blockieren.
4. Nichtblockierende POSIX-Record-Locks auf vorhandenen Standard-dpkg-Frontend-, dpkg-DB-, APT-Listen- und Archivsperrdateien versuchen. Vorhandene Dateien ohne create, truncate oder Symlink-Follow öffnen; reguläre root-eigene einfach verlinkte Inodes prüfen, Austausch beim Öffnen erkennen, doppelte Inodes ablehnen. Alle vier Sperren während Beobachtungschecks gehalten; Deskriptoren schließen bei normalem oder Fehlerexit. Fehlende/belegte Dateien blockieren, keine Sperrdatei erstellt/entfernt.
5. Cachebeobachtung unter Sperren wiederholen und partial prüfen. partial muss same-device, Modus 0700, root oder lokaler _apt-UID gehören und leer sein. Selbst legitimer Partialdownload blockiert ersten Kandidaten; nichts gelöscht.
6. candidate/not_needed/no_visible_reclaimable_packages aus beobachteten verfügbaren Bytes und Zielrichtlinie klassifizieren.

Helper hat gewöhnliche 20-Sekunden-Frist, jede apt-config-Abfrage fünf Sekunden/4 KiB Capture. Verzeichnis-/Dateigrenzen und nofollow reduzieren Risiko, keine Garantie gegen ununterbrechbares Kernelwarten, gleichzeitige Administratoränderung, Mountnamespaces oder kompromittierten privilegierten Host. Sperrerwerb beeinträchtigt vorübergehend andere Paketprozesse; kein Routinepolling, explizite Prüfung, kein völlig nebenwirkungsfreier Probe. Nach Freigabe kann anderer Prozess sofort sperren. Verfügbarkeit zum Prüfzeitpunkt keine Reservierung für zukünftigen apt-get-Aufruf; natives apt-get muss eigene Sperre erwerben. Feste Standardpfade absichtlich konservativ, kein Beweis, dass alle APT-Konfigurations-/Sperrpfade und Hooks Standard sind. Aktueller Helper etabliert keine dedizierte Wartungsserialisierung oder vollständige Konfigurationshook-Vertrauensgrenze.

## Ergebnisvertrag

Erfolgreiche Checks planned (candidate) oder not_needed, exit 0; keine sichtbaren freigebbaren Paketbytes blocked/7. Ungültige/unsichere Richtlinie/Layout, Sperrkonkurrenz oder nicht leeres partial blocked/7, fehlende/nicht verfügbare lokale Nachweise error/5, gewöhnliche Frist error/6, nicht unterstützte Argumente blocked/3. Native Fehler/Pfade nicht ausgegeben. Jede Antwort changed=false, apply_enabled=false, approval_granted=false, caller_identity_verified=false, verification_passed=null. Bei abgeschlossener Beobachtung meldet Helper, dass native Sperren gehalten und partial während Prüfung leer war; historische Beobachtungen, keine aktuellen Garantien.

Während Entwicklung kein tatsächlicher Ziel-Helper-Aufruf. CI testet Richtlinien-/Kontoparsing, entbehrliche Fixture-Dateien, realen Zwei-Prozess-POSIX-Sperrkonflikt, Sperrfreigabe, Symlink-/fehlende-Sperre-Ablehnung, gemeinsame Beobachtung und Apply-Verweigerung. Tatsächliches natives Debian-Sperrlayout, APT-Verhalten, Zielrechte und Dateisystem benötigen Wegwerf-VM-Konsolenabnahme gemäß [APT-CACHE-MAINTENANCE](APT-CACHE-MAINTENANCE.md).

## Vor Implementierung tatsächlichen Apply

Effektive APT-Konfiguration/Hooks, exakte native Pfade/Paketmanager-Nebenläufigkeit, Zielaufruferidentität, SSH-Hostkey-Bindung, unveränderlichen installierten Code, dedizierte Pro-Host-Operationssperre und strikt begrenzten Zielprivilegaufruf prüfen. Alle Bedingungen unmittelbar vor Änderung erneut prüfen; alte Prüfung nie als Genehmigung weitertragen. Natives apt-get clean verwaltet eigene Archivsperre; keine kollidierenden POSIX-Sperren beim Spawnen halten, native Sperren nie abschalten. Installierte Pakete, Paketdatenbank, fremde Daten und Logs erhalten. Freibytes danach unabhängig prüfen. Kein unbeschränktes sudo oder allgemeine Interpreterrechte. Erst nach Wegwerf-VM-Abnahme darf separat geprüfter Apply-Pfad aktiviert werden.

Referenzen:
https://manpages.debian.org/bookworm/apt/apt-get.8
https://manpages.debian.org/testing/apt/apt.conf.5.en.html
https://sources.debian.org/src/apt/3.3.8/apt-pkg/contrib/fileutl.cc

0.31.3 ergänzt getrennten delegierten Check-only-Einstieg, installierten Executable-Pfad und Aufruferidentitätsprüfung. Historisches Konsolenverfahren oben für --check weiter gültig; delegierte Nutzung braucht separate geprüfte Privileggrenze in [APT-DELEGATED-CHECK](APT-DELEGATED-CHECK.md). Kein Apply aktiviert.
