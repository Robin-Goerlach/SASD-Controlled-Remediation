# M3 H05 lokale Vorschau — experimenteller Vertrag v1

Erster SCR-Merge verifiziert: main `b1a3979549074fbd6df889c1f9753dc13943a986`, [CI 49016642881](https://github.com/Robin-Goerlach/SASD-Controlled-Remediation/actions/runs/49016642881) erfolgreich. Neuer Entwicklungsbranch implementiert kleinsten rein lokalen H05-Auftrag/Preview (FR-01, FR-03, FR-04, FR-18). H05 APT-Archivbereinigung erster Kandidat, keine Zielabnahme oder Apply. Vorhandene APT-ID, Inventory-Namens-/Zielprüfung, Katalogleser und Integer-Schwellenprüfung wiederverwendet. Keine neue Laufzeitabhängigkeit oder installierte CLI.

## Eingabe und lokaler Aufruf

[Synthetischer Auftrag](../../examples/scr-preview-request.example.json) Version 1, exakte H05-Operations-ID, ein expliziter Inventory-Alias und beantragte Root-Mount-Byte-Schwellen. Ganzzahlen (keine Booleans), Trigger >= 0, Minimum >= 1, beide <= 2^64-1 und Trigger < Minimum. Beantragte Grenzen, keine Berechtigungen. Unbekannte/doppelte Schlüssel, nicht unterstützte Version/Operation, mehrere/Wildcard-Ziele, anderer Mount und über 8192 Bytes abgelehnt. stdin muss endliches JSON liefern; Bytegrenze garantiert keine harte Pipe-Lesefrist.

Aus geprüftem Checkout in eigener Entwicklungs-venv mit installiertem SCR-Wheel oder Quelle, mit explizitem synthetischem Inventory mit lab01 in sasd_targets und non-root-Konto:

```sh
python -m sasd_admin.scr_preview --source-root /absolute/reviewed/checkout \
    --inventory /absolute/private/hosts.yml < examples/scr-preview-request.example.json
```

Beispiel provisioniert keine Inventare/Rechte. Pfade sind explizite lokale Betreiberoptionen, nicht aus Auftrag gelesen. Bestehende vertrauenswürdige lokale Leser prüfen Katalog/Inventory. Kein Default-Inventory, Richtlinienlesen, SSH, Executable-Lookup, native Probe oder Änderung. Absolute .yml/.yaml-Inventardatei erforderlich. Keine allgemeine Befehls-/Apply-/Check-Dispatch-Option. Fehlende CLI-Optionen sind argparse-Nutzungsfehler, keine JSON-Auftragsergebnisse.

## Ergebnisvertrag

Schema 1, lokal erzeugte Korrelations-request_id (kein Grant/Token), execution_mode=local-preview. Erfolg: planned/Exit 0, validierter Alias, feste H05-ID, requested_constraints, Katalog-/Playbook-SHA256, local_validation_passed=true. Digests identifizieren beobachtete lokale Bytes, keine Signatur/Autorisierung. Alle Ergebnisse policy_checked=false, host_key_verified=false, target_readiness=not_checked, target_contacted=false, dispatch_attempted=false, changed=false, execution_enabled=false, approval_granted=false, verification_passed=null. Denied/Exit 3 bei ungültigem Auftrag/lokal abgelehnter Voraussetzung; error/Exit 5 bei nicht verfügbarer lokaler I/O. Nur feste Reason-Kennungen, keine rohen Aufträge, Pfade, aufgelöste SSH-Adresse/Konto oder Exceptions bei Fehlern. Keine positive Eignung oder effektive Richtliniengrenze aus lokaler Validierung ableiten.

## Tests und nächste Arbeit

Sechs Testmethoden für Erfolg, 20 ungültige Fälle vor Katalog-/Inventory-Lesen, inaktives/fremdes/root/unbekanntes Ziel, unsichere/fehlende Pfade, private Fehlerunterdrückung, unverändertes Inventory und begrenztes stdin. Ziel-/Prozess-/Netzwerkzugriff und Richtlinienlesen gemockt und verboten. Isolierter installierter Wheel-Vertrag prüft neue Preview ebenfalls. CI vor Erfolgsaussage beobachten. Kein übernommener Quellcode, Helper-Byte, Manifest oder Archiv verändert.

Nächste Arbeit: Ergebnisschema prüfen und eng begrenzte lokale Richtlinieneignung mit vorhandener maintenance_policy.evaluate. Kein Zielkontakt bis gesonderter Genehmigung, tatsächlichem Bookworm-Profil, verifizierter Hostidentität, Laborsnapshot und unabhängiger Konsole. Spätere Check-only-Helper benötigen gesonderte Bereitstellungs-/Rechteprüfung. Alle M4-nativen Schranken geschlossen.