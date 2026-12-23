"""No forecast may move when anything that became known after its issue time is changed.

Runs on made-up data in the benchmark's layout. Skipped where OpenSTEF is not installed.
    PYTHONPATH=grid pytest grid/test_leak.py
"""

import sys
from pathlib import Path

import pytest

pytest.importorskip("openstef_beam")
sys.path.insert(0, str(Path(__file__).parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import gridlib  # noqa: E402
import synth  # noqa: E402
import table  # noqa: E402
import zeroshot  # noqa: E402

DAY = pd.Timestamp("2024-05-15", tz="UTC")
ISSUE = DAY - pd.Timedelta(hours=18)


def spoil(root: Path) -> None:
    """Change every value that was not yet known at the issue time."""
    for p in root.rglob("*.parquet"):
        d = pd.read_parquet(p)
        late = (d["available_at"] > ISSUE).to_numpy()
        for c in d.columns.drop(["timestamp", "available_at"]):
            d.loc[late, c] = d.loc[late, c] * 7 + 1000
        d.to_parquet(p)


def spoil_at_issue(root: Path) -> None:
    """Change the load stamped exactly at the issue time: it may cover the 15 minutes after it."""
    for p in root.rglob("*.parquet"):
        d = pd.read_parquet(p)
        if "load" in d:
            d.loc[(d["available_at"] == ISSUE).to_numpy(), "load"] += 1e6
            d.to_parquet(p)


@pytest.fixture(scope="module", params=["station_installation", "wind_park"])
def frames(request, tmp_path_factory):
    out = []
    for spoiled in (False, True):
        root = tmp_path_factory.mktemp("d") / "liander_dataset"
        root.mkdir()
        synth.main(root)
        if spoiled:
            spoil(root)
        tp = gridlib.Liander2024TargetProvider(data_dir=root)
        ts = tp.get_targets()
        t = next(t for t in ts if t.group_name == request.param)
        gl = zeroshot.group_loader(tp)
        mats = [m for _, m in zeroshot.build(t, [ISSUE], "wx+price+cal+nb", 960, 288, tp, gl)]
        for m in mats:  # the target's own future is blanked by pack(), as in the published runner
            m[0, 960:] = 0
        if spoiled:
            spoil_at_issue(root)
        near = table.weather_near(tp, ts, t, {}, 2)
        out.append((table.build_target(tp, t, near), mats[0]))
    return out


def test_features_do_not_see_the_future(frames):
    a, b = (f[0] for f in frames)
    rows = (a.index >= DAY) & (a.index < DAY + pd.Timedelta(days=1))
    cols = [c for c in a.columns if c not in ("y", "scored", "key", "avail")]
    pd.testing.assert_frame_equal(a.loc[rows, cols], b.loc[rows, cols])
    assert not np.allclose(a.loc[rows, "y"], b.loc[rows, "y"])


def test_model_input_does_not_see_the_future(frames):
    np.testing.assert_array_equal(frames[0][1], frames[1][1])


def test_model_input_equals_the_benchmarks_own(tmp_path):
    from types import SimpleNamespace

    from openstef_beam.backtesting.restricted_horizon_timeseries import RestrictedHorizonVersionedTimeSeries
    from openstef_core.datasets import VersionedTimeSeriesDataset
    from openstef_foundation_models.models.forecasting.chronos.common import ChronosEngine

    root = tmp_path / "liander_dataset"
    root.mkdir()
    synth.main(root)
    tp = gridlib.Liander2024TargetProvider(data_dir=root)
    t = next(t for t in tp.get_targets() if t.group_name == "wind_park")
    parts = [tp.get_measurements_for_target(t), tp.get_predictors_for_target(t)]
    data = RestrictedHorizonVersionedTimeSeries(
        VersionedTimeSeriesDataset.concat(parts, mode="outer"), ISSUE.to_pydatetime()
    )
    w = data.get_window(ISSUE - pd.Timedelta(days=10), ISSUE + pd.Timedelta(days=3), ISSUE).data
    names = [c for c in w if c == "load" or c in zeroshot.BASE]
    window = SimpleNamespace(
        target_column="load",
        feature_names=names[1:],
        forecast_start=ISSUE,
        sample_interval=zeroshot.STEP,
        data=w,
    )
    engine = ChronosEngine(SimpleNamespace(metadata=SimpleNamespace(max_covariates=None)))
    want, _ = engine.build_inputs([window], 960, 304)
    got, _ = zeroshot.pack([m for _, m in zeroshot.build(t, [ISSUE], "base", 960, 304, tp, None)], 960, None)
    assert names[0] == "load" and set(want) == set(got)
    for k in want:
        np.testing.assert_array_equal(want[k], got[k])


def test_walk_forward_does_not_see_the_future():
    import train

    rng = np.random.default_rng(0)
    t = pd.date_range("2024-03-01", periods=96 * 60, freq="15min", tz="UTC")
    y = np.sin(np.arange(len(t)) / 96 * 2 * np.pi) + rng.normal(0, 0.1, len(t))
    df = pd.DataFrame({"t": t, "y": y, "issue": gridlib.issue_time(t), "s_abs": 1.0, "served": True})
    df["scored"] = True
    df["avail"] = t + pd.Timedelta(days=2)
    z = np.zeros((len(t), len(train.WIDE))) + np.linspace(-1, 1, len(train.WIDE))
    X = pd.DataFrame({"tod": np.arange(len(t)) % 96})
    p = {**train.PARAMS, "min_child_samples": 20}
    args = (X, z, np.ones(len(t)), 1, 14, p, 20)
    _, a = train.walk(df, *args, verbose=False)
    cut = pd.Timestamp("2024-04-10", tz="UTC")
    df2 = df.copy()
    df2.loc[df2["t"] >= cut, "y"] += 5
    df2.loc[::7, "scored"] = False  # which hours are scored is only known afterwards
    _, b = train.walk(df2, *args, verbose=False)
    same = (df["issue"] <= cut).to_numpy()
    np.testing.assert_array_equal(a[same], b[same])
    assert not np.allclose(a[~same], b[~same])


def test_lean_is_exact_on_a_known_case():
    from stack import lean

    lv = np.linspace(0.001, 0.999, 999)
    q = np.tile(lv, (1, 1))  # uniform on 0..1, weight = max(x, 0.1)
    got = lean(q, lv, np.array([1.0]), taus=(0.5,))[0, 0]
    total = 0.1 * 0.1 + (1 - 0.01) / 2
    want = np.sqrt(0.01 + 2 * (total / 2 - 0.01))
    assert abs(got - want) < 0.003


@pytest.mark.parametrize("late", [0, 2])
def test_recent_errors_use_only_published_outcomes(late):
    """Changing every outcome not yet published at an issue time must not move that day's inputs."""
    import stack

    rng = np.random.default_rng(1)
    t = pd.date_range("2024-03-01", periods=40 * 96, freq="15min", tz="UTC")
    df = pd.DataFrame({"t": t, "y": rng.normal(size=len(t)), "issue": gridlib.issue_time(t)})
    df["avail"], df["key"] = t + pd.Timedelta(days=late), pd.Categorical(["a"] * len(t))
    zero, one = np.zeros(len(t)), np.ones(len(t))
    before = stack.recent_errors(df, zero, one)
    day = np.arange(30 * 96, 31 * 96)
    hidden = df["avail"] >= df["issue"].iloc[day[0]]
    changed = df.assign(y=np.where(hidden, 1e6, df["y"]))
    after = stack.recent_errors(changed, zero, one)
    for c in before:
        assert np.isfinite(before[c][day]).any()
        np.testing.assert_allclose(before[c][day], after[c][day], equal_nan=True)


def test_scores_stop_when_forecasts_are_missing():
    import stack

    t = pd.date_range("2024-03-01", periods=96, freq="15min", tz="UTC")
    df = pd.DataFrame({"t": t, "y": np.arange(96.0), "scored": True, "key": pd.Categorical(["a"] * 96)})
    q = np.tile(np.arange(96.0)[:, None], (1, 7))
    assert stack.score_frame(df, q)["w"].iloc[0] == 0
    q[5] = np.nan
    with pytest.raises(SystemExit):
        stack.score_frame(df, q)
    assert stack.score_frame(df, q, partial=True)["n"].iloc[0] == 95


def test_new_forecasts_never_keep_old_scores(tmp_path, monkeypatch):
    import stack

    monkeypatch.setattr(stack, "RUNS", tmp_path)
    t = pd.date_range("2024-03-01", periods=96, freq="15min", tz="UTC")
    df = pd.DataFrame(
        {"t": t, "issue": gridlib.issue_time(t), "served": True, "key": pd.Categorical(["g/a"] * 96)}
    )
    stack.save_run("m", df, np.zeros((96, 7)))
    (tmp_path / "m" / "evaluation").mkdir()
    stack.save_run("m", df, np.ones((96, 7)))
    assert not (tmp_path / "m" / "evaluation").exists()
    assert pd.read_parquet(tmp_path / "m/backtest/g/a/predictions.parquet").iloc[0, 0] == 1
