from abc import ABC, abstractmethod
from pathlib import Path

from tankfinder.stations import StationList


class StationSource(ABC):
    """Base interface for all station data sources."""

    @abstractmethod
    def load(self, lat, lng, radius_km) -> StationList:
        """Load stations and return a StationList."""


class CsvSource(StationSource):
    """Load stations from a CSV file and optionally filter by radius."""

    def __init__(self, csv_path):
        self.csv_path = Path(csv_path)

    def load(self, lat, lng, radius_km) -> StationList:
        stations = StationList.from_csv(str(self.csv_path))
        # Only filter by distance when coordinates are provided
        if lat is not None and lng is not None:
            stations = stations.within_radius(lat, lng, radius_km)
        return stations


class TankerkoenigSource(StationSource):
    """Adapter for loading stations from the Tankerkoenig API."""

    DEFAULT_LOCATION = (47.7267, 10.3139)  # Kempten fallback

    def __init__(self, client):
        self.client = client

    def load(self, lat, lng, radius_km) -> StationList:
        # Fall back to default coordinates when none are passed
        if lat is None or lng is None:
            lat, lng = self.DEFAULT_LOCATION
        return StationList.from_api(self.client, lat, lng, radius_km)


def create_source(source_name, csv_path, client=None) -> StationSource:
    """Build a StationSource from a name using a mapping instead of if/elif."""
    name = (source_name or "csv").strip().lower()
    builders = {
        "csv": lambda: CsvSource(csv_path),
        "api": lambda: TankerkoenigSource(client),
    }
    if name not in builders:
        raise ValueError(f"Unknown data source: {source_name}")
    return builders[name]()