# Sprint 4 (03.12.–16.12.2026)

## Rollen
- Product Owner: Paul Thurner
- Scrum Master: _TODO_
- Entwicklung: Adrian Pfatischer, Julian Fischer, Raphael Goester

## Planning
**Sprintziel:** Der Nutzer bekommt eine Route zur gewählten Tankstelle. Die Datenquellen sind objektorientiert gekapselt, und die Architektur ist im README dokumentiert.

| # | Story | Wer | Wartet auf |
|---|---|---|---|
| _TODO_ | PO: Sprint 3 abschließen, Sprint 4 begleiten | Paul | – |
| 60 | API-Format für Route (`/api/route`) | Paul | – |
| _TODO_ | `Application` als Dataclass | Paul | – |
| 62 | `StationSource`: Datenquellen nach SOLID trennen | Julian (mit Paul) | – |
| 63 | Karte: Countdown und Tank-Slot | Paul | – |
| _TODO_ | Branch Protection für `main` | Adrian | – |
| _TODO_ | `RouteClient` (OSRM) | Adrian | – |
| _TODO_ | Flask: `/api/route` | Adrian | #60, RouteClient, #62 |
| _TODO_ | Karte: Symbol Standort, günstigste grün | Raphael | #63 |
| _TODO_ | Karte: „Route hierher“ | Raphael | `/api/route`, Symbole |
| _TODO_ | `Station` als Dataclass mit Properties | Julian | #62 |
| 70 | Tests für `StationList` | Julian | – |
| _TODO_ | README: Architektur mit Klassendiagramm | Julian + Paul | #62, RouteClient, Station |

## SOLID
**Problem 1:** `StationList.from_api()` kennt das Tankerkönig-Format (`isOpen`, `place`, `houseNumber`), `StationList` filtert und rechnet aber auch.
Prinzip: **S** (zwei Aufgaben in einer Klasse)
Entscheidung: Umwandlung in `TankerkoenigSource` auslagern.

**Problem 2:** `app.py` wählt die Datenquelle mit `if DATENQUELLE == "api" … else …` und erzeugt den Tankerkönig-Client selbst.
Prinzip: **O** (jede neue Quelle = weiteres `elif`), **D** (Abhängigkeit fest eingebaut)
Entscheidung: abstrakte Basisklasse `StationSource`, Auswahl über ein Dictionary, die Quelle wird `app.py` beim Start übergeben.
Neue Klassen: `StationSource`, `CsvSource`, `TankerkoenigSource`

**Geprüft:** **L** – beide Quellen haben `load(lat, lng, radius_km)` und liefern eine `StationList`. **I** – `StationSource` hat nur eine Methode, kein Verstoß.

## Entwurfsmuster
**Gewählt:**
- **Adapter:** `TankerkoenigSource` übersetzt die Tankerkönig-Antwort in unser Format.
- **Factory:** `create_source()` wählt die Quelle über ein Dictionary statt `if/elif`.

**Geprüft, nicht nötig:** **Strategy** – wir sortieren nur nach Preis. Erst wenn z. B. eine Sortierung nach Entfernung dazukommt, wäre Strategy sinnvoll.

## Review (16.12.2026)
_TODO am Sprintende_

## Retro (16.12.2026)
**Maßnahme für Sprint 5:** _TODO (eine Maßnahme + verantwortliche Person)_
