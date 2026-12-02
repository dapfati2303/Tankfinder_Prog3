import copy
import json
import sys
from pathlib import Path

import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from tankfinder.stations import StationList

FIXTURE_PATH = Path(__file__).resolve().parent / "fixtures" / "tankerkoenig_kempten.json"

class FakeClient:
    """Test-Client, der die gespeicherte JSON-Antwort ohne Internet-Request liefert."""

    def __init__(self, stations):
        self._stations = stations
        self.last_call = None

    def search(self, lat, lng, radius_km):
        self.last_call = {"lat": lat, "lng": lng, "radius_km": radius_km}
        return self._stations


def load_stations_fixture():
    with FIXTURE_PATH.open(encoding="utf-8") as f:
        return json.load(f)["stations"]


def test_from_api_mapping_and_prices():
    raw = load_stations_fixture()
    client = FakeClient(raw)

    stations = StationList.from_api(client, lat=47.7267, lng=10.3139, radius_km=10)
    records = stations.get_all()

    assert client.last_call == {"lat": 47.7267, "lng": 10.3139, "radius_km": 10}
    assert len(records) == 20
    assert records[0]["city"] == "Kempten (Allgäu)"
    assert records[0]["street"] == "Memminger Str. 60"
    assert records[0]["is_open"] is True
    assert records[0]["dist"] == 0.9
    assert records[2]["street"] == "Schumacherring 96"

    # Fehlender Preis (null / false) soll leer (NaN/None) sein, nicht 0
    station_missing_e10 = next(s for s in records if s["id"] == "8e971f79-acba-46a1-83fe-f99baa215c30")
    assert pd.isna(station_missing_e10["e10"])
    assert stations.cheapest("e10")["e10"] == 1.789
    assert stations.mean_price("e10") is not None


def test_from_api_closed_station():
    raw = copy.deepcopy(load_stations_fixture())
    raw[0]["isOpen"] = False

    client = FakeClient(raw)
    stations = StationList.from_api(client, lat=47.7267, lng=10.3139, radius_km=10)

    open_list = stations.open_only()
    assert len(open_list.get_all()) == 19
    assert all(s["is_open"] is True for s in open_list.get_all())


if __name__ == "__main__":
    test_from_api_mapping_and_prices()
    test_from_api_closed_station()
    print("Alles OK: from_api() funktioniert wie erwartet!")