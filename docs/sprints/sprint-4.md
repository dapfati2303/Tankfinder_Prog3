# Sprint 4 (03.12.–16.12.2026)

## Rollen
- Product Owner: Paul Thurner
- Scrum Master: Paul Thurner
- Entwicklung: Adrian Pfatischer, Julian Fischer, Raphael Goester

## Planning
**Sprintziel:** Der Nutzer bekommt eine Route zur gewählten Tankstelle. Die Datenquellen sind objektorientiert gekapselt, und die Architektur ist im README dokumentiert.

| Issue | Story | Wer | Wartet auf | Pull Request | Stand |
|---|---|---|---|---|---|
| … | PO: Sprint 3 abschließen, Sprint 4 begleiten | Paul | – | #76, dieser PR | ✅ |
| #60 | API-Format für Route (`/api/route`) | Paul | – | #75 | ✅ |
| #61 | `Application` als Dataclass | Paul | – | #77 | ✅ |
| #62 | `StationSource`: Datenquellen nach SOLID trennen | Julian | – | #73 | ✅ |
| #63 | Karte: Countdown und Tank-Slot beim Request-Limit | Paul | – | #72 | ✅ |
| … | Branch Protection für `main` | Adrian | – | (Einstellung) | ✅ |
| #65 | `RouteClient` (OSRM) mit `Route`-Dataclass | Adrian | – | #79 | ✅ |
| #66 | Flask: `/api/route` | Adrian | #60, #65, #62 | #80 | ✅ |
| #67 | Karte: Symbol für Standort, günstigste Tankstelle grün | Raphael | #63 | #78 | ✅ |
| #68 | Karte: „Route hierher“ | Raphael | #66, #67 | #82 | ✅ |
| #69 | `Station` als Dataclass mit Properties | Julian | #62 | #81 | ✅ |
| #70 | Tests für `StationList` | Julian | – | #74 | ✅ |
| … | README: Architektur mit Klassendiagramm | Julian + Paul | #62, #65, #69 | dieser PR | ✅ |

## SOLID
**Problem 1:** `StationList.from_api()` kennt das Tankerkönig-Format (`isOpen`, `place`, `houseNumber`), `StationList` filtert und rechnet aber auch.
Prinzip: **S** (zwei Aufgaben in einer Klasse)
Entscheidung: Umwandlung in den Adapter `TankerkoenigSource` auslagern.
Stand: Die Quelle ist als Adapter gekapselt, die Feld-Umwandlung steckt aber noch in `StationList.from_api()` → offen für Sprint 5.

**Problem 2:** `app.py` wählte die Datenquelle mit `if DATENQUELLE == "api" … else …` und erzeugte den Tankerkönig-Client selbst.
Prinzip: **O** (jede neue Quelle = weiteres `elif`), **D** (Abhängigkeit fest eingebaut)
Entscheidung und Umsetzung (#62): abstrakte Basisklasse `StationSource` mit `CsvSource` und `TankerkoenigSource`, Auswahl über ein Dictionary in `create_source()`, `app.py` bekommt die Quelle beim Start (`SOURCE`) und ruft nur `SOURCE.load(...)` auf.

**Geprüft:**
- **L**: Beide Quellen haben `load(lat, lng, radius_km)` und liefern eine `StationList`.
- **I**: `StationSource` hat nur eine Methode, kein Verstoß.
- Beim Routing wurde **D** gleich mit umgesetzt: `app.py` hält einen austauschbaren `ROUTER`, Tests setzen einen Fake ein.

## Entwurfsmuster
**Gewählt:**
- **Factory:** `create_source()` wählt die Datenquelle über ein Dictionary statt `if/elif`.
- **Adapter:** `TankerkoenigSource` passt die Tankerkönig-API an unsere Schnittstelle `StationSource` an.

**Geprüft, nicht nötig:** **Strategy**. Wir sortieren nur nach Preis. Erst wenn z. B. eine Sortierung nach Entfernung dazukommt, wäre Strategy sinnvoll.

## Review (17.12.2026)
- **Sprintziel erreicht.** In der Karte gibt es bei jeder Tankstelle „Route hierher“: Die Route erscheint als Linie mit Entfernung und Fahrzeit (z. B. Kempten → BayWa Marktoberdorf: 27,1 km, 25,8 Min.). Die Datenquellen sind über `StationSource` gekapselt, und die Architektur ist mit Klassendiagramm im README dokumentiert.
- Neu im Backend: `RouteClient` (OSRM) mit `Route`-Dataclass und Properties, Endpunkt `/api/route`, `StationSource` mit `CsvSource`/`TankerkoenigSource`, `Station`- und `Application`-Dataclass.
- Neu in der Karte: Countdown und Tank-Slot beim Request-Limit, blauer Punkt für den eigenen Standort, günstigste Tankstelle grün hervorgehoben.
- Qualität: 34 automatische Tests (pytest, Test-Doubles), Branch Protection auf `main` – seitdem kein Merge mehr ohne Review.
- **Offen für Sprint 5:**
  - Umwandlung der Tankerkönig-Felder aus `StationList.from_api()` in den Adapter `TankerkoenigSource` verschieben
  - `id` (jetzt Text statt Zahl) und `dist` (eine Nachkommastelle) an `docs/api.md` angleichen
- Version **0.4.0**

## Retro (17.12.2026)
**Gut gelaufen**
- Die Retro-Maßnahme aus Sprint 3 hat gewirkt: Branch Protection verhindert Merges ohne Review.
- Das API-Format für die Route stand früh, Backend und Karte passten ohne Nacharbeit zusammen.
- Jeder hatte einen eigenen Teil mit OOP-Bezug (Dataclasses, Abstraktion, Properties).

**Nicht gut gelaufen**
- Viele Pull Requests kamen erst in den letzten zwei Sprinttagen.
- PR #77 (Application-Dataclass) lag drei Tage ohne Review.
- Ein „Comment“ wurde als Review abgegeben statt „Approve“ – der Merge war deshalb blockiert.
- Branch-Namen folgen noch nicht immer dem Schema `feature/<nr>-…`.

**Maßnahme für Sprint 5:** Jeder schaut täglich in „Review requests“ und reviewt innerhalb von 24 Stunden – verantwortlich: … (Scrum Master Sprint 5)