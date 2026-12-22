"""Berlin price lists: number, ditto, matching and page-cutting rules on made-up rows and pages."""

from __future__ import annotations

import importlib.util
import sys
from fractions import Fraction as F
from pathlib import Path
from types import ModuleType

import numpy as np
import pytest
from pytest import fixture, mark

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(
        f"{name}_under_test", ROOT / "research" / "lib" / f"{name}.py"
    )
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


@fixture(scope="module")
def b() -> ModuleType:
    return _load("berlinlist")


@mark.parametrize(
    ("raw", "want"),
    [
        ("97½a98a¼", (F(195, 2), F(98), F(393, 4))),
        ("101 1/2", (F(203, 2),)),
        ("149,75à150à149,50", (F(599, 4), F(150), F(299, 2))),
        ("92,05", (F(1841, 20),)),
        ("½", (F(1, 2),)),
        ("-", ()),
    ],
)
def test_prices(b: ModuleType, raw: str, want: tuple[F, ...]) -> None:
    p = b.parse_price(raw)
    assert p.values == want and not p.problem and not p.unreadable


def test_doubtful_digits_never_become_a_price(b: ModuleType) -> None:
    assert b.parse_price("1?4,50").unreadable and not b.parse_price("1?4,50").values
    assert b.parse_price("97 4/2").problem
    assert b.parse_price("9x").problem


READING = """
H|1|Eisenbahn-Prioritäten
R|2|Bergisch-Märk. I. Ser.|4 1/2;1/1|99,50|bz
R|3|do. II. Ser.|do.;do.|98,25|bz G
R|4|do. do. Lit. B.|do.;1/4|97,00|G
R|5|Berlin-Anhalter|4;1/1|-|
R|6|do. Lit. C.|do.;do.|9?,10|bz
H|7|Bank-Aktien
R|8|do. junge|4;1/1|88,00|G
"""


def test_ditto_marks(b: ModuleType) -> None:
    rows = b.parse_reading(READING).rows
    assert [r.full for r in rows[:5]] == [
        "Bergisch-Märk. I. Ser.",
        "Bergisch-Märk. II. Ser.",
        "Bergisch-Märk. II. Ser. Lit. B.",
        "Berlin-Anhalter",
        "Berlin-Anhalter Lit. C.",
    ]
    assert b.expand_mid(rows)[2] == ["4 1/2", "1/4"]
    assert "unreadable" in rows[4].flags
    # A ditto never reaches over a heading into another group of papers.
    assert "ditto-without-parent" in rows[5].flags


def test_names(b: ModuleType) -> None:
    assert b.name_similarity("Breft-Grajewo", "Brest-Grajewo") > 0.95
    assert b.name_similarity("Berliner Bank-Aktien", "Berlin. Bank-Act.") == 1
    same_issue = b.name_similarity("Oberschles. Em. 1873", "Oberschles. Em. 1874")
    assert same_issue < b.name_similarity("Oberschles. Em. 1873", "Oberfchlef. Em. 1873")


def _rows(b: ModuleType, items: list[tuple[str, str]], prev: str = "") -> list[object]:
    text = "\n".join(f"Q|{i}|{n}||{p}bz|{prev}" for i, (n, p) in enumerate(items, 1))
    rows: list[object] = b.parse_reading(text).rows
    return rows


def test_a_new_paper_does_not_shift_the_others(b: ModuleType) -> None:
    old = _rows(b, [("Aachener Bank", "90,00"), ("Kölner Gas", "80,00"), ("Posener Zucker", "70")])
    new = _rows(b, [("Aachener Bank", "91,00"), ("Altonaer Hütte", "10,00"),
                    ("Kölner Gas", "81,00"), ("Posener Zucker", "71")])  # fmt: skip
    sure, doubts = b.link_issues(old, new)
    assert sure == {0: 0, 2: 1, 3: 2} and not doubts


def test_twin_names_are_left_open(b: ModuleType) -> None:
    old = _rows(b, [("Union Bergwerk", "90,00"), ("Union Bergwerk", "50,00")])
    new = _rows(b, [("Union Bergwerk", "51,00")])
    sure, doubts = b.link_issues(old, new)
    assert not sure and len(doubts) == 1


def test_two_readings(b: ModuleType) -> None:
    x = b.parse_reading("R|1|Aachener Bank||90,00|bz\nR|2|Kölner Gas||80,00|G\nR|3|Posen||-|")
    y = b.parse_reading("R|1|Aachener Bank||90,00|bz\nR|2|Kölner Gas||30,00|G\nR|3|Posen||-|")
    ag, agreed = b.compare(x, y)
    assert (ag.paired, ag.both_priced, ag.price_same) == (3, 2, 1)
    assert [r.line for r in agreed] == [1, 3]
    assert [d["line"] for d in ag.third_look] == [2]


def test_score_tells_wrong_share_from_wrong_number(b: ModuleType) -> None:
    truth = _rows(b, [("Aachener Bank", "90"), ("Kölner Gas", "80"), ("Posener Zucker", "70"),
                      ("Weimarer Bank", "60")])  # fmt: skip
    read = _rows(b, [("Aachener Bank", "90"), ("Kölner Gas", "30"), ("Posener Zucker", "7?")])
    s = b.score(read, truth)
    assert (s["prices"], s["right"], s["wrong number"], s["left open"], s["missing"]) == (
        4,
        1,
        1,
        1,
        1,
    )
    assert s["accuracy of prices given"] == 0.5


def test_previous_price_column(b: ModuleType) -> None:
    old = _rows(b, [("Aachener Bank", "90,00"), ("Kölner Gas", "80,00")])
    new = _rows(b, [("Aachener Bank", "91,00"), ("Kölner Gas", "81,00")], prev="90,00")
    c = b.check_previous(old, new)
    assert c["same"] == 1 and len(c["different"]) == 1


def test_page_is_cut_into_numbered_lines(tmp_path: Path) -> None:
    pil = pytest.importorskip("PIL.Image")
    pg = _load("berlinpage")
    rng = np.random.default_rng(5)
    page = np.full((1500, 1200), 225.0)
    per_column = 40
    for left in (40, 440, 840):
        if left > 40:
            page[60:1440, left - 21 : left - 18] = 30
        for i in range(per_column):
            y = 80 + i * 34
            for x in range(left, left + 330, 12):  # blocks of "letters"
                page[y : y + 15, x : x + int(rng.integers(5, 10))] = 40
    page += rng.normal(0, 6, page.shape)
    pil.fromarray(page.clip(0, 255).astype("uint8")).save(tmp_path / "p.png")
    strips = pg.cut(tmp_path / "p.png", tmp_path / "out", per_strip=25)
    assert {s.column for s in strips} == {1, 2, 3}
    assert strips[-1].last == 3 * per_column
    assert abs(strips[0].lines[0] - 87) <= 4
    again = pg.cut(tmp_path / "p.png", tmp_path / "out", per_strip=25, offset=10, tag="b-")
    assert again[-1].last == 3 * per_column and again[0].last == 10


def test_fetch_obeys_robots_and_cap(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    f = _load("berlinfetch")
    asked: list[str] = []

    def fake(url: str, limit: int = 0) -> bytes:
        asked.append(url)
        return b"User-agent: *\nDisallow: /private/" if url.endswith("robots.txt") else b"x"

    monkeypatch.setattr(f, "get", fake)
    with pytest.raises(SystemExit, match="forbids"):
        f.fetch(tmp_path, ["https://h.example/private/1.jpg"], pause=0)
    assert asked == ["https://h.example/robots.txt"]
    monkeypatch.setattr(f, "CAP", 2)
    f.fetch(tmp_path, [f"https://h.example/{i}/full/max/0/default.jpg" for i in (1, 2)], pause=0)
    # Another size of a page already taken is not a new page; a new page is refused.
    f.fetch(tmp_path, ["https://h.example/2/full/800,/0/default.jpg"], pause=0)
    with pytest.raises(SystemExit, match="cap"):
        f.fetch(tmp_path, ["https://h.example/3/full/max/0/default.jpg"], pause=0)


def test_blank_lines_do_not_switch_robots_rules_off() -> None:
    f = _load("berlinfetch")
    robots = """User-agent: badbot
Disallow: /

User-agent: *

# Kitodo.
Disallow: /viewer
Disallow: /aktienf%C3%BChrer

Disallow: /en/
Allow: /en/open/
"""
    ok = {u: f.allowed(robots, "https://h.example" + u) for u in
          ("/viewer/x", "/en/service/", "/en/open/1", "/aktienführer", "/scan/1.jpg",
           "/")}  # fmt: skip
    assert ok == {"/viewer/x": False, "/en/service/": False, "/en/open/1": True,
                  "/aktienführer": False, "/scan/1.jpg": True, "/": True}  # fmt: skip


def test_exception_counts_to_ten_and_stops(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    f = _load("berlinfetch")
    base = "https://digi.bib.uni-mannheim.de/periodika/fileadmin/data/DeutReunP_1_18800508/"
    urls = [f"{base}default/1_1880_107_{i:02d}.jpg" for i in range(1, 13)]
    sent: list[str] = []

    def fake(url: str, limit: int = 0) -> bytes:
        sent.append(url)
        return b"\xff\xd8 picture"

    monkeypatch.setattr(f, "get", fake)
    for bad in (base + "DeutReunP_1_18800508.pdf", "https://h.example/1.jpg"):
        with pytest.raises(SystemExit, match="no exception"):
            f.fetch_test_page(tmp_path, bad, pause=0)
    for u in [*urls[:10], urls[0]]:  # the page asked for twice is served from disk
        f.fetch_test_page(tmp_path, u, pause=0)
    with pytest.raises(SystemExit, match="all 10"):
        f.fetch_test_page(tmp_path, urls[10], pause=0)
    assert sent == urls[:10]

    other = tmp_path / "refused"
    monkeypatch.setattr(f, "get", lambda url, limit=0: b"<html>are you a bot?")
    with pytest.raises(SystemExit, match="not an image"):
        f.fetch_test_page(other, urls[0], pause=0)
    monkeypatch.setattr(f, "get", fake)
    with pytest.raises(SystemExit, match="refused earlier"):
        f.fetch_test_page(other, urls[1], pause=0)


def test_shortened_ranges_and_premiums(b: ModuleType) -> None:
    want = {
        "58,40à20à30": [58.4, 58.2, 58.3],
        "206à5,75à6,00": [206, 205.75, 206],
        "251,50à52à50,50à52à1,50": [251.5, 252, 250.5, 252, 251.5],
        "132,25à31,75à80": [132.25, 131.75, 131.8],
        "90,10à89,90à90": [90.1, 89.9, 90],
        "155,10à54": [155.1, 154],
        "159,50à58,25à,50": [159.5, 158.25, 158.5],
        "161¾à60¾": [161.75, 160.75],
        "63½ à 4¼ à ⅛": [63.5, 64.25, 64.125],
        "n. 105,60": [105.6],
        "137,50à37eà37,25": [137.5, 137, 137.25],
        "4,1825": [4.1825],
    }
    for text, values in want.items():
        assert [float(v) for v in b.parse_price(text).values] == values, text
    p = b.parse_price("73,75à73,25à73½—0,60")
    assert [float(v) for v in p.values] == [73.75, 73.25, 73.5]
    assert p.premium is not None and float(p.premium) == 0.6


def test_rows_with_two_price_columns(b: ModuleType) -> None:
    a = b.parse_reading("Q|1|Aachen 1908|4;1.4.10|96,30b G|96,10 G\nQ|2|do. 1909|4|-|95,00eb B")
    two = b.parse_reading("Q|1|Aachen 1908|4;1.4.10|96,30b G|96,10 G\nQ|2|do. 1909|4|-|95,60eb B")
    assert (a.rows[0].price_raw, a.rows[0].suffix) == ("96,30", "b G")
    ag, agreed = b.compare(a, two)
    assert (ag.prev_priced, ag.prev_same, len(agreed)) == (2, 1, 1)
    assert ag.third_look[0]["why"] == "previous"
