# Firebase backend setup

The backend is Firebase: Cloud Functions (Python) + Firestore, region
**asia-south1** (Mumbai). The frontend works without it (direct live-API
fallback); deploying the backend adds hourly snapshots, history and a
read API.

## Two backend paths (read this first)

Cloud Functions (2nd gen) and scheduled functions require the **Blaze**
(pay-as-you-go) plan. To keep this project at **₹0**, the default path is:

- **Firestore** on the free Spark plan (asia-south1), and
- **GitHub Actions** hourly ingestion
  (`.github/workflows/hourly-ingest.yml`) writing snapshots to Firestore
  with a service account stored as a repo secret.

The Cloud Functions code in `backend/functions/` stays ready: if the
project ever moves to Blaze, `firebase deploy --only functions` replaces
the GitHub Actions scheduler with no frontend changes.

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

## Blaze-free hourly ingest (GitHub Actions)

1. Firebase Console → Project settings → Service accounts →
   Generate new private key (downloads a JSON — treat it as a password).
2. GitHub repo → Settings → Secrets and variables → Actions →
   New repository secret: name `FIREBASE_SERVICE_ACCOUNT`,
   value = the full JSON file contents.
3. Delete the downloaded JSON from your computer after saving the secret.
4. Actions tab → "Hourly AQI ingest to Firestore" → Run workflow to test.
   After that it runs hourly on its own and skips cleanly until the
   secret exists.
