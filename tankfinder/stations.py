import math
import pandas as pd
from dataclasses import asdict
from tankfinder.station import Station


class StationList:
    """Manages a list of fuel stations backed by a pandas DataFrame."""

    def __init__(self, data: pd.DataFrame = None, name: str = "default"):
        self.name = name
        self.data = pd.DataFrame() if data is None else data

    @classmethod
    def from_csv(cls, path: str, name: str = "default") -> "StationList":
        """Load station data from a CSV file."""
        df = pd.read_csv(path)
        return cls(data=df, name=name)

    @classmethod
    def from_records(cls, records: list[dict], name: str = "default") -> "StationList":
        """Build a StationList from normalized station dictionaries."""
        columns = [
            "id",
            "name",
            "brand",
            "street",
            "city",
            "lat",
            "lng",
            "e5",
            "e10",
            "diesel",
            "is_open",
            "dist",
        ]
        if not records:
            return cls(data=pd.DataFrame(columns=columns), name=name)
        return cls(data=pd.DataFrame(records, columns=columns), name=name)

    @classmethod
    def from_api(
        cls,
        client,
        lat: float,
        lng: float,
        radius_km: float,
        name: str = "default",
    ) -> "StationList":
        """Load station data from the Tankerkoenig API client."""
        raw_stations = client.search(lat=lat, lng=lng, radius_km=radius_km)
        columns = [
            "id",
            "name",
            "brand",
            "street",
            "city",
            "lat",
            "lng",
            "e5",
            "e10",
            "diesel",
            "is_open",
            "dist",
        ]
        if not raw_stations:
            return cls(data=pd.DataFrame(columns=columns), name=name)

        rows = []
        for s in raw_stations:
            street = str(s.get("street") or "").strip()
            house_nr = str(s.get("houseNumber") or "").strip()
            if house_nr and not street.endswith(house_nr):
                street = f"{street} {house_nr}".strip()

            def clean_price(val):
                if val is None or isinstance(val, bool):
                    return None
                return float(val)

            rows.append(
                {
                    "id": s.get("id"),
                    "name": s.get("name"),
                    "brand": s.get("brand"),
                    "street": street,
                    "city": s.get("place"),
                    "lat": s.get("lat"),
                    "lng": s.get("lng"),
                    "e5": clean_price(s.get("e5")),
                    "e10": clean_price(s.get("e10")),
                    "diesel": clean_price(s.get("diesel")),
                    "is_open": bool(s.get("isOpen", False)),
                    "dist": s.get("dist"),
                }
            )

        df = pd.DataFrame(rows, columns=columns)
        return cls(data=df, name=name)

    def get_all(self) -> list[dict]:
        """Return all stations as a list of dictionaries."""
        return self.data.to_dict(orient="records")

    @staticmethod
    def _clean_float(val) -> float | None:
        if val is None or pd.isna(val) or isinstance(val, bool):
            return None
        return float(val)

    def stations(self) -> list[Station]:
        """Return all stations as a list of Station dataclass instances."""
        if self.data.empty:
            return []

        result: list[Station] = []
        for row in self.data.to_dict(orient="records"):
            result.append(
                Station(
                    id=str(row.get("id") or ""),
                    name=str(row.get("name") or ""),
                    brand=str(row.get("brand") or ""),
                    street=str(row.get("street") or ""),
                    city=str(row.get("city") or ""),
                    lat=float(row.get("lat")) if row.get("lat") is not None and not pd.isna(row.get("lat")) else 0.0,
                    lng=float(row.get("lng")) if row.get("lng") is not None and not pd.isna(row.get("lng")) else 0.0,
                    e5=self._clean_float(row.get("e5")),
                    e10=self._clean_float(row.get("e10")),
                    diesel=self._clean_float(row.get("diesel")),
                    is_open=bool(row.get("is_open", False)),
                    dist=self._clean_float(row.get("dist")),
                )
            )
        return result


    def filter_by_brand(self, brand: str) -> "StationList":
        """Filter stations by a specific brand name."""
        if self.data.empty or "brand" not in self.data.columns:
            return StationList(name=f"{self.name} - filtered by {brand}")

        filtered_df = self.data[self.data["brand"].str.lower() == brand.lower()].copy()
        return StationList(data=filtered_df, name=f"{self.name} - filtered by {brand}")

    def cheapest(self, fuel: str) -> dict | None:
        """Return the cheapest station for a given fuel type as a dictionary."""
        if self.data.empty or fuel not in self.data.columns:
            return None
        valid_df = self.data.dropna(subset=[fuel])
        if valid_df.empty:
            return None
        cheapest_row = valid_df.loc[valid_df[fuel].idxmin()]
        return cheapest_row.to_dict()

    def open_only(self) -> "StationList":
        """Return a new StationList containing only open stations."""
        if self.data.empty or "is_open" not in self.data.columns:
            return StationList(name=f"{self.name} - open only")
        filtered_df = self.data[self.data["is_open"] == True].copy()
        return StationList(data=filtered_df, name=f"{self.name} - open only")

    def below_price(self, fuel: str, limit: float) -> "StationList":
        """Filter stations whose price for a fuel type is at or below the given limit."""
        if self.data.empty or fuel not in self.data.columns:
            return StationList(name=f"{self.name} - below {limit}")
        valid_df = self.data.dropna(subset=[fuel])
        filtered_df = valid_df[valid_df[fuel] <= limit].copy()
        return StationList(data=filtered_df, name=f"{self.name} - below {limit}")

    def sorted_by_price(self, fuel: str) -> "StationList":
        """Return a new StationList sorted ascending by price for a given fuel type."""
        if self.data.empty or fuel not in self.data.columns:
            return StationList(name=f"{self.name} - sorted by {fuel}")
        valid_df = self.data.dropna(subset=[fuel])
        sorted_df = valid_df.sort_values(by=fuel).copy()
        return StationList(data=sorted_df, name=f"{self.name} - sorted by {fuel}")

    def mean_price(self, fuel: str) -> float | None:
        """Calculate the average price for a given fuel type."""
        if self.data.empty or fuel not in self.data.columns:
            return None
        valid_df = self.data.dropna(subset=[fuel])
        if valid_df.empty:
            return None
        return float(valid_df[fuel].mean())

    def to_records(self) -> list[dict]:
        """Return stations as a list of dictionaries in API format."""
        return [asdict(s) for s in self.stations()]

    def within_radius(
        self,
        latitude: float,
        longitude: float,
        radius_km: float,
    ) -> "StationList":
        """Return stations within radius_km and append calculated distance in km."""
        if "lat" not in self.data.columns or "lng" not in self.data.columns:
            raise ValueError("Station data requires lat and lng columns")

        result = self.data.copy()
        station_lats = pd.to_numeric(result["lat"], errors="coerce")
        station_lngs = pd.to_numeric(result["lng"], errors="coerce")
        distances = []

        center_lat = math.radians(latitude)
        center_lng = math.radians(longitude)

        for station_lat, station_lng in zip(station_lats, station_lngs):
            if pd.isna(station_lat) or pd.isna(station_lng):
                distances.append(float("nan"))
                continue

            lat_radians = math.radians(station_lat)
            lng_radians = math.radians(station_lng)
            delta_lat = lat_radians - center_lat
            delta_lng = lng_radians - center_lng

            a = (
                math.sin(delta_lat / 2) ** 2
                + math.cos(center_lat)
                * math.cos(lat_radians)
                * math.sin(delta_lng / 2) ** 2
            )
            a = min(1.0, max(0.0, a))
            distance = 6371 * 2 * math.atan2(
                math.sqrt(a),
                math.sqrt(1 - a),
            )
            distances.append(distance)

        result["dist"] = distances
        result = result[result["dist"] <= radius_km].copy()
        return StationList(data=result, name=f"{self.name} - within {radius_km} km")


if __name__ == "__main__":
    # Sample run for local verification
    station_list = StationList.from_csv("data/tankstellen.csv")
    print(f"Loaded stations: {len(station_list.get_all())}")

    print("Average E10 price:", station_list.mean_price("e10"))
    cheapest_super = station_list.cheapest("e10")
    print("Cheapest E10 station:", cheapest_super)