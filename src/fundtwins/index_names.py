"""Which index a fund says it follows, read from its own prospectus, in one comparable form."""

from __future__ import annotations

import re

_MARKS = re.compile(r"[®™©℠*†]|\((?:R|TM|SM)\)", re.I)
_PROVIDERS = (
    "S&P|S & P|MSCI|FTSE|Russell|CRSP|Bloomberg|Barclays|Dow Jones|Nasdaq|NASDAQ|ICE|Morningstar|"
    "Solactive|Wilshire|NYSE|Markit|iBoxx|J\\.?P\\.? ?Morgan|JPMorgan|JPX|STOXX|Cboe|CBOE|Indxx|"
    "WisdomTree|Fidelity|Schwab|Dorsey|Zacks|STOXX|MVIS|BITA|VettaFi|Alerian|CSI|SSE|KOSPI|DAX|"
    "FT Wilshire|Hang Seng|Nikkei|TOPIX|Merrill|BofA|Citi|Credit Suisse|Cohen|Prime|NYSE Arca|"
    "BlueStar|Syntax|EQM|Global X|ISE|Goldman|Janus|Northern Trust|Research Affiliates|RAFI|Value"
)
_VERBS = (
    r"(?:track|tracks|tracking|correspond\w*|replicat\w*|match\w*|performance of|results of|"
    r"return of|returns of|comprising|included in|composed of|measured by|represented by)"
)
_NAME = re.compile(
    _VERBS
    + r"[^.;]{0,220}?\b(?:the|an?)\s+((?:[A-Z0-9][\w&.,'/+%-]*|&|of|and|ex|U\.S\.|-|\+|to|in|the)"
    + r"(?:\s+(?:[A-Z0-9(][\w&.,'/+%)-]*|&|of|and|ex|ex-US|U\.S\.|-|–|\+|to|in|by)){0,16}?"
    + r"\s+(?:Index|Average|Benchmark))\b",
)
_ANY = re.compile(
    r"\b((?:" + _PROVIDERS + r")(?:\s+(?:[A-Z0-9(][\w&.,'/+%)-]*|&|of|and|ex|-|–|\+|to|in)){0,14}?"
    r"\s+(?:Index|Average))\b"
)
_DROP = {
    "index",
    "indices",
    "the",
    "inc",
    "net",
    "gross",
    "tr",
    "total",
    "return",
    "usd",
    "nr",
    "average",
    "benchmark",
    "unhedged",
    "in",
    "dollars",
    "float",
    "adjusted",
    "underlying",
}
_SAME = {
    "barclays": "",
    "u.s": "us",
    "u.s.": "us",
    "usa": "us",
    "united states": "us",
    "500®": "500",
    "aggregate": "agg",
    "treasuries": "treasury",
    "yr": "year",
    "years": "year",
}
_BAD = re.compile(
    r"^(?:underlying|target|benchmark|reference|parent|fund|its|tracking|securities|component)\b",
    re.I,
)


def clean(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"&(?:amp|#38);", "&", text)
    text = re.sub(r"&(?:nbsp|#160);", " ", text)
    text = re.sub(r"&(?:reg|trade|#174|#8482|#8480|copy);", "", text)
    text = re.sub(r"&#(?:8217|146|39);|’", "'", text)
    text = re.sub(r"&#\d+;|&\w+;", " ", text)
    text = _MARKS.sub("", text)
    return re.sub(r"\s+", " ", text).strip()


def find_index(text: str) -> str | None:
    """The first index named as the thing to track; None when no name can be read safely."""
    text = clean(text)
    for m in _NAME.finditer(text):
        name = m.group(1).strip()
        if not _BAD.match(name) and len(name.split()) >= 2:
            return name
    m2 = _ANY.search(text)
    return m2.group(1).strip() if m2 else None


def key(name: str | None) -> str | None:
    """Same index, same key: order kept, marks, filler words and spelling variants removed."""
    if not name:
        return None
    s = clean(name).lower().replace("s & p", "s&p").replace("standard & poor's", "s&p")
    s = s.replace("nasdaq-100", "nasdaq 100").replace("u.s.", "us").replace("ex-us", "ex us")
    s = s.replace("ex-usa", "ex us").replace("j.p. morgan", "jpmorgan").replace("+", " plus ")
    s = re.sub(r"[^\w&%.]+", " ", s)
    words = [_SAME.get(w, w) for w in s.split()]
    kept = [w for w in words if w and w not in _DROP]
    return " ".join(kept) or None


# A word on one side only means a different fund, however alike the returns look.
NEAR_MISS: dict[str, re.Pattern[str]] = {
    "currency hedged": re.compile(r"\bhedged\b|\bhdg\b", re.I),
    "values screen": re.compile(
        r"\b(?:esg|sri|screened|catholic|biblical|sustainab\w*|climate|paris|carbon|fossil|"
        r"responsib\w*|social|socially|aware|vegan|shariah|halal|gender|jesg)\b",
        re.I,
    ),
    "equal weight": re.compile(r"\bequal\b|\brevenue\b|\bfundamental\b|\brafi\b", re.I),
    "growth": re.compile(r"\bgrowth\b", re.I),
    "value": re.compile(r"\bvalue\b", re.I),
    "leveraged or inverse": re.compile(
        r"\b(?:ultra\w*|inverse|bear|leverag\w*|[23]x|-1x|1\.\d+x|2\.\d+x|short (?:s&p|qqq|dow|russell|"
        r"msci|high|20|7)\w*)\b",
        re.I,
    ),
    "covered call or buffer": re.compile(
        r"\b(?:buffer\w*|covered|buywrite|buy-write|premium income|option\w*|defined|floor|"
        r"barrier|hedged equity|yieldmax|0dte|enhanced)\b",
        re.I,
    ),
    "fixed end date": re.compile(
        r"\bibonds\b|\bbulletshares\b|\btarget (?:date|maturity)\b|\bterm (?:corporate|treasury|"
        r"muni\w*)\b|\b20[2-7]\d\b",
        re.I,
    ),
    "one US state": re.compile(
        r"\b(?:california|new york|ny|minnesota|massachusetts|new jersey|ohio|virginia|maryland|"
        r"pennsylvania|michigan|arizona|colorado|oregon|georgia|carolina|connecticut|hawaii|"
        r"kentucky|missouri|tennessee|florida|texas)\b",
        re.I,
    ),
    "without China": re.compile(r"\bex[- ]china\b", re.I),
    "dividends": re.compile(r"\bdividend\w*\b|\byield\b", re.I),
    "low volatility": re.compile(r"\bvolatility\b|\blow vol\b", re.I),
    "momentum": re.compile(r"\bmomentum\b", re.I),
    "quality": re.compile(r"\bquality\b", re.I),
    "size": re.compile(r"\bsmall\b|\bsmallcap\b|\bmicro\w*\b", re.I),
    "mid size": re.compile(r"\bmid\b|\bmidcap\b", re.I),
}


def near_miss(a: str, b: str) -> list[str]:
    """Labels that appear in one text and not in the other."""
    return [k for k, rx in NEAR_MISS.items() if bool(rx.search(a)) != bool(rx.search(b))]
