"""Route calculation via OSRM (Open Source Routing Machine, https://project-osrm.org).

The public OSRM demo server needs no API key and is meant for light use,
which fits our project (one request per click on "Route hierher").
"""

from dataclasses import dataclass

import requests


class RoutingError(Exception):
    """Raised when no route could be calculated (network error or no route found)."""


@dataclass(frozen=True)
class Route:
    """A driving route, stored in the units OSRM delivers (meters, seconds)."""

    distance_m: float
    duration_s: float
    geometry: list  # [[lat, lng], ...] in driving direction

    @property
    def distance_km(self):
        """Length of the route in km, rounded to one decimal."""
        return round(self.distance_m / 1000, 1)

    @property
    def duration_min(self):
        """Driving time in minutes, rounded to one decimal."""
        return round(self.duration_s / 60, 1)

    def to_dict(self):
        """Return the route in the JSON format from docs/api.md."""
        return {
            "distance_km": self.distance_km,
            "duration_min": self.duration_min,
            "geometry": self.geometry,
        }


class RouteClient:
    """Client for the OSRM routing service (car profile)."""

    BASE_URL = "https://router.project-osrm.org/route/v1/driving"
    TIMEOUT_S = 10

    def __init__(self, base_url=BASE_URL):
        self.base_url = base_url

    def route(self, from_lat, from_lng, to_lat, to_lng):
        """Calculate the driving route from start to destination and return a Route."""
        # OSRM expects "lng,lat" (not lat,lng!), start and destination separated by ";"
        coordinates = f"{from_lng},{from_lat};{to_lng},{to_lat}"
        params = {"overview": "full", "geometries": "geojson"}
        try:
            response = requests.get(f"{self.base_url}/{coordinates}", params=params, timeout=self.TIMEOUT_S)
            data = response.json()
        except (requests.RequestException, ValueError):
            # No technical details for the user (see issue #65)
            raise RoutingError("Route konnte nicht berechnet werden") from None

        if data.get("code") != "Ok" or not data.get("routes"):
            raise RoutingError("Route konnte nicht berechnet werden")

        best = data["routes"][0]
        # OSRM delivers [lng, lat], Leaflet needs [lat, lng]
        geometry = [[lat, lng] for lng, lat in best["geometry"]["coordinates"]]
        return Route(distance_m=best["distance"], duration_s=best["duration"], geometry=geometry)