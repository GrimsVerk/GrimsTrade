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


def _write(root: Path, sid: str, vals: dict[tuple[int, int], float]) -> None:
    d = root / "e4-indep-1" / "nber"
    d.mkdir(parents=True, exist_ok=True)
    lines = [f"{y} {mo:4d} {v:.4f}" for (y, mo), v in sorted(vals.items())]
    (d / f"{sid}.dat").write_text("\n".join(lines) + "\n", encoding="latin-1")


def _months(y0: int, y1: int) -> list[tuple[int, int]]:
    return [(y, mo) for y in range(y0, y1 + 1) for mo in range(1, 13)]


def test_missing_file_asks_for_a_manual_download(m: ModuleType, tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="by hand"):
        m.levels(tmp_path)


def test_raw_series_is_cut_at_1870_12(m: ModuleType, tmp_path: Path) -> None:
    # alternating up/down months: strongly negative lag-1 acf, clearly not smoothed
    vals = {ym: 20.0 * (1.05 if i % 2 else 1.0) for i, ym in enumerate(_months(1855, 1872))}
    _write(tmp_path, m.SID, vals)
    lev = m.levels(tmp_path)
    assert max(lev) == m.iu.ym(1870, 12)
    assert min(lev) == m.iu.ym(1855, 1)
    assert len(lev) == 16 * 12


def test_smoothed_series_is_refused(m: ModuleType, tmp_path: Path) -> None:
    # a slow smooth wave, like Macaulay's graduated curve (m11005a): lag-1 acf near 1
    vals = {ym: 20.0 * math.exp(0.2 * math.sin(i / 10)) for i, ym in enumerate(_months(1857, 1870))}
    _write(tmp_path, m.SID, vals)
    with pytest.raises(ValueError, match="smoothed"):
        m.levels(tmp_path)


def test_pooled_count_adds_the_uk_falls(m: ModuleType) -> None:
    k, n, p = m.pooled_count(SimpleNamespace(k=2, n=3))
    assert (k, n) == (9, 10)
    assert p == pytest.approx(11 / 1024)
