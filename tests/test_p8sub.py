"""Offline tests for the primary-source loaders that replace P8 (p8-resource-1).

Made-up values in tiny fixture files laid out as the cache holds the real ones: the Board's H.15
zip and package zips, BLS flat files. No network, no real data.
"""

from __future__ import annotations

import io
import sys
import zipfile
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import blsflat  # type: ignore[import-not-found]  # noqa: E402
import fedboard  # type: ignore[import-not-found]  # noqa: E402
import long_x as lx  # type: ignore[import-not-found]  # noqa: E402
import p8sub  # type: ignore[import-not-found]  # noqa: E402

NS = "http://www.SDMX.org/resources/SDMXML/schemas/v1_0/message"


def _zip(stem: str, series: dict[str, list[tuple[str, str]]]) -> bytes:
    parts = [f'<?xml version="1.0"?><message:MessageGroup xmlns:message="{NS}"><DataSet>']
    for name, obs in series.items():
        parts.append(f'<Series SERIES_NAME="{name}">')
        for day, value in obs:
            st = "ND" if value == "-9999" else "A"
            parts.append(f'<Obs TIME_PERIOD="{day}" OBS_VALUE="{value}" OBS_STATUS="{st}"/>')
        parts.append("</Series>")
    parts.append("</DataSet></message:MessageGroup>")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr(f"{stem}_data.xml", "".join(parts))
    return buf.getvalue()


BLS_HEAD = "series_id        \tyear\tperiod\t       value\tfootnote_codes\n"


@pytest.fixture
def root(tmp_path: Path) -> Path:
    h15 = tmp_path / "fed-h15" / p8sub.H15_SNAP
    h15.mkdir(parents=True)
    (h15 / "FRB_h15_xml.zip").write_bytes(
        _zip(
            "H15",
            {
                "RIFLGFCY10_N.B": [
                    ("2025-01-02", "4.57"),
                    ("2025-01-03", "4.60"),
                    ("2025-01-06", "-9999"),
                ],
                "RIFLGFCY02_N.B": [("2025-01-02", "4.25"), ("2025-01-03", "4.27")],
                "RIFSPFF_N.M": [("2024-12-31", "4.48"), ("2025-01-31", "4.33")],
            },
        )
    )  # fmt: skip
    h8 = fedboard.path(tmp_path, "H8", p8sub.BOARD_DEFAULT_SNAP)
    h8.parent.mkdir(parents=True)
    h8.write_bytes(
        _zip("H8", {"B1002NCBAM": [("2025-01-31", "5000000.0"), ("2025-02-28", "5100500.0")]})
    )
    z1 = fedboard.path(tmp_path, "Z1", p8sub.BOARD_DEFAULT_SNAP)
    z1.parent.mkdir(parents=True)
    z1.write_bytes(
        _zip("Z1", {"FL663067003.Q": [("2025-03-31", "123.0"), ("2025-06-30", "125.5")]})
    )
    cu = tmp_path / "bls-flat" / p8sub.BLS_SNAP / "cu"
    cu.mkdir(parents=True)
    (cu / "cu.data.1.AllItems").write_text(
        BLS_HEAD
        + "CUUR0000SA0      \t2024\tM12\t     315.605\t\n"
        + "CUUR0000SA0      \t2024\tM13\t     313.689\t\n"
        + "CUUR0000SA0      \t2025\tM01\t     317.671\t\n"
        + "CUSR0000SA0      \t2025\tM01\t     317.000\t\n"
    )
    return tmp_path


def test_h15_daily_monthly_and_spread(root: Path) -> None:
    assert p8sub.load("H.15 RIFLGFCY10_N.B", root) == {
        date(2025, 1, 2): 4.57,
        date(2025, 1, 3): 4.60,
    }
    # monthly average re-dated to the first of the month, as P8 dates it
    assert p8sub.load("H.15 RIFSPFF_N.M", root) == {date(2024, 12, 1): 4.48, date(2025, 1, 1): 4.33}
    # P8's spread = H.15 RIFLGFCY10_N.B - H.15 RIFLGFCY02_N.B on days both exist, rounded to 2
    # decimals
    assert p8sub.load("H.15 RIFLGFCY10_N.B minus RIFLGFCY02_N.B", root) == {
        date(2025, 1, 2): 0.32,
        date(2025, 1, 3): 0.33,
    }


def test_board_package_scale_and_redate(root: Path) -> None:
    # H.8 package in millions -> P8's billions; the period dated on the first of the month
    got = p8sub.load("H.8 B1002NCBAM", root)
    assert got == pytest.approx({date(2025, 1, 1): 5000.0, date(2025, 2, 1): 5100.5})
    # Z.1 quarter-end -> first day of the quarter
    assert p8sub.load("Z.1 FL663067003.Q", root) == {
        date(2025, 1, 1): 123.0,
        date(2025, 4, 1): 125.5,
    }


def test_bls_drops_annual_average(root: Path) -> None:
    assert p8sub.load("BLS CUUR0000SA0", root) == {
        date(2024, 12, 1): 315.605,
        date(2025, 1, 1): 317.671,
    }
    assert p8sub.load("BLS CUSR0000SA0", root) == {date(2025, 1, 1): 317.0}


def test_csv_text_round_trips_through_old_parser_and_cuts(root: Path) -> None:
    text = p8sub.csv_text("H.15 RIFLGFCY10_N.B", date(2025, 1, 2), root)
    assert text.splitlines()[0] == "observation_date,H.15 RIFLGFCY10_N.B"
    assert lx.parse_p8v(text) == [(date(2025, 1, 2), 4.57)]
    assert lx.parse_p8v(p8sub.csv_text("BLS CUUR0000SA0", None, root)) == [
        (date(2024, 12, 1), 315.605),
        (date(2025, 1, 1), 317.671),
    ]


def test_bls_period_dates() -> None:
    assert blsflat.period_date(2025, "M03") == date(2025, 3, 1)
    assert blsflat.period_date(2025, "Q03") == date(2025, 7, 1)
    assert blsflat.period_date(2025, "M13") is None
    assert blsflat.period_date(2025, "Q05") is None


def test_bls_parse_refuses_status_page_and_missing_series() -> None:
    with pytest.raises(ValueError, match="not a time.series"):
        blsflat.parse("<html>Access Denied</html>", ["CUUR0000SA0"])
    with pytest.raises(ValueError, match="not in file"):
        blsflat.parse(BLS_HEAD + "CUUR0000SA0\t2025\tM01\t1.0\t\n", ["CUSR0000SA0"])


def test_contact_errors_never_hold_a_value(tmp_path: Path) -> None:
    cfg = tmp_path / "local.toml"
    with pytest.raises(blsflat.ContactError):
        blsflat.read_contact(cfg)
    priv = tmp_path / "priv"
    priv.mkdir()
    cfg.write_text(f'private_dir = "{priv}"\n')
    with pytest.raises(blsflat.ContactError, match="contact.toml missing"):
        blsflat.read_contact(cfg)
    (priv / "contact.toml").write_text('contact_email = "not-an-address"\n')
    with pytest.raises(blsflat.ContactError) as e:
        blsflat.read_contact(cfg)
    assert "not-an-address" not in str(e.value)
    (priv / "contact.toml").write_text('contact_email = "x@example.org"\n')
    assert blsflat.read_contact(cfg) == "x@example.org"


def test_contact_only_in_user_agent_never_in_output_or_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """blsflat.fetch puts the (dummy) contact into the request header only: not into stdout,
    stderr, the cached file, the cache manifest or an error message."""
    import urllib.request

    import grimstrade.cache as gc

    dummy = "dummy-contact-7f3a@example.invalid"
    priv = tmp_path / "priv"
    priv.mkdir()
    (priv / "contact.toml").write_text(f'contact_email = "{dummy}"\n')
    cfg = tmp_path / "local.toml"
    cfg.write_text(f'private_dir = "{priv}"\n')
    orig = blsflat.read_contact
    monkeypatch.setattr(blsflat, "read_contact", lambda config=cfg: orig(config))
    cache = tmp_path / "cache"
    cache.mkdir()
    monkeypatch.setattr(gc, "cache_root", lambda: cache)
    monkeypatch.setattr(blsflat.time, "sleep", lambda s: None)
    agents: list[str] = []
    bodies = {"cu/cu.data.1.AllItems": (BLS_HEAD + "CUUR0000SA0\t2025\tM01\t1.0\t\n").encode()}

    class Resp:
        def __init__(self, body: bytes) -> None:
            self.body = body

        def __enter__(self) -> Resp:
            return self

        def __exit__(self, *a: object) -> None:
            return None

        def read(self) -> bytes:
            return self.body

    def fake_urlopen(req: urllib.request.Request, timeout: float = 0) -> Resp:
        agents.append(str(req.get_header("User-agent")))
        rel = req.full_url.removeprefix(blsflat.BASE)
        return Resp(bodies.get(rel, b"<html>Access Denied</html>"))

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    blsflat.fetch(["cu/cu.data.1.AllItems"], "2026-01-01")
    with pytest.raises(SystemExit) as e:
        blsflat.fetch(["cu/cu.data.99.Missing"], "2026-01-01")
    assert agents and all(dummy in a for a in agents)  # used where it belongs
    out = capsys.readouterr()
    assert dummy not in out.out + out.err + str(e.value)
    files = [f for f in tmp_path.rglob("*") if f.is_file() and f.parent != priv]
    assert any(f.name == "cu.data.1.AllItems" for f in files)
    for f in files:
        assert dummy.encode() not in f.read_bytes(), f


def test_every_switched_copy_id_has_a_source() -> None:
    for ids in p8sub.COPY_LAST.values():
        for sid in ids:
            assert p8sub.has(sid), sid


def test_long_x_build_reads_primary_for_public_ids(
    root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import long_x_build as lb  # type: ignore[import-not-found]

    monkeypatch.setattr(lb, "root", lambda: root)
    # patch the module object long_x_build holds (a test elsewhere may re-import p8sub)
    monkeypatch.setitem(lb.p8sub.COPY_LAST["data-long-3"], "H.15 RIFLGFCY10_N.B", date(2025, 1, 2))
    assert lb.p8v("H.15 RIFLGFCY10_N.B") == [(date(2025, 1, 2), 4.57)]
    assert lb.has("H.15 RIFLGFCY10_N.B")
    # a third-party id with no retired file left fails clearly
    us_long = lb.p8_label(lb.PUBA_LONG, "US")
    assert not lb.has(us_long)
    # p8-slip-2: the retired copy is refused outright unless a reproduction names a gate ...
    monkeypatch.delenv("GRIMSTRADE_P8_REPRODUCE", raising=False)
    with pytest.raises(RuntimeError, match="quarantined"):
        lb.p8v(us_long)
    # ... p8-slip-3: a gate this reader does not serve is refused too ...
    monkeypatch.setenv("GRIMSTRADE_P8_REPRODUCE", "W36")
    with pytest.raises(RuntimeError, match="quarantined"):
        lb.p8v(us_long)
    # ... and with the flag naming a bond gate, a missing copy still fails clearly
    monkeypatch.setenv("GRIMSTRADE_P8_REPRODUCE", "W63")
    with pytest.raises(FileNotFoundError, match="not re-sourced"):
        lb.p8v(us_long)


def test_validate_bonds_treasury_yields_come_from_h15(
    root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """p8-treasury-prefix-1: the ETF checks' daily Treasury yields are the open H.15 series,
    never a P8 copy (no reproduction flag is needed to read them)."""
    import long_x_build as lb

    assert sorted(lb.UST_DAILY) == [1, 2, 5, 7, 10, 20, 30]
    for m, sid in lb.UST_DAILY.items():
        assert sid in lb.p8sub.COPY_LAST["data-long-3"], sid
        src = lb.p8sub.SOURCES[sid]
        assert (src.kind, src.name) == ("h15", f"RIFLGFCY{m:02d}_N.B")
    monkeypatch.setattr(lb, "root", lambda: root)
    monkeypatch.delenv("GRIMSTRADE_P8_REPRODUCE", raising=False)
    monkeypatch.setitem(lb.p8sub.COPY_LAST["data-long-3"], lb.UST_DAILY[10], date(2025, 1, 3))
    ret = lb.daily_bond(lb.UST_DAILY[10], 10.0)
    assert [d for d, _ in ret] == [date(2025, 1, 3)]
    assert (
        ret[0][1]
        == lx.bond_returns([(date(2025, 1, 2), 4.57), (date(2025, 1, 3), 4.60)], 10.0)[0][1]
    )


def test_smoothscreen_daily_raw_kinds_are_declared() -> None:
    """p8-treasury-prefix-1: the daily raw rows' kind is declared, not read off an id prefix;
    the ten-year yield is screened in first differences, the two exchange rates in logs."""
    import smoothscreen1_run as sr  # type: ignore[import-not-found]

    assert sr.DAILY_RAW == {
        "H.15 RIFLGFCY10_N.B": "yield",
        "H.10 RXI_N.B.JA": "price",
        "H.10 RXI$US_N.B.UK": "price",
    }
    for sid in sr.DAILY_RAW:
        assert sid in p8sub.COPY_LAST["data-long-3"], sid  # served from the open file
    it = sr.Item("g", "n", "D", sr.DAILY_RAW["H.15 RIFLGFCY10_N.B"], {0: 4.0, 1: 4.5})
    assert sr.xdict(it) == {1: 0.5}


def test_coverage_series_are_the_committed_table() -> None:
    """p8-treasury-prefix-2: `coverage()` takes a fixed list instead of listing the P8 vintage
    folder; it holds exactly the committed table's series, every re-sourced one among them."""
    import json

    import long_x_build as lb

    res = Path(__file__).resolve().parents[1] / "research" / "results" / "data-long-3.json"
    ids = [r["id"] for r in json.loads(res.read_text())["coverage"]]
    assert len(set(lb.COVERAGE_SERIES)) == len(lb.COVERAGE_SERIES) == len(ids)
    assert set(lb.COVERAGE_SERIES) == set(ids)
    assert set(lb.p8sub.COPY_LAST["data-long-3"]) <= set(lb.COVERAGE_SERIES)


def test_coverage_reads_resourced_series_from_the_publisher(
    root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """p8-treasury-prefix-2: a re-sourced series' coverage row comes from the open file with no
    reproduction flag; a series with no open source still needs one."""
    import long_x_build as lb

    monkeypatch.setattr(lb, "root", lambda: root)
    monkeypatch.delenv("GRIMSTRADE_P8_REPRODUCE", raising=False)
    sid = "H.15 RIFLGFCY10_N.B"
    monkeypatch.setitem(lb.p8sub.COPY_LAST["data-long-3"], sid, date(2025, 1, 3))
    monkeypatch.setattr(lb, "COVERAGE_SERIES", (sid,))
    assert lb.coverage() == [{"id": sid, "first": "2025-01-02", "last": "2025-01-03", "obs": 2}]
    monkeypatch.setattr(lb, "COVERAGE_SERIES", (sid, lb.p8_label(lb.PUBA_LONG, "US")))
    with pytest.raises(RuntimeError, match="quarantined"):
        lb.coverage()


def test_smoothscreen_daily_raw_group_names_the_board() -> None:
    import smoothscreen1_run as sr

    assert sr.DAILY_RAW_GROUP == "Board H.15/H.10"
