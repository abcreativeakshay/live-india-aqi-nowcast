# Architecture

## Design goals

1. **Always live.** The frontend must show real data even before the
   Firebase backend is deployed, and if any single source is down.
2. **Honest ML.** Causal features only, strict time-split evaluation,
   persistence baseline always reported next to model scores.
3. **Big Data shape, small bill.** Partitioned Parquet lakehouse + Spark
   transforms that scale from a laptop to Databricks/EMR unchanged.
4. **India-first.** Indian NAQI categories and health advice, IST times,
   Firebase region asia-south1 (Mumbai).

## Components

### Frontend (`frontend/`, Vercel/Netlify)
Static HTML/CSS/JS, no build step. Fetches hourly PM2.5/PM10/NO2/O3 per
city, computes Indian NAQI in the browser (same CPCB breakpoints as the
Python code, unit-tested there), renders city cards, a 48h/24h PM2.5
chart and CPCB station table. When `functionsBaseUrl` is set in
`config.js`, it can read Firestore-backed snapshots instead.

### Backend (`backend/`, Firebase)
- `ingest_hourly` — scheduled Cloud Function (hourly, Asia/Kolkata):
  fetches all 10 cities, writes `aqi_snapshots/{city}_{yyyymmddHH}` and
  updates `cities/{city}` in Firestore.
- `get_all_cities` / `get_city_aqi` — HTTPS read API over Firestore.
- Firestore rules: public read, **no client writes** (Admin SDK only).

### ML (`ml/`)
- `aqi.py` — CPCB NAQI sub-index interpolation + categories.
- `data.py` — Open-Meteo AQ + weather fetch, CPCB station fetch.
- `features.py` — causal lags (1–48h), rolling means/max, diffs,
  hour sin/cos, calendar, lat/lon.
- `train.py` — direct multi-horizon LightGBM (+6h, +24h), last-7-days
  test split, metrics vs persistence, writes `artifacts/metrics.json`.

### Big Data pipelines (`pipelines/`)
- `ingest_hourly.py` — hourly fetch → Parquet partitioned by
  `date=/city=`; optional Firestore mirror with a service account.
- `spark_transform.py` — Spark daily aggregates + 24h rolling means
  into curated tables.

## Data flow (hourly)

1. Scheduler triggers ingestion (Cloud Function and/or pipeline).
2. Raw hourly rows land in the lakehouse partition for that date/city
   and as a Firestore snapshot.
3. Spark curated jobs aggregate daily/rolling tables for analysis.
4. Models retrain on the growing history; metrics are committed.
5. Frontend reads the freshest available source and labels it.
