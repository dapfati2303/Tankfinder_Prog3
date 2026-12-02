"""Access to the Tankerkoenig API (https://creativecommons.tankerkoenig.de).

The API key is managed in exactly one place: the .env file in the repository
root (template: .env.example). The real .env is never committed.

Quick test (from the repository root):  python -m tankfinder.tankerkoenig
"""

import math
import os
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
PLACEHOLDER = "dein-api-key-hier"


class TankerkoenigError(Exception):
    """Custom error for everything related to the Tankerkoenig API."""


class RateLimitError(TankerkoenigError):
    """Raised when a new request would exceed the Tankerkoenig request limit."""

    def __init__(self, retry_after):
        self.retry_after = retry_after
        super().__init__(f"Zu viele Anfragen, bitte noch {retry_after} Sekunden warten")


class TankerkoenigClient:
    """Client for the Tankerkoenig API."""

    BASE_URL = "https://creativecommons.tankerkoenig.de/json"
    ENV_VARIABLE = "TANKERKOENIG_API_KEY"
    MAX_RADIUS_KM = 25
    MIN_INTERVAL_S = 60       # Tankerkoenig allows at most 1 request per minute
    CACHE_TTL_S = 5 * 60      # cached answers are reused for 5 minutes

    def __init__(self, api_key):
        if not api_key or not api_key.strip() or api_key.strip() == PLACEHOLDER:
            raise TankerkoenigError("Ungültiger API-Key: Der Key ist leer oder noch der Platzhalter.")
        self.api_key = api_key.strip()
        self._cache = {}                  # (lat, lng, radius) -> (timestamp, stations)
        self._last_request_time = None

    @classmethod
    def from_env(cls, env_path=ENV_PATH):
        """Create a client with the API key from the .env file."""
        load_dotenv(env_path)
        api_key = os.getenv(cls.ENV_VARIABLE)

        if not api_key or not api_key.strip() or api_key.strip() == PLACEHOLDER:
            raise TankerkoenigError(
                f"Kein Tankerkönig-API-Key gefunden. "
                f"Kopiere .env.example nach .env und trage dort deinen Key ein: "
                f"{cls.ENV_VARIABLE}=<dein Key>"
            )
        return cls(api_key)

    def search(self, lat, lng, radius_km=10):
        """Search stations around a location and return the 'stations' list unchanged.

        Answers are cached for CACHE_TTL_S seconds. A new request earlier than
        MIN_INTERVAL_S after the last one raises RateLimitError.
        """
        radius_km = min(float(radius_km), self.MAX_RADIUS_KM)
        cache_key = (round(float(lat), 4), round(float(lng), 4), radius_km)
        now = time.monotonic()

        # 1. Same location and radius asked recently -> answer from cache
        cached = self._cache.get(cache_key)
        if cached is not None and now - cached[0] < self.CACHE_TTL_S:
            return cached[1]

        # 2. Respect the request limit
        if self._last_request_time is not None:
            waited = now - self._last_request_time
            if waited < self.MIN_INTERVAL_S:
                raise RateLimitError(math.ceil(self.MIN_INTERVAL_S - waited))

        # 3. Real request
        self._last_request_time = now
        params = {
            "lat": lat, "lng": lng, "rad": radius_km,
            "sort": "dist", "type": "all", "apikey": self.api_key,
        }
        try:
            response = requests.get(f"{self.BASE_URL}/list.php", params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
        except (requests.RequestException, ValueError):
            # Do not pass on the original error: its text contains the URL including the API key.
            raise TankerkoenigError("Tankerkönig ist nicht erreichbar") from None

        if not data.get("ok"):
            raise TankerkoenigError(f"Tankerkönig meldet Fehler: {data.get('message', 'unbekannt')}")

        self._cache[cache_key] = (now, data["stations"])
        return data["stations"]

    def __repr__(self):
        """Show only the last 4 characters of the key so it does not end up in logs."""
        return f"TankerkoenigClient(api_key='…{self.api_key[-4:]}')"


if __name__ == "__main__":
    try:
        client = TankerkoenigClient.from_env()
        print("API-Key geladen:", client)
    except TankerkoenigError as error:
        print("Fehler:", error)