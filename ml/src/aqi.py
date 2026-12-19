"""Indian National Air Quality Index (NAQI) calculation.

Implements the CPCB breakpoint method for PM2.5 and PM10 (24-hour
averages in the official method; here applied to hourly concentrations
for nowcasting, which is documented as an approximation in
docs/DATA_SOURCES.md).

NAQI categories (CPCB):
    0-50    Good
    51-100  Satisfactory
    101-200 Moderate
    201-300 Poor
    301-400 Very Poor
    401-500 Severe
"""

from __future__ import annotations

# (conc_low, conc_high, aqi_low, aqi_high) breakpoints, ug/m3
PM25_BREAKPOINTS = [
    (0, 30, 0, 50),
    (31, 60, 51, 100),
    (61, 90, 101, 200),
    (91, 120, 201, 300),
    (121, 250, 301, 400),
    (251, 500, 401, 500),
]

PM10_BREAKPOINTS = [
    (0, 50, 0, 50),
    (51, 100, 51, 100),
    (101, 250, 101, 200),
    (251, 350, 201, 300),
    (351, 430, 301, 400),
    (431, 600, 401, 500),
]

CATEGORIES = [
    (50, "Good", "Minimal impact. Enjoy outdoor activity."),
    (100, "Satisfactory", "Minor breathing discomfort for sensitive people."),
    (200, "Moderate", "Breathing discomfort for people with lung/heart disease, children and older adults."),
    (300, "Poor", "Breathing discomfort for most people on prolonged exposure."),
    (400, "Very Poor", "Respiratory illness on prolonged exposure. Avoid outdoor exertion."),
    (500, "Severe", "Health emergency. Avoid all outdoor activity."),
]


def sub_index(concentration: float | None, breakpoints: list[tuple]) -> float | None:
    """Linear interpolation inside the matching CPCB breakpoint band."""
    if concentration is None:
        return None
    c = max(0.0, float(concentration))
    for conc_low, conc_high, aqi_low, aqi_high in breakpoints:
        if c <= conc_high:
            if conc_high == conc_low:
                return float(aqi_high)
            return aqi_low + (aqi_high - aqi_low) * (c - conc_low) / (conc_high - conc_low)
    return 500.0  # capped at Severe


def indian_aqi(pm25: float | None, pm10: float | None) -> dict:
    """Return NAQI, category, dominant pollutant and health advice.

    Official NAQI needs >=3 pollutants including PM2.5 or PM10; with the
    two particulate pollutants available hourly from CAMS/Open-Meteo we
    report the max sub-index and label it a particulate NAQI estimate.
    """
    s25 = sub_index(pm25, PM25_BREAKPOINTS)
    s10 = sub_index(pm10, PM10_BREAKPOINTS)
    candidates = [(s, name) for s, name in [(s25, "PM2.5"), (s10, "PM10")] if s is not None]
    if not candidates:
        return {"aqi": None, "category": "Unknown", "dominant_pollutant": None,
                "advice": "No particulate data available."}
    value, dominant = max(candidates)
    aqi = int(round(min(value, 500)))
    for limit, category, advice in CATEGORIES:
        if aqi <= limit:
            return {"aqi": aqi, "category": category,
                    "dominant_pollutant": dominant, "advice": advice}
    return {"aqi": aqi, "category": "Severe", "dominant_pollutant": dominant,
            "advice": CATEGORIES[-1][2]}
