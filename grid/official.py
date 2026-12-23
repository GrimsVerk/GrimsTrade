"""Run the published models, or score saved forecasts, with the benchmark's own pipeline.

    python grid/official.py gblinear|xgboost|ensemble [--every-6h] [--only KEY ...]
    python grid/official.py chronos-3-tiny|chronos-3-mini|chronos-3-small [--every-6h]
    python grid/official.py score NAME          # NAME = a folder under runs/ with forecasts

The benchmark scores only the newest forecast issued by 06:00 on the day before. By default we issue
forecasts at 06:00 only, which is four times cheaper; `--every-6h` is the benchmark's own schedule,
used to check that both give the same score. Scoring code and settings are never changed.
"""

from __future__ import annotations

import argparse
import logging
import os
from datetime import time, timedelta
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")

import pandas as pd
from openstef_beam.backtesting import BacktestConfig
from openstef_beam.backtesting.backtest_forecaster import BacktestForecasterConfig
from openstef_beam.benchmarking.benchmarks.liander2024 import create_liander2024_benchmark_runner
from openstef_beam.benchmarking.callbacks.strict_execution_callback import StrictExecutionCallback
from openstef_beam.benchmarking.storage.local_storage import LocalBenchmarkStorage
from openstef_core.types import LeadTime, Q

from gridlib import CACHE, MODEL_REVISION, RAW, RUNS, dev_keys, key, provider
from stack import set_aside

QUANTILES = [Q(q) for q in (0.05, 0.1, 0.3, 0.5, 0.7, 0.9, 0.95)]


def trained_factory(name: str, cache: Path):
    """The configurations of the benchmark's own example scripts, copied unchanged."""
    from openstef_beam.benchmarking.baselines.openstef4 import (
        create_openstef4_preset_backtest_forecaster,
    )
    from openstef_meta.presets import EnsembleForecastingWorkflowConfig
    from openstef_models.presets import ForecastingWorkflowConfig
    from openstef_models.transforms.general import SampleWeightConfig

    common = dict(
        model_id="common_model_",
        horizons=[LeadTime.from_string("PT36H")],
        quantiles=QUANTILES,
        model_reuse_enable=False,
        mlflow_storage=None,
        radiation_column="shortwave_radiation",
        rolling_aggregate_features=["mean", "median", "max", "min"],
        wind_speed_column="wind_speed_80m",
        pressure_column="surface_pressure",
        temperature_column="temperature_2m",
        relative_humidity_column="relative_humidity_2m",
        energy_price_column="EPEX_NL",
    )
    if name == "ensemble":
        config = EnsembleForecastingWorkflowConfig(
            **common,
            ensemble_type="learned_weights",
            base_models=["lgbm", "gblinear"],
            combiner_model="lgbm",
            forecaster_sample_weights={
                "gblinear": SampleWeightConfig(method="exponential", weight_exponent=1.0),
                "lgbm": SampleWeightConfig(weight_exponent=0.0),
                "xgboost": SampleWeightConfig(weight_exponent=0.0),
                "lgbm_linear": SampleWeightConfig(weight_exponent=0.0),
            },
        )
    else:
        config = ForecastingWorkflowConfig(**common, model=name, verbosity=0)
    backtest = BacktestForecasterConfig(
        requires_training=True,
        predict_length=timedelta(days=7),
        predict_min_length=timedelta(minutes=15),
        predict_context_length=timedelta(days=14),
        predict_context_min_coverage=0.5,
        training_context_length=timedelta(days=90),
        training_context_min_coverage=0.5,
        predict_sample_interval=timedelta(minutes=15),
    )
    return create_openstef4_preset_backtest_forecaster(config, backtest, cache_dir=cache)


def chronos_factory(size: str):
    from openstef_foundation_models.integrations.beam import FoundationModelBacktestForecaster
    from openstef_foundation_models.models import Chronos3
    from openstef_foundation_models.presets.forecasting_workflow import (
        ForecastingWorkflowConfig,
        create_forecasting_workflow,
    )
    from openstef_models.utils.feature_selection import Include

    workflow = create_forecasting_workflow(
        ForecastingWorkflowConfig(
            model="chronos3",
            checkpoint=Chronos3(size).checkpoint(revision=MODEL_REVISION),
            quantiles=QUANTILES,
            horizons=[LeadTime.from_string("P3D")],
            target_column="load",
            selected_features=Include("load", "shortwave_radiation", "wind_speed_80m", "temperature_2m"),
        )
    )
    return lambda _c, _t: FoundationModelBacktestForecaster.from_workflow(workflow, batch_size=16)


class SavedForecaster:
    """Stands in for a model when the forecasts are already on disk."""

    config = BacktestForecasterConfig(
        requires_training=False,
        predict_length=timedelta(days=2),
        predict_min_length=timedelta(minutes=15),
        predict_context_length=timedelta(0),
        predict_context_min_coverage=0.0,
        training_context_length=timedelta(0),
        training_context_min_coverage=0.0,
    )
    quantiles = QUANTILES


def summary(run_dir: Path) -> pd.DataFrame:
    """Global metrics per target, read back from the benchmark's own reports."""
    store = LocalBenchmarkStorage(base_path=run_dir)
    rows = []
    for t in provider().get_targets():
        if not store.has_evaluation_output(t):
            continue
        rep = store.load_evaluation_output(t).subset_reports[0]
        g = next(m for m in rep.metrics if m.window == "global").metrics
        rows.append(
            {
                "group": t.group_name,
                "target": t.name,
                "weighted": g["global"]["rCRPS_sample_weighted"],
                "rCRPS": g["global"]["rCRPS"],
                "rMAE": g[Q(0.5)]["rMAE"],
                "n": len(rep.subset.data),
                "expected": expected_rows(t),
            }
        )
    return pd.DataFrame(rows)


def expected_rows(t) -> int:
    return int(pd.read_parquet(CACHE / "table" / f"{key(t)}.parquet", columns=["scored"])["scored"].sum())


def show(run_dir: Path, wanted: list) -> None:
    s = summary(run_dir)
    s = s[(s["group"] + "/" + s["target"]).isin([key(t) for t in wanted])]
    short = s[s["n"] != s["expected"]]
    if len(s) != len(wanted) or len(short):
        raise SystemExit(
            f"{len(s)} of {len(wanted)} stations scored, {len(short)} with missing rows: no score"
        )
    s.to_csv(run_dir / "scores.csv", index=False)
    cols = ["weighted", "rCRPS", "rMAE"]
    print(s.groupby("group")[cols].mean().round(4).to_string())
    print("ALL", len(s), "stations", s["n"].sum(), "rows", s[cols].mean().round(5).to_dict())


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("model")
    p.add_argument("name", nargs="?")
    p.add_argument("--every-6h", action="store_true")
    p.add_argument("--only", nargs="*")
    p.add_argument("--dev", action="store_true", help="development stations only")
    p.add_argument("--suffix", default="")
    p.add_argument("--partial", action="store_true", help="score the stations that have forecasts")
    a = p.parse_args()
    logging.basicConfig(level=logging.ERROR)
    if a.model == "score":
        run_dir, factory = RUNS / a.name, lambda _c, _t: SavedForecaster()
    else:
        run_dir = RUNS / f"official-{a.model}{'-6h' if a.every_6h else ''}{a.suffix}"
        factory = (
            chronos_factory(a.model)
            if a.model.startswith("chronos")
            else trained_factory(a.model, run_dir / "cache")
        )
    tp = provider()
    wanted = tp.get_targets()
    if a.dev:
        dk = dev_keys(wanted)
        wanted = [t for t in wanted if key(t) in dk]
    if a.only:
        wanted = [t for t in wanted if any(o in key(t) for o in a.only)]
    if a.model == "score":
        saved = run_dir / "backtest"
        there = [t for t in wanted if (saved / key(t) / "predictions.parquet").exists()]
        if len(there) < len(wanted) and not a.partial:
            raise SystemExit(f"forecasts for {len(there)} of {len(wanted)} stations; --partial scores those")
        wanted = there
        set_aside(run_dir / "evaluation")  # the benchmark would keep the old scores
    if len(wanted) < len(tp.get_targets()):
        object.__setattr__(tp, "get_targets", lambda _f=None: wanted)
    runner = create_liander2024_benchmark_runner(
        data_dir=RAW,
        storage=LocalBenchmarkStorage(base_path=run_dir),
        target_provider=tp,
        callbacks=[StrictExecutionCallback()],
    )
    if not a.every_6h:
        runner.backtest_config = BacktestConfig(
            prediction_sample_interval=timedelta(minutes=15),
            predict_interval=timedelta(hours=24),
            train_interval=timedelta(days=7),
            align_time=time.fromisoformat("06:00+00"),
        )
    runner.run(factory, run_name=run_dir.name, n_processes=1, skip_analysis=True)
    show(run_dir, wanted)


if __name__ == "__main__":
    main()
