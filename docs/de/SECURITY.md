# Sicherheitsrichtlinie

[Englisches Original](../../SECURITY.md)

SASD Controlled Remediation (SCR) ist ein experimentelles Linux-Wiederherstellungsprojekt. Dieses Dokument beschreibt das Sicherheitsmodell, den aktuellen Freigabestatus und den vorgesehenen Meldeprozess. Es ist weder Sicherheitszertifizierung noch Bereitstellungsanleitung oder Berechtigung zur Ausführung privilegierter Operationen.

## Unterstützte Versionen und aktueller Status

| Version / Artefakt | Status |
| --- | --- |
| SCR-Produktivfreigaben | Keine |
| SCR main am ursprünglichen Dokumentationsstand | Nur Grundlagen, keine importierte Laufzeit |
| SCR-Importbranch | Experimenteller vorläufiger Quellstand; erste unabhängige CI bestanden; keine native Freigabe; Review offen |
| Upstream-Toolbox 0.36.5 | Experimenteller Quellprototyp, zur Extraktion eingefroren; kein produktives natives Apply |
| Zukünftige SCR-Laborartefakte | Nur exakt geprüftes Profil/Commit/Artefakt; kein impliziter Produktivsupport |

Es gibt noch keine unterstützte Produktivversion oder garantierte Dauer der Sicherheitswartung. Versionsmatrix, Sicherheitsupdate-Richtlinie und Upgrade-Verfahren müssen vor Betriebsfreigabe festgelegt werden. Erfolgreiche Quell-CI bedeutet keine sichere Zielinstallation. Alte und neue experimentelle Änderungspfade nicht aktivieren.

## Schwachstellen melden

Vermutete Sicherheitslücken bitte privat an den Maintainer melden. Falls GitHubs private Schwachstellenmeldung aktiviert ist, die Funktion **Security → Report a vulnerability** des Repositories verwenden. Andernfalls einen verifizierten privaten Kontakt suchen; keine sensiblen Details öffentlich posten, nur um Kontakt herzustellen. Dieses Dokument behauptet weder aktivierte private Meldungen noch nennt es eine unverifizierte E-Mail-Adresse.

Gewöhnliche nicht sensible Fehler im Issue-Tracker melden. Sicherheitsberichte sollen exakten betroffenen Commit/Artefakt, Operation/Profil, Umgebung, Annahmen, beobachtetes Verhalten, erwartete Grenze, Auswirkungen und minimale sichere Reproduktion mit synthetischen Daten oder entbehrlichem System enthalten. Hostnamen, private Adressen, Zugangsdaten, tatsächliche Richtlinien, Rohlogs, Versuchs-IDs und reale Vorfallnachweise schwärzen bzw. entfernen. Keine Geheimnisse als Beweis übermitteln.

Keine Systeme testen, die einem nicht gehören oder für deren Prüfung keine ausdrückliche Autorisierung besteht. Keine experimentellen privilegierten Helper auf Produktivhosts ausführen, fremde Ressourcen verändern oder native Sperren umgehen, um Auswirkungen zu demonstrieren. Offenlegung mit Maintainer koordinieren; keine feste Reaktions- oder Patchfrist versprochen. Formeller Meldekontakt und unterstützter Freigabeprozess sind offen (D13).

Vorgesehener Maintainer-Prozess: privat bestätigen und priorisieren; mit begrenzten synthetischen/entbehrlichen Nachweisen reproduzieren; betroffene Profile und Versionen bewerten; Nachweise erhalten und gegebenenfalls betroffene Operationen vorübergehend verweigern; fokussierte Korrektur mit Regressionstests entwickeln; Paketierung und Digests prüfen; Gegenmaßnahmen kommunizieren und Veröffentlichung nach Review koordinieren. Keine Exploit-Details, Kundendaten oder privaten Nachweise in öffentlicher CI oder Issues. Keine Behauptung, dass dieser Prozess bereits personell besetzt oder automatisiert ist.

## 1. Sicherheitsziele und Vertrauensannahmen

SCR soll Korrekturen auf eine bekannte Aktion, exakte Ressource und explizite administrative Autorität begrenzen, mit aktuellen Nachweisen, begrenzter Ausführung und unabhängiger Ergebniserfassung.

Vertrauenswürdige Komponenten einer zukünftigen abgenommenen Bereitstellung sind Administrator/Richtlinieninstanz, Kernel, OS-Identitäts- und Dateisystemmechanismen, verifizierte Zielidentität, vertrauenswürdiger Installationspfad und geprüfte Helper-/Laufzeitabhängigkeiten. Controller-Anforderungen sind keine Zielautorität; Monitoring ist kein vertrauenswürdiger Rechteaussteller. Öffentliches Repository, externe Ereignisse, Benutzerdaten und native Ausgaben werden nicht blind vertraut.

Das Modell schützt nicht vor vollständig kompromittiertem root, Kernel, Hypervisor, vertrauenswürdigem Administrator oder bösartigem zugrunde liegendem Speicher. Bösartige Controller können weiterhin legitime Leseeffekte oder Denial of Service innerhalb erlaubter Rechte verursachen. Stärkere Attestierung, Hardwarevertrauen und verteilte adversarielle Koordination sind weder implementiert noch vorausgesetzt. SCR ersetzt OS-Zugriffskontrollen nicht.

## 2. Bedrohungsmodell

| ID | Bedrohung | Vorgesehene Gegenmaßnahme | Restrisiko / Abnahme |
| --- | --- | --- | --- |
| TH-01 | Gefälschte oder alte Monitoring-Anforderung | Exakte typisierte Operation, explizites Ziel, aktuelle Nachweise, unabhängige Berechtigungen | Alarmkorrektheit nicht garantiert; Aufrufer kann unnötige Arbeit anfordern |
| TH-02 | Falscher Host/Konto oder SSH-Abfangen | Unabhängige Hostkey-Aufnahme, exakter Pin, delegierte lokale Identität und erneute Validierung | Kompromittierter gepinnter Host/administrative Schlüsselverwaltung außerhalb des Nachweises |
| TH-03 | Rechteausweitung oder Argumentinjektion | Fester Helper-Einstieg, validierte Argumente, keine Shell/Durchleitung, isolierter Interpreter, minimale Rechte | Native Parser und installierter Code benötigen Review |
| TH-04 | Richtlinienmanipulation oder abgelaufene Absicht | Vertrauenswürdige root-eigene Dateien, striktes begrenztes Schema, Uhr-/Fensterprüfung und Wiederholungsprüfungen | Uhrmanipulation und externe privilegierte Schreiber bleiben Risiken |
| TH-05 | Absichtlicher Stopp/Vorfallisolation | Expliziter Sollzustand, Stoppeinstufung und positive aktuelle Freigabe | Alte H14-Prüfung noch nicht koordiniert; Rennen mit externen Akteuren bleibt |
| TH-06 | Pfadtraversierung, Symlink/Hardlink, Mount-/Inode-Austausch | Feste Bereiche, nofollow/vertrauenswürdiger dirfd, Metadatenprüfungen, Identitätsprüfung vor/nach Operation | TOCTOU und nicht unterstützte Layouts/native Seiteneffekte benötigen Profilreview |
| TH-07 | Gleichzeitige native Transaktion oder konkurrierende SCR-Anforderung | Kooperative Sperre und dauerhafte Reservierung; tatsächliches natives Sperrprotokoll separat erforderlich | Fehlende Marker bedeuten keinen Sperrerwerb; Administratoren müssen nicht kooperieren |
| TH-08 | Unterbrochener Versuch, voller Datenträger, Absturz, Replay oder Rollback | Exklusive synchronisierte Datensätze, Boot-/Uhrprüfungen, Teilzustand erhalten, keine Rückerstattung | Speicherdauerhaftigkeit und VM-Rollback/externer root benötigen reale Abnahme |
| TH-09 | Gefälschter Erfolg, alte PID/Socket, unabhängiger positiver Zustand | Strikter Decoder, unabhängige Baseline/Nachprüfung, Identität und mehrere Beobachtungsrunden | Ausgewählte Beobachtungen sind kein Kausalitätsnachweis oder Beleg kontinuierlicher Verfügbarkeit |
| TH-10 | Verlust von Nachweisen/Daten durch breite Wiederherstellung | Expliziter Schutzbereich, Aufbewahrungs-/Vorfallprüfung und Negativtests | Metadatenvergleich ist kein vollständiger Byte-Integritätsnachweis |
| TH-11 | Ressourcenerschöpfung durch riesige Ausgaben, Graphen, Scans oder Hänger | Begrenztes Parsing, Traversierung, Ausgabe und Fristen | Kernel-I/O und entfernte Terminierung können kooperative Budgets überschreiten |
| TH-12 | Abhängigkeits-/Supply-Chain-Austausch oder unbeabsichtigte Artefaktänderung | Geprüfte fixierte Quellen/Artefakte, deterministischer Build, CI mit minimalen Rechten | Digest allein ist weder Signatur noch Attestierung oder Quellvertrauen |
| TH-13 | Öffentliches Datenleck beim Import, Test oder Bericht | Inhalts-/Historienprüfung, inerte Fixtures, Ausgabeminimierung, private Nachweise | Secret-Scanner beweist keine Abwesenheit; alle veröffentlichten Daten prüfen |

Gegenmaßnahmen auf SEC-01–07 und relevante FR/NFR in [REQUIREMENTS](../REQUIREMENTS.md) sowie T01–T14 in [ROADMAP](../ROADMAP.md) zurückführen. Offene Gegenmaßnahmen bleiben Freigabeblocker des betreffenden Profils. Keine Sicherheitseigenschaft aus Tests anderer Distributionen oder Operationen ableiten.

## 3. Identität, Rechte und Richtlinien

Ein explizites Ziel je Anforderung. SSH-Identität über genehmigten vertrauenswürdigen Kanal unabhängig bestätigen und exaktes Hostkey-Matching erhalten. Geänderte Hostkeys nicht automatisch akzeptieren; gewöhnlicher known_hosts-Erfolg entspricht nicht dem erforderlichen Pin. Lokales Zielkonto/UID und Operationsrichtlinie prüfen, nicht nur Controller-Aussagen oder vom Aufrufer gesetzte Umgebung.

Controller- und Zielrechte trennen. Zukünftige Ziel-Helper werden durch administrativ geprüften vertrauenswürdigen Prozess installiert und exponieren nur die exakte Operation. Übernommene Check-only-Helper sind mit festen ausführbaren Pfaden, exakten Argumenten, administrativ kontrollierten Dateien und isoliertem Interpretermodus entworfen. Kein allgemeines Python, keine Shell, unbeschränktes sudo, breites Ansible become oder implizite Rechteerhöhung. Kein beschreibbarer Checkout als root. Keine automatische sudoers-/Richtlinienprovisionierung bei Extraktion oder Standard-CI. Tatsächlicher Befehl, Eigentümer, Modus, Umgebung, Abhängigkeiten und Rechtevorschrift müssen vor Laborinstallation abgenommen sein.

Berechtigungen müssen explizit, begrenzt und aktuell sein. Controller- und Zielbeschränkungen werden geschnitten. Fehlende, ungültige, alte oder nicht passende Nachweise verweigern. Genehmigung ist kein aufruferkontrollierter Boolean, Digest, Request-ID, erfolgreicher Check oder Review-Verweis. Weder Controller noch Monitoring-Anforderung dürfen zusätzliche Zielautorität erzeugen.

Im übernommenen Dienstmodell blockieren fehlende Freigabe und jede nicht freigebende Sperre; Ablauf hebt sie nicht auf. Geprüfte Restart-Einstufung und aktueller passender clear-Datensatz sind zusätzliche Voraussetzungen, keine hinreichende Autorisierung. Ein aus Sicherheitsgründen isolierter oder absichtlich gestoppter Dienst darf nicht reaktiviert werden, weil er enabled ist oder Monitoring Ausfall meldet. Gemeinsame H14-/Aktivierungsdurchsetzung und Sperraktualisierungsprotokoll bleiben offene Schranken vor nativem Start. Alte H14-Logik nicht als Umgehung verwenden.

## 4. Sichere Ausführung, Persistenz und Verifikation

Kein nativer Apply-Pfad ist derzeit genehmigt. Jede zukünftige freigegebene Operation braucht exakt abgenommenes Profil und separate Autorisierung von Ziel, Operation und Bereitstellung. Fester Adapter mit begrenzten Eingaben und geprüfter nativer Semantik; keine generischen Ersatzbefehle, beliebigen Pfade/Unit-Namen oder Ausweitung des Bereinigungsbereichs bei Fehler.

Kooperatives flock koordiniert nur teilnehmende SCR-Prozesse in seiner Domäne. Native Paketmanager und systemd können unabhängig arbeiten. Native Sperrdauer, Seiteneffekte, externe Akteure und Sperrreihenfolge müssen verstanden und getestet werden. Sperrmarker nicht entfernen, um Fortschritt zu erzwingen.

Versuch vor Änderung reservieren und dauerhafte Buchung an vertrauenswürdigen Zustandspfaden erhalten. Aktuelle One-shot-Profile füllen ihr Budget nie automatisch wieder auf. Fehlerhafte/partielle Datensätze und fehlenden Abschluss als blockierende/unklare Nachweise erhalten. Prozessende, Timeout, Neustart, fsync-Fehler oder erfolgreiche ausgewählte Beobachtung autorisieren keinen Retry. Zustandshistorie bei Upgrade/Deinstallation erhalten; kein stiller Reset. VM-Snapshots und externe root-Aktionen können Persistenzannahmen ungültig machen; keine Rollback-Resistenz ohne abgenommenen Entwurf behaupten.

Nachprüfung muss unabhängigen Zustand/Funktion messen, passende Identität binden und nicht verfügbare Daten von unerfüllter Bedingung unterscheiden. Kein Reparaturerfolg allein aus nativem Rückgabecode, positiven Beobachtungen oder benutzergeliefertem Beleg. Unsicherheit erhalten, wenn Aktion erfolgt sein könnte, aber Nachweise fehlen. Keine privaten Versuchs-IDs externen Aufrufern exponieren oder als Autorität behandeln. Kooperative Fristen sind keine harte Präemption; unknown melden, wenn Terminierung nicht feststellbar ist.

Nachweiserhalt ist Anforderung, kein optionales Logging. Keine generische Entfernung von Logs, Benutzerdaten, Backups, Datenbanken, Integritätsbaselines oder Wiederherstellungsmaterial. H15 verlangt exakte synthetische Fixture und Vorfall-/Aufbewahrungsprüfung; keine beliebigen Signale oder Löschung realer Beweise. Bei Paketcache-Arbeit paketbezogenen Bereich, Wiederbeschaffbarkeit und effektive native Einstellungen feststellen; Vergleiche geschützter Metadaten beweisen keine vollständige Integrität. Nicht unterstütztes Layout blockiert; keine Produktionsmounts oder Sicherheitskonfiguration ändern, um Checks bestehen zu lassen.

## 5. Öffentliches Repository und Datenverarbeitung

Dieses Repository ist öffentlich. Keine Zugangsdaten, privaten SSH-Schlüssel, realen Inventare, realen Berechtigungen/Sperren, Maschinenkennungen, Vorfalllogs, aufgezeichneten Prozessargumente, nativen Rohdiagnosen, privaten Versuchsdatensätze oder vertraulichen Organisationsdetails committen. Synthetische Beispiele ohne Autorität verwenden (null grant, abgelaufene nicht freigebende Sperre, reine Dokumentationsplatzhalter). Vorgesehene Importdateien, ausführbare Skripte, generierte Artefakte und zu übertragende Historie prüfen. Vorhandensein upstream ist keine automatische Erlaubnis zur Wiederveröffentlichung.

Reale Labornachweise getrennt an genehmigtem privatem Ort mit minimalem Zugriff und angemessener Aufbewahrung halten. Öffentliche Berichte dürfen bereinigte Testergebnisse, Commit-/Artefakt-Digests, unterstützte Umgebungsversionen und undurchsichtige nicht sensible Referenzen enthalten. Keine tatsächlichen Richtlinienreferenzen veröffentlichen oder privaten Host durch Kombination harmloser Felder identifizierbar machen. Ausführliche Roh-stderr/stdout bei sensiblen Fehlern vermeiden. Keine geheimnishaltigen argv/Umgebungsdaten loggen. Zukünftige betriebliche Aufbewahrungs-, Redaktions- und Zugriffsrichtlinien benötigen Review; keine zentrale Nachweisdatenbank vorausgesetzt.

Wenn ein Geheimnis oder private Daten versehentlich committet wurden, weitere Veröffentlichung stoppen, Maintainer privat informieren, exponierte Geheimnisse als möglicherweise kompromittiert behandeln und Rotation/Widerruf organisieren. Historienumschreiben, Löschung und Vorfallreaktion benötigen ausdrückliche Maintainer-Koordination; nicht still Quelle umschreiben oder Untersuchungsnachweise vernichten. Entfernen einer öffentlichen Datei garantiert nicht Entfernung aus Klonen, Forks oder Caches.

## 6. Lieferkette, CI und Freigabe

Ursprüngliches MIT-Copyright erhalten und Drittanbieterlizenzen prüfen. Extraktion auf exakte Quell-SHA fixieren und Datei-Hashes/Transformationen dokumentieren. Import und Verhaltensänderungen in separaten Commits. Abhängigkeiten, native Werkzeuge und Helper-Bundle-Closure prüfen. Bewegliche Branches nicht als implizit vertrauenswürdige Abhängigkeiten akzeptieren. Artefaktidentität und Herkunft prüfen; passender SHA-256 belegt Konsistenz mit erwarteten Bytes, keine Signatur oder vollständige Prozessattestierung.

Standard-CI unprivilegiert mit entbehrlichen synthetischen Daten, lesenden Tokenrechten wo ausreichend, geprüften fixierten Actions und ohne Produktionszugangsdaten oder Netzwerkziele. Skripte vor Ausführung prüfen. Standardtests frei von tatsächlicher sudo-Installation, Systemänderung und realem Zielzugriff halten. Unerwartete Test-Skips oder geänderte Helper-Bytes melden und prüfen statt still normalisieren.

Vor Freigabe einer Operation tatsächliche Zielumgebung, genehmigte Artefakt-/Rechtegrenze, native Nebenläufigkeit und Fristverhalten, Negativtests, unabhängige Vor-/Nachbedingungen, geschützten Zustand, Absturz-/Rollback-Recovery, Installation/Upgrade/Deinstallation, Betreibereskalation und Restrisiko dokumentieren. Jede Operation-/Provider-/Layout-Kombination separat abnehmen. Sicherheitskorrektur oder erfolgreiche CI öffnet keine Freigabeschranke automatisch. Native Ausführung bleibt bis zu ausdrücklich geprüfter Entscheidung verweigert.

Siehe [Architektur](../ARCHITECTURE.md), [Anforderungen](../REQUIREMENTS.md), [Extraktionsplan](../EXTRACTION-PLAN.md) und [Roadmap](../ROADMAP.md) für zugehörige Entwicklungs- und Abnahmekontrollen.
