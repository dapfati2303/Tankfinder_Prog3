"""Flask backend for Tankfinder.

Start (from repository root):  python app.py
Available at:                  http://localhost:5000
API specification:             docs/api.md
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory

from tankfinder.application import APP
from tankfinder.stations import StationList
from tankfinder.tankerkoenig import RateLimitError, TankerkoenigClient, TankerkoenigError

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"
CSV_PATH = BASE_DIR / "data" / "tankstellen.csv"

ALLOWED_FUELS = ("e5", "e10", "diesel")

# Data source from .env: "csv" (test data, default) or "api" (Tankerkoenig)
load_dotenv(BASE_DIR / ".env")
DATA_SOURCE = os.getenv("DATENQUELLE", "csv").strip().lower()

# Default location if no lat/lng is given and DATENQUELLE=api (Kempten)
DEFAULT_LOCATION = (47.7267, 10.3139)

# One client for the whole app, so cache and request limit work across requests
_client = None

# Serve all files from frontend/ (CSS, JS, images, ...) directly under /,
# e.g. frontend/css/style.css -> http://localhost:5000/css/style.css
app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")
app.json.ensure_ascii = False  # Keep non-ASCII characters readable in JSON responses

# ---------------------------------------------------------------- Helpers

def error_response(message, status=400):
    """Return an error response according to docs/api.md: {"error": "..."}."""
    return jsonify({"error": message}), status


def parse_bool(value):
    """Convert 'true'/'false' (case-insensitive) to bool, or raise ValueError."""
    value = value.strip().lower()
    if value == "true":
        return True
    if value == "false":
        return False
    raise ValueError(value)


def get_client():
    """Create the Tankerkoenig client on first use and reuse it afterwards."""
    global _client
    if _client is None:
        _client = TankerkoenigClient.from_env()
    return _client


def load_stations(latitude, longitude, radius_km):
    """Load stations from the configured data source (DATENQUELLE in .env)."""
    if DATA_SOURCE == "api":
        if latitude is None:
            latitude, longitude = DEFAULT_LOCATION
        return StationList.from_api(get_client(), latitude, longitude, radius_km)

    stations_list = StationList.from_csv(str(CSV_PATH))
    if latitude is not None:
        stations_list = stations_list.within_radius(latitude, longitude, radius_km)
    return stations_list


# ---------------------------------------------------------------- Routes

@app.route("/")
def index():
    """Serve the frontend start page."""
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/api/info")
def info():
    """Return project status information from APP.status()."""
    return jsonify({"status": APP.status()})


@app.route("/api/stations")
def stations():
    """Return stations filtered by fuel, open_only, max_price and location via StationList."""
    # --- Validate query parameters ---
    fuel = request.args.get("fuel", "e5").strip().lower()
    if fuel not in ALLOWED_FUELS:
        return error_response(f"Unbekannte Spritsorte: {fuel}")

    open_only_value = request.args.get("open_only", "false")
    try:
        open_only = parse_bool(open_only_value)
    except ValueError:
        return error_response(f"Ungültiger Wert für open_only: {open_only_value} (erlaubt: true, false)")

    max_price = None
    max_price_value = request.args.get("max_price")
    if max_price_value is not None:
        try:
            max_price = float(max_price_value.replace(",", "."))
        except ValueError:
            return error_response(f"Ungültiger Wert für max_price: {max_price_value} (Zahl erwartet)")
        if max_price <= 0:
            return error_response("max_price muss größer als 0 sein")

    # --- Optional location (see docs/api.md) ---
    latitude = longitude = None
    radius_km = 10.0
    lat_value = request.args.get("lat")
    lng_value = request.args.get("lng")
    if (lat_value is None) != (lng_value is None):
        return error_response("lat und lng müssen zusammen angegeben werden")
    if lat_value is not None:
        try:
            latitude = float(lat_value.replace(",", "."))
            longitude = float(lng_value.replace(",", "."))
        except ValueError:
            return error_response("lat und lng müssen Zahlen sein")
        if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
            return error_response("Koordinaten außerhalb des gültigen Bereichs")
        radius_value = request.args.get("radius", "10")
        try:
            radius_km = float(radius_value.replace(",", "."))
        except ValueError:
            return error_response(f"Ungültiger Wert für radius: {radius_value} (Zahl erwartet)")
        if not 1 <= radius_km <= 25:
            return error_response("radius muss zwischen 1 und 25 liegen")

    # --- Load stations from the configured data source ---
    try:
        stations_list = load_stations(latitude, longitude, radius_km)
    except RateLimitError as error:
        return jsonify({"error": str(error), "retry_after": error.retry_after}), 429
    except TankerkoenigError as error:
        return error_response(str(error), status=503)

    # --- Filter and sort via StationList ---
    if open_only:
        stations_list = stations_list.open_only()

    if max_price is not None:
        stations_list = stations_list.below_price(fuel, max_price)

    stations_list = stations_list.sorted_by_price(fuel)

    station_records = stations_list.to_records()

    return jsonify({
        "fuel": fuel,
        "count": len(station_records),
        "stations": station_records,
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)