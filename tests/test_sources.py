from tankfinder.sources import CsvSource, TankerkoenigSource, create_source
from tankfinder.stations import StationList


class FakeClient:
    """Fake API client returning sample station dicts for unit tests."""

    def __init__(self, stations):
        self.stations = stations
        self.calls = []

    def search(self, lat, lng, radius_km):
        # Record call arguments so tests can verify fallback coordinates
        self.calls.append((lat, lng, radius_km))
        return self.stations


def test_tankerkoenig_source_maps_fields_and_fallback():
    client = FakeClient(
        [
            {
                "id": "st-1",
                "name": "Station One",
                "brand": "Aral",
                "street": "Hauptstr.",
                "houseNumber": "12",
                "place": "Kempten",
                "lat": 47.7267,
                "lng": 10.3139,
                "e5": 1.859,
                "e10": 1.799,
                "diesel": 1.729,
                "isOpen": True,
                "dist": 0.5,
            }
        ]
    )
    source = TankerkoenigSource(client)

    result = source.load(None, None, 10)

    assert isinstance(result, StationList)
    assert client.calls == [(47.7267, 10.3139, 10)]
    records = result.to_records()
    assert records[0]["street"] == "Hauptstr. 12"
    assert records[0]["city"] == "Kempten"
    assert records[0]["is_open"] is True


def test_csv_source_loads_stations(tmp_path):
    csv_file = tmp_path / "stations.csv"
    csv_file.write_text(
        "id,name,brand,street,city,lat,lng,e5,e10,diesel,is_open,dist\n"
        "1,CSV Station,Shell,Musterweg 1,Kempten,47.7267,10.3139,1.8,1.75,1.7,True,1.0\n",
        encoding="utf-8",
    )

    source = create_source("csv", csv_file)
    result = source.load(47.7267, 10.3139, 5)

    assert isinstance(result, StationList)
    assert len(result.to_records()) == 1