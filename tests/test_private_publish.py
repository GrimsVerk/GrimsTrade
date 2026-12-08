"""private-publish-2 (CoS ruling 2026-12-08 17:30 UTC): in private mode nothing public is a
continuous function of a P2 price. The leak tests of docs/data-sources.md, "Private-mode
publishing".

Offline, synthetic answers only: a placeholder host stands in for private data source P2 and the
key is fake (`test_private_record`'s harness). A record of about two years of synthetic random-walk
prices is switched to private mode late in one month and run every few days until two calendar
months are complete, each run committed like the daily job does (run, split, guard, commit).

What is checked:
1. every live book is classified, discrete or continuous; a discrete book's weights are small
   fractions (its label), a continuous book's are refused as a label;
2. the public decision line of a continuous book holds no number at all (nothing to invert:
   review-444's quadratic needs a weight); a discrete book's holds its state label only;
3. every public file the private run writes is on an allowlist, each field of an allowed type
   (dates, names, kinds, labels, hex digests, whole-percent monthly cells, scrubbed text);
4. non-interference: the same record with private prices moved by a cent here and there gives the
   same public files byte for byte, once the opaque hashes are set aside (commitments, keyed row
   digests, the keyed state digest); the labels and the monthly cells do not move;
5. a discrete rule's label tells which side of the rule's own threshold a price is on and nothing
   finer: every close on the same side gives the same label (the honest bound, one-sided at the
   threshold, is in research/private-publish-2.md);
6. the yardsticks (buy and hold) publish monthly whole percent only, like every book;
7. a commitment opens with its record and salt and with nothing else.
"""

import json
import math
import random
import re
from collections.abc import Callable, Mapping
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest
from test_private_record import (  # noqa: F401 - p2_config is an autouse fixture there
    HOST,
    SALT,
    SECRET,
    daily_job,
    git,
    p2_config,
)

from grimstrade import data, ledger, publish, weekly
from grimstrade.data import Bar
from grimstrade.strategies import BENCHMARKS, CONTINUOUS, DISCRETE, LIVE, NOTES, presets

START = date(2025, 1, 1)
END = date(2027, 1, 10)
DAYS = [START + timedelta(days=i) for i in range((END - START).days + 1)]
SWITCH = datetime(2026, 11, 26, 22, 30, tzinfo=UTC)
RUNS = [SWITCH + timedelta(days=n) for n in range(1, 40, 3)]  # to 2027-01-03: Dec complete
RATE = 3.91
ETFS = {"SPY": 431.17, "QQQ": 377.43, "GLD": 189.61, "TLT": 93.37}
COINS = {"XBTUSD": 61234.57, "ETHUSD": 3121.79}

Path_ = dict[tuple[str, date], tuple[float, float, float, float]]


def paths(seed: int = 7) -> Path_:
    """Seeded random-walk bars (daily sd about 1% for ETFs, 3% for coins), every day; the ETF
    answers keep weekdays only."""
    out: Path_ = {}
    for sym, start in {**ETFS, **COINS}.items():
        rng = random.Random(f"{seed}-{sym}")
        sd = 0.03 if sym in COINS else 0.01
        close = start
        for d in DAYS:
            o = close * (1 + rng.gauss(0, sd / 4))
            c = o * (1 + rng.gauss(0.0003, sd))
            h, lo = (
                max(o, c) * (1 + abs(rng.gauss(0, sd / 3))),
                min(o, c) * (1 - abs(rng.gauss(0, sd / 3))),
            )
            out[sym, d] = (round(o, 2), round(h, 2), round(lo, 2), round(c, 2))
            close = c
    return out


def market(bars: Path_) -> Callable[[str], bytes]:
    sessions = [d for d in DAYS if d.weekday() < 5]

    def get(url: str) -> bytes:
        if "yahoo" in url and "events=div" in url:
            return json.dumps({"chart": {"result": [{"meta": {}}], "error": None}}).encode()
        if "yahoo" in url and "events=history" in url:
            sym = url.split("/chart/")[1].split("?")[0]
            ts = [int(datetime(d.year, d.month, d.day, 14, 30, tzinfo=UTC).timestamp())
                  for d in sessions]  # fmt: skip
            rows = [bars[sym, d] for d in sessions]
            quote = {
                k: [r[j] for r in rows] for j, k in enumerate(("open", "high", "low", "close"))
            }
            quote["volume"] = [1000] * len(sessions)
            result = {"timestamp": ts, "indicators": {"quote": [quote]}}
            return json.dumps({"chart": {"result": [result], "error": None}}).encode()
        if url.startswith(f"https://{HOST}/bars/"):
            sym = url.split("/bars/")[1].split("?")[0]
            out = []
            for d in sessions:
                o, h, lo, c = bars[sym, d]
                out.append({"t": f"{d}T05:00:00Z", "o": o, "h": h, "l": lo, "c": c, "v": 1000})
            return json.dumps({"bars": out, "next_page_token": None}).encode()
        if url.startswith(f"https://{HOST}/distributions"):
            return json.dumps({"items": {"cash": []}}).encode()
        if url.startswith("https://home.treasury.gov/"):
            lines = [f"{d:%m/%d/%Y},{RATE:.2f}" for d in reversed(sessions)]
            return "\n".join(['Date,"13 WEEKS BANK DISCOUNT"', *lines]).encode()
        if "kraken" in url:
            pair = url.split("pair=")[1].split("&")[0]
            krows: list[list[object]] = []
            for d in DAYS:
                t = int(datetime(d.year, d.month, d.day, tzinfo=UTC).timestamp())
                o, h, lo, c = bars[pair, d]
                krows.append([t, str(o), str(h), str(lo), str(c), "0", "10", 1])
            return json.dumps({"error": [], "result": {"P": krows, "last": krows[-1][0]}}).encode()
        raise OSError("blocked")

    return get


def build(tmp: Path, bars: Path_) -> Path:
    """The switch day in public mode, then private runs every three days, committed."""
    trail, code = tmp / "trail", tmp / "code"
    trail.mkdir(parents=True)
    code.mkdir()
    git(trail, SWITCH, "init", "-q")
    get = market(bars)
    assert daily_job(trail, code, SWITCH, None, get) == []
    for now in RUNS:
        assert daily_job(trail, code, now, SECRET, get) == []
    return trail


def nudged(bars: Path_, seed: int = 11) -> Path_:
    """`bars` with one private-era ETF or coin bar in five moved by a cent (all four prices)."""
    rng = random.Random(seed)
    out = dict(bars)
    for (sym, d), b in bars.items():
        if d > SWITCH.date() and rng.random() < 0.2:
            step = rng.choice((-0.01, 0.01))
            out[sym, d] = tuple(round(x + step, 2) for x in b)  # type: ignore[assignment]
    return out


@pytest.fixture(scope="module")
def trails(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, Path]:
    mp = pytest.MonkeyPatch()  # the autouse p2_config fixture is function-scoped
    from test_private_record import CONFIG

    from grimstrade import marketdata, sources

    mp.setenv(marketdata.CONFIG, json.dumps(CONFIG))
    mp.setattr(marketdata, "MIN_INTERVAL", 0.0)
    saved = dict(sources.HEADERS)
    try:
        base = paths()
        one = build(tmp_path_factory.mktemp("one"), base)
        two = build(tmp_path_factory.mktemp("two"), nudged(base))
    finally:
        mp.undo()
        sources.HEADERS.clear()
        sources.HEADERS.update(saved)
    return one, two


def after_switch(trail: Path) -> dict[str, str]:
    """Each path committed after the switch day, as the branch tip has it (absent: deleted)."""
    first = git(trail, SWITCH, "rev-list", "--reverse", "HEAD").split()[0]
    names = git(trail, SWITCH, "diff", "--name-only", first, "HEAD").split()
    return {n: (trail / n).read_text() for n in names if (trail / n).exists()}


def private_lines(trail: Path) -> list[dict[str, object]]:
    return [r for r in ledger.decisions(trail) if "commitment" in r]


# --- 1. classes ---


def test_every_live_book_has_one_class() -> None:
    assert set(LIVE) == DISCRETE | CONTINUOUS and not DISCRETE & CONTINUOUS
    assert set(BENCHMARKS) <= DISCRETE  # the yardsticks are fixed mixes


def test_a_continuous_weight_is_refused_as_a_label() -> None:
    assert publish.state_label({"SPY": 0.6, "TLT": 0.4}) == "SPY 3/5, TLT 2/5"
    assert publish.state_label({s: 1 / 6 for s in ("BTC", "ETH", "SPY")}) == (
        "BTC 1/6, ETH 1/6, SPY 1/6"
    )
    assert publish.state_label({}) == "cash"
    with pytest.raises(ValueError, match="not discrete"):
        publish.state_label({"SPY": 0.7150042})


def test_discrete_books_label_on_the_record(trails: tuple[Path, Path]) -> None:
    one, _ = trails
    lines = private_lines(one)
    assert {r["strategy"] for r in lines} == set(LIVE)
    for r in lines:
        name = str(r["strategy"])
        assert r["kind"] == ("discrete" if name in DISCRETE else "continuous")
        assert ("state" in r) == (name in DISCRETE)
    # The synthetic paths make the rules move: some discrete book changes state after the switch.
    labels = {(r["strategy"], r["state"]) for r in lines if "state" in r}
    assert len(labels) > len(DISCRETE)


# --- 2./3. what the public files hold: an allowlist of field types ---

DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TIME = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(Z|\+00:00)$")
HEX = re.compile(r"^[0-9a-f]+$")
LABEL = re.compile(r"^(cash|[A-Z]{3} \d{1,3}/\d{1,3}(, [A-Z]{3} \d{1,3}/\d{1,3})*)$")
PCT = re.compile(r"^(0|[+-]\d{1,3})%$")


def is_hex(v: object, n: int | None = None) -> bool:
    return isinstance(v, str) and bool(HEX.match(v)) and (n is None or len(v) == n)


def dates_of(v: object) -> bool:
    return isinstance(v, dict) and all(k in data.UNIVERSE and DAY.match(x) for k, x in v.items())


def check_decision(r: Mapping[str, object]) -> list[str]:
    allowed = {"time", "strategy", "kind", "data_through", "commitment", "state", "code",
               "code_hash"}  # fmt: skip
    bad = [f"field {k}" for k in set(r) - allowed]
    kind = "discrete" if r["strategy"] in DISCRETE else "continuous"
    ok = (
        TIME.match(str(r["time"])) and isinstance(r["strategy"], str)
        and dates_of(r["data_through"]) and is_hex(r["commitment"], 64)
        and is_hex(r.get("code_hash", "0")) and is_hex(r.get("code", "0"))
        and (r["kind"] == kind and r["strategy"] in LIVE
             or r["kind"] == publish.CLOSE and "state" not in r and "code_hash" not in r)
    )  # fmt: skip
    if "state" in r:
        ok = ok and r["kind"] == "discrete" and bool(LABEL.match(str(r["state"])))
    return bad if ok else [*bad, f"a value in {sorted(r)}"]


BAND = re.compile(r"^([+-]\d{1,3}) to ([+-]\d{1,3})%$")
PERIOD = {"M": re.compile(r"^\d{4}-\d{2}$"), "Q": re.compile(r"^\d{4}-Q[1-4]$")}


def tables(text: str) -> list[tuple[str, list[str], list[list[str]]]]:
    """[(kind "M"/"Q", header, rows)] of the public summary's tables."""
    out: list[tuple[str, list[str], list[list[str]]]] = []
    block: list[str] = []
    for line in [*text.splitlines(), ""]:
        if line.startswith("|"):
            block.append(line)
            continue
        if block:
            header = [c.strip() for c in block[0].strip("|").split("|")]
            rows = [[c.strip() for c in r.strip("|").split("|")] for r in block[2:]]
            kind = "Q" if header[1:] and PERIOD["Q"].match(header[1]) else "M"
            out.append((kind, header, rows))
            block = []
    return out


def check_monthly(text: str) -> list[str]:
    """The public summary (private-publish-3): prose, then a quarterly table (5-point bands,
    books with a P2 instrument) and a monthly one (whole percent, books of coins and cash only).
    Each cell is its period's figure or '-'. Outside the tables no number at all."""
    bad = []
    for kind, header, rows in tables(text):
        assert header[0] == "Strategy" and all(PERIOD[kind].match(c) for c in header[1:])
        for cells in rows:
            name = cells[0].removesuffix(" (yardstick)")  # a fixed plain name, never a figure
            book = next((b for b, p in weekly.PLAIN.items() if p == name), name)
            bad += [] if book in weekly.PLAIN or book in LIVE else [cells[0]]
            if weekly.schedule(book)[0] != kind:
                bad.append(f"{cells[0]} in the {kind} table")
            for c in cells[1:]:
                if c == "-":
                    continue
                m = BAND.match(c)
                if kind == "M":
                    bad += [] if PCT.match(c) else [c]
                elif not m or int(m[2]) - int(m[1]) != weekly.BAND or int(m[1]) % weekly.BAND:
                    bad.append(c)
    prose = "\n".join(x for x in text.splitlines() if not x.startswith("|"))
    bad += re.findall(r"\d[\d.,]*", prose)
    return bad


def allowlist_problems(path: str, text: str) -> list[str]:
    """Each public file the private run may write, with the type of every field in it."""
    jl = [json.loads(x) for x in text.splitlines() if x.strip()] if path.endswith(".jsonl") else []
    if path == "ledger/decisions.jsonl":
        return [f"{r['strategy']}: {p}" for r in jl if "commitment" in r for p in check_decision(r)]
    if path == "ledger/tries.jsonl":
        keys = {"name", "note", "first_tried"}
        return [str(r) for r in jl if r["name"] not in NOTES or r["note"] != NOTES[r["name"]]
                or not TIME.match(r["first_tried"]) or set(r) - keys]  # fmt: skip
    if path == "ledger/problems.jsonl":  # scrubbed: dates, times and small counts only
        return [p for r in jl for p in r["problems"] if publish.scrub(p) != p]
    if path == publish.STATE_DIGESTS.as_posix():
        return [str(r) for r in jl if set(r) != {"time", "state", "data_through"}
                or not is_hex(r["state"], 64) or not dates_of(r["data_through"])]  # fmt: skip
    if path == "data/sources.jsonl":
        return [str(r) for r in jl if any(isinstance(v, float) for v in r.values())]
    if path.startswith("data/digests/"):
        bad = []
        for line in text.splitlines():
            key, mac, *seen = line.split()
            if (
                not (DAY.match(key.split(":")[-1]) and is_hex(mac, 64))
                or seen
                and not TIME.match(seen[0])
            ):
                bad.append(line)
        return bad
    if path == "state/portfolio.json":
        rows = json.loads(text)
        return [
            b for b, v in rows.items() if set(v) != {"marked_on"} or not DAY.match(v["marked_on"])
        ]
    if path == "state/witness.txt":
        return [] if is_hex(text.strip()) or not text.strip() else [text[:80]]
    if path in ("reports/scoreboard.md", "reports/backtest.md"):
        what = "scoreboard" if "scoreboard" in path else "backtests"
        return [] if text == weekly.PRIVATE_STUB.format(what=what) else [path]
    if path == "reports/weekly.md":
        return check_monthly(text)
    return [f"{path}: not a file a private-mode run may write"]


def test_every_public_file_is_on_the_allowlist(trails: tuple[Path, Path]) -> None:
    one, _ = trails
    files = after_switch(one)
    assert {"ledger/decisions.jsonl", "reports/weekly.md", "state/portfolio.json"} <= set(files)
    problems = {p: allowlist_problems(p, t) for p, t in files.items()}
    assert {p: x for p, x in problems.items() if x} == {}


def test_the_allowlist_catches_what_it_must() -> None:
    """The checker itself: a weight, a fill count, a weekly figure or a decimal are refused."""
    line = {"time": "2026-12-01T22:30:00Z", "strategy": "vol_target_spy", "kind": "continuous",
            "data_through": {"SPY": "2026-12-01"}, "commitment": "a" * 64}  # fmt: skip
    assert check_decision(line) == []
    assert check_decision({**line, "weights": {"SPY": 0.71}}) == ["field weights"]
    assert check_decision({**line, "state": "SPY 1/1"}) != []  # continuous: no label
    assert allowlist_problems("state/portfolio.json", '{"b": {"marked_on": "2026-12-01", '
                              '"fills": 3}}') == ["b"]  # fmt: skip
    table = "# M\n\nText.\n\n| Strategy | 2026-11 |\n|---|---:|\n| Hold Bitcoin | +3% |\n"
    assert check_monthly(table) == []
    assert check_monthly(table.replace("+3%", "+3.2%")) == ["+3.2%"]
    assert check_monthly(table + "\nAs of the week to 2026-12-04: 1.07\n") != []
    quarter = ("# Q\n\nText.\n\n| Strategy | 2026-Q4 |\n|---|---:|\n"
               "| Hold the US stock market (SPY) (yardstick) | +5 to +10% |\n")  # fmt: skip
    assert check_monthly(quarter) == []
    assert check_monthly(quarter.replace("+5 to +10%", "+6%")) == ["+6%"]  # whole percent
    assert check_monthly(quarter.replace("+5 to +10%", "+5 to +7%")) == ["+5 to +7%"]
    assert check_monthly(quarter.replace("2026-Q4", "2026-12")) != []  # SPY is not monthly


def test_a_continuous_line_holds_no_number_to_invert(trails: tuple[Path, Path]) -> None:
    """review-444's quadratic (research/review-444.md) needs a weight; the line has none, and
    no number of any kind (its data_through dates are dates of bars the digests list anyway)."""
    one, _ = trails
    for r in private_lines(one):
        if r["strategy"] in CONTINUOUS:
            flat = json.dumps({k: v for k, v in r.items() if k != "data_through"})
            assert not re.search(r"\d+\.\d+", flat), r
            assert set(r) <= {"time", "strategy", "kind", "data_through", "commitment", "code",
                              "code_hash"}  # fmt: skip


# --- 4. non-interference ---


def masked(path: str, text: str) -> str:
    """`text` with the opaque hashes set aside: the commitments, the keyed row digests and the
    keyed state digest. Nothing else is masked."""
    if path == "ledger/decisions.jsonl":
        rows = [json.loads(x) for x in text.splitlines()]
        return "\n".join(json.dumps({**r, "commitment": "-"} if "commitment" in r else r)
                         for r in rows)  # fmt: skip
    if path == publish.STATE_DIGESTS.as_posix():
        return "\n".join(json.dumps({**json.loads(x), "state": "-"}) for x in text.splitlines())
    if path.startswith("data/digests/"):
        return "\n".join(" ".join(p if i != 1 else "-" for i, p in enumerate(x.split()))
                         for x in text.splitlines())  # fmt: skip
    return text


def test_moving_private_prices_moves_no_public_byte(trails: tuple[Path, Path]) -> None:
    one, two = trails
    a, b = after_switch(one), after_switch(two)
    assert set(a) == set(b)
    differ = [p for p in a if masked(p, a[p]) != masked(p, b[p])]
    assert differ == []
    # ...while the run did see the moved prices: the keyed row digests differ, and so do the
    # commitments of the records whose whole-percent weights or reasons moved with them.
    ca = [r["commitment"] for r in private_lines(one)]
    cb = [r["commitment"] for r in private_lines(two)]
    assert any(x != y for x, y in zip(ca, cb, strict=True))
    spy = publish.digest_path(data.bars_path(Path(), "SPY")).as_posix()
    assert a[spy] != b[spy]


# --- 5. a discrete rule's threshold ---


def trend_label(history: dict[str, list[Bar]]) -> str:
    weights, _ = presets.middle(history)
    return publish.state_label(weights)


def test_a_discrete_label_says_only_which_side_of_its_threshold() -> None:
    """The Middle preset holds an asset while its 12-month return is above zero. Its label on
    a day is the same for every close on the same side of that threshold (the close a year
    before): a reader learns the side, a one-sided bound at the rule's own level, and nothing
    closer. Across the threshold the label changes (the test sees a change when there is one)."""
    rng = random.Random(3)
    first = date(2025, 1, 1)
    history: dict[str, list[Bar]] = {}
    for sym, start in (("SPY", 431.17), ("TLT", 93.37)):
        c, bars = start, []
        for i in range(400):
            d = first + timedelta(days=i)
            if d.weekday() < 5:
                c *= 1 + rng.gauss(0, 0.01)
                bars.append(Bar(d, c, c * 1.002, c * 0.998, c, 1000.0))
        history[sym] = bars
    spy = history["SPY"]
    last = spy[-1]
    year_ago = [b for b in spy if b.date <= last.date - timedelta(days=365)][-1]
    threshold = year_ago.close

    def with_close(c: float) -> dict[str, list[Bar]]:
        return {**history, "SPY": [*spy[:-1], Bar(last.date, c, c * 1.002, c * 0.998, c, 1000.0)]}

    above = {trend_label(with_close(threshold * (1 + x))) for x in (1e-9, 1e-4, 0.01, 0.2, 2.0)}
    below = {trend_label(with_close(threshold * (1 - x))) for x in (0.0, 1e-4, 0.01, 0.2, 0.9)}
    assert len(above) == 1 and len(below) == 1 and above != below


# --- 6. yardsticks ---


def test_the_yardsticks_publish_only_what_the_schedule_allows(trails: tuple[Path, Path]) -> None:
    """Buy and hold: equity = price. The coin yardstick (public prices only) has whole-percent
    month cells; the ETF yardsticks only quarterly 5-point bands, and none before a complete
    quarter of private record (this record has none: the switch is late in November)."""
    one, _ = trails
    text = (one / "reports" / "weekly.md").read_text()
    assert check_monthly(text) == []
    found = {kind: (header, rows) for kind, header, rows in tables(text)}
    header, rows = found["M"]
    assert "2026-12" in header and "2027-01" not in header  # January is not complete
    btc = next(r for r in rows if r[0].startswith(weekly.PLAIN["buy_hold_btc"]))
    assert btc[header.index("2026-12")] != "-"
    names = [r[0] for r in rows]
    for b in BENCHMARKS:
        assert any(n.startswith(weekly.PLAIN[b]) for n in names) == (b in weekly.P2_FREE)
    assert "Q" not in found  # no complete private quarter yet


# --- 7. opening a commitment ---


def test_a_commitment_opens_with_its_record_and_salt_only(trails: tuple[Path, Path]) -> None:
    one, _ = trails
    line = [r for r in private_lines(one) if r["strategy"] == "vol_target_spy"][-1]
    c = str(line["commitment"])
    record = ledger._OPENED[c]  # the runner's record, opened in this process
    salt = publish.decision_salt(SALT, "vol_target_spy", str(line["time"])).hex()
    assert publish.opens(c, salt, record)
    assert not publish.opens(c, salt, {**record, "weights": {"SPY": 0.5}})
    other = publish.decision_salt(SALT, "vol_target_spy", "2026-12-01T00:00:00Z").hex()
    assert not publish.opens(c, other, record)
    assert not publish.opens(c, publish.decision_salt("0f" * 32, "vol_target_spy",
                                                      str(line["time"])).hex(), record)  # fmt: skip
    # The documented recipe, by hand: sha256(salt || canonical JSON).
    import hashlib

    text = json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    assert hashlib.sha256(bytes.fromhex(salt) + text.encode()).hexdigest() == c
    assert math.isclose(sum(record["weights"].values()), record["weights"].get("SPY", 0.0))
