"""Feature engineering for PM2.5 nowcasting.

Direct multi-horizon approach: one model per horizon (+6h, +24h).
Features are strictly causal (lags / rolling windows ending at t),
so the same code path serves training and live inference.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

LAGS = [1, 3, 6, 12, 24, 48]
ROLLING = [6, 24]
BASE_COLS = ["pm2_5", "pm10", "nitrogen_dioxide", "ozone",
             "temperature_2m", "relative_humidity_2m",
             "wind_speed_10m", "precipitation"]


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add causal lag/rolling/calendar features per city."""
    out = []
    for _, group in df.groupby("city", sort=False):
        g = group.sort_values("time").copy()
        for lag in LAGS:
            g[f"pm25_lag_{lag}"] = g["pm2_5"].shift(lag)
            g[f"pm10_lag_{lag}"] = g["pm10"].shift(lag)
        for window in ROLLING:
            g[f"pm25_roll_{window}"] = g["pm2_5"].shift(1).rolling(window).mean()
            g[f"pm25_rollmax_{window}"] = g["pm2_5"].shift(1).rolling(window).max()
        g["pm25_diff_1"] = g["pm2_5"].diff(1)
        g["pm25_diff_24"] = g["pm2_5"].diff(24)
        hour = g["time"].dt.hour
        g["hour_sin"] = np.sin(2 * np.pi * hour / 24)
        g["hour_cos"] = np.cos(2 * np.pi * hour / 24)
        g["dow"] = g["time"].dt.dayofweek
        g["month"] = g["time"].dt.month
        out.append(g)
    return pd.concat(out, ignore_index=True)


def feature_columns(df: pd.DataFrame) -> list[str]:
    cols = [c for c in BASE_COLS if c in df.columns]
    cols += [c for c in df.columns
             if c.startswith(("pm25_lag_", "pm10_lag_", "pm25_roll", "pm25_diff_"))]
    cols += ["hour_sin", "hour_cos", "dow", "month", "lat", "lon"]
    return [c for c in cols if c in df.columns]


def add_target(df: pd.DataFrame, horizon_hours: int) -> pd.DataFrame:
    """Target = PM2.5 at t + horizon, per city."""
    df = df.copy()
    df["target_pm25"] = df.groupby("city")["pm2_5"].shift(-horizon_hours)
    return df
