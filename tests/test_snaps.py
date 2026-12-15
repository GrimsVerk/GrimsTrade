"""Research loaders pick the latest DATED snapshot, not the last-sorted entry (lib/snaps.py).

Before this, invest-1's `_latest()` took the last-sorted folder under `yahoo-1d`, which became
another lane's named folder (`combo2-spgsci`, no ^GSPC) and broke invest-1 and its rescores.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType

import pytest

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"


def _load(name: str) -> ModuleType:
    sys.path.insert(0, str(LIB))
    spec = importlib.util.spec_from_file_location(f"{name}_under_test_snaps", LIB / f"{name}.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def snaps() -> ModuleType:
    return _load("snaps")


def test_named_folder_sorting_last_is_skipped(snaps: ModuleType, tmp_path: Path) -> None:
    for name in ("2026-11-12", "2025-01-01", "combo2-spgsci", "zz-later"):
        (tmp_path / name).mkdir()
    (tmp_path / "2027-01-01").write_text("a file, not a snapshot folder")
    assert snaps.latest_dated(tmp_path) == tmp_path / "2026-11-12"


def test_need_skips_dated_folders_without_the_file(snaps: ModuleType, tmp_path: Path) -> None:
    for name in ("2026-11-01", "2026-11-18"):
        (tmp_path / name).mkdir()
    (tmp_path / "2026-11-01" / "monthly.csv").write_text("x")
    assert snaps.latest_dated(tmp_path, need="monthly.csv") == tmp_path / "2026-11-01"


def test_dated_files_with_suffix(snaps: ModuleType, tmp_path: Path) -> None:
    for name in ("2026-11-12.json", "2026-11-13.json", "notes.json", "2026-11-14.csv"):
        (tmp_path / name).write_text("{}")
    (tmp_path / "2026-11-15.json").mkdir()  # a folder never counts as a file snapshot
    assert snaps.latest_dated(tmp_path, ".json") == tmp_path / "2026-11-13.json"


def test_no_dated_entry_raises(snaps: ModuleType, tmp_path: Path) -> None:
    (tmp_path / "combo2-spgsci").mkdir()
    with pytest.raises(FileNotFoundError, match="no dated snapshot"):
        snaps.latest_dated(tmp_path)


def test_invest1_yahoo_skips_named_folder(tmp_path: Path) -> None:
    inv = _load("invest1")
    good = tmp_path / "yahoo-1d" / "2026-11-12"
    good.mkdir(parents=True)
    (tmp_path / "yahoo-1d" / "combo2-spgsci").mkdir()
    bar = {"timestamp": [86400], "indicators": {"adjclose": [{"adjclose": [1.5]}]}}
    (good / "^GSPC.json").write_text('{"chart": {"result": [' + json.dumps(bar) + "]}}")
    obs = inv.yahoo_daily(tmp_path, "^GSPC")
    assert [v for _, v in obs] == [1.5]


def test_variant_tokens_map_both_ways(snaps: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    """names-ids-4: frozen rows keep the old spelling; `old_variant` maps a new name to it (P10
    and P8 tokens), `new_variant` maps a saved name back with the P8 tokens only. Made-up tokens."""
    tables = {"P10": {"newidx": "oldidx"}, "P8": {"plain-and": "code-and", "plain30": "code30"}}

    def value(pid: str, key: str) -> dict[str, str]:
        if pid not in tables:
            raise snaps.privdata.PrivateDataError("none")
        return tables[pid]

    monkeypatch.setattr(snaps.privdata, "value", value)
    assert snaps.old_variant("plain-and@etf") == "code-and@etf"
    assert snaps.old_variant("newidx-plain30") == "oldidx-code30"
    assert snaps.new_variant("code30") == "plain30" and snaps.new_variant("oldidx") == "oldidx"
    assert snaps.new_variant(snaps.old_variant("plain30")) == "plain30"
    del tables["P8"]
    assert snaps.old_variant("plain-and") == "plain-and" and snaps.new_variant("code30") == "code30"


def test_p10_inputs_map_whole_names(snaps: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    """names-ids-5: slow-1's saved screen spells the inputs labels-2 renamed with P10's index
    names; `new_input` gives the public name for whole names only, `old_input` the reverse.
    Made-up index names."""
    reg = {"names": {"a": "IDXA", "b": "IDXB"}}

    def value(pid: str, key: str) -> dict[str, str]:
        if pid != "P10" or key not in reg:
            raise snaps.privdata.PrivateDataError("none")
        return reg[key]

    monkeypatch.setattr(snaps.privdata, "value", value)
    assert snaps.new_input("idxa") == "iv" and snaps.new_input("idxa_term6") == "iv_term6"
    assert snaps.new_input("idxb_idxa") == "volvol_iv"
    assert snaps.new_input("idxa_other") == "idxa_other"  # not a renamed input: unchanged
    assert snaps.new_input("z30") == "z30"
    assert all(snaps.new_input(snaps.old_input(n)) == n for n in snaps.P10_INPUTS)
    assert snaps.old_input("iv_term") == "idxa_term" and snaps.old_input("z7") == "z7"
    del reg["names"]  # no `[P10] names`: the lookup fails like a missing registry
    assert snaps.new_input("idxa") == "idxa" and snaps.old_input("iv") == "iv"


def test_p8_series_fills_the_registry_template(
    snaps: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """names-pass-p8codes-1: per-country P8 ids come from the registry's `[P8.series]` template
    by public key; a registry without the key, and no registry at all, raise a clear error (a
    reproduction never globs the wrong files). Made-up ids."""
    reg: dict[str, object] = {"series": {"credit (P8 copy)": "X{c}CR"}}

    def section(pid: str) -> dict[str, object]:
        assert pid == "P8"
        return reg

    monkeypatch.setattr(snaps.privdata, "section", section)
    snaps._p8_series.cache_clear()
    assert snaps.p8_series("credit (P8 copy)", "US") == "XUSCR"
    with pytest.raises(snaps.privdata.PrivateDataError, match="has no key"):
        snaps.p8_series("other (P8 copy)", "US")

    def gone(pid: str) -> dict[str, object]:
        raise snaps.privdata.PrivateDataError("none")

    monkeypatch.setattr(snaps.privdata, "section", gone)
    snaps._p8_series.cache_clear()
    with pytest.raises(snaps.privdata.PrivateDataError, match="need the private registry"):
        snaps.p8_series("credit (P8 copy)", "US")
    snaps._p8_series.cache_clear()
