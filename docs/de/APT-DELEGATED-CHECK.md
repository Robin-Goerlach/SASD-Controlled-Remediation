# Delegierte APT-Prüfung — 0.31.3

[Englisches Original](../APT-DELEGATED-CHECK.md). Historische Entwicklungsdokumentation; keine neue Ausführungsfreigabe.

Entwicklungskandidat. Ergänzt Controller-zu-Ziel-Check-only-Pfad mit festem, separat installiertem Executable und vorhandenem gepinntem SSH-Transport. Kein Apply-Befehl, keine Cachebereinigung oder automatische Installation. Durch diese Repositoryänderung keine Rechtekonfiguration installiert.

    playbookctl privileged-precheck maintain/filesystem/apt-cache-cleanup lab01 \
        -i /absolute/private/hosts.yml --source-root . --confirm-privileged-precheck

Nur nach expliziter Autorisierung entbehrlichen Debian-12/13-Laborhosts und Review beider Richtlinien und Zielrechte ausführen. Befehl kann vorübergehend native APT-/dpkg-Sperren erwerben; kein periodisches Monitoring. Controller prüft und revalidiert root-eigene Richtlinie und exakten Hostpin vor festem Ansible-Befehl (kein allgemeines become). Timeout standardmäßig 45 Sekunden. Zielbefehl ruft nur festes Check-only-Executable per nichtinteraktivem sudo auf. Keine benutzergelieferten Argumente, Pfade oder Interpreteroptionen durchgereicht.

## Zielinstallation und Privilegiengrenze (nur manuelles Laborreview)

Committetes apt_target.py und SHA-256 prüfen, lokaler root-Administrator installiert exakte Bytes als /usr/local/libexec/sasd/apt-cache-check, root-eigen Modus 0755, mit root-eigenen nicht beschreibbaren Vorfahrenverzeichnissen. Fester Shebang verwendet System-Python mit isoliertem Modus ohne site-Verarbeitung. Checkout nicht selbst als root ausführen. Keine automatische Installation oder sudoers-Datei geliefert. Separate lokale Richtlinie muss vorgesehenem Zielkonto und UID entsprechen. Siehe [APT-TARGET-HELPER](APT-TARGET-HELPER.md) für Check-only-Richtlinie.

Wenn Administrator delegierte Laborprüfungen aktivieren möchte, effektive sudo-Richtlinie mit visudo und sudo -l prüfen. Nur exaktes installiertes Executable mit einzelnem literalem --check-delegated als root, nichtinteraktiv, mit Umgebungsreset und NOSETENV erlauben; bevorzugt zusätzlich geprüfte Digestbindung. Nie Interpreter, beliebige Befehlsargumente, Shell, breites Ansible become oder unbeschränktes sudo gewähren. Keine vom Aufrufer gelieferten SUDO_*-Variablen, Python- oder APT-Einstellungen erhalten. Tatsächliches sudo muss aufrufendes Konto und numerische UID liefern. Helper behandelt Felder nur unter separat administrierter sudo-Grenze als vertrauenswürdig; kein kryptografischer Beweis, privilegierter Akteur kann sie fälschen. Vor Aktivierung andere effektive sudo-Berechtigungen prüfen. Keine Regel automatisch erzeugt/installiert.

Delegierter Pfad verlangt reale/effektive root-UID, isoliertes Python, exakten Installationspfad, vertrauenswürdige Dateieigentümer/-modi und keine Symlinks. SUDO_USER/SUDO_UID müssen aktueller lokaler Zielberechtigung und eindeutiger lokaler Kontodatenbank entsprechen. Berichtet Digest installierter Datei zum Prüfzeitpunkt; Controller vergleicht eigene installierte Helper-Quellbytes. Versionskonsistenzprüfung, keine Remote-Attestierung oder Beweis tatsächlich geladenen Executables bei kompromittiertem Host oder root-Rennen. Vorhandener lokaler --check-Pfad bleibt für Konsolenadministrator nutzbar und stellt keine delegierte Aufruferidentität fest. --apply abgelehnt.

## Kombinierte Nachweise

Beide Richtlinien unabhängig administriert. Effektiver Trigger ist min(Controllertrigger, Zieltrigger), erforderliche Mindestfreibytes max(Controllerminimum, Zielminimum). Erfolgreiche delegierte Prüfung muss konsistente Zielbeobachtungen, aktuelle Zielrichtlinie, korrektes Aufruferkonto, Helper-Digest/-Version, während Prüfung gehaltene native Sperren und leeres partial melden. Controller validiert vollständigen Erfolgs-Envelope und berechnet Ziel-/kombinierte Entscheidungen neu. Nicht passender Bericht, nativer Code ungleich null, stderr-Warnung oder fehlender Nachweis fail closed. Fehlgeschlagene rohe Helper-/sudo-Ausgabe nicht zurückgegeben. Keine Behauptung, Sperren bleiben nach Prüfung gehalten. Ergebnis bleibt execution_enabled=false, approval_granted=false, apply_enabled=false und verification_passed=null. Keine Aktion nach Kandidatenergebnis.

## Erforderliche Laborschranken vor zukünftigem Apply

- Tatsächliche SSH-Verbindung mit richtigem Pin und ausdrückliche Falschpin-Ablehnung.
- Exakte sudo-Regel mit vorgesehenem Konto; falsches Konto/UID, fehlende Richtlinie, abgelaufene Berechtigung, beliebige Argumente und Umgebungsüberschreibung müssen scheitern. Keine weiteren breiteren sudo-Rechte des Kontos bestätigen.
- Vertrauen in installierten Helper/Interpreter bestätigen; geänderte Version/Digest muss Controller ablehnen. Direkten lokalen Konsolenpfad separat prüfen. sudo-Verhalten Debian 12/13 bestätigen.
- Reale native APT-Sperren, unsicheres Layout, partial und effektive root-Konfiguration testen. Sowohl strengere Controller- als auch Zielschwellen testen. Keine Produktivplatten absichtlich füllen.
- Zielseitige Operationsserialisierung und root-seitige APT-Konfiguration/Hooks vor Apply-Implementierung prüfen. Keine Bereinigung oder Produktivbereitstellung durch Meilenstein autorisiert.

CI nutzt ausschließlich entbehrliche lokale Fixtures und gemockten nativen Dispatch. Reale sudo-, SSH- und Zieldateisystemabnahme offen.
