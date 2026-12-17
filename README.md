# Tankfinder

> **Aktuelles Sprintziel (Sprint 4, 03.12.–16.12.2026):**
> Der Nutzer bekommt eine Route zur gewählten Tankstelle. Die Datenquellen sind objektorientiert
> gekapselt, und die Architektur ist im README dokumentiert.

Tankfinder ist eine Web-App, die Autofahrern die günstigsten Tankstellen (Super E5, Super E10, Diesel)
in ihrer Umgebung zeigt: auf einer Karte und als sortierte Liste, mit Filtern und später mit Route zur Tankstelle.

Projekt im Modul E 308 Programmieren 3, Hochschule Kempten, Wintersemester 2026/27.

## Funktionen

| Funktion | Stand |
|---|---|
| Tankstellen auf Karte und in Tabelle anzeigen | ✅ Sprint 2 |
| Filter: Spritsorte, Höchstpreis, nur geöffnete | ✅ Sprint 2 |
| Sortierung nach Preis, günstigste zuerst | ✅ Sprint 2 |
| Echte Preise von Tankerkönig rund um den Standort | ✅ Sprint 3 |
| Standort per Browser, Suchradius bis 25 km | ✅ Sprint 3 |
| Countdown und Slot Machine                 | ✅ Sprint 4 |
| Route zur gewählten Tankstelle | ✅ Sprint 4 |
| Standort und günstigste Tankstelle hervorgehoben | ✅ Sprint 4 |

## Technik und warum

| Teil | Wahl | Begründung |
|---|---|---|
| Backend | **Flask** (Python) | Schlankes Web-Framework: liefert die Webseite aus und stellt eine JSON-Schnittstelle (`/api/stations`) bereit. Backend und Oberfläche sind dadurch klar getrennt und können parallel entwickelt werden. |
| Karte | **Leaflet** (JavaScript) mit OpenStreetMap | Kostenlos, ohne API-Key, sehr verbreitet. Marker, Popups und Standort per Browser sind direkt möglich, ohne dass bei jeder Änderung die ganze Seite neu lädt. |
| Datenverarbeitung | **pandas** | Filtern und Sortieren von Tabellen mit wenig Code, gekapselt in der Klasse `StationList`. |
| Daten | **Tankerkönig-API** + CSV-Testdaten | Tankerkönig liefert echte Preise der Markttransparenzstelle. Die CSV dient für Tests und als Fallback (die API erlaubt nur 1 Anfrage pro Minute). |

**Warum nicht Streamlit?** Streamlit haben wir in Sprint 1 im Spike ausprobiert. Für eine interaktive Karte mit eigener Logik
im Browser (Standort, Marker aktualisieren ohne Neuladen) ist die Kombination Flask + Leaflet flexibler.

## Installation und Start

Voraussetzungen: Python 3.10 oder neuer, Git.

```bash
git clone https://github.com/dapfati2303/Tankfinder_Prog3.git
cd Tankfinder_Prog3

python -m venv .venv
source .venv/Scripts/activate      # Windows (Git Bash)
# source .venv/bin/activate        # macOS/Linux

pip install -r requirements.txt
python app.py
```

Dann im Browser öffnen: http://127.0.0.1:5000. Beenden mit `Strg + C`.

### Tankerkönig-API-Key (optional)

Ohne Key läuft die App mit den Testdaten aus `data/tankstellen.csv`.
Für echte Preise:

1. Key kostenlos beantragen: https://creativecommons.tankerkoenig.de
2. `.env.example` nach `.env` kopieren und den Key eintragen.
3. Die `.env` wird **nie** committet (steht in `.gitignore`).

## Projektstruktur

```
app.py                  Einstiegspunkt: Flask-App und Routen
tankfinder/
  application.py        Application-Klasse (Name, Version, Team)
  stations.py           StationList: Filtern, Sortieren, Auswerten
  tankerkoenig.py       Zugriff auf die Tankerkönig-API
frontend/index.html     Oberfläche mit Leaflet-Karte
data/tankstellen.csv    Testdaten (10 Tankstellen im Allgäu)
docs/api.md             Schnittstelle zwischen Backend und Frontend
docs/sprints/           Planning, Review und Retro je Sprint
spikes/                 Experimente aus Sprint 1
```

## Architektur

## Architektur

Die App ist in drei Schichten aufgeteilt. Die Oberfläche kennt nur die JSON-Schnittstelle, Flask kennt nur die Datenquelle, und nur die Datenquellen wissen, woher die Daten kommen.

```
Browser (frontend/index.html, Leaflet)
        │  fetch /api/stations, /api/route
        ▼
Flask (app.py) ── Routen prüfen Parameter und geben JSON zurück
        │  SOURCE.load(...)          ROUTER.route(...)
        ▼                              ▼
StationSource ──► StationList ──► Station     RouteClient ──► Route
 (CSV / Tankerkönig)                            (OSRM)
```

### Klassendiagramm

```mermaid
classDiagram
    direction LR

    class StationSource {
        <<abstract>>
        +load(lat, lng, radius_km) StationList
    }
    class CsvSource {
        +csv_path
        +load(lat, lng, radius_km) StationList
    }
    class TankerkoenigSource {
        +DEFAULT_LOCATION
        +client
        +load(lat, lng, radius_km) StationList
    }
    StationSource <|-- CsvSource
    StationSource <|-- TankerkoenigSource
    TankerkoenigSource o-- TankerkoenigClient : nutzt

    class TankerkoenigClient {
        +MIN_INTERVAL_S
        +CACHE_TTL_S
        +from_env()$ TankerkoenigClient
        +search(lat, lng, radius_km) list
    }
    class TankerkoenigError
    class RateLimitError {
        +retry_after
    }
    Exception <|-- TankerkoenigError
    TankerkoenigError <|-- RateLimitError

    class StationList {
        -data : DataFrame
        +from_csv(path)$ StationList
        +from_api(client, lat, lng, radius_km)$ StationList
        +open_only() StationList
        +below_price(fuel, limit) StationList
        +sorted_by_price(fuel) StationList
        +within_radius(lat, lng, radius_km) StationList
        +cheapest(fuel)
        +mean_price(fuel)
        +stations() list~Station~
        +to_records() list
    }
    class Station {
        <<dataclass>>
        +id, name, brand, street, city
        +lat, lng, e5, e10, diesel
        +is_open, dist
        +address : str
        +price(fuel) float
    }
    StationSource ..> StationList : liefert
    StationList ..> Station : erzeugt

    class RouteClient {
        +BASE_URL
        +route(from_lat, from_lng, to_lat, to_lng) Route
    }
    class Route {
        <<dataclass, frozen>>
        +distance_m, duration_s, geometry
        +distance_km : float
        +duration_min : float
        +to_dict() dict
    }
    class RoutingError
    Exception <|-- RoutingError
    RouteClient ..> Route : liefert

    class Application {
        <<dataclass>>
        +name, version, description
        +developers, maintainer, tags
        +status() str
    }
```

### Welche OOP-Konzepte wo

| Konzept | Wo | Warum |
|---|---|---|
| **Kapselung** | `TankerkoenigClient`, `RouteClient`, `StationList` | API-Key, Cache, Request-Limit, HTTP-Details und pandas bleiben innen; außen gibt es nur `search()`, `route()` und die Filtermethoden. |
| **Abstraktion** | `StationSource` (ABC mit `@abstractmethod load`) | legt fest, *was* jede Datenquelle können muss, nicht *wie*. |
| **Vererbung** | `CsvSource`/`TankerkoenigSource` erben von `StationSource`; `RateLimitError` → `TankerkoenigError` → `Exception`; `RoutingError` → `Exception` | gemeinsame Schnittstelle bzw. eigene, gezielt abfangbare Fehler. |
| **Polymorphismus** | `SOURCE.load(...)` in `app.py` | Flask ruft immer `load()` auf, egal ob CSV oder Tankerkönig dahintersteckt. |
| **Komposition** | `TankerkoenigSource` *hat einen* `TankerkoenigClient`; `StationList` *hat einen* DataFrame; `app.py` *hat* `SOURCE` und `ROUTER` | Objekte werden zusammengesteckt statt vererbt. |
| **Dataclass** | `Station`, `Route` (`frozen=True`), `Application` | reine Datenobjekte, `__init__`, `__repr__`, `__eq__` werden erzeugt; fachliche Daten sind Klassen statt loser dicts. |
| **Property** | `Station.address`, `Route.distance_km`, `Route.duration_min` | berechnete Werte, die wie Attribute gelesen werden. |
| **Klassenmethoden** | `StationList.from_csv()`, `from_api()`, `TankerkoenigClient.from_env()` | alternative Konstruktoren. |
| **Duck Typing / Test-Doubles** | `FakeClient` in den Tests, `unittest.mock` | Tests ohne echte API, weil nur die Methode `search()` bzw. `route()` gebraucht wird. |

### SOLID und Entwurfsmuster

- **S**: Datenquellen (`sources.py`), Datenhaltung (`StationList`), Routing (`routing.py`) und Web-Schicht (`app.py`) sind getrennt.
- **O**: Eine neue Datenquelle braucht nur eine neue Unterklasse von `StationSource` und einen Eintrag im Dictionary von `create_source()`, kein weiteres `if/elif`.
- **L**: Beide Quellen haben dieselbe Signatur `load(lat, lng, radius_km)` und liefern eine `StationList`.
- **D**: `app.py` bekommt Datenquelle und Routing-Client einmal beim Start (`SOURCE`, `ROUTER`); in Tests werden sie durch Fakes ersetzt.
- **Factory**: `create_source()` wählt die Quelle über ein Dictionary.
- **Adapter**: `TankerkoenigSource` passt die Tankerkönig-API an unsere `StationSource`-Schnittstelle an.
- Geprüft, nicht nötig: **Strategy** – es gibt nur eine Sortierung (nach Preis).

Bekannte Baustelle: Die Umwandlung der Tankerkönig-Felder (`isOpen`, `place`, `houseNumber`) steckt noch in `StationList.from_api()` und soll in Sprint 5 in den Adapter `TankerkoenigSource` umziehen.

### Wo bewusst keine Klasse

- **Flask-Routen** (`index`, `info`, `stations`, `route_to_station`) sind Funktionen, weil Flask Routen so vorsieht; eine Klasse brächte keinen Mehrwert.
- **Hilfsfunktionen** wie `parse_bool()`, `error_response()` und `valid_coordinates()` haben keinen eigenen Zustand.
- **Frontend**: Das JavaScript in `index.html` ist größtenteils funktional aufgebaut; nur der Tank-Slot ist eine Klasse (`SlotMachine`), weil er Zustand (läuft gerade / Walzen) hat.
## Team

| Name | GitHub |
|---|---|
| Paul Thurner (Product Owner) | pthurner0815 |
| Adrian Pfatischer | … |
| Julian Fischer | … |
| Raphael Goester | … |

Die Rollen je Sprint (inkl. Scrum Master) stehen in `docs/sprints/`.

## Arbeitsweise

- Scrum mit 2-Wochen-Sprints, Board in GitHub Projects
- Änderungen nur über Pull Requests mit Review, verknüpft mit `Closes #N`
- KI-unterstützter Code wird im Pull Request gekennzeichnet

## Datenquellen und Lizenzen

- Spritpreise: [Tankerkönig](https://creativecommons.tankerkoenig.de), Lizenz CC BY 4.0
- Karte: © [OpenStreetMap](https://www.openstreetmap.org/copyright)-Mitwirkende
