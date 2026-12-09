"""The P8 read gate (p8-slip-2, DECISIONS 2026-12-09): P8-origin files, and draws or designs built
from them, are read only to re-run a gate, named in GRIMSTRADE_P8_REPRODUCE.

Offline: the readers raise before touching the cache, so these run in CI without data."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

import pytest

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))

ENV = "GRIMSTRADE_P8_REPRODUCE"
snaps = importlib.import_module("snaps")


@pytest.fixture(autouse=True)
def _no_flag(monkeypatch: pytest.MonkeyPatch) -> None:
    """conftest unloads research modules per test module: take the live `snaps`, the one the
    readers imported, so its error class is the one they raise."""
    global snaps
    snaps = importlib.import_module("snaps")
    assert snaps.P8_REPRODUCE_ENV == ENV
    monkeypatch.delenv(ENV, raising=False)


@pytest.mark.parametrize(
    ("path", "why"),
    [
        ("hh-credit-1/<P8V>/2026-12-02", "raw"),
        ("<P8>/api/latest/x/2026-11-13.json", "raw"),
        ("wide-58/<P8>/<P8>-x.csv", "raw"),
        ("tally-2/W53-J-003.npz", "W53"),
        ("tally-5/A-W50.npz", "W50"),
        ("tally-3/W50-PS-010.npz", "W50"),
        ("panel-dk-size-1/W55-F0s.npz", "W55"),
        ("panel-power-1/W56-PB.json", None),
        ("panel-dk-size-1/W56-S.npz", None),
        ("panel-power-1/W56-PS-003.npz", None),
        ("tally-2/W56-J-003.npz", "W56"),
        ("tally-2/W56-J2-003.npz", "W56"),
        ("tally-joint-1/W56-J3s8-001.npz", "W56"),
        ("tally-5/A-W56.npz", "W56"),
        ("gate-power-2/W56-007.npz", "W56"),
        ("tally-2/W59-J-003.npz", None),
        ("tally-5/A-W57.npz", None),
        ("tally-3/W500-PS-001.npz", None),
        ("french/2026-11-12/x.csv", None),
    ],
)
def test_origin(path: str, why: str | None) -> None:
    assert snaps.p8_origin(path) == why


def test_other_paths_pass_without_flag() -> None:
    assert snaps.p8_guard("tally-2/W59-J-003.npz") == Path("tally-2/W59-J-003.npz")


def test_raw_and_derived_raise_without_flag() -> None:
    for p in ("hh-credit-1/<P8V>/2026-12-02", "tally-5/A-W54.npz"):
        with pytest.raises(snaps.P8QuarantineError):
            snaps.p8_guard(p)
    with pytest.raises(snaps.P8QuarantineError):
        snaps.p8_guard("hh-credit-1/<P8V>/2026-12-02", "W53")


def test_flag_must_name_the_gate(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(ENV, "W54")
    assert snaps.p8_guard("corp-credit-1/<P8V>/x", "W54") == Path("corp-credit-1/<P8V>/x")
    assert snaps.p8_guard("tally-2/W54-J-001.npz") == Path("tally-2/W54-J-001.npz")
    with pytest.raises(snaps.P8QuarantineError):
        snaps.p8_guard("hh-credit-1/<P8V>/x", "W53")
    with pytest.raises(snaps.P8QuarantineError):
        snaps.p8_guard("tally-2/W53-J-001.npz")
    monkeypatch.setenv(ENV, "W53, W54")
    assert snaps.p8_guard("tally-2/W53-J-001.npz") == Path("tally-2/W53-J-001.npz")


def test_generic_reader_needs_a_gate_id(monkeypatch: pytest.MonkeyPatch) -> None:
    with pytest.raises(snaps.P8QuarantineError):
        snaps.p8_guard("<P8>/api/latest/x")
    monkeypatch.setenv(ENV, "yes")
    with pytest.raises(snaps.P8QuarantineError):
        snaps.p8_guard("<P8>/api/latest/x")
    monkeypatch.setenv(ENV, "W33")
    assert snaps.p8_guard("<P8>/api/latest/x") == Path("<P8>/api/latest/x")


@pytest.mark.parametrize(
    ("module", "func"),
    [
        ("hhcredit1", "load_vintages"),
        ("gatenull5", "load_w54"),
        ("panelepisodes1", "load_w55"),
        ("patentgate1", "load_counts"),
    ],
)
def test_leaf_readers_refuse_without_flag(module: str, func: str) -> None:
    """The four readers that rebuilt W53, W54, W55 and W50 after p8-exit-1 (p8-slip-2's finding)
    refuse before any cache access; without data (CI) they raise the same way."""
    mod = importlib.import_module(module)
    with pytest.raises(snaps.P8QuarantineError):
        getattr(mod, func)()


def test_leaf_reader_wrong_gate_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(ENV, "W54")
    mod = importlib.import_module("hhcredit1")
    with pytest.raises(snaps.P8QuarantineError):
        mod.load_vintages()


@pytest.mark.parametrize(
    ("module", "func", "args"),
    [
        ("tally2", "load_joint", ("W53", "J")),
        ("tally3", "load_draws", ("W50-PS",)),
        ("tallyjoint1", "load_joint", ("W55", "J3")),
        ("tally6", "load_npz", ("tally-6", "W50-PS")),
        ("tally5", "load_tg", ("W54", {})),
    ],
)
def test_draw_loaders_refuse_p8_gate_draws(
    module: str, func: str, args: tuple[object, ...]
) -> None:
    """Cached draws built from the P8-origin designs (tally-2's joint draws, tally-3 / tally-6's W50
    own runs, tally-5's A-files) are refused before the cache is touched."""
    mod = importlib.import_module(module)
    with pytest.raises(snaps.P8QuarantineError):
        getattr(mod, func)(*args)
