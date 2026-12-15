from dataclasses import dataclass


@dataclass
class Station:
    id: str
    name: str
    brand: str
    street: str
    city: str
    lat: float
    lng: float
    e5: float | None
    e10: float | None
    diesel: float | None
    is_open: bool
    dist: float | None = None

    @property
    def address(self) -> str:
        parts = [p for p in (self.street, self.city) if p]
        return ", ".join(parts)

    def price(self, fuel: str) -> float | None:
        if fuel == "e5":
            return self.e5
        if fuel == "e10":
            return self.e10
        if fuel == "diesel":
            return self.diesel
        raise ValueError(f"Unsupported fuel type: {fuel}")