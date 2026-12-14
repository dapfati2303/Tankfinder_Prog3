# Sprint 3 (19.11.–02.12.2026)

## Rollen
- Product Owner: Paul Thurner
- Scrum Master: Paul Thurner
- Entwicklung: Adrian Pfatischer, Julian Fischer, Raphael Goester

## Planning
**Sprintziel:** Die Karte zeigt echte Spritpreise von Tankerkönig rund um den Standort des Nutzers. Das Request-Limit wird eingehalten, und Testdaten bleiben als Fallback nutzbar.

| # | Issue | Wer | Stand 02.12. |
|---|---|---|---|
| 30 | API-Format für Standort erweitern (`lat`, `lng`, `radius`, `dist`, 429) | Paul | ✅ |
| 31 | Echte Tankerkönig-Antwort als Testdatei | Paul | ✅ |
| 44 | README überarbeiten (Sprintziel, Technik, Start-Anleitung) | Paul | ✅ (im Sprint ergänzt) |
| 32 | TankerkoenigClient: Grundgerüst und API-Key aus `.env` | Adrian | ✅ |
| 33 | TankerkoenigClient: `search()` | Adrian | ✅ |
| 34 | TankerkoenigClient: Cache und Request-Limit | Adrian | ✅ |
| 35 | Flask: `/api/stations` mit Standort und umschaltbarer Datenquelle | Adrian → **Paul übernommen** | ✅ |
| 36 | Flask nutzt StationList | Julian | ✅ |
| 37 | `StationList.from_api()` | Julian | ✅ |
| 38 | Karte: Standort per Browser | Raphael (Ortssuche, Radius) + **Paul übernommen** (Geolocation, Fallback) | ✅ |
| 39 | Karte: Fehlermeldungen und Lizenzhinweis | Raphael → **Paul übernommen** | ✅ |
| 55 | Hotfix: `/api/stations` gab nach Merge von #54 Fehler 500 | Paul | ✅ |
| – | Code auf Englisch (Bewertungskriterium) | Julian | ✅ |

## Review (03.12.2026)
- **Sprintziel erreicht.** Mit `DATENQUELLE=api` zeigt die Karte echte Preise von Tankerkönig rund um den Standort (Browser-Standort oder Ortssuche), das Request-Limit wird über Cache und 60-Sekunden-Sperre eingehalten, mit `DATENQUELLE=csv` laufen weiter die Testdaten.
- Neu: Tankerkönig-Client mit Key aus `.env`, Cache und Request-Limit; `StationList.from_api()`; umschaltbare Datenquelle in Flask; Ortssuche, Radius, „Mein Standort“; verständliche Fehlermeldungen und Lizenzhinweis.
- Qualität: Code auf Englisch, README mit Technik-Begründung und Start-Anleitung, 12 automatische Tests mit pytest und Test-Doubles (`FakeClient`, `unittest.mock`).
- Drei Issues (#35, #38, #39) hat der PO am letzten Sprinttag übernommen, damit das Sprintziel erreicht wird.
- Feedback des Professors: _TODO ergänzen._

## Retro (03.12.2026)
**Gut gelaufen**
- Kleine Issues und „Blocked by“ haben Abhängigkeiten sichtbar gemacht.
- Schnittstellen passten zusammen, weil sie vorher in `docs/api.md` festgelegt waren.
- Reviews haben echte Probleme gefunden: API-Key in Fehlermeldungen, `NaN` statt `null` bei fehlenden Preisen.

**Nicht gut gelaufen**
- Pull Requests lagen tagelang, vieles wurde erst am letzten Sprinttag fertig.
- Ein PR wurde ohne Review gemergt und hat `main` kaputt gemacht (jede Suche Fehler 500); der Hotfix wurde ebenfalls ohne Review gemergt.
- Blockierende Aufgaben (auch die des PO) kamen erst in der zweiten Sprintwoche.
- PO war zugleich Scrum Master, keine Rotation.

**Maßnahme für Sprint 4**
- _TODO: die beschlossene Maßnahme + verantwortliche Person, z. B. „Branch Protection auf main, niemand mergt ohne Approve – verantwortlich: Adrian“._
