"""Live data ingestion.

Primary hourly source (no API key): Open-Meteo Air Quality API, which
serves CAMS atmospheric-composition model output (PM2.5, PM10, NO2, O3,
CO, SO2, dust) with up to 92 past days and 7 forecast days.

Station observations: CPCB stations published on data.gov.in. The
official API needs a personal data.gov.in API key (see
docs/DATA_SOURCES.md); `fetch_cpcb_stations` uses a public mirror of
that feed for the dashboard station panel and is treated as optional —
the app must keep working if the mirror is down.
"""

from __future__ import annotations

import pandas as pd
import requests

OPEN_METEO_AQ = "https://air-quality-api.open-meteo.com/v1/air-quality"
OPEN_METEO_WX = "https://api.open-meteo.com/v1/forecast"
CPCB_MIRROR = "https://api.dharun.dev/v1/air-quality"

AQ_VARS = ["pm2_5", "pm10", "nitrogen_dioxide", "ozone",
           "carbon_monoxide", "sulphur_dioxide", "dust"]
WX_VARS = ["temperature_2m", "relative_humidity_2m",
           "wind_speed_10m", "wind_direction_10m", "precipitation"]


def _get_json(url: str, params: dict, timeout: int = 30) -> dict:
    resp = requests.get(url, params=params, timeout=timeout)
    resp.raise_for_status()
    return resp.json()


def fetch_city_hourly(city: dict, past_days: int = 60, forecast_days: int = 2) -> pd.DataFrame:
    """Hourly air-quality + weather frame for one city (Asia/Kolkata)."""
    aq = _get_json(OPEN_METEO_AQ, {
        "latitude": city["lat"], "longitude": city["lon"],
        "hourly": ",".join(AQ_VARS),
        "past_days": past_days, "forecast_days": forecast_days,
        "timezone": "Asia/Kolkata",
    })
    wx = _get_json(OPEN_METEO_WX, {
        "latitude": city["lat"], "longitude": city["lon"],
        "hourly": ",".join(WX_VARS),
        "past_days": past_days, "forecast_days": forecast_days,
        "timezone": "Asia/Kolkata",
    })
    df_aq = pd.DataFrame(aq["hourly"])
    df_wx = pd.DataFrame(wx["hourly"])
    df = df_aq.merge(df_wx, on="time", how="inner")
    df["time"] = pd.to_datetime(df["time"])
    df["city"] = city["name"]
    df["state"] = city["state"]
    df["lat"] = city["lat"]
    df["lon"] = city["lon"]
    return df.sort_values("time").reset_index(drop=True)


def fetch_cpcb_stations(city_name: str) -> list[dict]:
    """Latest CPCB station AQI rows for a city (optional enrichment)."""
    payload = _get_json(CPCB_MIRROR, {"city": city_name}, timeout=15)
    return payload.get("data", [])
