"""Pick the latest dated snapshot in the shared data cache.

Snapshot folders (and P8 files) are named by their fetch date, `YYYY-MM-DD`. Other lanes add
named folders next to them (e.g. `yahoo-1d/combo2-spgsci`), which sort after the dated ones;
"last-sorted entry" therefore is not "latest snapshot". Only dated names count here.
"""

from __future__ import annotations

import contextlib
import functools
import os
import re
from pathlib import Path

from grimstrade import privdata


def p8path(rel: str) -> str:
    """`rel` with P8's cache names filled in from the private registry: `<P8V>` ->
    `[P8] vintage_dir` (vintage copies), `<P8>` -> `[P8] dir` (latest copies), and every public
    series key in it (an open publisher's own code, e.g. 'H.15 RIFLGFCY10_N.B') -> P8's own id
    (`[P8.ids]`; labels-3: the copies' file and folder names are P8's ids, public text and code
    name the publisher's code). The P8 copies are kept, not used for new work (p8-exit-1); only
    their old readers and checkers resolve them. Without a private registry (CI, another machine)
    `rel` comes back unchanged, so a read of a P8 copy then fails on the `<P8>` path while code
    that never touches the cache still runs."""
    try:
        vdir, ldir = privdata.text("P8", "vintage_dir"), privdata.text("P8", "dir")
    except privdata.PrivateDataError:
        return rel
    ids, keys = _p8_ids()
    if keys is not None:
        rel = keys.sub(lambda m: ids[m.group(0)], rel)
    for pat, template in _p8_labels():
        rel = pat.sub(lambda m, t=template: t.format(c=m.group("c") or ""), rel)
    return rel.replace("<P8V>", vdir).replace("<P8>", ldir)


@functools.cache
def _p8_ids() -> tuple[dict[str, str], re.Pattern[str] | None]:
    try:
        ids = {str(k): str(v) for k, v in privdata.value("P8", "ids").items()}
    except privdata.PrivateDataError:
        return {}, None
    alt = "|".join(re.escape(k) for k in sorted(ids, key=len, reverse=True))
    return ids, re.compile(alt) if ids else None


def p8_key(p8id: str) -> str:
    """The public key of the series whose P8 copy is named `p8id` (the reverse of `p8_id`), for
    lists built from the copies' file names; a per-country P8 id gives its `p8_label` through
    `[P8.series]` (names-pass-p8codes-2). Other names, and every name without the registry, come
    back unchanged."""
    ids = _p8_ids()[0]
    key = next((k for k, v in ids.items() if v == p8id), None)
    if key is not None:
        return key
    for (label, c), rev in _p8_ids_back().items():
        m = rev.fullmatch(p8id)
        if m:
            return label.replace(c, m.group("c")) if c else label
    return p8id


def p8_id(key: str) -> str:
    """P8's own id of the series with public key `key` (the publisher named and its own code,
    e.g. 'H.15 RIFLGFCY10_N.B', 'BLS CUSR0000SA0'), from the private registry (`[P8.ids]`): the
    file names, folder names and column headers of the retired P8 copies (labels-3). A
    per-country label (`p8_label`) resolves through `[P8.series]` (names-pass-p8codes-2). A key
    without an entry, and every key without the registry, comes back unchanged."""
    ids = _p8_ids()[0]
    if key in ids:
        return ids[key]
    for pat, template in _p8_labels():
        m = pat.fullmatch(key)
        if m:
            return template.format(c=m.group("c") or "")
    return key


# Public keys of open publishers' per-country series held as P8 copies (`p8_series`; P8's own
# ids in the private registry, `[P8.series]`).
# Each key names the publisher's own series code (<cc> = the country) and plain words.
BIS_HH_CREDIT = "BIS Q.<cc>.H.A.M.770.A household credit to GDP (P8 copy)"
BIS_CORP_CREDIT = "BIS Q.<cc>.N.A.M.770.A non-financial corporate credit to GDP (P8 copy)"
BIS_REAL_PROPERTY = "BIS Q.<cc>.R.628 real residential property prices (P8 copy)"
UNEMP_HARMONISED = "publisher A MEI LRHUTTTT harmonised unemployment rate, monthly (P8 copy)"
UNEMP_REGISTERED = "publisher A MEI LMUNRRTT registered unemployment rate, monthly (P8 copy)"
IE_GDP = "Eurostat namq_10_gdp Q.CP_MNAC.NSA.B1GQ.IE Ireland GDP (P8 copy)"
# names-pass-p8codes-2: the long-run macro builders' publisher A (MEI subject codes; <cc> = the
# two-letter country, <ccc> = the three-letter one) and publisher B (legacy IFS indicator codes,
# PCPS commodity codes) series held as P8 copies (data-long-3, data-long-4, bond-resource-1).
PUBA_LONG = "publisher A MEI IRLTLT01 <cc> 10-year government bond yield (P8 copy)"
PUBA_3M = "publisher A MEI IR3TIB01 <cc> 3-month interbank rate (P8 copy)"
PUBA_CALL = "publisher A MEI IRSTCI01 <cc> call money rate (P8 copy)"
PUBA_SHARES = "publisher A MEI SPASTT01 <cc> share price index (P8 copy)"
PUBA_CPI_M = "publisher A MEI CPALTT01 <ccc> CPI all items, monthly (P8 copy)"
PUBA_CPI_Q = "publisher A MEI CPALTT01 <ccc> CPI all items, quarterly (P8 copy)"
PUBB_DISCOUNT = "publisher B IFS FID_PA <cc> discount rate (P8 copy)"
PUBB_TBILL = "publisher B IFS FITB_PA <cc> Treasury bill rate (P8 copy)"
PUBB_OIL = "publisher B PCPS POILWTI WTI crude oil price, US dollars (P8 copy)"
PUBB_COPPER = "publisher B PCPS PCOPP copper price, US dollars (P8 copy)"
PUBB_WHEAT = "publisher B PCPS PWHEAMT wheat price, US dollars (P8 copy)"
PUBB_MAIZE = "publisher B PCPS PMAIZMT maize price, US dollars (P8 copy)"
PUBB_NATGAS = "publisher B PCPS PNGASUS US natural gas price, US dollars (P8 copy)"
_PLACES = {"<ccc>": "[A-Z]{3}", "<cc>": "[A-Z]{2}"}


def p8_label(key: str, c: str = "") -> str:
    """The public label of the series with key `key` for country `c`: the key with its country
    placeholder (`<cc>` or `<ccc>`) filled in, e.g. 'publisher A MEI IR3TIB01 JP 3-month interbank
    rate (P8 copy)'. Pure (no registry): code and results carry the label; `p8_id`, `p8path` and
    `p8_key` map it to and from P8's own id through `[P8.series]`."""
    for ph in _PLACES:
        if ph in key:
            return key.replace(ph, c)
    return key


def p8_label_country(key: str, label: str) -> str | None:
    """The country code that `p8_label(key, c)` filled in to give `label`, or None if `label` is
    not one of the key's labels."""
    for ph, rx in _PLACES.items():
        if ph in key:
            a, b = key.split(ph, 1)
            m = re.fullmatch(re.escape(a) + f"({rx})" + re.escape(b), label)
            return m.group(1) if m else None
    return "" if label == key else None


@functools.cache
def _p8_labels() -> tuple[tuple[re.Pattern[str], str], ...]:
    """(label pattern, P8 id template) for every `[P8.series]` key whose country placeholder
    matches its template's `{c}` (keys without either too); empty without the registry."""
    try:
        series = _p8_series()
    except privdata.PrivateDataError:
        return ()
    out = []
    for key, template in series.items():
        ph = next((p for p in _PLACES if p in key), None)
        if (ph is None) != ("{c}" not in template):
            continue
        if ph is None:
            out.append((re.compile(re.escape(key) + "(?P<c>)"), template))
        else:
            a, b = key.split(ph, 1)
            rx = re.escape(a) + f"(?P<c>{_PLACES[ph]})" + re.escape(b)
            out.append((re.compile(rx), template))
    return tuple(out)


@functools.cache
def _p8_ids_back() -> dict[tuple[str, str], re.Pattern[str]]:
    """(key, its placeholder or "") -> the pattern of P8's ids of that key, for `p8_key`."""
    try:
        series = _p8_series()
    except privdata.PrivateDataError:
        return {}
    out = {}
    for key, template in series.items():
        ph = next((p for p in _PLACES if p in key), "")
        if (ph == "") != ("{c}" not in template):
            continue
        a, _, b = template.partition("{c}")
        rx = re.escape(a) + (f"(?P<c>{_PLACES[ph]})" if ph else "(?P<c>)") + re.escape(b)
        out[(key, ph)] = re.compile(rx)
    return out


def p8_series(key: str, c: str = "") -> str:
    """P8's own id of the per-country series with public key `key` (the publisher's own code
    and plain words, e.g. 'BIS Q.<cc>.H.A.M.770.A household credit to GDP (P8 copy)') for
    two-letter country code `c`, from the private registry (`[P8.series]`, a template with a
    `{c}` field): the file names and column headers of the retired P8 copies
    (names-pass-p8codes-1; P8's own series codes count as names, so public text and code use
    the key). Only readers of the P8 copies call it (a reproduction needs the registry), so a
    missing registry or key raises `PrivateDataError` naming what is missing: a reproduction
    never globs the wrong files."""
    series = _p8_series()
    if key not in series:
        raise privdata.PrivateDataError(f"{privdata.REGISTRY} [P8.series] has no key {key!r}")
    return series[key].format(c=c)


@functools.cache
def _p8_series() -> dict[str, str]:
    try:
        table = privdata.section("P8")
    except privdata.PrivateDataError as e:
        raise privdata.PrivateDataError(
            f"P8 series ids need the private registry ({e}); a re-run of a P8-origin gate is a "
            "reproduction on the machine that holds the registry"
        ) from e
    return {str(k): str(v) for k, v in table.get("series", {}).items()}


# ---------------------------------------------------------------- P8 read gate (p8-slip-2)
# p8-exit-1 (DECISIONS 2026-12-08) quarantined the P8-origin files; p8-slip-2 (DECISIONS
# 2026-12-09) puts the rule in code. A gate's RECORDED results (t, counts, pass or fail) may be
# used freely; raw P8-origin files, and designs, panels and cached draws built from them, may only
# be read to re-run that gate and check its recorded number. Every reader of such a path calls
# `p8_guard(path, gate)`, which raises unless the environment variable `P8_REPRODUCE_ENV` names
# the gate being re-run (comma- or space-separated gate ids, e.g. "W53" or "W54,W55").
P8_REPRODUCE_ENV = "GRIMSTRADE_P8_REPRODUCE"
# Gates whose designs were rebuilt from P8-origin files (W50 patent grants; W53-W55 BIS series via
# P8): every cached file named after one of them (`W53-J-003.npz`, `A-W50.npz`, `W55-PS-010.npz`,
# `W53-F0.npz`, ...) is a draw or design built from P8 data.
P8_GATES = ("W50", "W53", "W54", "W55")
# The bond family whose yields or short rates are P8 copies (p8-slip-3, CoS ruling 2026-12-09
# 13:59 UTC): their cached null and power draws (tally-3 / tally-6 `W63-J*`, tally-5 `A-W63`,
# tally-bond-indep-1 `W70-J2-*`, panel-snull-2 `W63-S`, w63-si-1 `W63-t`, gate-power-2's
# `W63-*`, ...) were built from P8 data and are reproduction-only from 2026-12-09 08:55 UTC.
P8_BOND_GATES = ("W63", "W66", "W70", "W76", "W78", "R76")
_P8_DERIVED = re.compile(
    r"^(?:A-|dose-)?(" + "|".join((*P8_GATES, *P8_BOND_GATES)) + r")(?:[-_.]|$)"
)
# Gates whose own dose and design hold no P8 value, so their own per-gate caches pass; refused are
# only the caches built WITH P8 data or by a run that read P8 copies after p8-exit-1:
# - W56 (p8-slip-2, CoS ruling 2026-12-09 13:27 UTC; evidence in research/p8-slip-2.md): its joint
#   draws with W53-W55 (tally-2 `W56-J*`, tally-joint-1 `W56-J3*`, whose calendar and fill come
#   from the P8-built designs), tally-5's `A-W56` (built on those joint batches), and
#   gate-power-2's W56 draws (captured by running house-value-1 with its P8 control reads).
# - W74 (p8-slip-3): its t path reads no P8 value (bond-resource-1, #544), and tally-5's own
#   draws (2026-12-07, before #406) pass; gate-power-2's W74 draws were captured on 2026-12-08 by
#   running affine-tp-1's code, which then loaded the P8 bond yields (`inflmemxc1.load`) after
#   p8-exit-1, so they are refused as W56's are.
# - gate-power-cure-1 (after gate-power-custody #550; lead's rulings 2026-12-09): gate-power-2's
#   draws and designs (files under `gate-power-2/` named after the gate; `gatepower2.load` checks
#   `gate-power-2/<gid>` before the cache) are refused for
#   - GP2_UNTOUCHED_P8_RUN: rows untouched by the audit (their own inputs hold no P8 value), whose
#     capture run also read P8 copies (W58, W108 after the row's fits; W91, W95, W98, W99, W100,
#     W101 before them: an earlier gate's inputs, W96's or W102's BEA series, the H.8 as-known
#     vintages of a shown cell). Their recorded power figures stand; only the cached draws are
#     refused. W59 added by p8-gap-3 (hook-replay-1's finding): wide-34's run read W55's P8
#     vintages for a shown correlation before W59's fits; W59 rebuilt alone with every P8 open
#     blocked reproduces its true-fit t (research/p8-gap-3.md).
#   - GP2_HELD: every row gate-power-custody holds (P8 on the row's own path; W63, W66, W78 are
#     refused everywhere already as bond gates). W82 among them: its open copy does not reproduce
#     its t (gate-power-cure-1). W96 (held-rows-rebuild-3), W97 and W102 (held-rows-cure-4) were
#     cured on open copies; their open-copy draws live in those lanes' own cache folders, and the
#     P8-built gate-power-2 files stay refused.
#   Their other caches (tally lanes, panel-power-1, ...) pass.
GP2_UNTOUCHED_P8_RUN = ("W58", "W59", "W91", "W95", "W98", "W99", "W100", "W101", "W108")
GP2_HELD = ("W48", "W51", "W73", "R73", "W82", "W83", "W90", "W96", "W97", "W102", "R99")
_P8_BUILT_FILE: dict[str, re.Pattern[str] | None] = {
    "W56": re.compile(r"^(?:A-W56\.|W56-J)"),
    "W74": None,
    **dict.fromkeys((*GP2_UNTOUCHED_P8_RUN, *GP2_HELD)),
}
_P8_BUILT_DIRS = {g: ("gate-power-2",) for g in _P8_BUILT_FILE}
_P8_BUILT_GATE = re.compile(r"^(?:A-)?(" + "|".join(_P8_BUILT_FILE) + r")(?:[-_.]|$)")
# Readers of raw P8 copies that serve more than one gate, or none (p8-slip-3: closes the gap where
# such a reader passed on ANY gate id, e.g. W99). Each reader names the gates whose recorded
# inputs it serves; `p8_guard(path, reader=...)` passes only when the flag names one of them. The
# sets come from the callers on main (code search, 2026-12-09); an empty set means the reader
# serves no gate (a data check, a backtest), so its P8 copies cannot be read at all. A
# reproduction refused here for a gate that truly reads through the reader adds the gate in a
# reviewed PR.
P8_READERS: dict[str, frozenset[str]] = {
    # inflmemxc1.load: ten-year yields and short rates of the bond family (W74 until #544)
    "long_x_build": frozenset((*P8_BOND_GATES, "W74")),
    # macro records: wide-55's and dose-rebuild-1's W90 (real 10-year yield); W91, panic-words-1
    # (W34) and news-pessimism-day-1 (W123) import macro but read no P8 value through it
    "macro": frozenset(("W90",)),
    # copies not re-sourced: wide-35 (W60, W61), wide-58 (W96), wide-59 (W97, W98), wide-60 (W99,
    # W100); h8-cell-1 and dose-rebuild-1 (W100)
    "p8sub": frozenset(("W60", "W61", "W96", "W97", "W98", "W99", "W100")),
    # W33's margin series and R32's yields and food prices (W32 reads only climdiv)
    "parkedgates1": frozenset(("R32", "W33")),
    "wide45": frozenset(("W73", "R73")),
    "wide51": frozenset(("W82", "W83")),
    "wide53": frozenset(("R87",)),  # the R87 replication's ten-year yield (W86, W87 read none)
    # W96's wages and PCE (W95 reads none); since held-rows-rebuild-3 wide58 reads BEA's tables and
    # only that lane's flagged reproduction (heldrebuild3.p8_design) reads the P8 copies
    "wide58": frozenset(("W96",)),
    "wide60": frozenset(("W99", "W100")),
    # W102's investment and stock: since held-rows-cure-4 wide61 reads BEA's release-archive files
    # for them, and only flagged reproductions (heldrebuild3.p8_design) read the P8 copies
    "wide61": frozenset(("W101", "W102")),
    # serve no gate: data-long-4 checks, a replication outside the gates, backtests, descriptive
    "long_macro_build": frozenset(),
    "usd1": frozenset(),
    "invest1": frozenset(),
    "jstcreditsmooth1": frozenset(),
    "smoothscreen1_run": frozenset(),
}
# Gates whose own readers read raw P8 copies under their own id (`p8_guard(path, "W53")`); kept
# in step with the call sites by tests/test_p8audit.py.
P8_DIRECT_GATES = frozenset(
    ("R36", "R99", "W48", "W50", "W51", "W53", "W54", "W55", "W58", "W80", "W81", "W100", "W108")
)


def p8_allowed(why: str) -> frozenset[str]:
    """The gate ids a reproduction flag may name to read a P8-origin path of kind `why` (what
    `p8_origin` returned): the gate itself for a draw or design built from P8 data; for raw P8
    copies, every gate that reads them through a guarded reader (`P8_DIRECT_GATES` and every
    `P8_READERS` set). The open-audit hook (p8audit.py, p8-audit-ci) sees only the path, not the
    reader, so it allows this union; `p8_guard` at the reader stays the narrow check."""
    if why != "raw":
        return frozenset((why,))
    return P8_DIRECT_GATES.union(*P8_READERS.values())


class P8QuarantineError(RuntimeError):
    """A P8-origin file (or a draw or design built from one) was read outside a reproduction."""


@functools.cache
def _p8_dir_names() -> tuple[str, ...]:
    names = ["<P8>", "<P8V>"]
    for key in ("dir", "vintage_dir"):
        with contextlib.suppress(privdata.PrivateDataError):
            names.append(privdata.text("P8", key))
    return tuple(names)


def p8_origin(path: str | Path) -> str | None:
    """Why `path` is P8-origin: "raw" (a folder or file of P8 copies), the gate id whose draws or
    design it holds (a cached file named after one of `P8_GATES` or `P8_BOND_GATES`, or one of
    W56's or W74's P8-built caches), or None."""
    parts = Path(path).parts
    names = _p8_dir_names()
    if any(p == n or p.startswith(n + "-") for p in parts for n in names):
        return "raw"
    if not parts:
        return None
    m = _P8_DERIVED.match(parts[-1])
    if m:
        return m.group(1)
    b = _P8_BUILT_GATE.match(parts[-1])
    if b:
        g = b.group(1)
        pat = _P8_BUILT_FILE[g]
        if (pat is not None and pat.match(parts[-1])) or any(d in parts for d in _P8_BUILT_DIRS[g]):
            return g
    return None


def p8_reproduce() -> frozenset[str]:
    """The gate ids named in `GRIMSTRADE_P8_REPRODUCE` (empty when unset)."""
    raw = os.environ.get(P8_REPRODUCE_ENV, "")
    return frozenset(t for t in re.split(r"[,\s]+", raw.strip()) if t)


def p8_guard(path: str | Path, gate: str | None = None, reader: str | None = None) -> Path:
    """Return `path` unchanged (as a Path) if it is not P8-origin. Otherwise raise
    `P8QuarantineError` unless `GRIMSTRADE_P8_REPRODUCE` names the gate being re-run: `gate`
    (the reader's own gate), else the gate a derived file is named after, else (raw P8 copies read
    by a reader that serves several gates or none) one of the gates in `P8_READERS[reader]`. A raw
    P8 read with neither `gate` nor `reader` is always refused (p8-slip-3)."""
    if reader is not None and reader not in P8_READERS:
        raise ValueError(f"p8_guard: unknown reader {reader!r}; add it to snaps.P8_READERS")
    why = p8_origin(path)
    if why is None:
        return Path(path)
    named = p8_reproduce()
    if gate is not None or why != "raw":
        want = gate or why
        if want in named:
            return Path(path)
        need = f"name {want}"
    else:
        serves = P8_READERS.get(reader or "", frozenset())
        if named & serves:
            return Path(path)
        need = (
            "name one of the gates this reader serves: " + ", ".join(sorted(serves))
            if serves
            else "(nothing: this reader serves no gate, so the copies are not read)"
        )
    raise P8QuarantineError(
        f"P8-origin input ({'raw P8 copies' if why == 'raw' else 'built from ' + why}) is "
        f"quarantined (p8-exit-1, p8-slip-2): read only to re-run a gate and check its recorded "
        f"number; set {P8_REPRODUCE_ENV} to {need}. Recorded results may be used freely."
    )


# ------------------------------------------------ P0 reproduction flag (restricted-audit-2)
# P0 (CoS ruling 2026-12-08 17:02 UTC; research/p0-held-copy-1.md): the old price host's bars and
# every raw response ever fetched from it are held, frozen and REPRODUCTION ONLY (re-run and
# verify past gates; never a new test, gate, feature or re-score). The open audit
# (research/lib/p8audit.py) refuses every open or listing of a P0 path unless `P0_REPRODUCE_ENV`
# names a record allowed to re-run on it (`p0_allowed`).
P0_REPRODUCE_ENV = "GRIMSTRADE_P0_REPRODUCE"
# The records that may re-run on the held copy: every gate and replication RUN before the ruling
# (main at commit d25102a9, 2026-12-08 17:02 UTC; derivation in research/restricted-audit-2.md,
# "Who may name what"): W1-W111 without the unused ids W42, W52, W67, W92 and W94, and the ten
# replications that ran (R32 ... R111; R44, R46-R51, R54-R63, R65, R66, R68, R69, R71, R72, R86-R90
# and R93 never ran). The hook cannot tell which of them read P0 (no gate -> file map): a gate whose
# driver reads no P0 bar simply never opens one. Frozen: a gate numbered later may not read P0.
P0_UNUSED = frozenset(("W42", "W52", "W67", "W92", "W94"))
P0_RECORDS = frozenset(
    {f"W{i}" for i in range(1, 112)} - P0_UNUSED
    | {"R32", "R36", "R45", "R53", "R64", "R73", "R76", "R99", "R106", "R111"}
)
# Lanes whose train tries read the held versions without a gate id (p0-held-copy-1, "Which past
# gates used which version"): ideas-1 (version B), the eu-* lanes, diversifier-1, breadth-book-1.
# Pre-ruling train lanes that read version A through the harness are not listed: their tries are
# not gates, so re-running them is no reproduction of a recorded gate number.
P0_LANES = frozenset(
    ("ideas-1", "diversifier-1", "breadth-book-1", *(f"eu-{i}" for i in range(1, 9)))
)
# Runner-written P0 copies (CoS ruling 2026-12-09 23:25 UTC: ETF and index bars written by the
# daily runner or copied from paper-trail; the runner only ever ran on the old price host): only
# replaying or reconciling a recorded run to check its recorded output may read them, and the flag
# names the lane or test doing that. These are the lanes that made the copies on disk.
P0_RUNNER_RECORDS = frozenset(("reconcile-reuse-1", "runner-faults-2", "review-444", "data-exit-2"))
P0_KINDS = ("held", "runner")


def p0_allowed(name: str, kind: str = "held") -> bool:
    """Whether the reproduction flag may name `name` to read a P0 path of `kind`: "held" (the held
    copy, the in-place folders, old lane copies) opens for `P0_RECORDS` and `P0_LANES`; "runner"
    (runner-written copies: bars, rates and revisions of a trail copy, the ETF hours and their
    archives) opens for `P0_RUNNER_RECORDS` only. A name opens every path of its kind: the flag is
    not bound to one gate's files or one held version (the records give no gate -> file map)."""
    if kind == "runner":
        return name in P0_RUNNER_RECORDS
    return name in P0_RECORDS or name in P0_LANES


def p0_reproduce() -> frozenset[str]:
    """The records named in `GRIMSTRADE_P0_REPRODUCE` (empty when unset)."""
    raw = os.environ.get(P0_REPRODUCE_ENV, "")
    return frozenset(t for t in re.split(r"[,\s]+", raw.strip()) if t)


# ----------------------------------------------- P10 reproduction flag (restricted-audit-2)
# P10 (CoS ruling 2026-12-09 23:20 UTC): held, frozen, REPRODUCTION ONLY, as P0: its files and
# anything built from them may be read only to re-run a recorded gate or lane and check its recorded
# number; no new test, feature or reading; never re-fetched. The open audit refuses every open or
# listing of a P10 path unless `P10_REPRODUCE_ENV` names one of `P10_RECORDS`: the gates and lanes
# whose code read P10 files before the ruling (derivation in research/restricted-audit-2.md).
P10_REPRODUCE_ENV = "GRIMSTRADE_P10_REPRODUCE"
P10_RECORDS = frozenset(
    (
        *("W86", "W87", "W88", "W93"),  # wide-53, wide-54, wide-57
        *("info-1", "micro-1-screen", "slow-1-screen", "volume-1-screen", "usd-1"),
        *("insure-3", "insure-4", "calm-drag-1", "gap-2002-1", "asset-ledger-1"),
        *("iv-call-1", "step-dose-1", "survey-6", "smooth-screen-1"),
    )
)


def p10_allowed(name: str) -> bool:
    """Whether the reproduction flag may name `name` to read a P10 path (any of them: not bound to
    one record's files)."""
    return name in P10_RECORDS


DATED = re.compile(r"\d{4}-\d{2}-\d{2}")

# Pinned snapshots, relative to the cache root. Lanes whose records cite a fixed fetch read these
# folders on purpose (not the latest one), so a rerun reproduces the recorded numbers. Name every
# pinned folder here, once; `tests/test_cache_picks.py` fails on a hard-coded copy elsewhere.
YAHOO_1D_PIN = "yahoo-1d/2026-11-12"
FRENCH_PIN = "french/2026-11-12"  # Ken French's factor and industry files
FRENCH_WIDE49_PIN = "french/2026-12-07"  # factor files fetched by wide-49, read by wide-50
SHILLER_PIN = "shiller/2026-11-12"  # Shiller's ie_data.xls
FEAR_GREED_PIN = "fear-greed/2026-11-12"  # fear and greed index history
PHILLY_RTDSM_PIN = "philly-rtdsm/2026-11-12"  # Philadelphia Fed real-time data set
# gate-power-cure-1: RTDS unemployment-rate vintages (rucQvMd.xlsx, quarterly vintages); the
# 2026-11-12 folder's ruc_qvmd.xlsx is a 404 page
GPCURE1_RTDS_UR_PIN = "gate-power-cure-1/phil/2026-12-09"
# data-wide-3 (research/data-wide-3.md): keyless academic data libraries, fetched 2026-12-08
DW3_OSAP_PIN = "data-wide-3/osap/2026-12-08"  # Open Source Asset Pricing, release 2026.10
DW3_JKP_PIN = "data-wide-3/jkp/2026-12-08"  # Jensen-Kelly-Pedersen global factor returns
DW3_AQR_PIN = "data-wide-3/aqr/2026-12-08"  # AQR data library sets not cached before
DW3_GLOBALQ_PIN = "data-wide-3/globalq/2026-12-08"  # Hou-Xue-Zhang q5 factors
DW3_BSV_PIN = "data-wide-3/bsv/2026-12-08"  # Baltussen et al. factor premiums 1800-2016
DW3_FED_PIN = "data-wide-3/fed/2026-12-08"  # Fed Board: Kim-Wright, TIPS curve, FOMC calendar pages
DW3_PHILLY_PIN = "data-wide-3/philly/2026-12-08"  # Philadelphia Fed Livingston survey
DW3_NYFED_PIN = "data-wide-3/nyfed/2026-12-08"  # NY Fed Survey of Consumer Expectations
DW3_SFFED_PIN = "data-wide-3/sffed/2026-12-08"  # SF Fed news sentiment, policy surprises, USMPD
DW3_EPU_PIN = "data-wide-3/epu/2026-12-08"  # Baker-Bloom-Davis EPU and EMV
DW3_ECB_PIN = "data-wide-3/ecb/2026-12-08"  # ECB speeches, EA-MPD
DW3_CFTC_PIN = "data-wide-3/cftc/2026-12-08"  # CFTC disaggregated COT, futures only
DW3_MOF_PIN = "data-wide-3/mof/2026-12-08"  # Japan MOF weekly portfolio flows
DW3_BIS_PIN = "data-wide-3/bis/2026-12-08"  # BIS credit, debt service, credit gap, global liquidity
P8R2_BIS_PIN = "p8-resource-2/bis/2026-12-09"  # BIS property prices (WS_SPP); one vintage
# Other shared top-level folders pinned by date (eng-pins-2).
PHILLY_SPF_PIN = "philly-spf/2026-11-19"  # Survey of Professional Forecasters (Dispersion_1.xlsx)
FED_H41_PIN = "fed-ddp/h41-2026-11-19"  # Fed DDP H.4.1 release (H41.zip)
DATAHUB_GOLD_PIN = "datahub-gold/2026-11-18"  # monthly gold price (monthly.csv)
DAMODARAN_PIN = "damodaran/2026-11-18"  # Damodaran's histretSP.xls
COINMETRICS_PIN = "coinmetrics/full/2026-11-13"  # Coin Metrics community pages (assets/<coin>/)
TREASURY_DTS_PIN = "treasury/dts-2026-11-18"  # Daily Treasury Statement pages
TREASURY_CURVE_PIN = "treasury/2026-11-12"  # daily par yield curve, one CSV a year
ECB_PIN = "ecb-2026-11-18"  # ECB yield-curve files read by eu-8
P8_UST10Y_PIN = p8path(
    "<P8>/api/latest/H.15 RIFLGFCY10_N.B/2026-11-13.json"
)  # one P8 file read as pinned (wide-53)
FRENCH_GSY_PIN = "french-gsy/2026-11-18"  # extra daily French files fetched by gsy
# A lane's own dated folder is named once in that lane's module. When other lanes read it too, it
# gets a pin here (eng-pins-2); the writer (fetch script) may still spell the date itself.
DATA_LONG3_P8V_PIN = p8path("data-long-3/<P8V>/2025-11-10")  # P8 vintage 2025-11-10
DATA_LONG3_YAHOO_PIN = "data-long-3/yahoo/2026-11-24"
DATA_LONG4_P8V_PIN = p8path("data-long-4/<P8V>/2025-11-10")  # P8 vintage 2025-11-10
DATA_LONG4_FRENCH_PIN = "data-long-4/french/2026-11-24"  # French international country files
DATA_WIDE1_USGS_PIN = "data-wide-1/usgs/2026-11-19"
CORP_CREDIT_P8V_PIN = p8path("corp-credit-1/<P8V>/2026-12-02")  # W54's P8 vintage files
INSURE2_RAW_PIN = "insure-2/raw-2026-11-18"  # insure-2's raw Yahoo and French files
HOUSE_PRICE_P8V_PIN = p8path("house-price-1/<P8V>/2026-12-02")  # W55's P8 vintage files
HH_CREDIT_P8_PIN = p8path("hh-credit-1/<P8>/2026-12-02")  # BIS household credit via P8
PARKED_GATES_CLIMDIV_PIN = "parked-gates-1/climdiv/2026-11-25"  # nClimDiv PDSI file
# Hand downloads by the CoS browser agent (sites that refuse scripts), one folder per source.
BOND_RES1_FINMARK_PIN = "manual-2026-12-09/oecd-finmark"  # publisher A (OECD) rates, by hand
PARKED_GATES_P8_PIN = p8path("parked-gates-1/<P8>/2026-11-25")  # P8 copies (retired, p8-exit-1)


# Private datasets (owner rule 2026-12-08): their pinned folders and file names are not named here
# but in the private registry `<private_dir>/datasets.toml` (`grimstrade.privdata`), by id.


def p1_file(key: str) -> str:
    """A held P1 file of the 2026-11-25 snapshot, relative to the cache root: `bonds_zip` (the
    clean all-securities file; member `bonds_member`), `nyse_index` (NYSE 1815-1925 price-weighted
    index), `spse_index` (St Petersburg / NYSE 1865-1917 comparison)."""
    return privdata.text("P1", key)


def p15_manual_dir() -> str:
    """Hand download of publisher D (P15) by the CoS browser agent (US railroad stock price index,
    raw (P15 a), US long-term government bond yield (P15 m)), relative to
    the cache root (`[P15] manual_dir`)."""
    return privdata.text("P15", "manual_dir")


# Public labels of P10's indices (names in the private registry, `[P10] names`; labels-2).
IV_INDEX = "US equity implied-volatility index (P10 a)"
VOLVOL_INDEX = "implied-volatility-of-volatility index (P10 b)"
IV3M_INDEX = "three-month implied-volatility index (P10 c)"
IV6M_INDEX = "six-month implied-volatility index (P10 d)"
IV9D_INDEX = "nine-day implied-volatility index (P10 e)"
TAIL_SKEW_INDEX = "tail-skew index (P10 f)"
PROTECTIVE_PUT = "protective-put index (P10 g)"
TAIL_HEDGE = "tail-hedge index (P10 h)"
BUY_WRITE = "buy-write index (P10 i)"
COLLAR = "collar index (P10 j)"
PUT_WRITE = "put-write index (P10 k)"
P10_LABELS = {
    "a": IV_INDEX,
    "b": VOLVOL_INDEX,
    "c": IV3M_INDEX,
    "d": IV6M_INDEX,
    "e": IV9D_INDEX,
    "f": TAIL_SKEW_INDEX,
    "g": PROTECTIVE_PUT,
    "h": TAIL_HEDGE,
    "i": BUY_WRITE,
    "j": COLLAR,
    "k": PUT_WRITE,
}
# Short names of P10's strategy indices in try variant names (`p10-<short>@insure3`, ...).
P10_SHORT = {
    PROTECTIVE_PUT: "protput",
    TAIL_HEDGE: "tailhedge",
    BUY_WRITE: "buywrite",
    COLLAR: "collar",
    PUT_WRITE: "putwrite",
}
# Private publishers' series held as P8 copies (P8 ids in the private registry, `[P8] copies`).
ELECTRICITY = "US electricity output index (P15 n, P8 copy)"
ELECTRICITY_LATER = "US electricity output index, later segment (P15 o, P8 copy)"
CONSUMER_SENTIMENT = "US consumer sentiment survey index (P18, P8 copy)"
PATENT_GRANTS = "utility patent grants (P14, P8 copy)"

_TAG = re.compile(r"\((P\d+)(?: ([a-z]))?(, P8 copy)?\)")


def _tag(label: str) -> tuple[str, str, bool] | None:
    """(id, letter, via P8) of a public label such as 'tail-hedge index (P10 h)', or None."""
    m = _TAG.search(label)
    return (m.group(1), m.group(2) or "", bool(m.group(3))) if m else None


def p10_name(label: str) -> str:
    """P10's own name of the index labelled `label` ('US equity implied-volatility index (P10 a)'),
    from the private registry (`[P10] names`): file names and column headers of the held files.
    A string without a P10 tag (e.g. 'CLOSE') comes back unchanged."""
    t = _tag(label)
    if not t or t[0] != "P10" or t[2]:
        return label
    return str(privdata.value("P10", "names")[t[1]])


def p10_label(name: str) -> str:
    """The public label of P10's own index name `name` (a file stem of a held copy); other names,
    and every name without the private registry, come back unchanged."""
    try:
        names = privdata.value("P10", "names")
    except privdata.PrivateDataError:
        return name
    for letter, own in names.items():
        if own == name:
            return P10_LABELS[letter]
    return name


def p15_file(label: str) -> str:
    """P15's own file id of the series labelled `label` ('... (P15 a)'), from the private
    registry (`[P15] series`). A string without a P15 tag comes back unchanged."""
    t = _tag(label)
    if not t or t[0] != "P15" or t[2]:
        return label
    return str(privdata.value("P15", "series")[t[1]])


def p8_copy(label: str, **fmt: str) -> str:
    """P8's series id of a private publisher's series held as a P8 copy, labelled
    '... (P10 a, P8 copy)', from the private registry (`[P8] copies`, `{c}`-style fields filled
    from `fmt`). A string without a P8-copy tag is a public key of an open publisher's series and
    comes back as `p8_id(label)` (labels-3)."""
    t = _tag(label)
    if not t or not t[2]:
        return p8_id(label)
    key = f"{t[0]} {t[1]}".strip()
    return str(privdata.value("P8", "copies")[key]).format(**fmt)


def _variant_tokens(pids: tuple[str, ...] = ("P10", "P8")) -> dict[str, str]:
    """New token -> its spelling in frozen rows and held caches, from the private registry:
    `[P10] variant_tokens` (labels-2) and `[P8] variant_tokens` (names-ids-4: names built from
    P8's own series codes). A missing table, or no registry, gives no tokens."""
    out: dict[str, str] = {}
    for pid in pids:
        with contextlib.suppress(privdata.PrivateDataError):
            out.update({str(k): str(v) for k, v in privdata.value(pid, "variant_tokens").items()})
    return out


def old_variant(var: str) -> str:
    """A try variant name as the frozen tries rows spell it: labels-2 renamed P10's index names in
    variant names (`protput`, `tailhedge`, ...), names-ids-4 the names built from P8's series
    codes; the old tokens are in the private registry (`_variant_tokens`). Without the registry
    `var` comes back unchanged."""
    for new, old in _variant_tokens().items():
        var = var.replace(new, old)
    return var


def new_variant(var: str) -> str:
    """The reverse of `old_variant` for the P8 tokens only (P10's short old tokens would also hit
    plain words), for names read back from a cache written before names-ids-4 (slow-1's saved
    screen): the public spelling. Without the registry `var` comes back unchanged."""
    for new, old in _variant_tokens(("P8",)).items():
        var = var.replace(old, new)
    return var


# names-ids-5: input names labels-2 renamed from P10's index names (a = the implied-volatility
# index, b = its volatility index), public token -> P10 letter. A cache saved before the rename
# (slow-1's screen) spells these inputs with P10's names in lower case.
P10_INPUT_TOKENS = {"iv": "a", "volvol": "b"}
P10_INPUTS = ("iv", "iv_term", "iv_term6", "volvol_iv")


def _p10_inputs() -> dict[str, str]:
    """Public input name -> its spelling before labels-2 (tokens joined by `_`; P10's names from
    the private registry, `[P10] names`). No registry gives an empty map."""
    try:
        names = privdata.value("P10", "names")
    except privdata.PrivateDataError:
        return {}
    tok = {k: str(names[v]).lower() for k, v in P10_INPUT_TOKENS.items()}
    return {n: "_".join(tok.get(t, t) for t in n.split("_")) for n in P10_INPUTS}


def new_input(name: str) -> str:
    """The public name of an input read back from a cache saved before labels-2 (slow-1's
    screen), matched as a whole name; any other name, and every name without the private
    registry, comes back unchanged."""
    return {old: new for new, old in _p10_inputs().items()}.get(name, name)


def old_input(name: str) -> str:
    """The reverse of `new_input`: the saved spelling of a public input name (keys of slow-1's
    saved rotations); whole names only."""
    return _p10_inputs().get(name, name)


def p10_index(name: str) -> str:
    """Held P10 daily index history labelled `name` ('US equity implied-volatility index (P10 a)',
    ...), relative to the cache root (`[P10] index_dir`, the pinned 2026-11-12 snapshot, and
    `index_file`)."""
    fname = p10_name(name)
    return f"{privdata.text('P10', 'index_dir')}/{privdata.text('P10', 'index_file', name=fname)}"


def p10_ratio(kind: str) -> str:
    """Held P10 put/call ratio history `kind` (total, equity, index), relative to the cache root
    (`[P10] ratio_dir`, the pinned 2026-11-13 snapshot, and `ratio_file`)."""
    return f"{privdata.text('P10', 'ratio_dir')}/{privdata.text('P10', 'ratio_file', kind=kind)}"


def p10_folder() -> str:
    """Sub-folder name of P10 files inside a lane's own raw folder (insure-3, survey-6)."""
    return privdata.text("P10", "lane_folder")


def latest_dated(base: Path, suffix: str = "", need: str | None = None) -> Path:
    """The last-dated entry `YYYY-MM-DD<suffix>` under `base`.

    With `suffix=""` only folders count (and, with `need`, only folders holding that file);
    otherwise only files named `YYYY-MM-DD<suffix>`.
    """
    picks = []
    for p in base.iterdir():
        stem = p.name[: len(p.name) - len(suffix)] if suffix else p.name
        if not (p.name.endswith(suffix) and DATED.fullmatch(stem)):
            continue
        if (p.is_file() if suffix else p.is_dir()) and (need is None or (p / need).exists()):
            picks.append(p)
    if not picks:
        what = f"YYYY-MM-DD{suffix}" + (f"/{need}" if need else "")
        raise FileNotFoundError(f"no dated snapshot {what} under {base}")
    return max(picks, key=lambda p: p.name)
