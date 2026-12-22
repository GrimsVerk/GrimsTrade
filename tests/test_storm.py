"""The storm forecaster's building blocks, offline and on made-up prices (only to find bugs)."""

import importlib
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

np: Any = pytest.importorskip("numpy")
for lib in ("scipy", "numba", "pandas", "lightgbm"):
    pytest.importorskip(lib)

NAMES = ("base", "shape", "paths", "feats", "peek", "calendar_us", "storm", "rivals")


@pytest.fixture(scope="module")
def mods() -> Iterator[dict[str, Any]]:
    folder = str(Path(__file__).parents[1] / "storm")
    sys.path.insert(0, folder)
    yield {k: importlib.import_module(k) for k in NAMES}
    sys.path.remove(folder)


@pytest.fixture(scope="module")
def px(mods: dict[str, Any], tmp_path_factory: pytest.TempPathFactory) -> Any:
    """200 days of made-up minutes with calm and wild spells."""
    root = tmp_path_factory.mktemp("storm")
    (root / "px").mkdir()
    rng = np.random.default_rng(1)
    n = 200 * 1440
    width = 5e-4 * np.exp(np.repeat(rng.normal(0, 0.5, n // 240), 240))
    c = 100 * np.exp(np.cumsum(rng.normal(0, 1, n) * width))
    x = np.stack([c, c * 1.0002, c * 0.9998, c, *(rng.random((4, n)) * 100)], 1)
    x[5000:5010] = np.nan
    np.savez(root / "px" / "BTC.npz", t0=mods["base"].minute("2026-01-01"), X=x)
    old, mods["base"].DATA = mods["base"].DATA, str(root)
    out = mods["base"].Px("BTC")
    mods["base"].DATA = old
    return out


def test_closed_form_score_matches_simulation(mods: dict[str, Any]) -> None:
    rng = np.random.default_rng(0)
    tau, y, n = 0.5, 1.3, 200_000
    x = np.sort(rng.normal(size=n) * np.exp(tau * rng.normal(size=n) - tau**2 / 2))
    spread = (2 * np.arange(1, n + 1) - n - 1) @ x / n**2
    want = np.abs(x - y).mean() - spread
    got = float(mods["shape"].crps(np.array([y]), 1.0, tau)[0])
    assert got == pytest.approx(want, rel=0.01)


def test_quantile_matching_hits_the_target(mods: dict[str, Any]) -> None:
    s = np.full(12, 0.01)
    r, sd = mods["paths"].simulate(s, np.random.default_rng(3), inc=5)
    want = mods["storm"].quant(np.full(2, 0.02), np.full(2, 0.4))
    out = mods["paths"].match(r, sd, (6,), lambda k: want)
    assert np.allclose(np.sort(out.reshape(1000, 2, 6).sum(2), 0), want)


def test_windows_with_missing_prices_are_refused(mods: dict[str, Any], px: Any) -> None:
    b = mods["base"]
    g = mods["feats"].prompts(px, "1h", b.minute("2026-01-03"), b.minute("2026-01-08"), 7, 0)
    hole = px.t0 + 5000
    assert len(g) > 100
    assert not ((g + 60 >= hole) & (g - 1440 < hole + 10)).any()


def test_the_future_cannot_change_what_was_learned_or_measured(
    mods: dict[str, Any], px: Any
) -> None:
    b, f, p = mods["base"], mods["feats"], mods["peek"]
    cut = b.minute("2026-06-01")
    rng = np.random.default_rng(5)
    bad = p.scramble(px, cut - 1, rng)
    one, two = b.Season(px, cut), b.Season(bad, cut)
    assert np.array_equal(one.P, two.P)
    assert one.cap == two.cap
    end = cut + 5000
    m = np.array([end - 100, end])
    u = f.State(px, one).at(m)
    v = f.State(p.scramble(px, end, rng), two).at(m)
    assert all(np.array_equal(u[k], v[k], equal_nan=True) for k in u)
    r, q = (
        mods["rivals"].Standard("har", x, "1h", cut, "2026-03-01", every=600) for x in (px, bad)
    )
    assert np.array_equal(r.best[2], q.best[2])


def test_news_calendar_is_plausible(mods: dict[str, Any]) -> None:
    ev = mods["calendar_us"].events("NVDA")
    assert {"CPI", "NFP", "FOMC", "EARN"} <= set(ev)
    assert all((np.diff(t) > 0).all() for t in ev.values())
