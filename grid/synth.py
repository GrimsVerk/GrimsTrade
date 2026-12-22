"""Made-up data in the benchmark's file layout. For finding bugs only, never for a score."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

GROUPS = ["mv_feeder", "station_installation", "transformer", "solar_park", "wind_park"]


def main(root: Path) -> None:
    rng = np.random.default_rng(1)
    t = pd.date_range("2024-01-01", "2024-07-01", freq="15min", tz="UTC", inclusive="left")
    n = len(t)
    h = t.hour + t.minute / 60
    season = np.cos(2 * np.pi * (t.dayofyear - 15) / 365)
    sun = np.clip(np.sin(np.pi * (h - 5) / 14), 0, None) * (0.6 - 0.4 * season)

    def ar(rho: float, sd: float) -> np.ndarray:
        e = rng.normal(0, sd * np.sqrt(1 - rho**2), n)
        x = np.zeros(n)
        for i in range(1, n):
            x[i] = rho * x[i - 1] + e[i]
        return x

    cloud = 1 / (1 + np.exp(-ar(0.995, 1.5)))
    wind = np.clip(7 + ar(0.998, 3), 0, None)
    temp = 10 - 7 * season + 4 * np.sin(np.pi * (h - 9) / 12) + ar(0.999, 3)
    rows = []
    for g in GROUPS:
        for k in range(3):
            name = f"Fake {g} {k}"
            solar = 900 * sun * (1 - 0.8 * cloud) * (1 + 0.05 * rng.normal())
            power = np.clip((wind - 3) / 9, 0, 1) ** 2
            dow = np.where(t.dayofweek < 5, 1.0, 0.75)
            cons = 10 * dow * (1 + 0.5 * np.exp(-((h - 18) ** 2) / 8)) + 0.2 * np.clip(15 - temp, 0, 30)
            y = {"solar_park": -solar / 60, "wind_park": -15 * power}.get(
                g, cons - (k / 2) * solar / 60
            ) + rng.normal(0, 0.3, n)
            late = pd.Timedelta(days=2 if g.endswith("park") else 0)
            load = pd.DataFrame({"timestamp": t, "available_at": t + late, "load": y})
            p = root / "load_measurements" / g
            p.mkdir(parents=True, exist_ok=True)
            load.to_parquet(p / f"{name}.parquet")
            parts = []
            for lead in (0, 24, 48, 72):  # one run a day at 00:00, known six hours later
                run = t.floor("D") - pd.Timedelta(hours=lead)
                err = (lead + 12) / 24
                parts.append(
                    pd.DataFrame(
                        {
                            "timestamp": t,
                            "available_at": run + pd.Timedelta(hours=5),
                            "shortwave_radiation": np.clip(solar * (1 + 0.1 * err * ar(0.99, 1)), 0, None),
                            "wind_speed_80m": np.clip(wind + 0.7 * err * ar(0.99, 1), 0, None),
                            "temperature_2m": temp + 0.5 * err * ar(0.99, 1),
                            "surface_pressure": 1013.0 + ar(0.999, 8),
                            "relative_humidity_2m": 80.0 + ar(0.99, 8),
                        }
                    )
                )
            p = root / "weather_forecasts_versioned" / g
            p.mkdir(parents=True, exist_ok=True)
            pd.concat(parts).to_parquet(p / f"{name}.parquet")
            rows.append(
                {
                    "name": name,
                    "description": "made up",
                    "group_name": g,
                    "latitude": 52.0 + 0.1 * k,
                    "longitude": 5.5 + 0.1 * k,
                    "upper_limit": float(np.quantile(y, 0.999)),
                    "lower_limit": float(np.quantile(y, 0.001)),
                    "benchmark_start": "2024-03-01T00:00:00Z",
                    "benchmark_end": "2024-06-30T00:00:00Z",
                    "train_start": "2024-01-01T00:00:00Z",
                }
            )
    price = 80 - 40 * sun + ar(0.99, 10)
    pd.DataFrame(
        {
            "timestamp": t,
            "available_at": t.floor("D") - pd.Timedelta(hours=11),
            "EPEX_NL": price,
        }
    ).to_parquet(root / "EPEX.parquet")
    pd.DataFrame(
        {
            "timestamp": t,
            "available_at": t - pd.Timedelta(days=30),
            "E1A": np.sin(h / 24 * 2 * np.pi),
        }
    ).to_parquet(root / "profiles.parquet")
    (root / "liander2024_targets.yaml").write_text(yaml.safe_dump(rows))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
