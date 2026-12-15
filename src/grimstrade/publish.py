"""Private record mode (data-exit-2; docs/data-sources.md, "The runner's data path").

Dormant until the Actions secret `MARKETDATA_API_KEY` is set (`marketdata.key`). With it set,
nothing downloaded is persisted on GitHub any more (owner rule 2026-12-08 and CoS ruling 05:55:
no downloaded data on GitHub in any form, caches and logs included), and the public record
carries none of our own numbers from which a downloaded price could be recalculated.

The downloaded record files (`PRIVATE`: the six bar files, the distributions, the revision log
and the bill rates) stop growing on `paper-trail` on the switch day and stay as they are (their
history is not rewritten). Every run **re-fetches** the rows since then: the run starts from the
frozen public files, so its usual "fetch from the day after the newest stored row" asks for the
whole stretch since the switch, and appends it under the record checkout for the run alone.
Nothing re-fetched is saved anywhere on GitHub: after the run, `split` puts each public file
back as the branch has it, and `guard`, in the commit step, refuses a commit while any of them
differs.

What the branch gets instead, per private file, is `data/digests/<file>.sha256`: append-only
lines `<row key> <HMAC-SHA-256 of the row> [<seen>]`, one per row version first used (the row
key is its date; `SYMBOL:ex_date` for distributions; `seen` is when a bill rate was first stored,
our own time stamp, which the replay needs to credit interest honestly). The HMAC key is derived
from the salt secret PRIVATE_SALT_KEY (`digest_key`; private-publish-3: not from the market-data
key, so rotating that key changes nothing here), so nobody without it can test a guessed price
against a digest (a plain hash could identify the vendor's rows), while the owner's desktop,
which holds the same key, can check the runner's work (`grimstrade.desktop ledger`). Each run
compares what it re-fetched with the newest digest of each row (`compare`): a source that
revised a row, or dropped one it served before, is a problem line naming the file and the day,
never a number; the revised version gets its own digest line, so revisions stay visible for good.

The public state and reports change too (licence finding of #398's review): `public_state`
keeps per book only the day it was marked and its number of fills (no cash, units or equity);
`ledger/state-digests.jsonl` gets one keyed digest of the detailed state per run (`commitment`),
so the private ledger the desktop rebuilds can be checked against what the runner computed;
problem lines, decision reasons and the run's log pass through `scrub`, which replaces every
number that is not a date, a time or a small count.
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import io
import json
import math
import re
import subprocess
import sys
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from datetime import date, datetime
from fractions import Fraction
from pathlib import Path
from typing import Any, TextIO

from grimstrade import data, ledger, rates

DIGESTS = Path("data/digests")
STATE_DIGESTS = Path("ledger/state-digests.jsonl")
LABEL = b"grimstrade record digest v1\x00"
# Per book, only the day it was last marked: a fill count moves when a price drifts a weight out
# of the gym's band, a threshold crossing of a price ratio (private-publish-2).
PUBLIC_STATE_KEYS = frozenset({"marked_on"})


def private_paths(symbols: Iterable[str] = data.UNIVERSE) -> list[Path]:
    """The record files that hold downloaded rows: frozen on the public branch in private mode."""
    bars = [data.bars_path(Path(), s) for s in symbols]
    return [*bars, data.DIVIDENDS, data.REVISIONS, rates.RATES]


PRIVATE = private_paths()


class StoreRefused(Exception):
    """The private split can't be done safely; nothing may be committed."""


@dataclass(frozen=True)
class Digest:
    key: str  # the row's date (`SYMBOL:ex_date` for distributions, `line<n>` for revisions)
    mac: str
    seen: str = ""  # bill rates only: when the row was first stored


# The keyed digests (rows, state) and the decision salts are derived from their own random
# secret, independent of the market-data key (CoS ruling 2026-12-08 22:32 UTC; private-publish-3):
# rotating the market-data key then changes no digest and no salt, and the data vendor, which
# knows its own credential, cannot open a commitment. The runner gets it as the Actions secret
# PRIVATE_SALT_KEY, the desktop from the mode-600 file `[private] salt_file` names in local.toml.
SALT_SECRET = "PRIVATE_SALT_KEY"
SALT_HEX_MIN = 64  # hex digits: at least 256 bits (`openssl rand -hex 32`)


def salt_secret(environ: Mapping[str, str] | None = None) -> str | None:
    """The salt secret from the environment, or None when it is not set. Raises ValueError,
    naming no value, when it is set but is not at least SALT_HEX_MIN hex digits."""
    import os

    value = (os.environ if environ is None else environ).get(SALT_SECRET, "").strip()
    if not value:
        return None
    if len(value) < SALT_HEX_MIN or any(ch not in "0123456789abcdefABCDEF" for ch in value):
        raise ValueError(f"{SALT_SECRET} is set but is not {SALT_HEX_MIN}+ hex digits (value "
                         "not shown)")  # fmt: skip
    return value.lower()


def digest_key(secret: str) -> bytes:
    """The HMAC key, derived from the salt secret (`PRIVATE_SALT_KEY`; never the market-data
    key). One-way: a digest reveals nothing of the secret. A new salt secret starts a new digest
    key (`compare` then says every row differs, and no earlier private line reopens: a record
    break to note in DECISIONS)."""
    return hashlib.sha256(LABEL + secret.encode()).digest()


def digest_path(rel: Path) -> Path:
    return DIGESTS / f"{rel.as_posix().replace('/', '__')}.sha256"


def _mac(key: bytes, line: bytes) -> str:
    return hmac.new(key, line, hashlib.sha256).hexdigest()


def _read(path: Path) -> bytes:
    return path.read_bytes() if path.exists() else b""


def published(root: Path, rel: Path) -> bytes:
    """`rel` as the record branch's newest commit has it (b"" if absent there)."""
    out = subprocess.run(
        ["git", "--no-replace-objects", "show", f"HEAD:{rel.as_posix()}"],
        cwd=root,
        capture_output=True,
        check=False,
    )
    return out.stdout if out.returncode == 0 else b""


def row_key(rel: Path, line: bytes, index: int) -> str | None:
    """The key a row is digested under; None for a CSV header."""
    if rel == data.REVISIONS:
        return f"line{index}"
    cells = line.decode().split(",")
    if rel == data.DIVIDENDS:
        return None if cells[0] == data.DIVIDEND_FIELDS[0] else f"{cells[0]}:{cells[1]}"
    return None if cells[0] == "date" else cells[0]


def digests(root: Path, rel: Path) -> list[Digest]:
    out = []
    for line in _read(root / digest_path(rel)).decode().splitlines():
        parts = line.split()
        if len(parts) >= 2:
            out.append(Digest(parts[0], parts[1], parts[2] if len(parts) > 2 else ""))
    return out


def private_rows(root: Path, rel: Path, key: bytes) -> list[tuple[Digest, bytes]]:
    """The rows of `rel` past the branch's version, with their digests. Raises StoreRefused if
    the file no longer starts with the branch's version (the run never rewrites a row)."""
    text, public = _read(root / rel), published(root, rel)
    if not text.startswith(public):
        raise StoreRefused(f"{rel}: the run changed lines the branch already has")
    extra = text[len(public) :]
    if extra and not extra.endswith(b"\n"):
        raise StoreRefused(f"{rel}: a row was cut short")
    out = []
    base = public.count(b"\n")
    for i, line in enumerate(extra.split(b"\n")[:-1]):
        k = row_key(rel, line, base + i)
        if k is None:
            continue
        seen = line.decode().split(",")[2] if rel == rates.RATES else ""
        out.append((Digest(k, _mac(key, line), seen), line))
    return out


def _label(rel: Path, k: str) -> str:
    if rel == data.DIVIDENDS:
        sym, _, day = k.partition(":")
        return f"{sym} distribution {day}"
    if rel == rates.RATES:
        return f"rates {k}"
    if rel == data.REVISIONS:
        return f"revisions {k}"
    return f"{rel.stem} {k}"


def _group(k: str) -> str:
    return k.rpartition(":")[0]


def compare(root: Path, secret: str, paths: Iterable[Path] = PRIVATE) -> list[str]:
    """Problem lines for re-fetched rows that differ from the newest digest of their key, and
    for keys the record digested before that today's answer no longer has (inside the span it
    does cover). Names the file and the day only, never a number."""
    key = digest_key(secret)
    out = []
    for rel in paths:
        latest = {d.key: d for d in digests(root, rel)}
        if not latest or rel == data.REVISIONS:
            continue
        have = {d.key: d.mac for d, _ in private_rows(root, rel, key)}
        both = [k for k in have if k in latest]
        changed = [k for k in both if have[k] != latest[k].mac]
        if len(both) >= 3 and len(changed) == len(both):
            out.append(f"{rel}: every re-fetched row differs from its digest: was the salt "
                       f"secret {SALT_SECRET} changed? (digests are keyed by it; a record break, "
                       "see docs/data-sources.md)")  # fmt: skip
            continue
        top: dict[str, str] = {}
        for k in have:
            top[_group(k)] = max(top.get(_group(k), k), k)
        missing = [k for k in latest if k not in have and k < top.get(_group(k), "")]
        out += [f"{_label(rel, k)}: the source's row differs from the one the record used "
                "before (digest differs); this run uses today's" for k in changed]  # fmt: skip
        out += [f"{_label(rel, k)}: the source no longer lists a row the record used before"
                for k in missing]  # fmt: skip
    return out


def first_seen(root: Path) -> dict[date, datetime]:
    """When each bill rate since the switch was first stored (from its first digest line): a
    re-fetched rate keeps that time, so the replay credits interest from when it was known."""
    out: dict[date, datetime] = {}
    for d in digests(root, rates.RATES):
        if d.seen and (day := date.fromisoformat(d.key)) not in out:
            out[day] = datetime.fromisoformat(d.seen.replace("Z", "+00:00"))
    return out


def split(root: Path, secret: str, paths: Iterable[Path] = PRIVATE) -> dict[str, int]:
    """After the run: append a digest line for each re-fetched row version not digested yet,
    and put every private file back as the branch has it. Returns {file: new digest lines}."""
    key = digest_key(secret)
    out: dict[str, int] = {}
    for rel in paths:
        work = root / rel
        if not work.exists():
            continue
        rows = private_rows(root, rel, key)
        latest = {d.key: d.mac for d in digests(root, rel)}
        new = []
        for d, _ in rows:
            if latest.get(d.key) != d.mac:
                new.append(d)
                latest[d.key] = d.mac
        if new:
            dest = root / digest_path(rel)
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("a") as f:
                f.write("".join(" ".join(x for x in (d.key, d.mac, d.seen) if x) + "\n"
                                for d in new))  # fmt: skip
        out[rel.as_posix()] = len(new)
        public = published(root, rel)
        if public:
            work.write_bytes(public)
        else:
            work.unlink()
    return out


def public_state(detailed: Mapping[str, Mapping[str, Any]]) -> dict[str, dict[str, Any]]:
    """The public `state/portfolio.json` in private mode: no cash, units, equity or fill count
    (from those a close or a fill price can be recalculated; a fill count marks a band
    crossing)."""
    return {
        book: {k: v for k, v in row.items() if k in PUBLIC_STATE_KEYS}
        for book, row in detailed.items()
    }


# A weight is a number the strategy computed from the closes it saw: a volatility-scaled one
# (`vol_target_spy`, `risk_parity`), at full precision, gives the new day's return back as a
# root of a quadratic, and with the public bars up to the switch day the close to the cent
# (review-444). In private mode every decision trades and records whole percent.
WEIGHT_STEP = 0.01


def coarse(weights: Mapping[str, float]) -> dict[str, float]:
    """`weights` in whole percent: each rounded down, then the percents the rounding lost (of
    the total, itself rounded down) given back to the largest remainders, ties by symbol. The
    total never grows (no leverage) and a fixed mix keeps its total (1/6 each: four 17% and two
    16%)."""
    units = {s: round(w / WEIGHT_STEP, 6) for s, w in weights.items() if w > 0}
    floors = {s: math.floor(u) for s, u in units.items()}
    extra = math.floor(round(math.fsum(units.values()), 6)) - sum(floors.values())
    for s in sorted(units, key=lambda s: (floors[s] - units[s], s))[: max(extra, 0)]:
        floors[s] += 1
    return {s: n / 100 for s, n in sorted(floors.items()) if n > 0}


# --- Private-mode publishing (CoS ruling 2026-12-08 17:30 UTC; private-publish-2) ---
#
# Nothing public may be a continuous function of a P2 price. Per day and book the public line
# holds the book's kind and a salted sha256 commitment of its full decision record; a coin-only
# book (it reads and holds no P2-priced instrument, `grimstrade.pricesource`; private-publish-4)
# also its state label if its rule is discrete (`strategies.DISCRETE`). A P2-priced book's line
# is the commitment only (`COMMITMENT_ONLY`). The salt is derived from the salt
# secret PRIVATE_SALT_KEY (`decision_salt`), so the runner and the desktop, which both hold it,
# make the same salt without storing it anywhere public; the desktop writes each salt and record
# to the private ledger (`grimstrade.desktop`).
#
# Opening a commitment (CoS ruling 2026-12-08 22:22 UTC: today nobody receives an opening and
# none is published; the owner decides who may ask): hand over the record
# (JSON) and the salt (hex). Anyone checks `opens(commitment, salt_hex, record)`:
# sha256(salt bytes || canonical JSON of the record) equals the public `commitment`, where the
# canonical JSON is `json.dumps(record, sort_keys=True, separators=(",", ":"),
# ensure_ascii=True)` in UTF-8. Each salt is an HMAC of the book and the decision time under a
# key derived from the secret: one opened salt says nothing about any other.

SALT_LABEL = b"grimstrade decision salt v1\x00"
LABEL_DENOMINATOR = 120  # a discrete book's weights are fractions with at most this denominator


def decision_salt(secret: str, strategy: str, time: str) -> bytes:
    msg = SALT_LABEL + f"{strategy}\x00{time}".encode()
    return hmac.new(digest_key(secret), msg, hashlib.sha256).digest()


def canonical(record: Mapping[str, Any]) -> bytes:
    return json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def commit(salt: bytes, record: Mapping[str, Any]) -> str:
    return hashlib.sha256(salt + canonical(record)).hexdigest()


def opens(commitment: str, salt_hex: str, record: Mapping[str, Any]) -> bool:
    """Whether `record` with `salt_hex` is what the public `commitment` was made of."""
    return hmac.compare_digest(commit(bytes.fromhex(salt_hex), record), commitment)


def state_label(weights: Mapping[str, float]) -> str:
    """A discrete book's state: each held asset with its weight as a small fraction
    (`SPY 3/5, TLT 2/5`; `cash` when nothing is held). Raises ValueError for a weight that is not
    a fraction with a denominator up to LABEL_DENOMINATOR: the book's rule is not discrete, and
    a label would publish a price-continuous number."""
    parts = []
    for sym, w in sorted(weights.items()):
        if w <= 0:
            continue
        f = Fraction(w).limit_denominator(LABEL_DENOMINATOR)
        if abs(float(f) - w) > 1e-9:
            raise ValueError("a weight that is no small fraction: the book is not discrete")
        parts.append(f"{sym} {f.numerator}/{f.denominator}")
    return ", ".join(parts) or "cash"


def decision_record(
    strategy: str,
    time: str,
    data_through: Mapping[str, str],
    code_hash: str,
    weights: Mapping[str, float],
    reason: str,
    discrete: bool,
) -> dict[str, Any]:
    """The full private decision record a commitment covers: the weights traded (whole percent,
    `coarse`), the strategy's reason as it gave it, the bars it saw (by date), the code
    fingerprint, and the state label for a discrete book."""
    record: dict[str, Any] = {
        "strategy": strategy,
        "time": time,
        "data_through": dict(sorted(data_through.items())),
        "code_hash": code_hash,
        "weights": coarse(weights),
        "reason": reason,
    }
    if discrete:
        record["state"] = state_label(weights)
    return record


CLOSE = "close"  # the `kind` of a book's final private line
# The `kind` of a P2-priced book's line (CoS ruling 2026-12-08 23:50 UTC; private-publish-4): the
# book read or held an instrument priced by P2 (`grimstrade.pricesource`), so its line carries the
# commitment and nothing else that is about the decision: no state label, and no performance
# figure anywhere. Coin-only books keep `discrete` (with the label) or `continuous`.
COMMITMENT_ONLY = "commitment-only"


def commitment_only_books(root: Path) -> frozenset[str]:
    """The books with a commitment-only line: they stay commitment-only for good."""
    return frozenset(r["strategy"] for r in ledger.decisions(root)
                     if r.get("kind") == COMMITMENT_ONLY)  # fmt: skip


def coin_only_books(root: Path) -> frozenset[str]:
    """The books whose private decision lines are all coin-only (at least one, no
    commitment-only line): the only books with a public performance figure."""
    rows = [r for r in ledger.decisions(root) if "commitment" in r and r.get("kind") != CLOSE]
    seen = {r["strategy"] for r in rows}
    return frozenset(seen - {r["strategy"] for r in rows if r.get("kind") == COMMITMENT_ONLY})


def close_record(
    strategy: str, time: str, data_through: Mapping[str, str], last: str
) -> dict[str, Any]:
    """The record a book's final line commits to when it leaves LIVE in private mode (CoS
    rulings 2026-12-08 22:22 and 22:32 UTC): its name, the time, the bars the run saw and the
    commitment of its last decision, so the closed track record is pinned for good."""
    return {"strategy": strategy, "time": time, "kind": CLOSE,
            "data_through": dict(sorted(data_through.items())), "last": last}  # fmt: skip


def closings(root: Path, live: Iterable[str]) -> list[tuple[str, str]]:
    """[(book, commitment of its last decision)] for every book with private lines that is not
    in `live` and has no close line yet."""
    live = set(live)
    last: dict[str, str] = {}
    closed: set[str] = set()
    for row in ledger.decisions(root):
        if "commitment" not in row:
            continue
        if row.get("kind") == CLOSE:
            closed.add(row["strategy"])
        else:
            last[row["strategy"]] = row["commitment"]
    return [(b, c) for b, c in last.items() if b not in live and b not in closed]


def seen_at(history: data.History, row: Mapping[str, Any]) -> dict[str, list[data.Bar]]:
    """The bars a decision line saw: visible at its time, up to its `data_through` dates."""
    through = row["data_through"]
    visible = data.visible_history(history, ledger.parse_time(row["time"]))
    return {
        s: [b for b in bars if s in through and b.date.isoformat() <= through[s]]
        for s, bars in visible.items()
    }


Strategies = Mapping[str, Callable[[data.History], tuple[dict[str, float], str]]]


def reopen(
    root: Path,
    secret: str,
    history: data.History,
    strategies: Strategies,
    discrete: Iterable[str],
    known: Mapping[str, Mapping[str, Any]] | None = None,
) -> tuple[dict[str, dict[str, Any]], list[str]]:
    """Every private-mode decision line under `root` reopened: its record rebuilt by re-running
    its strategy on the bars it saw (`known`: records already opened, e.g. the private
    ledger's), checked against its commitment, and registered for the replay
    (`ledger.open_records`). Returns {commitment: record} and a problem line per line that does
    not reopen (its strategy's code or a source row changed since; such a line is left out of
    the replay). The lines name the book and the time, never a number."""
    discrete = frozenset(discrete)
    opened: dict[str, dict[str, Any]] = {}
    problems = []
    last: dict[str, str] = {}
    for row in ledger.decisions(root):
        c = row.get("commitment")
        if c is None:
            continue
        name, t = row["strategy"], row["time"]
        salt = decision_salt(secret, name, t)
        if row.get("kind") == CLOSE:  # rebuilt from the ledger alone; never replayed
            rec = close_record(name, t, row["data_through"], last.get(name, ""))
            if commit(salt, rec) == c:
                opened[c] = rec
            else:
                problems.append(f"{name}: the close line of {t} does not reopen")
            continue
        last[name] = c
        if known and c in known and commit(salt, known[c]) == c:
            opened[c] = dict(known[c])
            continue
        if name not in strategies:  # a closed (or closing) book: no longer replayed
            continue
        try:
            weights, reason = strategies[name](seen_at(history, row))
            rec = decision_record(name, t, row["data_through"], row.get("code_hash", ""),
                                  weights, reason, name in discrete)  # fmt: skip
        except Exception as e:  # noqa: BLE001 - one line's failure must not stop the others
            problems.append(f"{name}: the decision of {t} could not be recomputed "
                            f"({type(e).__name__}); left out of the replay")  # fmt: skip
            continue
        if commit(salt, rec) != c:
            problems.append(f"{name}: the decision of {t} does not reopen (its code or a source "
                            "row changed since); left out of the replay")  # fmt: skip
            continue
        opened[c] = rec
    ledger.open_records(opened)
    return opened, problems


def commitment(secret: str, detailed: Mapping[str, Any]) -> str:
    """A keyed digest of the detailed state (canonical JSON): the desktop's rebuild of the
    private ledger must give the same."""
    text = json.dumps(detailed, indent=2, sort_keys=True) + "\n"
    return _mac(digest_key(secret), text.encode())


def allowed_paths(paths: Iterable[Path] = PRIVATE) -> frozenset[str]:
    """Every path a private-mode commit may add or change: the run's own ledger, state and
    report files, the sources log and the digest files of the private record files. Anything
    else (a new file under `data/`, a stray copy of a downloaded file) is refused by `guard`."""
    from grimstrade import ledger, run_daily

    own = [*ledger.APPEND_ONLY, ledger.WITNESS, STATE_DIGESTS, data.SOURCES_LOG]
    own += [Path(p) for p in run_daily.WRITTEN_EACH_RUN]
    own += [digest_path(rel) for rel in paths]
    return frozenset(p.as_posix() for p in own)


def touched(root: Path) -> list[str]:
    """The paths `git add -A` would stage under `root`: changed, deleted and new files (each
    untracked file on its own, ignored ones excepted, as `add -A` skips those too)."""
    out = subprocess.run(
        ["git", "status", "--porcelain=v1", "-z", "--untracked-files=all", "--no-renames"],
        cwd=root,
        capture_output=True,
        check=True,
    ).stdout.decode()
    return sorted({entry[3:] for entry in out.split("\0") if len(entry) > 3})


def guard(root: Path, paths: Iterable[Path] = PRIVATE) -> list[str]:
    """Before the commit: the private files that differ from the branch's version, any other
    path the commit would touch that is not in `allowed_paths`, and a public state that holds
    more than `PUBLIC_STATE_KEYS` (must be none)."""
    paths = list(paths)
    left = [rel.as_posix() for rel in paths if _read(root / rel) != published(root, rel)]
    allowed = allowed_paths(paths)
    left += [f"{p} (not a path a private-mode commit may touch)" for p in touched(root)
             if p not in allowed and p not in left]  # fmt: skip
    state = root / "state" / "portfolio.json"
    if state.exists():
        rows = json.loads(state.read_text())
        if any(set(row) - PUBLIC_STATE_KEYS for row in rows.values()):
            left.append("state/portfolio.json (holds cash, units or equity)")
    return left


# A date, a time or a date-time is kept; every other number is replaced unless it is a whole
# number under 100 (counts: "3 sessions", "+1 bars"). Decimals and percentages always go. A number
# glued to a letter, an underscore or a dot is a number too (`SPY512.34`, `px_512.34`, `x.512`):
# only a digit before it means the scan is inside a number it has already dealt with.
_TOKEN = re.compile(
    r"(?<!\d)\d{4}-\d{2}(?:-\d{2})?(?:[T ]\d{2}:\d{2}(?::\d{2})?(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})?)?"
    r"|(?<!\d)\d{2}:\d{2}(?::\d{2})?(?!\d)"
    r"|(?<!\d)[+-]?\.?\d+(?:,\d{3})*(?:\.\d+)?(?:[eE][+-]?\d+)?%?"
)
_DATE = re.compile(r"\d{4}-\d{2}|\d{2}:\d{2}")


def _hide(m: re.Match[str]) -> str:
    s = m.group(0)
    if _DATE.match(s):
        return s
    plain = s.lstrip("+-")
    if plain.isdigit() and int(plain) < 100:
        return s
    return "<n>"


def scrub(text: str) -> str:
    """`text` without the numbers a downloaded price could be recalculated from (private mode:
    problem lines, decision reasons and the run's log are public)."""
    return _TOKEN.sub(_hide, text)


# --- generic public failure messages (CoS ruling 2026-12-08 22:32 UTC, (b); private-publish-3) ---
#
# In private mode a public problem line or a failure in the Actions log says what kind of thing
# failed and for which instrument or book, nothing more: no count (a fill count marks a band
# crossing), no day, no amount, no quoted exception. The detail is rebuilt on the desktop, into the
# private ledger's `verify.jsonl` (`grimstrade.desktop`); nothing public carries it.

GENERIC_TAIL = "(detail in the private ledger)"


def generic(line: str, books: Iterable[str] = (), symbols: Iterable[str] = data.UNIVERSE) -> str:
    """The public form of one problem or failure line in private mode."""
    from grimstrade import reconcile

    head = line.strip()
    if head.startswith(reconcile.PREFIX):
        return f"{reconcile.PREFIX}: a check of the record failed {GENERIC_TAIL}"
    first = re.split(r"[\s:]", head, maxsplit=1)[0]
    if first in set(books):
        return f"{first}: a problem with this book's decision {GENERIC_TAIL}"
    if first.startswith("data/"):  # a digest line naming a file
        first = Path(first).stem.split("__")[-1]
    if first in set(symbols):
        return f"{first}: a data problem {GENERIC_TAIL}"
    if first in ("rates", "dividends", "corrections"):
        return f"{first}: a data problem {GENERIC_TAIL}"
    return f"a problem in the run {GENERIC_TAIL}"


class Generic(io.TextIOBase):
    """A text stream that passes on only the generic form of each line (private mode: the
    Actions log's failure stream is public)."""

    def __init__(self, inner: TextIO, books: Iterable[str] = ()) -> None:
        self.inner, self.books, self.buf = inner, tuple(books), ""

    def write(self, s: str) -> int:
        self.buf += s
        *lines, self.buf = self.buf.split("\n")
        for line in lines:
            if line.strip():
                self.inner.write(generic(line, self.books) + "\n")
        return len(s)

    def flush(self) -> None:
        if self.buf.strip():
            self.inner.write(generic(self.buf, self.books))
        self.buf = ""
        self.inner.flush()


class Scrubbed(io.TextIOBase):
    """A text stream that scrubs each line before passing it on (the public Actions log)."""

    def __init__(self, inner: TextIO) -> None:
        self.inner, self.buf = inner, ""

    def write(self, s: str) -> int:
        self.buf += s
        *lines, self.buf = self.buf.split("\n")
        for line in lines:
            self.inner.write(scrub(line) + "\n")
        return len(s)

    def flush(self) -> None:
        if self.buf:
            self.inner.write(scrub(self.buf))
            self.buf = ""
        self.inner.flush()


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("step", choices=["split", "guard"])
    p.add_argument("--root", type=Path, default=Path("trail"))
    args = p.parse_args(argv)
    try:
        if args.step == "split":
            secret = salt_secret()
            if secret is None:
                print(f"REFUSING: split needs the salt secret {SALT_SECRET}", file=sys.stderr)
                sys.exit(2)
            print(f"re-fetched rows put back, digests added: {split(args.root, secret)}")
        elif left := guard(args.root):
            print(f"REFUSING TO COMMIT: private files differ from the branch: {left}")
            sys.exit(2)
    except StoreRefused as e:
        print(f"REFUSING: {e} (docs/data-sources.md, 'The runner's data path')", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
