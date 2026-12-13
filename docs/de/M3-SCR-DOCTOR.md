# M3.4 — Lokale Voraussetzungenprüfung

Baseline `6c594bf2927d1ca8d8262fbeffd145a6865ab7d7`: CI 49029531602 mit 388 Regressionstests und installierter CLI bestanden. NFR-04/08, FR-18.

`scr doctor` prüft lokal Linux/Python, nichtprivilegierte Identität, virtuelle Umgebung, SCR-Distribution/Entry-Metadaten, PyYAML-Version und lokale PATH-Verfügbarkeit von ansible/ssh. Nur Paketmetadaten lesen, keine Programme starten, keine tatsächliche Executable-Version/Vertrauenswürdigkeit prüfen. Kein Netzwerk, Privilegwechsel, Installation, Konfigurationsreparatur oder Richtlinienschreiben. Ansible ist für lokale Vorschau nicht erforderlich; fehlende Transportwerkzeuge getrennt melden. Optionaler geprüfter absoluter Checkout nutzt vorhandenen H05-Prüfarchivvalidator im Speicher (keine ZIP-Datei). Explizites `--check-policy` benötigt auch den Quellpfad und nutzt erst nach Ressourcenprüfung den fest gebundenen vertrauensgeprüften Controller-Richtlinienleser/-parser. Keine Zielgrantprüfung oder Ausgabe von Grant-Metadaten. Fehlende, unlesbare oder abgelehnte Richtlinie unterscheidet sich von gültiger Struktur; leere gültige Richtlinie verweigert standardmäßig.

```sh
scr doctor
scr doctor --source-root /absolute/reviewed/checkout
scr doctor --source-root /absolute/reviewed/checkout --check-policy
```

JSON-Schema v1, Modus local-doctor. Exit 0/inspected: obligatorische lokale und ausdrücklich angeforderte Ressourcen-/Policy-Prüfungen bestanden; Exit 3/blocked: mindestens eine fehlgeschlagen. Warnung fehlender venv oder fehlender Transportwerkzeuge blockiert rein lokale Prüfung nicht. Argumentfehler Exit 2. lab_ready, native_accepted, approval_granted und execution_enabled immer false; target_readiness not_checked. Vorhandensein/Metadaten und Ressourcenkonsistenz belegen weder Executable-Vertrauen, native Kompatibilität, vollständige Installationsintegrität, Grant-Eignung noch Laborbereitschaft. CI nur Python 3.12; deklarierte Untergrenze 3.9 ist keine Supportzusage. Kein automatischer Reparaturmodus. Nächste Arbeit: M3-Branch konsolidieren und vor Eigentümerfreigabe zum Merge prüfen; native Laborprüfung separat gesperrt.