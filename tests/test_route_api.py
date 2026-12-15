"""Tests for GET /api/route in app.py (no real OSRM requests).Luck is what happens when preparation meets opportunity.-Seneca"""

import sys
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import app as app_module  # noqa: E402
from tankfinder.routing import Route, RoutingError  # noqa: E402

VALID_QUERY = "from_lat=47.7267&from_lng=10.3139&to_lat=47.778&to_lng=10.617"


class FakeRouteClient:
    """Test double: behaves like RouteClient, but needs no internet."""

    def __init__(self, fail=False):
        self.fail = fail
        self.calls = []

    def route(self, from_lat, from_lng, to_lat, to_lng):
        self.calls.append((from_lat, from_lng, to_lat, to_lng))
        if self.fail:
            raise RoutingError("Route konnte nicht berechnet werden")
        return Route(distance_m=27065.7, duration_s=1546.3,
                     geometry=[[47.7267, 10.3139], [47.778, 10.617]])


class RouteApiTest(unittest.TestCase):

    def setUp(self):
        self.client = app_module.app.test_client()
        self.old_router = app_module.ROUTER
        self.fake = FakeRouteClient()
        app_module.ROUTER = self.fake

    def tearDown(self):
        app_module.ROUTER = self.old_router

    def get(self, query):
        response = self.client.get("/api/route?" + query)
        return response.status_code, response.get_json()

    def test_valid_request_returns_route(self):
        status, data = self.get(VALID_QUERY)
        self.assertEqual(status, 200)
        self.assertEqual(data["distance_km"], 27.1)
        self.assertEqual(data["duration_min"], 25.8)
        self.assertEqual(data["geometry"][0], [47.7267, 10.3139])
        self.assertEqual(self.fake.calls, [(47.7267, 10.3139, 47.778, 10.617)])

    def test_missing_parameter_returns_400(self):
        status, data = self.get("from_lat=47.7267&from_lng=10.3139&to_lat=47.778")
        self.assertEqual(status, 400)
        self.assertIn("müssen angegeben werden", data["error"])
        self.assertEqual(self.fake.calls, [])

    def test_text_instead_of_number_returns_400(self):
        status, data = self.get("from_lat=abc&from_lng=10.3139&to_lat=47.778&to_lng=10.617")
        self.assertEqual(status, 400)
        self.assertIn("Zahlen", data["error"])

    def test_coordinates_out_of_range_return_400(self):
        status, _ = self.get("from_lat=95&from_lng=10.3139&to_lat=47.778&to_lng=10.617")
        self.assertEqual(status, 400)

    def test_routing_error_returns_503(self):
        app_module.ROUTER = FakeRouteClient(fail=True)
        status, data = self.get(VALID_QUERY)
        self.assertEqual(status, 503)
        self.assertEqual(data["error"], "Route konnte nicht berechnet werden")


if __name__ == "__main__":
    unittest.main()