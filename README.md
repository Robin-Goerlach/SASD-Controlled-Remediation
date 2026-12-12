# Historical safety archive / Historisches Sicherheitsarchiv

**Reference only — not active SCR code. Nur Referenz — kein aktiver SCR-Code.**

[English](#english) | [Deutsch](#deutsch) | [Active SCR project](https://github.com/Robin-Goerlach/SASD-Controlled-Remediation)

## English

### Where this comes from

SCR originated in the Ansible Operations Toolbox in [SASD Multi-Purpose Linux Server](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server), historical branch `feature/ansible-operations-toolbox`, directory `ansible-toolbox/`. During development, the toolbox grew from independently callable administration tools and playbooks into research on policy-controlled recovery. The owner separated that research into SASD Controlled Remediation (SCR) so both projects could develop independently without maintaining the same functionality twice.

### Why this archive exists

Created on 2026-12-12, before the original toolbox was cleaned up. The owner wanted to ensure that no useful implementation, test, fixture or design knowledge would be lost if files were later removed from the original active branch. The SCR development branch contains a selective import; this archive independently retains the complete two source snapshots, including files that are not part of SCR. If a missing dependency or historical contract is discovered later, recover the relevant material from the pinned archive instead of reimplementing it blindly.

### Contents and immutable references

| Archived path | Original source | Files / Git tree |
| --- | --- | --- |
| [ansible-toolbox/](ansible-toolbox/) | [0.36.5, cfbd2274ced3f23b44df0934cb0fc9e0363080d2](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/tree/cfbd2274ced3f23b44df0934cb0fc9e0363080d2/ansible-toolbox) | 342 / `f72c35a49329a8f0cbb6122ddcc62fa727159e06` |
| [scope-reset/ansible-toolbox/](scope-reset/ansible-toolbox/) | [Scope decision, aaf377e019269fb50cc4716478d80d42eef205bc](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server/tree/aaf377e019269fb50cc4716478d80d42eef205bc/ansible-toolbox) | 343 / `2662fca656b2a3fa2fd7bc959bc211538042231c` |
| [upstream-root-reference/](upstream-root-reference/) | Original root instructions and three CI workflows as inactive text | No active workflows |
| [LICENSE](LICENSE) | Original MIT notice | Unchanged |

The original, unmodified archive commit is [9483c79b5e09943bb60be90f15d3ee11a2ff13a9](https://github.com/Robin-Goerlach/SASD-Controlled-Remediation/tree/9483c79b5e09943bb60be90f15d3ee11a2ff13a9). This explanatory README is the only permitted change in this increment. Git deduplicates unchanged blobs. The two archived source tree hashes remain the definitive identities. This is snapshot preservation, not a transfer of all upstream commits or a backup of operational systems, private evidence or untracked files.

### How to use and preserve it

- Read-only research and selective recovery of missing source or tests, with provenance and review in the active SCR development branch.
- Never merge the archive into main or a development branch, execute historical helpers, install from this branch or treat historical examples as current authorization.
- Do not develop, reformat, translate or delete files inside the preserved trees. Keep this branch and the pinned original commit reachable. No force-push or history rewrite.
- Ordinary administration and independently callable playbooks remain owned by the original toolbox. Current SCR requirements and release gates prevail.
- Basic secret-pattern screening is not a comprehensive privacy or license audit. Never add private runtime evidence.

## Deutsch

### Woher stammt dieser Branch?

SCR entstand in der Ansible Operations Toolbox des Projekts [SASD Multi-Purpose Linux Server](https://github.com/Robin-Goerlach/SASD-Multi-Purpos-Linux-Server), im historischen Branch `feature/ansible-operations-toolbox` und Verzeichnis `ansible-toolbox/`. Aus einzeln aufrufbaren Administrationswerkzeugen und Playbooks entwickelte sich dort ein Forschungsprototyp zur richtliniengesteuerten Störungsbehebung. Der Projekteigentümer trennte diese Forschung als SASD Controlled Remediation (SCR) ab, damit beide Projekte eigenständig weiterentwickelt werden können, ohne dieselben Funktionen doppelt zu pflegen.

### Warum liegt dieses Archiv hier?

Am 12. Dezember 2026 wurde vor der Bereinigung der ursprünglichen Toolbox eine unabhängige Sicherung angelegt. Auch wenn dort später Dateien entfernt werden, sollen keine nützlichen Implementierungen, Tests, Fixtures oder Entwurfsentscheidungen verloren gehen. Der SCR-Entwicklungsbranch enthält eine gezielte Auswahl; dieses Archiv enthält dagegen beide vollständigen historischen Quellstände, auch diejenigen Dateien, die nicht zu SCR gehören. Wird später eine fehlende Abhängigkeit oder ein früherer Vertrag entdeckt, dient das fixierte Archiv der gezielten Wiederherstellung statt einer Doppelentwicklung.

### Inhalt und Herkunft

Die Tabelle im englischen Abschnitt enthält die exakten Quellcommits, Pfade, Dateianzahlen und Git-Tree-Prüfsummen. Der erste Stand umfasst 342 Dateien (0.36.5), der zweite 343 Dateien nach der Entscheidung zur Rückkehr der ursprünglichen Toolbox zu ihrem eigentlichen Umfang. Die ursprüngliche MIT-Lizenz und die Root-Anweisungen sowie drei CI-Workflows bleiben erhalten; letztere liegen ausschließlich als inaktiver Text vor.

Der unveränderte ursprüngliche Archivcommit ist [9483c79b5e09943bb60be90f15d3ee11a2ff13a9](https://github.com/Robin-Goerlach/SASD-Controlled-Remediation/tree/9483c79b5e09943bb60be90f15d3ee11a2ff13a9). Nur diese erklärende README wird in diesem Arbeitsschritt verändert. Die beiden historischen Quellbäume behalten ihre Prüfsummen. Das Archiv ist keine vollständige Übernahme der Git-Historie und keine Sicherung realer Betriebssysteme, privater Nachweise oder nicht versionierter Dateien.

### Nutzungs- und Erhaltungsregeln

- Ausschließlich lesende Recherche und gezielte Wiederherstellung fehlender Quellen oder Tests mit Herkunftsnachweis und Review im aktiven SCR-Entwicklungsbranch.
- Archiv niemals nach main oder in einen Entwicklungsbranch mergen, historische Helper ausführen oder aus diesem Branch installieren. Historische Beispiele sind keine aktuelle Autorisierung.
- Keine Weiterentwicklung, Umformatierung, Übersetzung oder Löschung innerhalb der gesicherten Quellbäume. Branch und fixierten ursprünglichen Commit erhalten; kein Force-Push oder Umschreiben der Historie.
- Allgemeine Administration und unabhängig aufrufbare Playbooks bleiben Aufgabe der ursprünglichen Toolbox. Aktuelle SCR-Anforderungen und Freigabeschranken haben Vorrang.
- Einfache Secret-Musterprüfung ersetzt kein umfassendes Datenschutz- oder Lizenzaudit. Keine privaten Betriebsnachweise hinzufügen.

Weitere Informationen: [SCR-Herkunftsdokumentation](https://github.com/Robin-Goerlach/SASD-Controlled-Remediation/blob/014e6dfc5159032a1ca474d5ea3bfb7e23c69a52/docs/PROVENANCE.md) und [historische Vollständigkeitsprüfung](https://github.com/Robin-Goerlach/SASD-Controlled-Remediation/blob/014e6dfc5159032a1ca474d5ea3bfb7e23c69a52/docs/HISTORY-REVIEW-0.30.md).
