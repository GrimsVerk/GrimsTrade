"""rail-1: the railroad loader refuses a missing or smoothed series and cuts at 1870-12."""

from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "research" / "lib" / "rail1.py"


@pytest.fixture(scope="module")
def m() -> ModuleType:
    spec = importlib.util.spec_from_file_location("rail1_under_test", PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


MANUAL, RECT = "pubd-manual", "pubd-rect"  # stand-ins for the private registry's P15 folders


@pytest.fixture(autouse=True)
def folders(m: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(m.snaps, "p15_manual_dir", lambda: MANUAL)
    monkeypatch.setattr(m.ed, "rect_dir", lambda: RECT)
    monkeypatch.setattr(m.snaps, "p15_file", lambda sid: sid)  # files named by label here


def _write(root: Path, sid: str, vals: dict[tuple[int, int], float], folder: str) -> None:
    lines = [f"{y} {mo:4d} {v:.4f}" for (y, mo), v in sorted(vals.items())]
    for sub in (folder, RECT):  # the pinned hand download and its twin
        d = root / sub
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{sid}.dat").write_text("\n".join(lines) + "\n", encoding="latin-1")


def _months(y0: int, y1: int) -> list[tuple[int, int]]:
    return [(y, mo) for y in range(y0, y1 + 1) for mo in range(1, 13)]


def test_missing_file_asks_for_a_manual_download(m: ModuleType, tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="by hand"):
        m.levels(tmp_path)


def test_raw_series_is_cut_at_1870_12(m: ModuleType, tmp_path: Path) -> None:
    # alternating up/down months: strongly negative lag-1 acf, clearly not smoothed
    vals = {ym: 20.0 * (1.05 if i % 2 else 1.0) for i, ym in enumerate(_months(1855, 1872))}
    _write(tmp_path, m.SID, vals, MANUAL)
    lev = m.levels(tmp_path, sha=None)
    assert max(lev) == m.iu.ym(1870, 12)
    assert min(lev) == m.iu.ym(1857, 1)  # FIRST_YM: 1855-1856 are an unreliable splice
    assert len(lev) == 14 * 12


def test_copies_that_differ_are_refused(m: ModuleType, tmp_path: Path) -> None:
    vals = {ym: 20.0 * (1.05 if i % 2 else 1.0) for i, ym in enumerate(_months(1855, 1872))}
    _write(tmp_path, m.SID, vals, MANUAL)
    with pytest.raises(ValueError, match="sha256"):
        m.levels(tmp_path)  # the pinned digest is the real file's
    (tmp_path / RECT / f"{m.SID}.dat").write_text("1857    1 1.0\n")
    with pytest.raises(ValueError, match="differ"):
        m.levels(tmp_path, sha=None)


def test_smoothed_series_is_refused(m: ModuleType, tmp_path: Path) -> None:
    # a slow smooth wave, like Macaulay's graduated curve (US railroad stock price index, smoothed
    # (P15 b)): lag-1 acf near 1
    vals = {ym: 20.0 * math.exp(0.2 * math.sin(i / 10)) for i, ym in enumerate(_months(1857, 1870))}
    _write(tmp_path, m.SID, vals, MANUAL)
    with pytest.raises(ValueError, match="smoothed"):
        m.levels(tmp_path, sha=None)


def test_pooled_count_adds_the_uk_falls(m: ModuleType) -> None:
    k, n, p = m.pooled_count(SimpleNamespace(k=2, n=3))
    assert (k, n) == (9, 10)
    assert p == pytest.approx(11 / 1024)
