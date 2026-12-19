# Building in public

This project is built in public: public repo, public metrics, public
roadmap, live demo. Every meaningful change gets a dated entry here —
including failures and honest limitations, not just wins.

## 2026-12-19 — Day 1: research → live MVP

**Decision:** Build 4–5 real-world AI/ML + Big Data projects, all live
and public. Project 1 = Live India AQI Nowcast. Stack decided by
Akshay: Firebase backend, Vercel/Netlify frontend, everything
documented on GitHub.

**Shipped today:**
- Live dashboard for 10 Indian cities (NAQI, category, health advice,
  48h/24h PM2.5 chart, CPCB station table).
- LightGBM PM2.5 nowcast trained on 60 days / 14,520 hourly rows:
  +6h MAE 12.25 µg/m³ (37.9% better than persistence),
  +24h MAE 19.02 µg/m³ (8.1% better). Last-7-days test split.
- Hourly ingestion into a date/city-partitioned Parquet lakehouse
  (720 rows verified on first run) + Spark transform job.
- Firebase backend code: scheduled hourly ingest to Firestore,
  read API, public-read/no-client-write security rules.
- Vercel + Netlify deploy config, GitHub Actions CI, unit tests.
- Docs: architecture, data sources, Firebase setup, deployment, roadmap.

**Live check (11:00 IST):** Pune AQI 71 (Satisfactory),
Delhi AQI 132 (Moderate).

**Honest limitations:**
- Hourly AQI is a particulate NAQI estimate from CAMS model output
  (Open-Meteo), not raw CPCB station observations. Station AQI is
  shown separately. Method + limits in docs/DATA_SOURCES.md.
- +24h forecast skill is modest (8.1% over persistence). Station
  training data + weather-forecast features are Phase 2.

**Next:** public GitHub repo → push → deploy frontend (Vercel/Netlify)
→ create Firebase project → deploy backend → launch post.

**Update (same day):** Public repo created and code pushed:
https://github.com/abcreativeakshay/live-india-aqi-nowcast
Added the Human-Centered Technology layer (Akshay's minor):
personalised advice by group, "Why this AQI?" plain-language
explanation, larger-text toggle and accessibility fixes.

**Update (same day, backend):** Firebase project
`live-india-aqi-nowcast` created on the free Spark plan (no billing):
Firestore in asia-south1 (Mumbai), production mode, web app registered,
config wired into the frontend. Hourly ingest runs Blaze-free via
GitHub Actions -> Firestore once the service-account secret is added.
