# Roadmap

## Phase 1 — Live MVP (done 2026-12-19)
- [x] Live dashboard: 10 cities, NAQI, chart, health advice, CPCB stations
- [x] LightGBM PM2.5 nowcast +6h/+24h with honest time-split metrics
- [x] Hourly ingestion → partitioned Parquet lakehouse
- [x] Spark transform (daily aggregates, 24h rolling)
- [x] Firebase backend code (scheduled ingest + read API + rules)
- [x] Vercel/Netlify deploy config, CI, docs
- [x] Public GitHub repo: github.com/abcreativeakshay/live-india-aqi-nowcast
- [x] Firebase project + Firestore (asia-south1, Spark plan)
- [ ] Live frontend URL in README (Vercel/Netlify)

## Phase 2 — Real station data + stronger model
- [ ] data.gov.in API key → ingest CPCB station history directly
- [ ] Train on station observations; compare CAMS vs station skill
- [ ] Weather-forecast features (wind/rain at target hour)
- [ ] Quantile forecasts (prediction intervals) + alert thresholds
- [ ] MLflow experiment tracking; weekly automated retraining

## Phase 3 — Product polish
- [ ] Map view with station markers; city comparison
- [ ] AQI alerts (web push / Telegram) when a city crosses Poor
- [ ] Public API docs page; embeddable city widget
- [ ] 50+ cities; Hindi UI toggle
