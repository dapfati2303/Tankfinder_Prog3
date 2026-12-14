# Sprint 1 (15.10.–05.11.2026)

Der Sprint wurde um eine Woche verlängert (ursprünglich zwei Wochen).

## Rollen
- Product Owner: Paul Thurner
- Scrum Master: Paul Thurner
- Entwicklung: Adrian Pfatischer, Julian Fischer, Raphael Goester

## Planning
**Sprintziel:** Das Team kann gemeinsam am Projekt arbeiten: Repository, Board und Entwicklungsumgebung stehen, und jedes Teammitglied hat in einem Spike die Grundlagen (Daten, Funktionen, Oberfläche) ausprobiert.

| Aufgabe | Wer |
|---|---|
| Repository, Branch-Regeln, Board (GitHub Projects) einrichten | Paul |
| `requirements.txt` und virtuelle Umgebung | Paul |
| Projektziel in der README beschreiben | Julian |
| Spike: Tankstellen-Daten, Funktionen und Streamlit-Seite | alle (je ein Ordner unter `spikes/`) |
| Paket `tankfinder` mit `Application`-Klasse | Paul |

## Review
- Repository und Board eingerichtet, Arbeit nur noch über Feature-Branches und Pull Requests.
- Alle vier Spikes liegen unter `spikes/` (Streamlit-Seiten mit Filter und Karte).
- Paket `tankfinder` mit `Application`-Klasse (Name, Version, Team) steht.
- Entscheidung für Sprint 2: **Flask als Backend und Leaflet für die Karte** statt Streamlit, weil sich die Karte damit im Browser flexibler steuern lässt (Begründung in der README).

## Retro
**Gut gelaufen**
- Jeder hat seine Entwicklungsumgebung zum Laufen gebracht und einen eigenen Spike abgeliefert.
- Die Spikes haben die Technologiewahl für Sprint 2 klar gemacht.

**Nicht gut gelaufen**
- Ein `git push --force` hat `main` überschrieben; der Stand musste wiederhergestellt werden.
- Git-Grundlagen (Branches, Pull, Merge) haben länger gedauert als geplant, deshalb wurde der Sprint um eine Woche verlängert.
- Teilweise wurden ungespeicherte oder unnötige Dateien committet.

**Maßnahmen für Sprint 2**
- Nie `--force` auf `main`; Änderungen nur über Pull Request mit Review.
- `git add <datei>` statt `git add .`; vor jedem Commit `git status` prüfen.
- Autosave in VS Code einschalten.
