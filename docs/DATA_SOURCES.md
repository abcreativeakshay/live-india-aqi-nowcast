# Data sources

## 1. Open-Meteo Air Quality API (primary, hourly)

- Endpoint: `https://air-quality-api.open-meteo.com/v1/air-quality`
- No API key; free for non-commercial use with attribution.
- Variables used: `pm2_5`, `pm10`, `nitrogen_dioxide`, `ozone`,
  `carbon_monoxide`, `sulphur_dioxide`, `dust`.
- Up to 92 past days and 7 forecast days, hourly, `Asia/Kolkata`.
- Weather (temperature, humidity, wind, precipitation) from
  `https://api.open-meteo.com/v1/forecast`.
- **What it really is:** CAMS (Copernicus Atmosphere Monitoring Service)
  atmospheric-composition model output, ~45 km global resolution — a
  modelled estimate, not a street-level sensor reading.

## 2. CPCB stations via data.gov.in (station panel + future training)

- Dataset: "Real time Air Quality Index from various locations",
  Central Pollution Control Board, Government Open Data License - India.
- Official API: `https://api.data.gov.in/resource/3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69`
  — requires a personal data.gov.in API key.
- The dashboard station panel currently reads a public mirror of that
  feed and degrades gracefully if it is unavailable. Phase 2 switches
  ingestion to the official API with our own key and trains on station
  history (see ROADMAP.md).

## AQI method and its limits

Indian NAQI (CPCB) converts each pollutant concentration to a sub-index
by linear interpolation between breakpoints; NAQI is the maximum
sub-index. Officially it uses 24-hour averages and requires ≥3
pollutants including PM2.5 or PM10.

This project computes a **particulate NAQI estimate** from hourly
PM2.5/PM10 so the dashboard and nowcast can update every hour. It is
labelled as an estimate in the UI and README, and the CPCB station AQI
is shown separately for comparison. Breakpoints live in
`ml/src/aqi.py` and are unit-tested in `ml/tests/test_aqi.py`.
