# Firebase backend setup

The backend is Firebase: Cloud Functions (Python) + Firestore, region
**asia-south1** (Mumbai). The frontend works without it (direct live-API
fallback); deploying the backend adds hourly snapshots, history and a
read API.

## One-time setup

1. Create a project at https://console.firebase.google.com
   (name suggestion: `live-india-aqi-nowcast`). Enable Firestore
   (production mode) and upgrade to the Blaze plan — Cloud Functions
   scheduled jobs require it; expected cost at this scale is ~₹0–100/month
   within free quotas for invocations, Firestore reads/writes are tiny
   (10 cities × 24 snapshots/day).
2. Install the CLI and log in:
   ```bash
   npm install -g firebase-tools
   firebase login
   firebase use --add   # select the project
   ```
3. Deploy rules, indexes and functions from the repo root:
   ```bash
   firebase deploy --only firestore,functions
   ```
4. Copy the web app config (Project settings → Your apps → Web) into
   `frontend/config.js`, and set `functionsBaseUrl` to the deployed
   functions base URL. These values are public identifiers; security is
   enforced by `backend/firestore.rules` (public read, no client writes).
5. Verify: open the `get_all_cities` function URL — after the first
   hourly run it returns all 10 cities. To seed immediately, run
   `python -m pipelines.ingest_hourly` with `FIREBASE_CREDENTIALS`
   pointing at a service-account JSON (never commit that file; it is
   git-ignored).

## Firestore schema

- `cities/{city}` — latest snapshot per city (dashboard grid).
- `aqi_snapshots/{city}_{yyyymmddHH}` — hourly history (charts, training).

Snapshot fields: `city, time_ist, pm2_5, pm10, no2, ozone, aqi,
category, dominant_pollutant, aqi_plus_6h, pm25_plus_24h, source,
ingested_at_utc`.
