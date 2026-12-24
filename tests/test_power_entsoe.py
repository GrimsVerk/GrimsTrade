"""The power desk's price loader (`power/entsoe.py`) on hand-made replies in ENTSO-E's XML format.

Every number is made up. Offline: a fake session answers in place of the API.
"""

import importlib.util
import io
import math
import sys
import zipfile
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import Any

import numpy as np
import pytest

POWER = Path(__file__).resolve().parents[1] / "power"
NS = "urn:iec62325.351:tc57wg16:451-3:publicationdocument:7:3"
ACK = "urn:iec62325.351:tc57wg16:451-1:acknowledgementdocument:7:0"
KEY = "11111111-2222-3333-4444-555555555555"
DE, AT = "10Y1001A1001A82H", "10YAT-APG------L"


class LostConnection(Exception):
    pass


@pytest.fixture
def en(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Any:
    """`power/entsoe.py`, loaded from the file, with `requests` stubbed and no key in sight."""
    monkeypatch.setitem(sys.modules, "requests", SimpleNamespace(RequestException=LostConnection))
    for name in ("ENTSOE_TOKEN", "ENTSOE_PER_MIN"):
        monkeypatch.delenv(name, raising=False)
    module: ModuleType | None = None
    for name in ("zones", "entsoe"):
        spec = importlib.util.spec_from_file_location(name, POWER / f"{name}.py")
        assert spec and spec.loader
        module = importlib.util.module_from_spec(spec)
        monkeypatch.setitem(sys.modules, name, module)
        spec.loader.exec_module(module)
    monkeypatch.chdir(tmp_path)
    return module


def z(t: datetime) -> str:
    return t.strftime("%Y-%m-%dT%H:%MZ")


def series(
    start: datetime,
    end: datetime,
    prices: dict[int, float] | list[float],
    step: str = "PT60M",
    curve: str = "A03",
    seq: int | None = 1,
    zone: str = DE,
    currency: str = "EUR",
    contract: str = "A01",
) -> str:
    """One TimeSeries, elements in the order of the official schema. `prices`: position -> price."""
    if isinstance(prices, list):
        prices = dict(enumerate(prices, 1))
    points = "".join(
        f"<Point><position>{k}</position><price.amount>{v}</price.amount></Point>"
        for k, v in prices.items()
    )
    name = "classificationSequence_AttributeInstanceComponent.position"
    position = f"<{name}>{seq}</{name}>" if seq else ""
    return f"""<TimeSeries><mRID>1</mRID><auction.type>A01</auction.type>
<businessType>A62</businessType><in_Domain.mRID codingScheme="A01">{zone}</in_Domain.mRID>
<out_Domain.mRID codingScheme="A01">{zone}</out_Domain.mRID>
<contract_MarketAgreement.type>{contract}</contract_MarketAgreement.type>
<currency_Unit.name>{currency}</currency_Unit.name>
<price_Measure_Unit.name>MWH</price_Measure_Unit.name>{position}<curveType>{curve}</curveType>
<Period><timeInterval><start>{z(start)}</start><end>{z(end)}</end></timeInterval>
<resolution>{step}</resolution>{points}</Period></TimeSeries>"""


def document(*parts: str) -> bytes:
    return f"""<?xml version="1.0" encoding="utf-8"?>
<Publication_MarketDocument xmlns="{NS}"><mRID>d</mRID><revisionNumber>1</revisionNumber>
<type>A44</type>{"".join(parts)}</Publication_MarketDocument>""".encode()


def says(text: str) -> bytes:
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<Acknowledgement_MarketDocument xmlns="{ACK}"><mRID>a</mRID>
<Reason><code>999</code><text>{text}</text></Reason></Acknowledgement_MarketDocument>""".encode()


NOTHING = says("No matching data found for Data item Day-ahead Prices [12.1.D].")


class Reply:
    def __init__(
        self, content: bytes, status: int = 200, headers: dict[str, str] | None = None
    ) -> None:
        self.content, self.status_code, self.headers = content, status, headers or {}
        self.text = content.decode("utf-8", "replace")


Answer = Reply | Exception


class Server:
    """Answers with the listed replies in turn (the last one for ever), or from a function."""

    def __init__(self, *replies: Answer, by: Callable[[dict[str, Any]], Answer] | None = None):
        self.replies, self.by = list(replies), by
        self.seen: list[tuple[dict[str, Any], dict[str, str]]] = []

    def get(
        self, url: str, params: Any, headers: Any, timeout: Any, allow_redirects: bool
    ) -> Reply:
        assert url == "https://web-api.tp.entsoe.eu/api" and not allow_redirects
        self.seen.append((dict(params), dict(headers)))
        one = self.by(params) if self.by else self.replies[0]
        if not self.by and len(self.replies) > 1:
            self.replies.pop(0)
        if isinstance(one, Exception):
            raise one
        return one


class Clock:
    def __init__(self) -> None:
        self.now = 0.0
        self.waits: list[float] = []

    def __call__(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += seconds
        self.waits.append(seconds)


def client(en: Any, server: Server, clock: Clock | None = None, **more: Any) -> Any:
    clock = clock or Clock()
    return en.Client(session=server, sleep=clock.sleep, clock=clock, **more)


def local(day: date) -> tuple[datetime, datetime]:
    """A delivery day in UTC: it runs from midnight to midnight in Brussels."""
    from zoneinfo import ZoneInfo

    zone = ZoneInfo("Europe/Brussels")
    a, b = (datetime.combine(day + timedelta(n), datetime.min.time(), zone) for n in (0, 1))
    return a.astimezone(UTC), b.astimezone(UTC)


WINTER = date(2025, 11, 12)
A, B = local(WINTER)


def test_quarter_hours_are_averaged_to_hours(en: Any) -> None:
    prices = [float(k) for k in range(96)]
    got = en.hourly(en.parse(document(series(A, B, prices, "PT15M", "A01"))), DE)
    assert len(got) == 24
    assert got[A] == 1.5 and got[A + timedelta(hours=23)] == 93.5


def test_left_out_positions_repeat_the_price_before(en: Any) -> None:
    """Curve type A03: only changes are sent. Here 10 from the start, 30 from position 3 on, and
    50 from position 90 to the end of the day."""
    got = en.hourly(en.parse(document(series(A, B, {1: 10, 3: 30, 90: 50}, "PT15M"))), DE)
    assert len(got) == 24
    assert got[A] == 20.0
    assert got[A + timedelta(hours=1)] == 30.0
    assert got[A + timedelta(hours=22)] == (30 + 3 * 50) / 4
    assert got[A + timedelta(hours=23)] == 50.0


def test_a_missing_position_in_a_fixed_curve_is_a_gap_and_never_filled(en: Any) -> None:
    note: dict[str, int] = {}
    prices = {k: 10.0 for k in range(1, 97) if k != 6}
    got = en.hourly(en.parse(document(series(A, B, prices, "PT15M", "A01"))), DE, note)
    assert A + timedelta(hours=1) not in got and len(got) == 23
    assert note == {"hours with parts missing": 1}


def test_a_repeat_never_runs_past_its_own_period(en: Any) -> None:
    text = document(series(A, A + timedelta(hours=2), {1: 7.0}))
    assert sorted(en.hourly(en.parse(text), DE)) == [A, A + timedelta(hours=1)]


@pytest.mark.parametrize(("day", "hours"), [(date(2025, 3, 30), 23), (date(2025, 10, 26), 25)])
def test_clock_change_days(en: Any, tmp_path: Path, day: date, hours: int) -> None:
    a, b = local(day)
    before, after = (local(day + timedelta(n)) for n in (-1, 1))
    text = document(
        series(*before, [1.0] * 24),
        series(a, b, [float(k) for k in range(hours)]),
        series(*after, [2.0] * 24),
    )
    first, last = day - timedelta(1), day + timedelta(1)
    server = Server(Reply(text))
    en.load(first, last, ["DE"], client=client(en, server), where=str(tmp_path))
    prices, real = en.table(first, last, ["DE"], str(tmp_path))
    assert (prices[0] == 1).all() and (prices[2] == 2).all()
    if hours == 23:  # 02:00 does not exist
        assert not real[1, 0, 2] and np.isnan(prices[1, 0, 2])
        assert prices[1, 0, 1] == 1 and prices[1, 0, 3] == 2 and prices[1, 0, 23] == 22
    else:  # 02:00 comes twice, as hours 2 and 3 of the day
        assert real.all() and prices[1, 0, 2] == 2.5
        assert prices[1, 0, 1] == 1 and prices[1, 0, 3] == 4 and prices[1, 0, 23] == 24


def test_only_the_common_auction_counts_whatever_the_order(en: Any) -> None:
    """Germany and Austria have a second auction the same morning (position 2)."""
    common = series(A, B, [100.0] * 96, "PT15M")
    second = series(A, B, [999.0] * 96, "PT15M", seq=2)
    for order in ((common, second), (second, common)):
        note: dict[str, int] = {}
        got = en.hourly(en.parse(document(*order)), DE, note)
        assert set(got.values()) == {100.0} and note == {"auction 2 left out": 1}
    assert en.hourly(en.parse(document(second)), DE) == {}  # never a stand-in


def test_zones_that_do_not_number_their_auction_are_read(en: Any) -> None:
    assert len(en.hourly(en.parse(document(series(A, B, [5.0] * 24, seq=None))), DE)) == 24
    both = document(series(A, B, [1.0] * 24, seq=1), series(A, B, [5.0] * 24, seq=None))
    assert set(en.hourly(en.parse(both), DE).values()) == {1.0}


def test_which_step_counts_changes_on_1_october_2025(en: Any) -> None:
    for day, expected in ((date(2025, 9, 30), 60.0), (date(2025, 10, 1), 15.0)):
        a, b = local(day)
        hour, quarter = series(a, b, [60.0] * 24), series(a, b, [15.0] * 96, "PT15M")
        for order in ((hour, quarter), (quarter, hour)):
            assert set(en.hourly(en.parse(document(*order)), DE).values()) == {expected}
    # Half-hours (Ireland), and an hourly series where nothing finer was sent.
    assert en.hourly(en.parse(document(series(A, B, [1.0, 2.0] * 24, "PT30M"))), DE)[A] == 1.5
    assert len(en.hourly(en.parse(document(series(A, B, [1.0] * 24))), DE)) == 24


def test_what_is_not_euro_day_ahead_or_this_zone_is_left_out(en: Any) -> None:
    note: dict[str, int] = {}
    text = document(
        series(A, B, [1.0] * 24, currency="PLN"),
        series(A, B, [2.0] * 24, contract="A07"),
        series(A, B, [3.0] * 24, zone=AT),
        series(A, B, [-4.5] * 24),
    )
    assert set(en.hourly(en.parse(text), DE, note).values()) == {-4.5}
    assert note == {"PLN per MWH left out": 1, "not day-ahead": 1, "other zone": 1}


def test_leva_become_euro_at_the_legal_rate(en: Any) -> None:
    """Seen in the first real replies: Bulgaria was priced in leva until January 2022."""
    note: dict[str, int] = {}
    text = document(series(A, B, [195.583] * 24, currency="BGN"))
    got = en.hourly(en.parse(text), DE, note)
    assert len(got) == 24 and all(abs(x - 100) < 1e-9 for x in got.values())
    assert note == {"BGN turned into euro": 1}


def test_a_later_series_wins_and_the_difference_is_noted(en: Any) -> None:
    note: dict[str, int] = {}
    text = document(series(A, B, [1.0] * 24), series(A, B, [2.0] + [1.0] * 23))
    assert en.hourly(en.parse(text), DE, note)[A] == 2.0
    assert note == {"hours sent twice with two prices": 1}


def test_no_data_a_zip_and_nonsense(en: Any) -> None:
    assert en.parse(NOTHING) == []
    packed = io.BytesIO()
    with zipfile.ZipFile(packed, "w") as archive:
        archive.writestr("1.xml", document(series(A, B, [1.0] * 24)))
        archive.writestr("2.xml", NOTHING)
    assert len(en.parse(packed.getvalue())) == 1
    good = document(series(A, B, [1.0] * 24))
    bad = [
        good[: len(good) // 2],
        b"<html><body>Gateway</body></html>",
        b"",
        says("Unexpected error occurred."),
        document(series(A, B, {25: 1.0})),
        document(series(A, B - timedelta(minutes=30), [1.0] * 24)),
        document(series(A, B, [1.0], "P1D")),
    ]
    for text in bad:
        with pytest.raises(en.BadReply):
            en.parse(text)


DAY_REPLY = Reply(document(series(A, B, [1.0] * 24)))


def test_the_client_tries_again_after_every_kind_of_hiccup(en: Any) -> None:
    server = Server(
        LostConnection("connection to https://x/?securityToken=" + KEY),
        Reply(b"", 503),
        Reply(DAY_REPLY.content[:700]),
        Reply(b"<html>busy</html>", 429, {"Retry-After": "7"}),
        DAY_REPLY,
    )
    clock = Clock()
    got, _ = en.get(client(en, server, clock), "DE", WINTER, WINTER)
    assert len(got) == 24 and len(server.seen) == 5
    assert max(clock.waits) >= 60  # shut out for minutes: asking again at once makes it longer
    with pytest.raises(en.EntsoeError, match="gave up after 3 tries: HTTP 500"):
        en.get(client(en, Server(Reply(b"", 500)), tries=3), "DE", WINTER, WINTER)
    with pytest.raises(en.EntsoeError, match="no time left"):
        en.get(client(en, Server(Reply(b"", 500)), until=30.0), "DE", WINTER, WINTER)


def test_a_wrong_question_is_not_repeated(en: Any) -> None:
    server = Server(Reply(says("The combination of parameters is not valid."), 400))
    with pytest.raises(en.EntsoeError, match="not valid"):
        en.get(client(en, server), "DE", WINTER, WINTER)
    assert len(server.seen) == 1


def test_the_request_rate_stays_under_the_limit(en: Any) -> None:
    clock = Clock()
    cl = client(en, Server(DAY_REPLY), clock)
    for _ in range(481):
        cl.ask({})
    assert clock.now >= 120  # at most 240 a minute; ENTSO-E allows 400


def test_the_key_goes_in_the_header_and_nowhere_else(
    en: Any, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("ENTSOE_TOKEN", KEY)
    server = Server(DAY_REPLY)
    en.get(client(en, server), "DE", WINTER, WINTER)
    params, headers = server.seen[0]
    assert headers["SECURITY_TOKEN"] == KEY and KEY not in str(params)
    assert params["documentType"] == "A44" and params["in_Domain"] == params["out_Domain"] == DE
    assert (params["periodStart"], params["periodEnd"]) == ("202511112300", "202511122300")

    # Refused as a header: the address parameter, once and for all later requests.
    server = Server(Reply(b"Unauthorized", 401), DAY_REPLY)
    cl = client(en, server)
    en.get(cl, "DE", WINTER, WINTER)
    en.get(cl, "DE", WINTER, WINTER)
    assert [q[0].get("securityToken") for q in server.seen] == [None, KEY, KEY]
    assert "SECURITY_TOKEN" not in server.seen[1][1]

    # Refused both ways: one clear error, and the key is in no message.
    for text in (f"no: securityToken={KEY}", f'{{"SECURITY_TOKEN": "{KEY}"}}', f"bad key {KEY}"):
        with pytest.raises(en.KeyRefused) as e:
            en.get(client(en, Server(Reply(text.encode(), 401))), "DE", WINTER, WINTER)
        assert KEY not in str(e.value) and e.value.__cause__ is None
    refused = client(en, Server(Reply(KEY.encode(), 401)), tries=2)
    monkeypatch.setattr(en, "Client", lambda **k: refused)
    assert en.probe() is False
    assert KEY not in capsys.readouterr().out


def test_without_a_key_the_proxy_is_trusted_to_add_it(en: Any) -> None:
    server = Server(DAY_REPLY)
    en.get(client(en, server), "DE", WINTER, WINTER)
    params, headers = server.seen[0]
    assert "SECURITY_TOKEN" not in headers and "securityToken" not in params
    refused = Server(Reply(b"Unauthorized", 401))
    with pytest.raises(en.KeyRefused, match="key sent as proxy"):
        en.get(client(en, refused), "DE", WINTER, WINTER)
    assert len(refused.seen) == 1


def by_day(price: Callable[[date], float], page: int = 100) -> Callable[[dict[str, Any]], Reply]:
    """A server that knows every day, two auctions each, and sends at most `page` series."""

    def answer(params: dict[str, Any]) -> Reply:
        a, b = (
            datetime.strptime(params[k], "%Y%m%d%H%M").replace(tzinfo=UTC)
            for k in ("periodStart", "periodEnd")
        )
        day, found = (a + timedelta(hours=3)).date(), []
        while local(day)[0] < b + timedelta(days=1):  # a whole day more than was asked for
            start, end = local(day)
            n = int((end - start) / timedelta(hours=1))
            found.append(series(start, end, [price(day)] * n))
            found.append(series(start, end, [-1.0] * n, seq=2))
            day += timedelta(days=1)
        part = found[params["offset"] : params["offset"] + page]
        return Reply(document(*part) if part else NOTHING)

    return answer


def test_a_long_stretch_comes_in_pages_and_files_and_is_not_fetched_twice(
    en: Any, tmp_path: Path
) -> None:
    server = Server(by=by_day(lambda d: float(d.toordinal())))
    first, last = date(2024, 5, 20), date(2025, 2, 3)
    where = str(tmp_path)
    notes = en.load(first, last, ["DE", "AT"], client=client(en, server), where=where)
    assert len(notes) == 6  # two zones, three half-years
    prices, real = en.table(first, last, ["DE"], where)
    days = np.array([(first + timedelta(k)).toordinal() for k in range(len(prices))])
    assert (np.nanmean(prices[:, 0], 1) == days).all() and real.all()
    assert max(p["offset"] for p, _ in server.seen) >= 300
    asked = len(server.seen)
    assert en.load(first, last, ["DE", "AT"], client=client(en, server), where=where) == {}
    assert len(server.seen) == asked
    # AT's own code never matches this server's German series: a gap, not a wrong price.
    assert np.isnan(en.table(first, last, ["AT"], where)[0]).all()


def test_too_long_a_stretch_is_halved(en: Any) -> None:
    whole = by_day(lambda d: 1.0)

    def answer(params: dict[str, Any]) -> Reply:
        a, b = (datetime.strptime(params[k], "%Y%m%d%H%M") for k in ("periodStart", "periodEnd"))
        if b - a > timedelta(days=20):
            return Reply(says("The amount of requested data exceeds allowed limit."), 400)
        return whole(params)

    first, last = date(2025, 1, 1), date(2025, 3, 1)
    got, _ = en.get(client(en, Server(by=answer)), "DE", first, last)
    assert len(got) == 60 * 24


def test_the_sealed_year_is_out_of_reach_and_dropped_unseen(en: Any, tmp_path: Path) -> None:
    server = Server(by=by_day(lambda d: float(d >= en.SEAL)))
    where = str(tmp_path)
    with pytest.raises(en.Sealed):
        en.load(date(2025, 12, 1), en.SEAL, ["DE"], client=client(en, server), where=where)
    with pytest.raises(en.Sealed):
        en.table(date(2025, 12, 1), en.SEAL, ["DE"], where)
    assert not server.seen
    last = en.SEAL - timedelta(days=1)
    en.load(date(2025, 12, 1), last, ["DE"], client=client(en, server), where=where)
    assert max(p["periodEnd"] for p, _ in server.seen) == "202512202300"
    for file in tmp_path.glob("*.npz"):  # the server sent a day too many
        with np.load(file) as stored:
            assert stored["hour"].max() * 3600 < local(en.SEAL)[0].timestamp()
            assert not stored["price"].any()


def test_the_report_names_gaps_but_no_price(
    en: Any, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    gone = date(2025, 1, 5)
    price = 7171.25

    def answer(params: dict[str, Any]) -> Reply:
        return Reply(
            document(
                *(
                    series(*local(date(2025, 1, k)), [price] * 24)
                    for k in range(3, 10)
                    if date(2025, 1, k) != gone
                )
            )
        )

    first, last = date(2025, 1, 1), date(2025, 1, 9)
    en.load(first, last, ["DE"], client=client(en, Server(by=answer)), where=str(tmp_path))
    found = en.report(first, last, where=str(tmp_path))["DE"]
    assert (found["first"], found["days"], found["gaps"]) == ("2025-01-03", 6, 1)
    assert found["last_gaps"] == [str(gone)]
    assert "7171" not in capsys.readouterr().out


def test_zone_table(en: Any) -> None:
    zones = sys.modules["zones"].ZONES
    codes = [eic for eic, _, _ in zones.values()]
    assert len(zones) == len(set(codes)) == 43
    assert all(len(eic) == 16 for eic in codes)
    for name, (_, _, neighbours) in zones.items():
        near = neighbours.split()
        assert len(near) >= 2 and name not in near and set(near) <= zones.keys()
    close = sys.modules["zones"].closes
    winter, summer = date(2027, 1, 15), date(2027, 7, 15)
    assert [close(k, d).hour for k in ("DE", "CH") for d in (winter, summer)] == [11, 10, 10, 9]
    # The night the clocks change: the auction for 28 March 2027 closes the day before.
    assert close("CH", date(2027, 3, 28)).hour == 10 and close("CH", date(2027, 3, 29)).hour == 9
    assert all(math.isfinite(close(k, winter).timestamp()) for k in zones)


# The shape of real replies (2026-12-23): which positions were sent, in which order the auctions
# came, the period's ends. Every number is made up: a position's price is the position itself.


def shape(sent: str) -> dict[int, float]:
    """'1-73 75-79' -> the positions that were sent, each with its own number as the price."""
    ranges = [[int(x) for x in part.split("-")] for part in sent.split()]
    return {k: float(k) for a, b in ranges for k in range(a, b + 1)}


def test_real_shape_quarter_hours_with_positions_left_out(en: Any) -> None:
    """NO2, 12 November 2025: no auction number, positions 74 and 80 not sent."""
    text = document(series(A, B, shape("1-73 75-79 81-96"), "PT15M", seq=None))
    got = en.hourly(en.parse(text), DE)
    assert len(got) == 24
    assert got[A] == 2.5  # positions 1 to 4
    assert got[A + timedelta(hours=18)] == (73 + 73 + 75 + 76) / 4
    assert got[A + timedelta(hours=19)] == (77 + 78 + 79 + 79) / 4


def test_real_shape_two_auctions_in_quarter_hours_the_second_one_first(en: Any) -> None:
    """DE, 12 November 2025: position 2 comes before position 1, both complete."""
    other = series(A, B, {k: 1000.0 + k for k in range(1, 97)}, "PT15M", seq=2)
    text = document(other, series(A, B, shape("1-96"), "PT15M", seq=1))
    note: dict[str, int] = {}
    got = en.hourly(en.parse(text), DE, note)
    assert [got[A + timedelta(hours=h)] for h in range(24)] == [4 * h + 2.5 for h in range(24)]
    assert note == {"auction 2 left out": 1}


def test_real_shape_autumn_clock_change_in_quarter_hours(en: Any, tmp_path: Path) -> None:
    """NL, 26 October 2025: 100 quarter-hours in one period; 27, 28 and 56 not sent."""
    day = date(2025, 10, 26)
    text = document(series(*local(day), shape("1-26 29-55 57-100"), "PT15M", seq=None))
    en.load(day, day, ["DE"], client=client(en, Server(Reply(text))), where=str(tmp_path))
    prices, real = en.table(day, day, ["DE"], str(tmp_path))
    assert real.all()
    third, fourth = (9 + 10 + 11 + 12) / 4, (13 + 14 + 15 + 16) / 4
    assert prices[0, 0, 2] == (third + fourth) / 2  # 02:00 comes twice: the mean
    assert prices[0, 0, 5] == (25 + 26 + 26 + 26) / 4
    assert prices[0, 0, 12] == (53 + 54 + 55 + 55) / 4
    assert prices[0, 0, 23] == (97 + 98 + 99 + 100) / 4


def test_real_shape_spring_clock_change(en: Any, tmp_path: Path) -> None:
    """NL, 30 March 2025: 23 hours in one period; 13 and 14 not sent."""
    day = date(2025, 3, 30)
    text = document(series(*local(day), shape("1-12 15-23"), seq=None))
    en.load(day, day, ["DE"], client=client(en, Server(Reply(text))), where=str(tmp_path))
    prices, real = en.table(day, day, ["DE"], str(tmp_path))
    assert [h for h in range(24) if not real[0, 0, h]] == [2]  # 02:00 does not exist
    assert prices[0, 0, 1] == 2 and prices[0, 0, 3] == 3
    assert list(prices[0, 0, 12:16]) == [12, 12, 12, 15] and prices[0, 0, 23] == 23


def pace(en: Any, seconds: Callable[[int], float], status: Callable[[int], int]) -> Any:
    """200 requests one after another, each with its own duration and status."""
    clock = Clock()
    count = [0]

    def answer(params: dict[str, Any]) -> Reply:
        count[0] += 1
        clock.now += seconds(count[0])
        return Reply(NOTHING, status(count[0]))

    one = client(en, Server(by=answer), clock, tries=50)
    for _ in range(200):
        one.ask({})
    return one


def test_requests_side_by_side_grow_only_while_the_server_keeps_up(en: Any) -> None:
    steady = pace(en, lambda n: 30.0, lambda n: 200)
    assert steady.steps[0] == (en.WIDE, 30.0) and steady.wide == en.MOST and steady.raising
    slower = pace(en, lambda n: 30.0 if n <= 30 else 60.0, lambda n: 200)
    assert not slower.raising and en.WIDE <= slower.wide < en.MOST
    failing = pace(en, lambda n: 30.0, lambda n: 599 if n > 30 and n % 4 == 0 else 200)
    assert not failing.raising and failing.wide < en.MOST
    refused = pace(en, lambda n: 30.0, lambda n: 429 if n == 60 else 200)
    assert not refused.raising and refused.wide == en.WIDE


def test_never_more_requests_side_by_side_than_allowed(en: Any) -> None:
    import threading

    now, most, lock = [0], [0], threading.Lock()
    together = threading.Barrier(en.WIDE, timeout=30)  # opens once that many are inside

    def answer(params: dict[str, Any]) -> Reply:
        with lock:
            now[0] += 1
            most[0] = max(most[0], now[0])
        together.wait()
        with lock:
            now[0] -= 1
        return Reply(NOTHING)

    one = client(en, Server(by=answer), per_min=10**9)
    one.raising = False
    threads = [threading.Thread(target=one.ask, args=({},)) for _ in range(40)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert most[0] == en.WIDE and one.open == 0
