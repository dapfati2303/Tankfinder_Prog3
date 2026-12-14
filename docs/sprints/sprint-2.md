# Sprint 2 (05.11.–18.11.2026)

## Rollen
- Product Owner: Paul Thurner
- Scrum Master: Paul Thurner
- Entwicklung: Adrian Pfatischer, Julian Fischer, Raphael Goester

## Planning
**Sprintziel:** Erste lauffähige Version mit Testdaten: Tankstellen lassen sich nach Spritsorte, Höchstpreis und Öffnungsstatus filtern und erscheinen auf einer Karte.

| Aufgabe | Wer | Pull Request |
|---|---|---|
| Testdaten (`data/tankstellen.csv`) und API-Vertrag (`docs/api.md`) | Paul | #23 |
| Flask-Backend mit `/api/info` und `/api/stations` | Adrian | #26 |
| Klasse `StationList` (Filtern, Sortieren, Auswerten) | Julian | #29 |
| Leaflet-Karte mit Markern und Popups | Raphael | #40 |

## Review
- **Sprintziel erreicht**, alle vier Aufgaben sind in `main`, Version **0.2.0**.
- Demo: App starten, Filter „bis 1,87 €, nur geöffnete“ → 2 Marker (BayWa, Avia).
- Alle Testwerte aus `docs/api.md` stimmen.

## Retro
**Gut gelaufen**
- Der API-Vertrag in `docs/api.md` hat sich bewährt: Backend und Karte konnten parallel entwickelt werden.
- Reviews haben echte Fehler vor dem Merge gefunden (falsch kodierte `requirements.txt`, falscher Spaltenname in `StationList`, Tippfehler im JSON).
- Der Tipp des Professors, Aufgaben kleiner zu schneiden, wurde bei `StationList` umgesetzt.

**Nicht gut gelaufen**
- Mehrere parallele Branches haben dieselbe Datei neu angelegt → Merge-Konflikte, zwei Pull Requests mussten geschlossen werden.
- Die Karte wurde erst am letzten Sprinttag fertig, weil sie auf das Backend gewartet hat.
- Uneinheitlicher Git-Ablauf (Branch-Namen, Merge-Art).

**Maßnahmen für Sprint 3**
- Aufgaben in kleine Issues zerlegen (Sprint 3: 11 Issues statt 4).
- Abhängigkeiten im Board mit „Blocked by“ markieren; begonnen wird nur, was auf **Ready** steht.
- Aufgaben, auf die andere warten, an den Sprintanfang legen.
- Bei aufeinander aufbauenden Teilen erst abzweigen, wenn der vorige Pull Request gemergt ist.
