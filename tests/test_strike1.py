"""Offline tests of strike-idleness-1 (research/lib/strike1.py, strike1_fetch.py): W108's dose and
the BLS fetcher's handling of the project contact (a dummy address; never a real one)."""

from __future__ import annotations

import json
import logging
import math
import sys
import urllib.error
import urllib.request
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import strike1 as s  # type: ignore[import-not-found]  # noqa: E402
import strike1_fetch as f  # type: ignore[import-not-found]  # noqa: E402
from wide27 import mi  # type: ignore[import-not-found]  # noqa: E402

DUMMY = "dummy.contact.7f3a@example.invalid"


# --- dose ---


def test_parse_ws_monthly_and_annual() -> None:
    text = (
        "series_id\tyear\tperiod\tvalue\tfootnote_codes\n"
        "WSU001           \t1981\tM01\t  12.5\t\n"
        "WSU001           \t1981\tM13\t 100.0\t\n"
        "WSU001           \t1981\tM02\t     -\t1\n"
        "WSU010           \t1981\tM01\t   3.0\tP\n"
    )
    mon, ann = s.parse_ws(text)
    assert mon["WSU001"] == {mi(1981, 1): 12.5}
    assert ann["WSU001"] == {1981: 100.0}
    assert mon["WSU010"] == {mi(1981, 1): 3.0}


def test_latest_year_out_from_february() -> None:
    assert s.latest_year(mi(2001, 1)) == 1999  # January 2001: year 2000 not yet out
    assert s.latest_year(mi(2001, 2)) == 2000  # February 2001: year 2000 out
    assert s.latest_year(mi(2001, 12)) == 2000


def test_idle_dose_window_and_base() -> None:
    mon = {m: 1.0 for m in range(mi(1981, 1), mi(1990, 1))}
    ann = {y: math.expm1(0.1 * (y - 1960)) for y in range(1960, 1990)}
    d = s.idle_dose(mon, ann, last=mi(1989, 12))
    assert min(d) == mi(1982, 1)  # needs 1981-01 .. 1981-12
    # row 1983-06: sum of 12 ones; Y0 = 1982, base = mean of 0.1 * (1973 .. 1982 - 1960) = 1.75
    assert d[mi(1983, 6)] == pytest.approx(math.log1p(12.0) - 1.75)
    # the newest month is m-1: a change in month m leaves D(m) alone
    mon2 = dict(mon)
    mon2[mi(1983, 6)] = 50.0
    assert s.idle_dose(mon2, ann, last=mi(1989, 12))[mi(1983, 6)] == d[mi(1983, 6)]
    assert s.idle_dose(mon2, ann, last=mi(1989, 12))[mi(1983, 7)] != d[mi(1983, 7)]
    d0 = s.idle_dose(mon2, ann, newest=0, last=mi(1989, 12))
    assert d0[mi(1983, 6)] == pytest.approx(math.log1p(11.0 + 50.0) - 1.75)
    assert min(d0) == mi(1981, 12)


def test_idle_dose_stops_at_a_gap() -> None:
    mon = {m: 1.0 for m in range(mi(1981, 1), mi(1990, 1)) if m != mi(1986, 3)}
    ann = {y: 1.0 for y in range(1960, 1990)}
    d = s.idle_dose(mon, ann, last=mi(1989, 12))
    assert max(d) == mi(1986, 3)  # the window of 1986-04 holds the missing month


def test_annual_dose_step() -> None:
    ann = {y: math.expm1(0.1 * (y - 1947)) for y in range(1947, 2000)}
    d = s.annual_dose(ann, last=mi(1999, 12))
    assert min(d) == mi(1958, 2)  # Y0 = 1957 with 1947 .. 1956 behind it
    # Y0 = 1970: 2.3 minus the mean of 1960 .. 1969 (1.3 .. 2.2) = 1.75
    assert d[mi(1971, 2)] == pytest.approx(2.3 - 1.75)
    assert d[mi(1971, 1)] == pytest.approx(2.2 - 1.65)


def test_gap_and_residual() -> None:
    u = {m: 5.0 for m in range(mi(1970, 1), mi(1990, 1))}
    u[mi(1985, 5)] = 7.0
    g = s.gap_series(u, last=mi(1989, 12))
    assert g[mi(1985, 6)] == pytest.approx(2.0 - 2.0 / 120)
    d = {m: 3.0 + 2.0 * g[m] for m in g}
    r = s.residualise(d, g)
    assert max(abs(v) for v in r.values()) < 1e-9


def test_parse_unrate() -> None:
    text = json.dumps(
        {
            "observations": [
                {"date": "1990-01-01", "value": "5.4"},
                {"date": "1990-02-01", "value": "."},
            ]
        }
    )
    assert s.parse_unrate(text) == {mi(1990, 1): 5.4}


# --- contact ---


def _setup(tmp: Path, contact: str | None = DUMMY, key: str = "contact_email") -> Path:
    priv = tmp / "private"
    priv.mkdir()
    if contact is not None:
        (priv / "contact.toml").write_text(f'{key} = "{contact}"\n')
    local = tmp / "repo" / "local.toml"
    local.parent.mkdir()
    local.write_text('private_dir = "../private"\n')
    return local


def test_contact_read_from_private_dir(tmp_path: Path) -> None:
    assert f.contact_email(_setup(tmp_path)) == DUMMY


@pytest.mark.parametrize(
    ("contact", "key", "needle"),
    [
        (None, "contact_email", "missing"),
        (DUMMY, "other", "contact_email"),
        ("nope", "contact_email", "contact_email"),
    ],
)
def test_contact_missing_fails_clearly(
    tmp_path: Path, contact: str | None, key: str, needle: str
) -> None:
    local = _setup(tmp_path, contact, key)
    with pytest.raises(SystemExit) as e:
        f.contact_email(local)
    msg = str(e.value)
    assert needle in msg
    assert DUMMY not in msg


def test_contact_no_local(tmp_path: Path) -> None:
    with pytest.raises(SystemExit) as e:
        f.contact_email(tmp_path / "local.toml")
    assert "local.toml" in str(e.value)


def test_contact_never_in_output_files_or_errors(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    contact = f.contact_email(_setup(tmp_path))
    seen: list[str] = []

    def opener(req: urllib.request.Request, timeout: float) -> bytes:
        seen.append(str(req.get_header("User-agent")))
        return b"series_id\tyear\tperiod\tvalue\n"

    root = tmp_path / "cache"
    lines = f.fetch_all(root, contact, opener, pause=0.0)
    for line in lines:
        print(line)
    assert len(seen) == len(f.FILES) and all(DUMMY in h for h in seen)  # it is sent ...

    def boom(req: urllib.request.Request, timeout: float) -> bytes:
        raise OSError(f"connection reset while sending {req.get_header('User-agent')}")

    def http(req: urllib.request.Request, timeout: float) -> bytes:
        raise urllib.error.HTTPError(req.full_url, 403, "Forbidden", {}, None)  # type: ignore[arg-type]

    for bad in (boom, http):
        with pytest.raises(RuntimeError) as e:
            f.get(f.BASE, contact, bad)
        print(e.value)
        assert DUMMY not in str(e.value) and e.value.__cause__ is None
    out = capsys.readouterr()
    logged = caplog.text
    on_disk = "".join(
        p.read_text(errors="replace") for p in root.rglob("*") if p.is_file()
    )  # files and the manifest
    for text in (out.out, out.err, logged, on_disk):
        assert DUMMY not in text  # ... and never printed, logged or stored
    assert "manifest" in " ".join(p.name for p in root.rglob("*"))


def test_listing_names() -> None:
    html = (
        '<A HREF="/pub/time.series/">[To Parent]</A> '
        '<A HREF="/pub/time.series/ws/ws.series">ws.series</A>'
    )
    assert f.listing(html) == ["ws.series"]
