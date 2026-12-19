# Live India AQI Nowcast

Live air quality for 10 Indian cities with PM2.5 nowcasting — a real-world
AI/ML + Big Data project: hourly ingestion into a partitioned lakehouse,
Spark transforms, LightGBM forecasting, a Firebase Firestore backend
(hourly ingest via GitHub Actions on the free Spark plan), and a
Vercel frontend.

**Live demo:** _deployment in progress (Vercel/Netlify)_
**Author:** Akshay Biradar · Built in public — see [BUILD_IN_PUBLIC.md](BUILD_IN_PUBLIC.md)

## What it does

- Shows current Indian NAQI (CPCB breakpoint method), category, dominant
  pollutant and health advice for Pune, Delhi, Mumbai, Bengaluru, Chennai,
  Hyderabad, Kolkata, Ahmedabad, Lucknow and Jaipur.
- Charts PM2.5 for the last 48 hours and next 24 hours per city.
- Shows CPCB station-level readings for the selected city.
- Trains LightGBM models that nowcast PM2.5 at **+6h** and **+24h** from
  causal lag/rolling/weather features.
- Ingests hourly data into a date/city-partitioned Parquet lakehouse and
  mirrors the latest snapshot to Firestore.

## Model results (honest, time-split)

Trained 2026-12-19 on 60 days of hourly data, 10 cities, 14,520 rows.
Test = last 7 days, never seen in training. Baseline = persistence
("PM2.5 stays where it is"), the standard nowcasting baseline.

| Horizon | Model MAE (µg/m³) | Persistence MAE | Improvement |
|---------|------------------:|----------------:|------------:|
| +6h     | **12.25**         | 19.73           | **37.9%**   |
| +24h    | **19.02**         | 20.69           | **8.1%**    |

Full metrics: [`ml/artifacts/metrics.json`](ml/artifacts/metrics.json).
Reproduce: `python -m ml.src.train --past-days 60`

## Architecture

```
Open-Meteo AQ API (CAMS) ─┐
CPCB stations (data.gov.in)┤
                           ▼
              Hourly ingestion (pipelines/ingest_hourly.py)
                           │
              ┌────────────┴────────────┐
              ▼                         ▼
   Parquet lakehouse            GitHub Actions (hourly)
   date=/city= partitions       -> Firestore (asia-south1)
              │                         │
        Spark transforms          Firestore snapshots
        (daily aggregates,              │
         24h rolling means)             ▼
              │                   Firestore snapshots
              ▼                         │
   LightGBM nowcast models              ▼
   (+6h, +24h PM2.5)        Frontend (Vercel / Netlify)
                            live API fallback built in
```

Details: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) ·
[docs/DATA_SOURCES.md](docs/DATA_SOURCES.md) ·
[docs/FIREBASE_SETUP.md](docs/FIREBASE_SETUP.md) ·
[docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) ·
[docs/ROADMAP.md](docs/ROADMAP.md) ·
[docs/HUMAN_CENTERED_TECHNOLOGY.md](docs/HUMAN_CENTERED_TECHNOLOGY.md)

## Human-Centered Technology

Akshay's minor is Human-Centered Technology, and it shapes this product:
personalised advice by group (children, older adults, asthma/heart
patients, outdoor workers), a plain-language "Why this AQI?"
explanation, accessibility (larger text, keyboard focus, screen-reader
live region, colour never the only signal), and transparent limits
next to every number. See
[docs/HUMAN_CENTERED_TECHNOLOGY.md](docs/HUMAN_CENTERED_TECHNOLOGY.md).

## Tech stack

| Layer | Technology |
|-------|------------|
| Frontend | HTML/CSS/JS, canvas charts, deployed on **Vercel or Netlify** |
| Backend | **Firebase Firestore** (asia-south1, Spark plan) + GitHub Actions hourly ingest; Cloud Functions code kept for a future Blaze upgrade |
| ML | LightGBM, scikit-learn, pandas |
| Big Data | Parquet lakehouse (partitioned), Apache Spark transforms |
| Data | Open-Meteo Air Quality API (CAMS), CPCB via data.gov.in |
| CI | GitHub Actions (tests + syntax checks) |

## Run locally

```bash
pip install -r requirements.txt
python -m pytest ml/tests -q          # NAQI calculation tests
python -m ml.src.train --past-days 60 # train + write metrics
python -m pipelines.ingest_hourly     # build lakehouse partitions
cd frontend && python -m http.server 8000   # open http://localhost:8000
```

## Repository layout

```
frontend/          static dashboard (Vercel/Netlify publish dir)
backend/functions/ Firebase Cloud Functions code (future Blaze path)
backend/           Firestore rules + indexes
ml/src/            NAQI math, data fetching, features, training
ml/tests/          unit tests
ml/artifacts/      metrics.json (model binaries are git-ignored)
pipelines/         hourly ingestion + Spark transform
docs/              architecture, data sources, setup, deployment, roadmap
```

## Limitations (stated plainly)

- Hourly AQI uses CAMS model output via Open-Meteo, not raw CPCB station
  observations; station readings are shown separately. Official NAQI uses
  24h averages of ≥3 pollutants — ours is a particulate NAQI estimate from
  hourly PM2.5/PM10. See docs/DATA_SOURCES.md.
- +24h skill is modest (8.1% over persistence). More history, CPCB station
  training data and weather-forecast features are on the roadmap.

## License

MIT
