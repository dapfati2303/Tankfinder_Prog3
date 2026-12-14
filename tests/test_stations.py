"""Unit tests for StationList core methods using the sample CSV dataset."""

from pathlib import Path

import pytest

from tankfinder.stations import StationList

CSV_PATH = Path(__file__).resolve().parent.parent / "data" / "tankstellen.csv"


def test_csv_values_from_docs():
    """Verify baseline statistics documented in docs/api.md."""
    stations = StationList.from_csv(str(CSV_PATH))

    assert len(stations.get_all()) == 10
    assert len(stations.open_only().get_all()) == 8
    assert stations.mean_price("e5") == pytest.approx(1.914, abs=1e-3)

    cheapest_baywa = stations.filter_by_brand("BayWa").cheapest("e5")
    assert cheapest_baywa is not None
    assert cheapest_baywa["e5"] == pytest.approx(1.859, abs=1e-3)

    assert len(stations.below_price("e5", 1.90).get_all()) == 4


def test_within_radius_kempten():
    """Check station counts within 10 km and 25 km of Kempten."""
    stations = StationList.from_csv(str(CSV_PATH))

    within_10 = stations.within_radius(47.7267, 10.3139, 10)
    within_25 = stations.within_radius(47.7267, 10.3139, 25)

    assert len(within_10.get_all()) == 1
    assert len(within_25.get_all()) == 5


def test_empty_station_list():
    """Empty StationList should return None for cheapest() and mean_price()."""
    empty = StationList()

    assert empty.cheapest("e5") is None
    assert empty.mean_price("e5") is None