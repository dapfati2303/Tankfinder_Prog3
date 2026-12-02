"""Tests for the Flask API in app.py (no real Tankerkoenig requests)."""

import json
import sys
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import app as app_module  # noqa: E402
from tankfinder.tankerkoenig import RateLimitError  # noqa: E402

FIXTURE_PATH = ROOT_DIR / "tests" / "fixtures" / "tankerkoenig_kempten.json"


class FakeClient:
    """Test double: behaves like TankerkoenigClient, but reads the fixture file."""

    def __init__(self, raise_limit=False):
        self.raise_limit = raise_limit
        self.calls = []

    def search(self, lat, lng, radius_km=10):
        self.calls.append((lat, lng, radius_km))
        if self.raise_limit:
            raise RateLimitError(42)
        data = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        return data["stations"]


class StationsApiTest(unittest.TestCase):
    def setUp(self):
        self.client = app_module.app.test_client()
        self.old_source = app_module.DATA_SOURCE
        self.old_client = app_module._client

    def tearDown(self):
        app_module.DATA_SOURCE = self.old_source
        app_module._client = self.old_client

    def get(self, query):
        response = self.client.get("/api/stations?" + query)
        return response.status_code, response.get_json()

    def test_csv_values_from_docs(self):
        app_module.DATA_SOURCE = "csv"
        self.assertEqual(self.get("")[1]["count"], 10)
        self.assertEqual(self.get("open_only=true")[1]["count"], 8)
        self.assertEqual(self.get("open_only=true&max_price=1.87")[1]["count"], 2)

    def test_csv_with_location(self):
        app_module.DATA_SOURCE = "csv"
        status, data = self.get("lat=47.7267&lng=10.3139&radius=25")
        self.assertEqual(status, 200)
        self.assertEqual(data["count"], 5)

    def test_api_uses_client_and_location(self):
        app_module.DATA_SOURCE = "api"
        fake = FakeClient()
        app_module._client = fake
        status, data = self.get("fuel=diesel&lat=47.7267&lng=10.3139&radius=10")
        self.assertEqual(status, 200)
        self.assertGreater(data["count"], 0)
        self.assertEqual(fake.calls, [(47.7267, 10.3139, 10.0)])
        prices = [s["diesel"] for s in data["stations"]]
        self.assertEqual(prices, sorted(prices))

    def test_api_response_is_valid_json(self):
        """Missing prices must be null, not NaN (NaN breaks JSON in the browser)."""
        app_module.DATA_SOURCE = "api"
        app_module._client = FakeClient()
        response = self.client.get("/api/stations?fuel=diesel&lat=47.7267&lng=10.3139")
        self.assertNotIn("NaN", response.get_data(as_text=True))

    def test_api_without_location_uses_default(self):
        app_module.DATA_SOURCE = "api"
        fake = FakeClient()
        app_module._client = fake
        status, _ = self.get("")
        self.assertEqual(status, 200)
        self.assertEqual(fake.calls[0][:2], app_module.DEFAULT_LOCATION)

    def test_api_rate_limit_returns_429(self):
        app_module.DATA_SOURCE = "api"
        app_module._client = FakeClient(raise_limit=True)
        status, data = self.get("lat=47.7267&lng=10.3139")
        self.assertEqual(status, 429)
        self.assertEqual(data["retry_after"], 42)

    def test_invalid_radius_returns_400(self):
        status, data = self.get("lat=47.7&lng=10.3&radius=40")
        self.assertEqual(status, 400)
        self.assertIn("radius", data["error"])


if __name__ == "__main__":
    unittest.main()