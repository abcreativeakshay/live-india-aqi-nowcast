# Launch post drafts (publish after live URL is up)

Replace `<LIVE_URL>` before posting. Claims checked against the deployed
architecture: GitHub Actions hourly ingest -> Firestore (Spark plan),
not Cloud Functions (that code is kept for a future Blaze upgrade).

## LinkedIn

Building in public — Project 1 of 5 🚀

I just shipped **Live India AQI Nowcast**: live air quality for 10
Indian cities with PM2.5 forecasting.

What I built:
• Hourly ingestion into a partitioned Parquet lakehouse + Spark transforms
• LightGBM nowcast models (+6h / +24h PM2.5)
• GitHub Actions hourly ingest → Firebase Firestore (asia-south1, free tier)
• Frontend on Vercel with CPCB station readings
• Human-Centered Technology layer (my minor): advice personalised for
  children, older adults, asthma/heart patients and outdoor workers,
  a plain-language "Why this AQI?", and accessibility built in

Honest results (last-7-days test, vs persistence baseline):
+6h MAE 12.25 µg/m³ — 37.9% better
+24h MAE 19.02 µg/m³ — 8.1% better

No Titanic notebooks. Real problem, live data, public metrics —
including the limitations, documented in the repo.

Live: <LIVE_URL>
Code: https://github.com/abcreativeakshay/live-india-aqi-nowcast

Next up: real-time UPI fraud detection with Kafka + Spark Streaming.
Follow along — all 5 projects will be built in public.

#MachineLearning #BigData #BuildInPublic #DataEngineering #AI

## X / Twitter

Building in public: Project 1/5 ✅

Live India AQI Nowcast — live AQI for 10 cities + PM2.5 forecast

• Hourly ingestion → Parquet lakehouse → Spark
• LightGBM +6h nowcast: 37.9% better than persistence
• GitHub Actions → Firestore backend, Vercel frontend
• Advice personalised by health group, not one number for everyone

Live: <LIVE_URL>
Code: https://github.com/abcreativeakshay/live-india-aqi-nowcast

Next: real-time UPI fraud detection.
