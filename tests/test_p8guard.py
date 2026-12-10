"""The P8 read gate (p8-slip-2, DECISIONS 2026-12-09): P8-origin files, and draws or designs built
from them, are read only to re-run a gate, named in GRIMSTRADE_P8_REPRODUCE.

Offline: the readers raise before touching the cache, so these run in CI without data."""

from __future__ import annotations

import ast
import importlib
import re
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
        # p8-slip-3: the bond family's draws (P8 yields and short rates)
        ("tally-3/W63-J-003.npz", "W63"),
        ("tally-6/R76-J2-001.npz", "R76"),
        ("tally-5/A-W78.npz", "W78"),
        ("tally-3/W66-J2-039.npz", "W66"),
        ("tally-6/W76-J-000.npz", "W76"),
        ("tally-bond-indep-1/indep/W70-J2-000.npz", "W70"),
        ("panel-snull-2/W63-S.npz", "W63"),
        ("w63-si-1/W63-t.npz", "W63"),
        ("gate-power-2/draws-b-v2/W66-000.npz", "W66"),
        ("gate-power-2/draws-d-v2/W78-039.npz", "W78"),
        # W74: own draws pass (t path reads no P8 value); gate-power-2's run read P8 copies
        ("tally-5/W74-000.npz", None),
        ("tally-5/A-W74.npz", None),
        ("gate-power-2/draws-b-v2/W74-003.npz", "W74"),
        # gate-power-cure-1: gate-power-2's draws of runs that read P8 copies beside the row
        ("gate-power-2/draws-b/W58-000.npz", "W58"),
        ("gate-power-2/draws-d-v2/W91-039.npz", "W91"),
        ("gate-power-2/draws-b-v2/W98-012.npz", "W98"),
        ("gate-power-2/W108-000.npz", "W108"),
        ("gate-power-2/draws-b-v2/W82-000.npz", "W82"),
        ("gate-power-2/draws-b-v2/W99-000.npz", "W99"),
        ("gate-power-2/draws-d-v2/W100-039.npz", "W100"),
        ("gate-power-2/draws-b/W101-001.npz", "W101"),
        ("gate-power-2/draws-b-v2/R73-000.npz", "R73"),
        ("gate-power-2/draws-d-v2/R99-005.npz", "R99"),
        ("gate-power-2/draws-b-v2/W102-000.npz", "W102"),
        ("tally-5/A-W73.npz", None),
        ("gate-power-2/draws-b-v2/W1000-000.npz", None),
        ("tally-5/A-W58.npz", None),
        ("tally-3/W91-J-001.npz", None),
        ("panel-power-1/W108-PS-003.npz", None),
        ("gate-power-cure-1/draws-b/W82-000.npz", None),
        ("gate-power-2/draws-b-v2/W1080-000.npz", None),
        ("gate-power-2/draws-b-v2/W59-000.npz", "W59"),  # p8-gap-3: run read W55's vintages
        ("gate-power-2/draws-b-v2/W60-000.npz", None),
        ("tally-3/W630-J-001.npz", None),
        ("tally-5/A-W64.npz", None),
        ("panel-snull-2/W38-S.npz", None),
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


def test_bond_draws_need_their_own_gate(monkeypatch: pytest.MonkeyPatch) -> None:
    """p8-slip-3: the bond draws pass only with the flag naming that gate."""
    with pytest.raises(snaps.P8QuarantineError):
        snaps.p8_guard("tally-3/W63-J-003.npz")
    monkeypatch.setenv(ENV, "W66")
    with pytest.raises(snaps.P8QuarantineError):
        snaps.p8_guard("tally-3/W63-J-003.npz")
    assert snaps.p8_guard("tally-6/W66-J2-001.npz") == Path("tally-6/W66-J2-001.npz")
    monkeypatch.setenv(ENV, "R76")
    assert snaps.p8_guard("tally-5/A-R76.npz") == Path("tally-5/A-R76.npz")
    with pytest.raises(snaps.P8QuarantineError):
        snaps.p8_guard("tally-5/A-W76.npz")


def test_raw_read_without_gate_or_reader_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    """p8-slip-3 closes p8-slip-2's gap: a raw P8 read that names neither its gate nor a reader
    no longer passes on any gate id."""
    for flag in ("", "yes", "W33", "W99", "W53"):
        monkeypatch.setenv(ENV, flag)
        with pytest.raises(snaps.P8QuarantineError):
            snaps.p8_guard("<P8>/api/latest/x")


def test_reader_passes_only_on_a_gate_it_serves(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(ENV, "W99")  # the reviewer's example: unrelated to the macro readers
    with pytest.raises(snaps.P8QuarantineError):
        snaps.p8_guard("<P8>/api/latest/x", reader="macro")
    monkeypatch.setenv(ENV, "W34")  # panic-words-1 imports macro but reads no P8 value through it
    with pytest.raises(snaps.P8QuarantineError):
        snaps.p8_guard("<P8>/api/latest/x", reader="macro")
    monkeypatch.setenv(ENV, "W90")
    assert snaps.p8_guard("<P8>/api/latest/x", reader="macro") == Path("<P8>/api/latest/x")
    monkeypatch.setenv(ENV, "W99, W63")
    assert snaps.p8_guard("data-long-3/<P8V>/x", reader="long_x_build") == Path(
        "data-long-3/<P8V>/x"
    )
    with pytest.raises(ValueError, match="unknown reader"):
        snaps.p8_guard("<P8>/x", reader="no_such_reader")


@pytest.mark.parametrize("reader", sorted(snaps.P8_READERS))
def test_every_reader_set(reader: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Each reader passes on each gate of its own small set and on nothing else; a reader that
    serves no gate never passes."""
    serves = snaps.P8_READERS[reader]
    assert len(serves) <= 8
    assert all(re.match(r"^[WR]\d+$", g) for g in serves)
    other = sorted({"W99", "W33", "W53", "W1", "R76"} - serves)
    monkeypatch.setenv(ENV, ",".join(other))
    with pytest.raises(snaps.P8QuarantineError):
        snaps.p8_guard("<P8V>/x", reader=reader)
    for g in serves:
        monkeypatch.setenv(ENV, g)
        assert snaps.p8_guard("<P8V>/x", reader=reader) == Path("<P8V>/x")


def _guard_calls() -> list[tuple[str, int, ast.Call, str]]:
    out = []
    for f in sorted(LIB.glob("*.py")):
        src = f.read_text()
        if "p8_guard(" not in src or f.stem == "snaps":
            continue
        for n in ast.walk(ast.parse(src)):
            if isinstance(n, ast.Call) and "p8_guard" in (
                getattr(n.func, "id", None),
                getattr(n.func, "attr", None),
            ):
                out.append((f.stem, n.lineno, n, src))
    return out


def test_raw_call_sites_name_a_gate_or_reader() -> None:
    """Static: every p8_guard call whose path mentions P8 names its gate or a known reader; every
    reader named is in `snaps.P8_READERS`."""
    calls = _guard_calls()
    assert len(calls) > 40
    for mod, line, n, src in calls:
        kw = {k.arg: k.value for k in n.keywords}
        if "reader" in kw:
            v = kw["reader"]
            assert isinstance(v, ast.Constant) and v.value in snaps.P8_READERS, (mod, line)
        named = len(n.args) > 1 or "gate" in kw or "reader" in kw
        arg = ast.get_source_segment(src, n.args[0]) or ""
        assert named or "p8" not in arg.lower(), (mod, line, arg)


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
        # p8-slip-3: the bond family
        ("tally3", "load_draws", ("W63-J",)),
        ("tally3", "load_draws", ("R76-J2",)),
        ("tally6", "load_npz", ("tally-6", "W70-J2")),
        ("tally5", "load_tg", ("W78", {})),
        ("gatepower2", "load", ("W66",)),
        ("gatepower2", "load", ("W74",)),
        ("gatepower2", "load", ("W58",)),
        ("gatepower2", "load", ("W82",)),
        ("gatepower2", "load", ("W91",)),
        ("gatepower2", "load", ("W98",)),
        ("gatepower2", "load", ("W108",)),
        ("gatepower2", "load", ("W59",)),  # p8-gap-3
        ("gatepower2", "load", ("W99",)),
        ("gatepower2", "load", ("W101",)),
        ("gatepower2", "load", ("W48",)),
        ("gatepower2", "load", ("R99",)),
        ("gatepower2", "load", ("W53",)),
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


def test_bond_dir_loader_refuses(tmp_path: Path) -> None:
    """tally-bond-indep-1's draw loader (unguarded before p8-slip-3) refuses W70's draws."""
    (tmp_path / "W70-J2-000.npz").write_bytes(b"")
    mod = importlib.import_module("tallybondindep1")
    with pytest.raises(snaps.P8QuarantineError):
        mod.load_dir(tmp_path, "W70-J2")


def test_gate_power_2_draws_of_untouched_rows_need_their_gate(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """gate-power-cure-1: a gate-power-2 draw passes only when the flag names its own gate."""
    f = "gate-power-2/draws-b-v2/W108-000.npz"
    monkeypatch.setenv(ENV, "W58")
    with pytest.raises(snaps.P8QuarantineError):
        snaps.p8_guard(f)
    monkeypatch.setenv(ENV, "W108")
    assert snaps.p8_guard(f) == Path(f)


@pytest.mark.parametrize("gid", (*snaps.GP2_HELD, *snaps.GP2_UNTOUCHED_P8_RUN))
def test_every_listed_gate_power_2_row_needs_its_flag(
    gid: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """gate-power-cure-1: every GP2_HELD / GP2_UNTOUCHED_P8_RUN id's gate-power-2 draws and design
    are refused without the flag and pass with it; its caches outside gate-power-2 pass."""
    inside = (f"gate-power-2/draws-b-v2/{gid}-000.npz", f"gate-power-2/{gid}")
    monkeypatch.delenv(ENV, raising=False)
    for f in inside:
        with pytest.raises(snaps.P8QuarantineError):
            snaps.p8_guard(f)
    for f in (f"tally-5/A-{gid}.npz", f"panel-power-1/{gid}-PS-003.npz"):
        assert snaps.p8_guard(f) == Path(f)
    with pytest.raises(snaps.P8QuarantineError):
        importlib.import_module("gatepower2").load(gid)
    monkeypatch.setenv(ENV, gid)
    for f in inside:
        assert snaps.p8_guard(f) == Path(f)


def test_every_held_gate_power_row_is_refused_in_gate_power_2() -> None:
    """gate-power-cure-1 (lead's ruling): gate-power-2's draws and designs of every row
    gate-power-custody holds are refused by the code gate, not by the held mark alone."""
    gc = importlib.import_module("gpcustody_recompute")
    for gid in gc.HELD:
        assert snaps.p8_origin(f"gate-power-2/draws-b-v2/{gid}-000.npz") == gid
        assert snaps.p8_origin(f"gate-power-2/{gid}") == gid
