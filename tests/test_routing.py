"""Tests for RouteClient and Route (no real OSRM requests). We test it all!"""

import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import requests

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from tankfinder.routing import Route, RouteClient, RoutingError  # noqa: E402

# Shortened real OSRM answer for Kempten -> BayWa Marktoberdorf
OSRM_ANSWER = {
    "code": "Ok",
    "routes": [{
        "distance": 27065.7,
        "duration": 1546.3,
        "geometry": {
            "type": "LineString",
            "coordinates": [[10.313066, 47.726731], [10.4012, 47.7391], [10.617, 47.778]],
        },
    }],
}


def fake_response(data):
    """Fake requests response that returns the given JSON data."""
    response = MagicMock()
    response.json.return_value = data
    return response


class TestRoute(unittest.TestCase):

    def test_properties_convert_units(self):
        route = Route(distance_m=27065.7, duration_s=1546.3, geometry=[])
        self.assertEqual(route.distance_km, 27.1)
        self.assertEqual(route.duration_min, 25.8)

    def test_to_dict_matches_api_format(self):
        route = Route(distance_m=1000, duration_s=60, geometry=[[47.7, 10.3]])
        self.assertEqual(route.to_dict(), {"distance_km": 1.0, "duration_min": 1.0, "geometry": [[47.7, 10.3]]})


class TestRouteClient(unittest.TestCase):

    def setUp(self):
        self.client = RouteClient()

    @patch("tankfinder.routing.requests.get")
    def test_route_returns_route_with_lat_lng_order(self, mock_get):
        mock_get.return_value = fake_response(OSRM_ANSWER)

        route = self.client.route(47.7267, 10.3139, 47.778, 10.617)

        self.assertIsInstance(route, Route)
        self.assertEqual(route.distance_km, 27.1)
        self.assertEqual(route.duration_min, 25.8)
        self.assertEqual(route.geometry[0], [47.726731, 10.313066])   # swapped to [lat, lng]
        self.assertEqual(route.geometry[-1], [47.778, 10.617])

    @patch("tankfinder.routing.requests.get")
    def test_request_uses_lng_lat_order_and_geojson(self, mock_get):
        mock_get.return_value = fake_response(OSRM_ANSWER)

        self.client.route(47.7267, 10.3139, 47.778, 10.617)

        url = mock_get.call_args.args[0]
        self.assertTrue(url.endswith("/10.3139,47.7267;10.617,47.778"))
        self.assertEqual(mock_get.call_args.kwargs["params"]["geometries"], "geojson")

    @patch("tankfinder.routing.requests.get")
    def test_network_error_raises_routing_error_without_details(self, mock_get):
        mock_get.side_effect = requests.ConnectionError("https://router... secret details")

        with self.assertRaises(RoutingError) as context:
            self.client.route(47.7267, 10.3139, 47.778, 10.617)

        self.assertEqual(str(context.exception), "Route konnte nicht berechnet werden")
        self.assertIsNone(context.exception.__cause__)

    @patch("tankfinder.routing.requests.get")
    def test_no_route_found_raises_routing_error(self, mock_get):
        mock_get.return_value = fake_response({"code": "NoRoute", "message": "Impossible route"})

        with self.assertRaises(RoutingError):
            self.client.route(47.7267, 10.3139, 40.0, -30.0)


if __name__ == "__main__":
    unittest.main()