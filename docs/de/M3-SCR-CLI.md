# M3.4 — SCR-Kommandozeileneinstieg für Entwicklung

Baseline `8261e437747f87bd3c43d021a9071cf1a73ceeba`: [CI 49028940204](https://github.com/Robin-Goerlach/SASD-Controlled-Remediation/actions/runs/49028940204) bestanden. FR-01/03/04/18, NFR-04/08; D03/D06 CLI-Entscheidung: genau ein installierter Konsoleneinstieg, scr = sasd_admin.scr_cli:main. Ersetzt bewusst die Null-Entry-Point-Importbaseline nur für SCR; alle 51 übernommenen historischen Kommandos bleiben ausgeschlossen. Bisherige Modulaufrufe bleiben möglich. Keine freigegebene stabile API oder native Funktion.

Aufruf aus isolierter nichtprivilegierter Umgebung mit installiertem Entwicklungswheel und separat geprüftem Checkout. Kein Standard-Inventory oder -Quellpfad.

```sh
scr --help
scr --version
scr preview --source-root /absolute/reviewed/checkout --inventory /absolute/private/hosts.yml < request.json
scr policy-check --source-root /absolute/reviewed/checkout --inventory /absolute/private/hosts.yml < request.json
scr transport-preview --source-root /absolute/reviewed/checkout --inventory /absolute/private/hosts.yml < request.json
scr build-review-artifact --source-root /absolute/reviewed/checkout --output /absolute/private/staging/h05.zip
```

Vier ursprüngliche lokale Unterbefehle, feste Weiterleitung an vorhandene geprüfte Module; keine beliebigen Kommandos, freien Argumente, Richtlinienüberschreibung, sudo, Zielkontakt oder Apply. Drei Auftragsbefehle behalten versionierten JSON-/Exitvertrag und begrenzte stdin-Eingabe; argparse-Nutzungsfehler Exit 2 ohne Ergebnis. Artefaktbefehl eigener bestehender JSON-Vertrag, schreibt nur neue lokale Staging-ZIP. Hilfe/Version importieren keine operativen Module. Exakte Entry-Metadaten, echter installierter Skripttest, Deinstallation und alle bisherigen Paritäts-/Legacy-Abwesenheitsprüfungen bleiben erhalten; Wheel-Prüfung erlaubt ausschließlich diesen Konsoleneinstieg. Keine native Abnahme. Nächste Arbeit: lokale lesende Voraussetzungenprüfung und Review des Merge-Kandidaten; Merge nach main benötigt Eigentümerfreigabe.

Der fünfte lokale Unterbefehl [doctor](M3-SCR-DOCTOR.md) prüft Voraussetzungen ohne Programmstart oder Installationsreparatur.
