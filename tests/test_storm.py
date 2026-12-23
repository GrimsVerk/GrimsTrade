"""The storm forecaster's building blocks, offline and on made-up prices (only to find bugs)."""

import importlib
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

np: Any = pytest.importorskip("numpy")
for lib in ("scipy", "numba", "pandas"):
    pytest.importorskip(lib)

NAMES = (
    "base",
    "shape",
    "paths",
    "feats",
    "peek",
    "calendar_us",
    "storm",
    "rivals",
    "report",
    "terms",
    "bars",
)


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
    later = p.scramble(px, end, rng)
    m = np.array([end - 100, end])
    u, v = f.State(px, one).at(m), f.State(later, two).at(m)
    assert all(np.array_equal(u[k], v[k], equal_nan=True) for k in u)
    make = mods["rivals"].Standard
    r, q = (make("har", x, "1h", cut, "2026-03-01", every=600) for x in (px, bad))
    assert np.array_equal(r.best[2], q.best[2])
    g = end + 2
    before = r(px, "1h", g)
    assert np.isfinite(before).all()
    assert np.array_equal(before, q.attach(later)(later, "1h", g))


@pytest.mark.filterwarnings("error")
def test_the_tail_number_is_found_even_at_the_end_of_its_range(mods: dict[str, Any]) -> None:
    s = mods["shape"]
    one, steps = np.ones(40_000), np.ones((40_000, 1))
    rng = np.random.default_rng(1)
    bell = np.abs(rng.normal(size=(40_000, 1)))
    wide = np.exp(rng.normal(size=(40_000, 1)))
    # a bell curve whose width varies: tail number 0.5 is found, 1.6 lies outside the range
    found = [
        s.best_tail(0 * one, bell * wide**k * np.exp(-(k**2) / 2), steps, one) for k in (0.5, 1.6)
    ]
    assert abs(found[0] - 0.5) < 0.1
    assert 1.1 < found[1] <= 1.2


def test_rivals_use_our_path_maker(mods: dict[str, Any], px: Any) -> None:
    s, tau = np.full(60, 4e-4), np.full(60, 0.4)
    x = mods["storm"].fan(100.0, s, tau, 0.01, "1h", 123)
    assert x.shape == (1000, 61)
    assert np.allclose(x * 100, np.round(x * 100))
    assert mods["rivals"].fan is mods["storm"].fan


def test_a_missing_rival_stops_the_report(
    mods: dict[str, Any], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    report = mods["report"]
    monkeypatch.setattr(report, "DATA", str(tmp_path))
    (tmp_path / "scores").mkdir()
    g = np.arange(5) * 60
    for k in ("storm", "sample"):
        np.savez(tmp_path / "scores" / f"{k}_BTC_1h.npz", g=g, S=np.ones((5, 9)))
    with pytest.raises(FileNotFoundError):
        report.paired("BTC", "1h")


def test_the_locked_test_is_100_days_inside_the_news_calendar(mods: dict[str, Any]) -> None:
    t, bars = mods["terms"], mods["bars"]
    assert len(bars.day_list(t.FIRST, t.LAST)) == 100
    assert t.LAST < mods["calendar_us"].END
    assert len(bars.missing("/nowhere", ["BTC"], t.FIRST, t.LAST)) == 100


def test_news_calendar_is_plausible(mods: dict[str, Any]) -> None:
    ev = mods["calendar_us"].events()
    assert {"CPI", "NFP", "FOMC", "PPI", "PCE", "RETAIL"} == set(ev)
    assert all(
        t.max() >= mods["base"].minute("2027-02-17") - 1440 or k == "FOMC" for k, t in ev.items()
    )
    assert all((np.diff(t) > 0).all() for t in ev.values())
