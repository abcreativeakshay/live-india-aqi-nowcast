"""Train PM2.5 nowcast models (+6h, +24h) and write honest metrics.

Evaluation: strict time split — last 7 days are the test set, never
seen in training. Baseline = persistence (PM2.5 stays at its current
value), the standard nowcasting baseline a model must beat.

Usage:
    python -m ml.src.train --past-days 60
Writes ml/artifacts/metrics.json and model pickles (git-ignored).
"""

from __future__ import annotations

import argparse
import json
import pickle
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

from ml.src.cities import CITIES
from ml.src.data import fetch_city_hourly
from ml.src.features import add_target, build_features, feature_columns

ARTIFACTS = Path(__file__).resolve().parents[1] / "artifacts"
HORIZONS = [6, 24]


def make_model():
    try:
        from lightgbm import LGBMRegressor
        return LGBMRegressor(
            n_estimators=600, learning_rate=0.05, num_leaves=63,
            subsample=0.9, colsample_bytree=0.9, random_state=42, verbose=-1,
        ), "LightGBM"
    except ImportError:
        return HistGradientBoostingRegressor(
            max_iter=500, learning_rate=0.06, random_state=42,
        ), "HistGradientBoosting"


def train_horizon(df: pd.DataFrame, horizon: int, test_start: pd.Timestamp) -> dict:
    data = add_target(df, horizon)
    cols = feature_columns(data)
    data = data.dropna(subset=cols + ["target_pm25"])
    # Only rows whose target time is already in the past can be labelled;
    # future rows have NaN target after the shift and are dropped above.
    train = data[data["time"] < test_start]
    test = data[data["time"] >= test_start]
    model, model_name = make_model()
    model.fit(train[cols], train["target_pm25"])
    pred = np.clip(model.predict(test[cols]), 0, None)
    persistence = test["pm2_5"].to_numpy()
    y = test["target_pm25"].to_numpy()
    metrics = {
        "horizon_hours": horizon,
        "model": model_name,
        "train_rows": int(len(train)),
        "test_rows": int(len(test)),
        "mae": round(float(mean_absolute_error(y, pred)), 2),
        "rmse": round(float(np.sqrt(mean_squared_error(y, pred))), 2),
        "persistence_mae": round(float(mean_absolute_error(y, persistence)), 2),
        "persistence_rmse": round(float(np.sqrt(mean_squared_error(y, persistence))), 2),
    }
    metrics["mae_improvement_pct_vs_persistence"] = round(
        100 * (metrics["persistence_mae"] - metrics["mae"]) / metrics["persistence_mae"], 1)
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    with open(ARTIFACTS / f"model_pm25_plus{horizon}h.pkl", "wb") as fh:
        pickle.dump({"model": model, "features": cols, "horizon": horizon}, fh)
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--past-days", type=int, default=60)
    args = parser.parse_args()

    frames = []
    for city in CITIES:
        print(f"fetching {city['name']} ...")
        frames.append(fetch_city_hourly(city, past_days=args.past_days, forecast_days=2))
    raw = pd.concat(frames, ignore_index=True)
    # Training uses only observed/modelled past, not the forecast tail.
    now = pd.Timestamp.now(tz="Asia/Kolkata").tz_localize(None).floor("h")
    past = raw[raw["time"] <= now]
    featured = build_features(past)
    test_start = featured["time"].max() - pd.Timedelta(days=7)

    results = [train_horizon(featured, h, test_start) for h in HORIZONS]
    report = {
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "cities": [c["name"] for c in CITIES],
        "past_days": args.past_days,
        "rows_total": int(len(past)),
        "test_window": f"last 7 days before {featured['time'].max()}",
        "target": "PM2.5 ug/m3",
        "results": results,
    }
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    (ARTIFACTS / "metrics.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
