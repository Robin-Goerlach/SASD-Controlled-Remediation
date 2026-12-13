# M3 H05 — lokale Transportvorschau mit Hostkey-Pinning

FR-02/05, SEC-01/03. Baseline `161ea3036f4d0589dc97325ed566d57f4e6067b4`: [CI 49018582672](https://github.com/Robin-Goerlach/SASD-Controlled-Remediation/actions/runs/49018582672) mit 353 Regressionen und installierter Richtlinienprüfung bestanden.

Die explizite lokale Option `--prepare-transport` setzt `--check-policy` voraus. Sie nutzt die vorhandene Richtlinienprüfung und den eingefrorenen Hostkey-/Ansible-Builder. Nach exakter Auftragsübereinstimmung entsteht ein temporärer privater Arbeitsbereich unter /tmp: ein Inventory-Host, ein fest hinterlegter Ed25519-Hostkey und isolierte Ansible-Konfiguration. Geprüft werden Dateirechte, exakter Inventory-/Key-Inhalt und feste SSH-Optionen (keine geerbte SSH-Konfiguration, keine alternativen Known-Hosts-Dateien, kein DNS-Vertrauen, Proxy, Multiplexing, Passwort-/Keyboard-Interactive-Authentifizierung, Forwarding oder Key-Update). Unbekannte oder doppelte SSH-Optionen werden abgelehnt. Arbeitsbereich vor Rückgabe entfernt, danach lokaler Kontext und Richtlinie erneut validiert. Kein Prozessstart, keine Verbindung. Einzig neuer positiver Nachweis `transport_prepared=true` nach vollständiger lokaler Vorbereitung und Revalidierung. `host_key_verified=false`, target_readiness=not_checked, target_contacted=false, approval_granted=false, execution_enabled=false, verification_passed=null bleiben unverändert. Kein Schlüssel, Fingerabdruck, Konfigurationsinhalt, Pfad oder aufgelöstes Konto/Adresse ausgegeben. Fehler verweigern oder melden lokale I/O mit festen Reasons. Geänderter/widerrufener Pin oder Kontext nach Vorbereitung liefert keinen positiven Nachweis. Keine kryptographische Peer-Verifikation, Zielrichtlinieneignung oder zukünftige Ausführungsberechtigung behauptet.

Lokaler Aufruf ausschließlich in isolierter Entwicklungsumgebung mit separat administrierter Richtlinie und explizitem privatem Inventory:
```sh
python -m sasd_admin.scr_preview --source-root /absolute/reviewed/checkout \
    --inventory /absolute/private/hosts.yml --check-policy --prepare-transport \
    < examples/scr-preview-request.example.json
```

Sieben neue Tests: Arbeitsbereichentfernung, fehlende Richtlinie, geänderter Pin, manipulierte Konfiguration/Ziel/Key/Dateirechte, lokale I/O-Fehler und Fingerabdruckabweichung; Prozess-/Netzwerkzugriff verboten. Eingefrorene Transportimplementierung und importierte Quellen unverändert. Reale SSH-Fälle mit richtigem/falschem Key, native Zielrichtlinie und delegierte APT-Locks NICHT AUSGEFÜHRT; explizite Labor-VM-Genehmigung ausstehend.