"""Lane policy-surprise-2, gate W109 `policy-surprise-drift-hf` (card
research/cards/policy-surprise-2.md, pushed before any number).

W105's hypothesis (polsurp1.py) re-tested on a cleaner dose: the USMPD 30-minute statement
surprise (Acosta, Ajello, Bauer, Loria and Miranda-Agrippino 2025; SF Fed's `mps.R` method,
rebuilt on train rows only) instead of the day-0 2-year change. Same outcome (20-year par bond
excess return, days +2 .. +20), sign, statistic and gate as W105. Placebo families carry the
true event's surprise to the placebo day (a 30-minute FOMC surprise does not exist on other
days): S = shifted calendars k = +19 .. +97 odd, R = same-weekday draws whose window misses the
event's own days 0 .. +20.

    uv run python -I research/lib/polsurp2.py dry    # dry run: counts and dose facts, no b or t
    uv run python -I research/lib/polsurp2.py real   # the one real run; writes the results file

Data (cached, nothing downloaded): `snaps.DW3_SFFED_PIN` (USMPD.xlsx, the Bauer-Swanson
surprises, SF Fed's mps.csv), plus W105's inputs read by polsurp1. Licensed-data rule: only
statistics are printed or written; no surprise value leaves this process. No row after
CUT_ROWS is used.
"""

from __future__ import annotations

import csv
import io
import math
import sys
import zipfile
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import datawide2  # noqa: E402
import gatenull6  # noqa: E402
import macro  # noqa: E402
import polsurp1 as p1  # noqa: E402
import snaps  # noqa: E402

RESULTS = HERE.parent / "results" / "policy-surprise-2.md"
CUT_ROWS = date(2025, 11, 9)  # last date of any surprise row used (train cut 2025-11-10)
PCA_COLS = ("MP1", "MP2", "ED2", "ED3", "ED4")  # as mps.R
SHIFTS = tuple(range(19, 98, 2))  # family S: 40 calendars, k = +19 .. +97 odd
OWN_LO, OWN_HI = -21, 19  # family R: drawn day <= day0 - 21 or >= day0 + 19
N_R = 40
SEED_R = 10901
N_PERM = 40
SEED_PERM = 10902
SIGN = -1  # predicted b < 0
EXCEL0 = date(1899, 12, 30)


# --------------------------------------------------------------------------- pure functions


def excel_date(v: object) -> date | None:
    if isinstance(v, int | float) and math.isfinite(v):
        return EXCEL0 + timedelta(days=int(v))
    if isinstance(v, str):
        try:
            return date.fromisoformat(v.strip()[:10])
        except ValueError:
            return None
    return None


def num(v: object) -> float:
    if isinstance(v, int | float):
        return float(v)
    try:
        return float(str(v).strip())
    except ValueError:
        return math.nan


def pc1_scores(m: np.ndarray) -> tuple[np.ndarray, float]:
    """First principal component scores of the columns of m, each standardised (mean 0,
    SD 1 with ddof 1, as R's prcomp(scale = TRUE)); and PC1's share of variance. The sign of
    the scores is arbitrary (the caller's scale regression fixes it)."""
    z = (m - m.mean(axis=0)) / m.std(axis=0, ddof=1)
    _, s, vt = np.linalg.svd(z, full_matrices=False)
    return z @ vt[0], float(s[0] ** 2 / (s**2).sum())


def scaled_surprise(pc: np.ndarray, dy: np.ndarray) -> tuple[np.ndarray, float]:
    """mps.R's normalisation: OLS dy = a + c pc over rows with a finite dy; surprise = c pc.
    Returns (surprise, c). The sign of c makes the surprise move dy one-for-one."""
    ok = np.isfinite(dy)
    x, y = pc[ok], dy[ok]
    c = float(((x - x.mean()) * (y - y.mean())).sum() / ((x - x.mean()) ** 2).sum())
    return c * pc, c


def shifted_pairs(
    pos: Sequence[int], k: int, true_pos: Sequence[int], n: int, near: int
) -> list[tuple[int, int]]:
    """Family S with a carried dose: (placebo day0, event index) for event i moved by k sessions;
    W105's drop rules (within `near` sessions of a true FOMC day0; day -1 or day +W1 not
    loaded)."""
    tp = np.asarray(sorted(true_pos))
    out = []
    for i, p in enumerate(pos):
        q = p + k
        if q - 1 < 0 or q + p1.W1 > n - 1:
            continue
        if np.abs(tp - q).min() <= near:
            continue
        out.append((q, i))
    return out


def weekday_pairs(
    pos: Sequence[int],
    days: Sequence[date],
    true_pos: Sequence[int],
    n_draws: int,
    seed: int,
    near: int = p1.NEAR_R,
) -> tuple[list[list[tuple[int, int]]], int]:
    """Family R with a carried dose: per draw, event i is replaced by a session of the same year
    and weekday (without replacement inside the draw, at least `near` sessions from every true
    FOMC day0, day -1 and day +W1 loaded, as W105) whose window misses the event's own days
    0 .. +W1 (drawn day <= day0 + OWN_LO or >= day0 + OWN_HI). A year short of candidates
    borrows from the nearest year (smallest abs gap, earlier first). Returns (draws of
    (placebo day0, event index), shortfall count)."""
    rng = np.random.default_rng(seed)
    tp = np.asarray(sorted(true_pos))
    n = len(days)
    pool: dict[tuple[int, int], list[int]] = {}
    for j, d in enumerate(days):
        if j - 1 < 0 or j + p1.W1 > n - 1 or np.abs(tp - j).min() < near:
            continue
        pool.setdefault((d.year, d.weekday()), []).append(j)
    years = sorted({y for y, _ in pool})
    draws, short = [], 0
    for _ in range(n_draws):
        left = {key: list(v) for key, v in pool.items()}
        out = []
        for i, p in enumerate(pos):
            y, w = days[p].year, days[p].weekday()
            for yr in sorted(years, key=lambda yr, y=y: (abs(yr - y), yr)):
                cand = [j for j in left.get((yr, w), []) if j <= p + OWN_LO or j >= p + OWN_HI]
                if cand:
                    if yr != y:
                        short += 1
                    pick = cand[int(rng.integers(len(cand)))]
                    left[(yr, w)].remove(pick)
                    out.append((pick, i))
                    break
        draws.append(out)
    return draws, short


def stat_pairs(
    pairs: Sequence[tuple[int, int]],
    x: Sequence[float],
    c: np.ndarray,
    window: tuple[int, int] = (p1.W0, p1.W1),
) -> tuple[float, float, int]:
    """One code path for the true events and every placebo: OLS of the window sum after each
    placebo day0 on the surprise of its event; (b, HC1 t, n)."""
    xs = [x[i] for _, i in pairs]
    ys = [p1.window_sum(c, q, *window) for q, _ in pairs]
    return p1.ols_hc1(ys, xs)


# --------------------------------------------------------------------------- data


def sffed_dir(root: Path | None = None) -> Path:
    return (root or macro.cache_root()) / snaps.DW3_SFFED_PIN


def load_usmpd(root: Path | None = None) -> list[dict[str, object]]:
    """USMPD `Statements` rows dated <= CUT_ROWS: date, unscheduled flag, the PCA columns."""
    rows = datawide2.read_xlsx_rows(sffed_dir(root) / "USMPD.xlsx", "Statements")
    head = [str(h) if h is not None else "" for h in rows[0]]
    ix = {h: i for i, h in enumerate(head)}
    out: list[dict[str, object]] = []
    for r in rows[1:]:
        if not r:
            continue
        d = excel_date(r[ix["Date"]])
        if d is None or d > CUT_ROWS:
            continue
        rec: dict[str, object] = {"date": d, "unsched": num(r[ix["Unscheduled"]]) == 1}
        for col in PCA_COLS:
            j = ix[col]
            rec[col] = num(r[j]) if j < len(r) else math.nan
        out.append(rec)
    return out


def load_bs(root: Path | None = None) -> dict[date, float]:
    """Bauer-Swanson MPS, `FOMC (update 2023)`, scheduled announcements (Unscheduled = 0)."""
    rows = datawide2.read_xlsx_rows(
        sffed_dir(root) / "monetary-policy-surprises-data.xlsx", "FOMC (update 2023)"
    )
    head = [str(h) if h is not None else "" for h in rows[0]]
    ix = {h: i for i, h in enumerate(head)}
    out: dict[date, float] = {}
    for r in rows[1:]:
        if not r or len(r) <= ix["MPS"]:
            continue
        d = excel_date(r[ix["Date"]])
        if d is None or d > CUT_ROWS or num(r[ix["Unscheduled"]]) != 0:
            continue
        v = num(r[ix["MPS"]])
        if math.isfinite(v):
            out[d] = v
    return out


def load_published_stmt(root: Path | None = None) -> dict[date, float]:
    """SF Fed's mps.csv STMT (full-sample estimate), rows <= CUT_ROWS; dose check only."""
    with zipfile.ZipFile(sffed_dir(root) / "monetary-policy-surprises.zip") as z:
        text = z.read("mps.csv").decode()
    out: dict[date, float] = {}
    for r in csv.DictReader(io.StringIO(text)):
        d = date.fromisoformat(r["Date"])
        v = num(r["STMT"])
        if d <= CUT_ROWS and math.isfinite(v):
            out[d] = v
    return out


def load_y1(root: Path | None = None) -> dict[date, float]:
    """Treasury par `1 Yr` close-to-close change (pp) on each session <= polsurp1.LAST."""
    base = (root or macro.cache_root()) / snaps.TREASURY_CURVE_PIN
    rows: dict[date, float] = {}
    for yr in range(p1.FIRST_YEAR, p1.LAST.year + 1):
        with (base / f"yield-curve-{yr}.csv").open() as f:
            for r in csv.DictReader(f):
                m, dd, yy = r["Date"].split("/")
                d = date(int(yy), int(m), int(dd))
                v = p1._num(r.get("1 Yr"))
                if d <= p1.LAST and math.isfinite(v):
                    rows[d] = v
    days = sorted(rows)
    return {d: rows[d] - rows[days[i - 1]] for i, d in enumerate(days) if i > 0}


# --------------------------------------------------------------------------- the design


@dataclass
class Design:
    ds: p1.Design  # W105's design (calendar, cumulated returns, its 253 events)
    events: list[int]  # gate events: W105 events with a scheduled USMPD statement surprise
    x: np.ndarray  # rebuilt surprise per gate event (pp of the one-year yield)
    unmatched: list[date]  # W105 events without a surprise
    n_pca: int
    n_scale: int
    share: float
    coef: float
    published: dict[date, float]


def build(root: Path | None = None) -> Design:
    ds = p1.build(root)
    rows = load_usmpd(root)
    ok = [r for r in rows if all(math.isfinite(float(r[c])) for c in PCA_COLS)]  # type: ignore[arg-type]
    m = np.array([[float(r[c]) for c in PCA_COLS] for r in ok])  # type: ignore[arg-type]
    pc, share = pc1_scores(m)
    y1 = load_y1(root)
    dy = np.array([y1.get(r["date"], math.nan) for r in ok])  # type: ignore[call-overload]
    surp, coef = scaled_surprise(pc, dy)
    sched = {r["date"]: float(s) for r, s in zip(ok, surp, strict=True) if not r["unsched"]}
    events, xs, unmatched = [], [], []
    for p in ds.events:
        d = ds.cv.days[p]
        if d in sched:
            events.append(p)
            xs.append(sched[d])
        else:
            unmatched.append(d)
    return Design(
        ds,
        events,
        np.array(xs),
        unmatched,
        len(ok),
        int(np.isfinite(dy).sum()),
        share,
        coef,
        load_published_stmt(root),
    )


def true_pairs(d: Design) -> list[tuple[int, int]]:
    return [(p, i) for i, p in enumerate(d.events)]


def placebos(d: Design) -> tuple[list[list[tuple[int, int]]], list[list[tuple[int, int]]], int]:
    n = len(d.ds.cv.days)
    fam_s = [shifted_pairs(d.events, k, d.ds.true_pos, n, p1.NEAR_S) for k in SHIFTS]
    fam_r, short = weekday_pairs(d.events, d.ds.cv.days, d.ds.true_pos, N_R, SEED_R)
    return fam_s, fam_r, short


def regime_line(d: Design) -> str:
    dates = [d.ds.cv.days[p] for p in d.events]
    y = [p1.window_sum(d.ds.c20, p, p1.W0, p1.W1) for p in d.events]
    rf = gatenull6.regime_flag(dates, list(d.x), y, SIGN, cut=p1.CUT)
    return gatenull6.dry_run_line("W109", rf, SIGN)


def corr(a: Sequence[float], b: Sequence[float]) -> tuple[float, int]:
    aa, bb = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    ok = np.isfinite(aa) & np.isfinite(bb)
    return float(np.corrcoef(aa[ok], bb[ok])[0, 1]), int(ok.sum())


def dry() -> None:
    d = build()
    ev, days = d.events, d.ds.cv.days
    y = np.array([p1.window_sum(d.ds.c20, p, p1.W0, p1.W1) for p in ev])
    print(f"W105 events {len(d.ds.events)}; matched {len(ev)} {days[ev[0]]} .. {days[ev[-1]]}")
    print("unmatched W105 dates: " + (", ".join(map(str, d.unmatched)) or "none"))
    print(
        f"PCA rows (statements <= {CUT_ROWS}, all of {', '.join(PCA_COLS)} finite) {d.n_pca}; "
        f"PC1 share of variance {d.share:.2f}; scale regression rows {d.n_scale}; "
        f"scale sign {'+' if d.coef > 0 else '-'}"
    )
    print(f"dose SD {np.std(d.x, ddof=1):.4f} pp, acf1 across events {p1.acf1(d.x):+.3f}")
    print(f"events with abs(dose) >= 0.10 pp: {(np.abs(d.x) >= 0.10).sum()}")
    pub = [d.published.get(days[p], math.nan) for p in ev]
    r, n = corr(d.x, pub)
    print(f"corr(rebuilt, published mps.csv STMT) {r:+.3f} over {n} events")
    r, n = corr(d.x, [d.ds.dose2[p] for p in ev])
    print(f"corr(rebuilt, W105 day-0 2-year change) {r:+.3f} over {n} events")
    bs = load_bs()
    r, n = corr(d.x, [bs.get(days[p], math.nan) for p in ev])
    print(f"corr(rebuilt, Bauer-Swanson MPS) {r:+.3f} over {n} events")
    print(f"finite outcome {np.isfinite(y).sum()}; outcome SD {np.nanstd(y, ddof=1):.2f} %")
    fam_s, fam_r, short = placebos(d)
    ns, nr = [len(s) for s in fam_s], [len(s) for s in fam_r]
    print(f"family S events per calendar: min {min(ns)} max {max(ns)}")
    print(f"family R events per draw: min {min(nr)} max {max(nr)}; shortfall {short}")
    print(regime_line(d))


def real() -> None:
    d = build()
    ev, days, ds = d.events, d.ds.cv.days, d.ds
    tp = true_pairs(d)
    b, t, n = stat_pairs(tp, d.x, ds.c20)
    fam_s, fam_r, short = placebos(d)
    ts_s = [stat_pairs(s, d.x, ds.c20)[1] for s in fam_s]
    ts_r = [stat_pairs(s, d.x, ds.c20)[1] for s in fam_r]
    rk_s, rk_r = p1.rank_pred(t, ts_s, SIGN), p1.rank_pred(t, ts_r, SIGN)
    ok = b < 0 and t <= -2 and rk_s <= 2 and rk_r <= 2
    verdict = "PASS (kill-only, unreplicated)" if ok else "FAIL"
    sd = float(np.std(d.x, ddof=1))
    out = [
        "# policy-surprise-2: W109 `policy-surprise-drift-hf`, the real run",
        "",
        "Card `research/cards/policy-surprise-2.md`; written by `research/lib/polsurp2.py real`.",
        "Statistics only (SF Fed data: no surprise value is printed).",
        "",
        f"- Events {n} ({days[ev[0]]} .. {days[ev[-1]]}); dose: USMPD 30-minute statement "
        f"surprise rebuilt on rows <= {CUT_ROWS} (pp of the one-year yield), SD {sd:.4f}, "
        f"acf1 {p1.acf1(d.x):+.3f}.",
        f"- **Gate: 20-year par bond excess return, days +2 .. +20, on the surprise: b {b:+.2f} % "
        f"per pp ({b * sd:+.3f} % per one-SD surprise), HC1 t {t:+.2f} (predicted b < 0).**",
        f"- Family S (40 shifted calendars, k = +19 .. +97 odd, carried dose): rank {rk_s} of 41; "
        + p1.null_text(ts_s),
        f"- Family R (40 same-weekday draws, seed {SEED_R}, carried dose; shortfall {short}): "
        f"rank {rk_r} of 41; " + p1.null_text(ts_r),
        f"- **Verdict: {verdict}.**",
        f"- {regime_line(d)}",
        "",
        "Shift-by-shift t (family S): "
        + ", ".join(f"{k:+d}: {v:+.2f}" for k, v in zip(SHIFTS, ts_s, strict=True)),
        "",
        "## Shown cells (not gating)",
        "",
        "| # | Cell | b (% per pp) | HC1 t | n |",
        "|---|---|---:|---:|---:|",
    ]

    def row(i: str, name: str, r: tuple[float, float, int]) -> None:
        out.append(f"| {i} | {name} | {r[0]:+.2f} | {r[1]:+.2f} | {r[2]} |")

    bs = load_bs()
    bs_ev = [(p, bs[days[p]]) for p in ev if days[p] in bs]
    row(
        "1",
        f"dose: Bauer-Swanson MPS (pp of ED4), events to {days[bs_ev[-1][0]]}",
        stat_pairs([(p, i) for i, (p, _) in enumerate(bs_ev)], [v for _, v in bs_ev], ds.c20),
    )
    row("2", "outcome: 2-year par bond excess return", stat_pairs(tp, d.x, ds.c2))
    row("3", "outcome: 10-year par bond excess return", stat_pairs(tp, d.x, ds.c10))
    tdays, tpx = p1.load_tlt()
    bill_at = {dd: ds.cv.y3m[i] for i, dd in enumerate(days)}
    bills, last = [], math.nan
    for dd in tdays:
        last = bill_at.get(dd, last)
        bills.append(last)
    tr = np.full(len(tdays), np.nan)
    for i in range(1, len(tdays)):
        gap = (tdays[i] - tdays[i - 1]).days
        tr[i] = 100 * (tpx[i] / tpx[i - 1] - 1) - bills[i - 1] * gap / 365
    tidx = {dd: i for i, dd in enumerate(tdays)}
    tc = p1.cumsum0(tr)
    tpairs = [
        (tidx[days[p]], i) for i, p in enumerate(ev) if days[p + 1] >= tdays[0] and days[p] in tidx
    ]
    row(
        "4",
        f"outcome: TLT excess return (cached Yahoo), events from {tdays[tpairs[0][0]]}",
        stat_pairs(tpairs, d.x, tc),
    )
    for name, lo, hi in (
        ("events 1994-2007", date(1994, 1, 1), date(2007, 12, 31)),
        ("events 2008-2025", date(2008, 1, 1), p1.LAST),
        ("events 2019-2025", date(2019, 1, 1), p1.LAST),
    ):
        row("5", name, stat_pairs([q for q in tp if lo <= days[q[0]] <= hi], d.x, ds.c20))
    big = set(sorted(range(len(ev)), key=lambda i: -abs(d.x[i]))[:5])
    row(
        "6",
        "without the 5 largest abs(dose)",
        stat_pairs([q for q in tp if q[1] not in big], d.x, ds.c20),
    )
    row("7", "window +2 .. +10", stat_pairs(tp, d.x, ds.c20, window=(2, 10)))
    row(
        "8",
        "day-0 reaction: 20-year bond excess return on day 0",
        stat_pairs(tp, d.x, ds.c20, window=(0, 0)),
    )
    rng = np.random.default_rng(SEED_PERM)
    ts_p = [stat_pairs(tp, d.x[rng.permutation(len(ev))], ds.c20)[1] for _ in range(N_PERM)]
    out += [
        "",
        f"Cell 9, permutation null (40 permutations of the surprise across the events, seed "
        f"{SEED_PERM}): rank {p1.rank_pred(t, ts_p, SIGN)} of 41; " + p1.null_text(ts_p),
        "",
        "Largest abs(dose) events (dropped in cell 6): "
        + ", ".join(str(days[ev[i]]) for i in sorted(big)),
    ]
    text = "\n".join(out) + "\n"
    RESULTS.write_text(text)
    print(text)


def _main(argv: Mapping[int, str] | Sequence[str]) -> None:
    cmd = argv[1] if len(argv) > 1 else "dry"
    {"dry": dry, "real": real}[cmd]()


if __name__ == "__main__":
    _main(sys.argv)
