"""Hourly ingestion into the partitioned lakehouse (Big Data layer).

Writes Parquet partitioned by date/city:
    data/lakehouse/date=YYYY-MM-DD/city=<city>/part.parquet

Run hourly via cron / Airflow / GitHub Actions. Optionally mirrors the
latest snapshot to Firestore when FIREBASE_CREDENTIALS points to a
service-account JSON (never commit that file).

Usage: python -m pipelines.ingest_hourly --past-days 2
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

import pandas as pd

from ml.src.aqi import indian_aqi
from ml.src.cities import CITIES
from ml.src.data import fetch_city_hourly

LAKEHOUSE = Path(__file__).resolve().parents[1] / "data" / "lakehouse"


def ingest(past_days: int = 2) -> pd.DataFrame:
    frames = []
    for city in CITIES:
        df = fetch_city_hourly(city, past_days=past_days, forecast_days=1)
        df["aqi"] = [indian_aqi(r.pm2_5, r.pm10)["aqi"] for r in df.itertuples()]
        frames.append(df)
    data = pd.concat(frames, ignore_index=True)
    data["date"] = data["time"].dt.date.astype(str)
    for (date, city), group in data.groupby(["date", "city"]):
        out_dir = LAKEHOUSE / f"date={date}" / f"city={city.lower()}"
        out_dir.mkdir(parents=True, exist_ok=True)
        group.drop(columns=["date"]).to_parquet(out_dir / "part.parquet", index=False)
    print(f"ingested {len(data)} rows for {data['city'].nunique()} cities "
          f"into {LAKEHOUSE}")
    return data


def mirror_latest_to_firestore(data: pd.DataFrame) -> None:
    creds = os.environ.get("FIREBASE_CREDENTIALS")
    if not creds:
        print("FIREBASE_CREDENTIALS not set — skipping Firestore mirror")
        return
    import firebase_admin
    from firebase_admin import credentials, firestore

    if not firebase_admin._apps:
        firebase_admin.initialize_app(credentials.Certificate(creds))
    db = firestore.client()
    latest = data.sort_values("time").groupby("city").tail(1)
    for row in latest.itertuples():
        result = indian_aqi(row.pm2_5, row.pm10)
        db.collection("cities").document(row.city.lower()).set({
            "city": row.city, "time_ist": str(row.time),
            "pm2_5": float(row.pm2_5), "pm10": float(row.pm10),
            "aqi": result["aqi"], "category": result["category"],
            "dominant_pollutant": result["dominant_pollutant"],
            "source": "Open-Meteo Air Quality API (CAMS)",
        })
    print(f"mirrored {len(latest)} cities to Firestore")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--past-days", type=int, default=2)
    args = parser.parse_args()
    mirror_latest_to_firestore(ingest(args.past_days))
