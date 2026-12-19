# Launch post drafts (publish after live URL is up)

Replace `<LIVE_URL>` and `<REPO_URL>` before posting.

## LinkedIn

Building in public — Project 1 of 5 🚀

I just shipped **Live India AQI Nowcast**: live air quality for 10
Indian cities with PM2.5 forecasting.

What I built:
• Hourly ingestion into a partitioned Parquet lakehouse + Spark transforms
• LightGBM nowcast models (+6h / +24h PM2.5)
• Firebase backend (Cloud Functions + Firestore, asia-south1)
• Frontend on Vercel/Netlify with CPCB station readings

Honest results (last-7-days test, vs persistence baseline):
+6h MAE 12.25 µg/m³ — 37.9% better
+24h MAE 19.02 µg/m³ — 8.1% better

No Titanic notebooks. Real problem, live data, public metrics —
including the limitations, documented in the repo.

Live: <LIVE_URL>
Code: <REPO_URL>

Next up: real-time UPI fraud detection with Kafka + Spark Streaming.
Follow along — all 5 projects will be built in public.

#MachineLearning #BigData #BuildInPublic #DataEngineering #AI

## X / Twitter

Building in public: Project 1/5 ✅

Live India AQI Nowcast — live AQI for 10 cities + PM2.5 forecast

• Hourly ingestion → Parquet lakehouse → Spark
• LightGBM +6h nowcast: 37.9% better than persistence
• Firebase backend, Vercel frontend

Live: <LIVE_URL>
Code: <REPO_URL>

Next: real-time UPI fraud detection.
