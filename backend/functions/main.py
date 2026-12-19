"""Firebase Cloud Functions backend (Python, asia-south1 / Mumbai).

Functions:
  ingest_hourly  — scheduled: fetch every city, store snapshot in
                   Firestore `aqi_snapshots/{city}_{yyyymmddHH}` and
                   update `cities/{city}` with the latest reading.
  get_city_aqi   — HTTPS: latest reading + 6h/24h forecast for a city.
  get_all_cities — HTTPS: latest reading for every city (dashboard grid).

Deploy:  firebase deploy --only functions,firestore
See docs/FIREBASE_SETUP.md. The frontend falls back to the direct
Open-Meteo API until these functions are deployed, so the site is
live from day one and gets faster/more reliable after deployment.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone

import requests
from firebase_admin import firestore, initialize_app
from firebase_functions import https_fn, scheduler_fn

initialize_app()
db = firestore.client()

CITIES = [
    {"name": "Pune", "lat": 18.5204, "lon": 73.8567},
    {"name": "Delhi", "lat": 28.6139, "lon": 77.2090},
    {"name": "Mumbai", "lat": 19.0760, "lon": 72.8777},
    {"name": "Bengaluru", "lat": 12.9716, "lon": 77.5946},
    {"name": "Chennai", "lat": 13.0827, "lon": 80.2707},
    {"name": "Hyderabad", "lat": 17.3850, "lon": 78.4867},
    {"name": "Kolkata", "lat": 22.5726, "lon": 88.3639},
    {"name": "Ahmedabad", "lat": 23.0225, "lon": 72.5714},
    {"name": "Lucknow", "lat": 26.8467, "lon": 80.9462},
    {"name": "Jaipur", "lat": 26.9124, "lon": 75.7873},
]

PM25_BP = [(0, 30, 0, 50), (31, 60, 51, 100), (61, 90, 101, 200),
           (91, 120, 201, 300), (121, 250, 301, 400), (251, 500, 401, 500)]
PM10_BP = [(0, 50, 0, 50), (51, 100, 51, 100), (101, 250, 101, 200),
           (251, 350, 201, 300), (351, 430, 301, 400), (431, 600, 401, 500)]


def _sub_index(c, bp):
    if c is None:
        return None
    c = max(0.0, float(c))
    for lo, hi, alo, ahi in bp:
        if c <= hi:
            return alo + (ahi - alo) * (c - lo) / (hi - lo)
    return 500.0


def indian_aqi(pm25, pm10):
    parts = [(v, n) for v, n in [(_sub_index(pm25, PM25_BP), "PM2.5"),
                                 (_sub_index(pm10, PM10_BP), "PM10")] if v is not None]
    if not parts:
        return None, "Unknown", None
    value, dominant = max(parts)
    aqi = int(round(min(value, 500)))
    category = ("Good" if aqi <= 50 else "Satisfactory" if aqi <= 100 else
                "Moderate" if aqi <= 200 else "Poor" if aqi <= 300 else
                "Very Poor" if aqi <= 400 else "Severe")
    return aqi, category, dominant


def fetch_city(city: dict) -> dict:
    resp = requests.get(
        "https://air-quality-api.open-meteo.com/v1/air-quality",
        params={"latitude": city["lat"], "longitude": city["lon"],
                "hourly": "pm2_5,pm10,nitrogen_dioxide,ozone",
                "past_days": 2, "forecast_days": 2,
                "timezone": "Asia/Kolkata"},
        timeout=30,
    )
    resp.raise_for_status()
    hourly = resp.json()["hourly"]
    now_ist = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%dT%H:00")
    idx = max(i for i, t in enumerate(hourly["time"]) if t <= now_ist) \
        if any(t <= now_ist for t in hourly["time"]) else 0
    aqi, category, dominant = indian_aqi(hourly["pm2_5"][idx], hourly["pm10"][idx])
    aqi6, _, _ = indian_aqi(hourly["pm2_5"][idx + 6], hourly["pm10"][idx + 6])
    return {
        "city": city["name"],
        "time_ist": hourly["time"][idx],
        "pm2_5": hourly["pm2_5"][idx],
        "pm10": hourly["pm10"][idx],
        "no2": hourly["nitrogen_dioxide"][idx],
        "ozone": hourly["ozone"][idx],
        "aqi": aqi, "category": category, "dominant_pollutant": dominant,
        "aqi_plus_6h": aqi6,
        "pm25_plus_24h": hourly["pm2_5"][idx + 24],
        "source": "Open-Meteo Air Quality API (CAMS)",
        "ingested_at_utc": datetime.now(timezone.utc).isoformat(),
    }


@scheduler_fn.on_schedule(schedule="every 1 hours", region="asia-south1",
                          timezone=scheduler_fn.Timezone("Asia/Kolkata"))
def ingest_hourly(event: scheduler_fn.ScheduledEvent) -> None:
    for city in CITIES:
        snapshot = fetch_city(city)
        doc_id = f"{city['name'].lower()}_{snapshot['time_ist'][:13].replace('-', '').replace('T', '')}"
        db.collection("aqi_snapshots").document(doc_id).set(snapshot)
        db.collection("cities").document(city["name"].lower()).set(snapshot)


def _json_response(payload, status=200):
    return https_fn.Response(json.dumps(payload), status=status,
                             headers={"Content-Type": "application/json",
                                      "Access-Control-Allow-Origin": "*"})


@https_fn.on_request(region="asia-south1")
def get_all_cities(req: https_fn.Request) -> https_fn.Response:
    docs = db.collection("cities").stream()
    return _json_response({"cities": [d.to_dict() for d in docs]})


@https_fn.on_request(region="asia-south1")
def get_city_aqi(req: https_fn.Request) -> https_fn.Response:
    name = (req.args.get("city") or "Pune").lower()
    doc = db.collection("cities").document(name).get()
    if not doc.exists:
        return _json_response({"error": f"no data for city '{name}'"}, status=404)
    return _json_response(doc.to_dict())
