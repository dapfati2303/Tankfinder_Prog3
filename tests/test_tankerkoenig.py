"""Tests for TankerkoenigClient: cache and request limit (no real requests)."""

import json
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from tankfinder.tankerkoenig import RateLimitError, TankerkoenigClient  # noqa: E402

FIXTURE_PATH = ROOT_DIR / "tests" / "fixtures" / "tankerkoenig_kempten.json"
KEMPTEN = (47.726, 10.314)


def fake_response():
    """Fake requests response that returns the stored Tankerkoenig answer."""
    response = MagicMock()
    response.json.return_value = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    return response


class TestCacheAndRateLimit(unittest.TestCase):

    def setUp(self):
        self.client = TankerkoenigClient("test-key")

    @patch("tankfinder.tankerkoenig.requests.get")
    def test_second_search_comes_from_cache(self, mock_get):
        mock_get.return_value = fake_response()

        first = self.client.search(*KEMPTEN, 10)
        second = self.client.search(*KEMPTEN, 10)

        self.assertEqual(mock_get.call_count, 1)   # only ONE real request
        self.assertEqual(first, second)

    @patch("tankfinder.tankerkoenig.requests.get")
    def test_other_location_too_early_raises_rate_limit(self, mock_get):
        mock_get.return_value = fake_response()

        self.client.search(*KEMPTEN, 10)
        with self.assertRaises(RateLimitError) as context:
            self.client.search(47.88, 10.62, 10)   # Kaufbeuren, not cached

        self.assertGreater(context.exception.retry_after, 0)
        self.assertLessEqual(context.exception.retry_after, TankerkoenigClient.MIN_INTERVAL_S)
        self.assertEqual(mock_get.call_count, 1)

    def test_min_interval_is_60_seconds(self):
        self.assertEqual(TankerkoenigClient.MIN_INTERVAL_S, 60)


if __name__ == "__main__":
    unittest.main()