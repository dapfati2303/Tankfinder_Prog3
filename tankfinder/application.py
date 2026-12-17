"""Project information for Tankfinder."""

from dataclasses import dataclass, field


@dataclass
class Application:
    """Name, version and team of the app – a pure data class with one method."""

    name: str
    version: str
    description: str
    developers: list[str] = field(default_factory=list)
    maintainer: str = ""
    tags: list[str] = field(default_factory=list)

    def status(self) -> str:
        """Return a readable status text for /api/info."""
        return (f"{self.name} {self.version}: {self.description}\n"
                f"Team: {', '.join(self.developers)} "
                f"(Maintainer: {self.maintainer})\n"
                f"Tags: {', '.join(self.tags)}")


APP = Application(
    name="Tankfinder",
    version="0.3.0",
    description="Günstigste Tankstellen im Umkreis finden und Route anzeigen",
    developers=["Paul Thurner", "Adrian Pfatischer", "Julian Fischer", "Raphael Goester"],
    maintainer="Paul Thurner",
    tags=["tankstellen", "spritpreise", "flask", "leaflet", "pandas", "tankerkoenig", "openstreetmap"],
)