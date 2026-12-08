"""Lane gate-null-6 (card research/cards/gate-null-6.md, pushed before any number).

Part A: how often does a crisis-dominated weekly dose (a few large spikes, lag-1 acf 0.5-0.8)
give a W58-like lean in the earlier-dose ("shifted") null under no true effect, and how often
does the current rank rule falsely pass such a dose? Synthetic doses against W58's real TLT
outcome rows (the outcome keeps its own regimes and crises at their dates).

Part B: a cheap regime-shift diagnostic (the dose's and the outcome's post-2008 mean shifts;
flag a gate whose predicted sign agrees with the favoured sign), run over the single-series
gates as a descriptive table.

Since #360 (lane eng-dryline-1): `pre_window_check` and `dry_run_line(..., pre=...)` add
regime-null-1's pre-window sentence (dose gap before the window, window-rotation median t beside
the shifted median). Descriptive only, never part of a verdict.

Since lane eng-stepflag-1: `regime_step_check` and `dry_run_line(..., step=...)` apply rule (b)
of DECISIONS.md 2026-12-08 (regime-step kill, kill-only, gate cards committed after that entry):
scope, STEP, FLAG, the dose's break date and the verdict, on regime-null-4's own functions.

    uv run python -I research/lib/gatenull6.py calib   # dose-only calibration (no outcome)
    uv run python -I research/lib/gatenull6.py real    # reproduce W58 with the fast statistic
    uv run python -I research/lib/gatenull6.py sim1 <cell> <outdir>  # one Part A cell
    uv run python -I research/lib/gatenull6.py simreport <outdir>     # Part A tables
    uv run python -I research/lib/gatenull6.py flags   # Part B

Output: research/results/gate-null-6-*.md. Needs GRIMSTRADE_DATA (the local cache) and the
research price cache for everything but the pure functions (tested in tests/test_gatenull6.py).
"""

from __future__ import annotations

import math
import sys
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from gatenull4 import nw_t_cols, rank_pred  # noqa: E402

RESULTS = HERE.parent / "results"
SHIFTS = tuple(range(27, 106, 2))  # W58's 40 earlier-dose calendars, weeks
N_SURR = 40
WINDOW = 52
TAU = 8.0
CUT = date(2009, 1, 1)
LEAN_N = 5  # W58: five of 40 shifted t at or below -2
LEAN_MED = 0.30  # W58's shifted median -0.30
PIN = date(2008, 9, 24)  # cell P: episode 1 starts here


# ------------------------------------------------------------------ Part B: the diagnostic


@dataclass
class RegimeFlag:
    n_pre: int
    n_post: int
    delta_x: float
    delta_y: float
    r_break: float
    favoured: int  # sign of b the two regime means alone favour (0 if undefined)
    flag: bool | None  # None: n/a (fewer than min_side rows on a side)


def regime_flag(
    dates: Sequence[date],
    dose: Sequence[float],
    y: Sequence[float],
    sign: int,
    cut: date = CUT,
    min_side: int = 24,
    dx_min: float = 0.25,
    dy_min: float = 0.10,
) -> RegimeFlag:
    """The card's diagnostic. Delta = (mean on rows >= cut minus mean before) / SD on the rows,
    for the dose (Delta_x) and the outcome (Delta_y); r_break = p (1 - p) Delta_x Delta_y with p
    the share of rows >= cut; favoured sign = sign(Delta_x Delta_y). FLAG when the favoured
    sign equals the predicted `sign`, |Delta_x| >= dx_min and |Delta_y| >= dy_min."""
    x = np.asarray(dose, dtype=float)
    yy = np.asarray(y, dtype=float)
    ok = ~(np.isnan(x) | np.isnan(yy))
    post = np.array([d >= cut for d in dates])[ok]
    x, yy = x[ok], yy[ok]
    n_post = int(post.sum())
    n_pre = int(len(post) - n_post)
    if n_pre < min_side or n_post < min_side:
        return RegimeFlag(n_pre, n_post, math.nan, math.nan, math.nan, 0, None)
    dx = float((x[post].mean() - x[~post].mean()) / x.std(ddof=1))
    dy = float((yy[post].mean() - yy[~post].mean()) / yy.std(ddof=1))
    p = n_post / len(post)
    fav = int(np.sign(dx * dy))
    flag = fav == sign and abs(dx) >= dx_min and abs(dy) >= dy_min
    return RegimeFlag(n_pre, n_post, dx, dy, p * (1 - p) * dx * dy, fav, flag)


def dry_run_line(
    gid: str,
    rf: RegimeFlag,
    sign: int,
    pre: PreWindow | None = None,
    step: StepCheck | None = None,
) -> str:
    """One line for a gate's dry run (DECISIONS.md 2026-12-02, #272). With `pre` (from
    `pre_window_check`; DECISIONS.md 2026-12-07, #360) the pre-window sentence is appended.
    With `step` (from `regime_step_check`; DECISIONS.md 2026-12-08, rule (b)) the regime-step
    sentence is appended last: scope, STEP, FLAG, break date and (b)'s verdict, the one part of
    the line that can be a (kill-only) condition. Without `pre` and `step` the text is exactly
    the #272 line, so existing callers print what they printed before."""
    sg = {1: "b > 0", -1: "b < 0", 0: "none"}
    if rf.flag is None:
        line = (
            f"{gid} regime check: n/a ({rf.n_pre} rows before {CUT}, {rf.n_post} from it; "
            "needs 24 a side)."
        )
    else:
        line = (
            f"{gid} regime check: dose post-2008 shift {rf.delta_x:+.2f} SD, outcome "
            f"{rf.delta_y:+.2f} SD, r_break {rf.r_break:+.3f}; favours {sg[rf.favoured]}, "
            f"predicted {sg[sign]}: {'FLAG (easy side)' if rf.flag else 'no flag'}."
        )
    if pre is not None:
        line = f"{line} {pre_window_text(pre, rf.favoured if rf.flag is not None else 0)}"
    if step is not None:
        line = f"{line} {step_check_text(step)}"
    return line


# ------------------------------------------------------------------ pre-window line (#360)


@dataclass
class PreWindow:
    """regime-null-1's descriptive line (#360): does the shifted family import the dose's
    pre-window regime? All fields descriptive; none feeds a verdict."""

    span: int  # largest shift: periods looked at before the first gate row
    n_pre: int  # dose values found in that span
    n_rows: int  # gate rows with a dose
    gap_sd: float  # (pre-span mean - gate-row mean) / gate-row SD (NaN if n_pre < 2)
    med_shift: float  # median of the shifted (earlier-dose) placebo t
    med_rot: float  # median of the window-rotation (F1) placebo t
    n_rot: int  # rotation placebos with a finite t


def rotate_pos(m: int, k: int, lo: int, hi: int) -> int:
    """Rotation by k inside [lo, hi] (as regimenull1.idx_rotate): lo + ((m - lo - k) mod L)."""
    return lo + (m - lo - k) % (hi - lo + 1)


def rotated_doses(
    dose: Mapping[int, float], rows: Iterable[int], shifts: Sequence[int]
) -> list[dict[int, float]]:
    """regime-null-1's F1 family: for each k, {row: dose at the row rotated by k inside the
    span of the gate rows that have a dose}. A rotated position without a dose is left out
    (the gate's fit drops that row, as it drops a shifted row that falls into a gap)."""
    have = sorted(m for m in rows if m in dose)
    if not have:
        raise ValueError("no gate row has a dose")
    lo, hi = have[0], have[-1]
    out = []
    for k in shifts:
        rot = {m: rotate_pos(m, k, lo, hi) for m in have}
        out.append({m: dose[r] for m, r in rot.items() if r in dose})
    return out


def pre_window(
    dose: Mapping[int, float],
    rows: Iterable[int],
    shifts: Sequence[int],
    ts_shift: Sequence[float],
    ts_rot: Sequence[float],
) -> PreWindow:
    """The dose's mean over the largest-shift span before the first gate row against its mean
    on the gate rows (in gate-row SD), and the two families' median t (NaN t ignored)."""
    have = sorted(m for m in rows if m in dose)
    if not have:
        raise ValueError("no gate row has a dose")
    on = np.array([dose[m] for m in have], dtype=float)
    span = max(shifts)
    pre = np.array([dose[m] for m in range(have[0] - span, have[0]) if m in dose], dtype=float)
    sd = float(on.std(ddof=1))
    gap = float((pre.mean() - on.mean()) / sd) if len(pre) >= 2 and sd > 0 else math.nan
    sh = np.asarray(ts_shift, dtype=float)
    ro = np.asarray(ts_rot, dtype=float)
    sh, ro = sh[np.isfinite(sh)], ro[np.isfinite(ro)]
    return PreWindow(
        span,
        len(pre),
        len(have),
        gap,
        float(np.median(sh)) if len(sh) else math.nan,
        float(np.median(ro)) if len(ro) else math.nan,
        len(ro),
    )


def pre_window_check(
    dose: Mapping[int, float],
    rows: Iterable[int],
    shifts: Sequence[int],
    ts_shift: Sequence[float],
    fit_t: Callable[[Mapping[int, float]], float],
) -> PreWindow:
    """`pre_window` with the rotation t computed by the gate's own fit: `fit_t(d)` returns the
    gate's t for dose `d` at shift 0 (e.g. `lambda d: wide28.fit(rows, d, spec)[1]`).
    `ts_shift` is the gate's shifted t, already computed. Reads its inputs, changes nothing."""
    rows = list(rows)
    ts_rot = [fit_t(d) for d in rotated_doses(dose, rows, shifts)]
    return pre_window(dose, rows, shifts, ts_shift, ts_rot)


def pre_window_text(pw: PreWindow, favoured: int = 0) -> str:
    """The sentence `dry_run_line` appends. A gap of 1 SD or more marks a shifted family that
    may import a pre-window regime (regime-null-1: W86 +3.28 SD, medians -1.28 against -0.34).
    With `favoured` (the regime check's favoured sign) it also says on which side of 0 the
    shifted median sits relative to that sign (wide-54's question on #272's line)."""
    if math.isnan(pw.gap_sd):
        gap = f"n/a ({pw.n_pre} dose values in the {pw.span} periods before the window)"
    else:
        gap = (
            f"{pw.gap_sd:+.2f} SD against the gate rows ({pw.n_pre} values in the {pw.span} "
            "periods before the window)"
        )
    out = (
        f"Pre-window check (descriptive): dose gap {gap}; shifted median t "
        f"{pw.med_shift:+.2f}, window-rotation median t {pw.med_rot:+.2f} ({pw.n_rot} rotations)"
    )
    if not math.isnan(pw.gap_sd) and abs(pw.gap_sd) >= 1:
        out += "; gap of 1 SD or more: the shifted family may carry the pre-window regime"
    if favoured and not math.isnan(pw.med_shift) and pw.med_shift != 0:
        side = "on" if np.sign(pw.med_shift) == favoured else "against"
        out += f"; shifted median {side} the side the regime shifts favour"
    return out + "."


# ------------------------------------------------------------------ rule (b) step check


B_KILLS = "(b) kills"
B_KILLS_IF = "(b) kills if the gate passes SQ-both"
B_NO_ACT = "(b) does not act"
B_OUT = "out of scope"
SCOPE_ACF = 0.9  # DECISIONS.md 2026-12-08: dose lag-1 acf on the gate rows >= 0.9
SCOPE_H_M = (3, 12)  # monthly outcomes rule (b) was sized on (months)


@dataclass
class StepCheck:
    """Rule (b) of DECISIONS.md 2026-12-08 (regime-null-4/5) on one gate's rows. STEP, FLAG,
    the Deltas and the break are computed whenever there are rows on both sides (shown even
    out of scope); the verdict uses them only in scope. Rows are on the gate's grid index (month
    `12 y + m - 1`, or `regimenull2.wk` week, Saturday to Friday) and "from 2009-01-01" means
    from the cut's grid step, exactly as in regime-null-4/5's simulation code."""

    freq: str  # "monthly" or "weekly"
    horizon: int  # outcome horizon (months for monthly rows, weeks for weekly rows)
    n_rows: int
    n_pre: int
    n_post: int
    acf1: float  # dose lag-1 acf on the gate rows (as `acf1_cols` / gatenull2.acf1)
    in_scope: bool
    why_out: str  # "" in scope
    delta_x: float
    delta_y: float
    break_date: date | None  # first row of the later segment of the dose's LS mean break
    break_steps: int | None  # break minus the cut, in grid steps (months or weeks)
    step: bool
    flag: bool
    favoured: int
    sign: int
    sq_both: bool | None
    verdict: str


def _grid(d: date, weekly: bool) -> int:
    import regimenull2 as r2

    return r2.wk(d) if weekly else r2.mi(d.year, d.month)


def regime_step_check(
    dose: Sequence[float],
    outcome: Sequence[float],
    rows: Sequence[date],
    predicted_sign: int,
    freq: str,
    horizon: int,
    sq_both: bool | None = None,
) -> StepCheck:
    """Rule (b) (DECISIONS.md 2026-12-08). `dose`, `outcome` and the row dates `rows` are
    aligned, one outcome series (a panel gate is out of scope and must not call this); `freq`
    "monthly" or "weekly"; `horizon` the outcome's length in grid steps; `sq_both` whether the
    gate passes the status-quo rule (None in a dry run, before the true t is known).

    Scope: monthly rows with a 3- or 12-month outcome, or weekly rows; dose lag-1 acf >= 0.9
    on the gate rows; >= 24 rows on each side of 2009-01-01. STEP and FLAG reuse
    `regimenull4.step_mask` / `flag_mask` / `ls_break` / `delta_cols` unchanged (the sized
    code): STEP |Delta_x| >= 0.5 and the dose's least-squares single mean break (each segment
    >= 15% of the rows) within 24 months / 104 weeks of 2009-01-01; FLAG |Delta_x| >= 0.25,
    |Delta_y| >= 0.10, sign(Delta_x Delta_y) = predicted sign. Rows with a NaN dose or outcome
    are dropped (as `regime_flag`). Kill-only: the verdict never turns a fail into a pass."""
    import regimenull4 as r4

    if freq not in ("monthly", "weekly"):
        raise ValueError(f"freq must be 'monthly' or 'weekly', not {freq!r}")
    if predicted_sign not in (-1, 1):
        raise ValueError("predicted_sign must be -1 or 1")
    weekly = freq == "weekly"
    x = np.asarray(dose, dtype=float)
    yy = np.asarray(outcome, dtype=float)
    if not len(x) == len(yy) == len(rows):
        raise ValueError("dose, outcome and rows must have the same length")
    ok = ~(np.isnan(x) | np.isnan(yy))
    c = np.array([_grid(d, weekly) for d in rows], dtype=int)[ok]
    ds = [d for d, k in zip(rows, ok, strict=True) if k]
    x, yy = x[ok], yy[ok]
    order = np.argsort(c, kind="stable")
    c, x, yy = c[order], x[order], yy[order]
    ds = [ds[i] for i in order]
    if len(c) and (np.diff(c) == 0).any():
        raise ValueError(f"two rows on one {'week' if weekly else 'month'} of the grid")
    cut = _grid(CUT, weekly)
    window = r4.STEP_WINDOW_W if weekly else r4.STEP_WINDOW_M
    n_pre, n_post = r4.sides(c, cut) if len(c) else (0, 0)
    a1 = float(acf1_cols(x[:, None])[0]) if len(x) >= 3 else math.nan
    why = []
    if not weekly and horizon not in SCOPE_H_M:
        why.append(f"monthly {horizon}-month outcome (sized on 3 and 12; stays on SQ-both)")
    if not a1 >= SCOPE_ACF:
        why.append(f"dose acf1 {a1:.3f} < {SCOPE_ACF}")
    if n_pre < r4.MIN_SIDE or n_post < r4.MIN_SIDE:
        why.append(f"{n_pre} / {n_post} rows before / from 2009-01-01 (needs {r4.MIN_SIDE} a side)")
    dx = dy = math.nan
    brk_date: date | None = None
    brk_steps: int | None = None
    step = flag = False
    fav = 0
    if n_pre >= 2 and n_post >= 2:
        post = c >= cut
        dxa = r4.delta_cols(x[:, None], post)
        dya = r4.delta_cols(yy[:, None], post)
        dx, dy = float(dxa[0]), float(dya[0])
        fav = int(np.sign(dx * dy))
        brk = r4.ls_break(x[:, None])
        brk_date = ds[int(brk[0])]
        brk_steps = int(c[int(brk[0])] - cut)
        step = bool(r4.step_mask(dxa, brk, c, cut, window)[0])
        flag = bool(r4.flag_mask(dxa, dya, predicted_sign, c, cut)[0])
    in_scope = not why
    if not in_scope:
        verdict = B_OUT
    elif step and flag and sq_both is None:
        verdict = B_KILLS_IF
    elif step and flag and sq_both:
        verdict = B_KILLS
    else:
        verdict = B_NO_ACT
    return StepCheck(
        freq, horizon, len(c), n_pre, n_post, a1, in_scope, "; ".join(why), dx, dy, brk_date,
        brk_steps, step, flag, fav, predicted_sign, sq_both, verdict,
    )  # fmt: skip


def step_check_text(sc: StepCheck) -> str:
    """The rule (b) sentence for a gate's dry run and record: scope, STEP, FLAG, break date,
    verdict. Appended by `dry_run_line(..., step=sc)`."""
    sg = {1: "b > 0", -1: "b < 0", 0: "none"}
    unit = "week" if sc.freq == "weekly" else "month"
    grid = f"{sc.freq} rows, {sc.horizon}-{unit} outcome"
    scope = "in scope" if sc.in_scope else f"out of scope ({sc.why_out})"
    head = (
        f"Regime-step check (rule (b), DECISIONS.md 2026-12-08): {grid}, {sc.n_rows} rows "
        f"({sc.n_pre} before / {sc.n_post} from 2009-01-01), dose acf1 {sc.acf1:.3f}: {scope}"
    )
    if sc.break_date is None:
        return f"{head}; STEP, FLAG n/a (fewer than 2 rows on a side); verdict: {sc.verdict}."
    lim = 104 if sc.freq == "weekly" else 24
    return (
        f"{head}; STEP {'yes' if sc.step else 'no'} (Delta_x {sc.delta_x:+.2f} SD, dose break "
        f"{sc.break_date.isoformat()}, {sc.break_steps:+d} {unit}s from the cut, window "
        f"+-{lim}); FLAG {'yes' if sc.flag else 'no'} (Delta_y {sc.delta_y:+.2f} SD, favours "
        f"{sg[sc.favoured]}, predicted {sg[sc.sign]}); verdict: {sc.verdict}."
    )


# ------------------------------------------------------------------ Part A: doses


def week_index(dates: Sequence[date], first: date) -> np.ndarray:
    """Whole weeks from `first` (dates must sit on its 7-day grid)."""
    out = np.array([(d - first).days for d in dates])
    if (out % 7).any():
        raise ValueError("dates off the weekly grid")
    return out // 7


def trailing_demean(lv: np.ndarray, window: int = WINDOW) -> np.ndarray:
    """x_t = L_t - mean(L_{t-window} .. L_{t-1}) along axis 0 (NaN for t < window)."""
    c = np.cumsum(np.concatenate([np.zeros((1,) + lv.shape[1:]), lv], axis=0), axis=0)
    out = np.full(lv.shape, np.nan)
    out[window:] = lv[window:] - (c[window:-1] - c[: -window - 1]) / window
    return out


def ar1(rng: np.random.Generator, n: int, s: int, phi: float) -> np.ndarray:
    """(n, s) stationary Gaussian AR(1) paths, unit marginal SD."""
    out = np.empty((n, s))
    out[0] = rng.standard_normal(s)
    eps = rng.standard_normal((n, s)) * math.sqrt(1 - phi * phi)
    for i in range(1, n):
        out[i] = phi * out[i - 1] + eps[i]
    return out


def episodes(starts: np.ndarray, n: int, amp: float, tau: float = TAU) -> np.ndarray:
    """(n, s) sum of amp * exp(-(t - t_j) / tau) for t >= t_j; starts (M, s) integer weeks."""
    t = np.arange(n)[:, None, None]
    lag = t - starts[None, :, :]
    out: np.ndarray = (amp * np.where(lag >= 0, np.exp(-np.maximum(lag, 0) / tau), 0.0)).sum(axis=1)
    return out


@dataclass
class DoseSpec:
    m: int  # episodes
    phi: float  # background AR(1)
    amp: float  # episode size in background SDs
    pin: int | None = None  # path week where episode 1 starts (cell P)


def spike_doses(
    rng: np.random.Generator, spec: DoseSpec, n_path: int, read: np.ndarray, s: int
) -> np.ndarray:
    """(len(read), s) synthetic doses: L = AR(1) + episodes, x = L - trailing 52-week mean,
    read off at path weeks `read` (all >= WINDOW)."""
    lv = ar1(rng, n_path, s, spec.phi)
    if spec.m > 0:
        st = rng.integers(0, n_path, (spec.m, s))
        if spec.pin is not None:
            st[0] = spec.pin
        lv += episodes(st, n_path, spec.amp)
    out: np.ndarray = trailing_demean(lv)[read]
    return out


def acf1_cols(x: np.ndarray) -> np.ndarray:
    """Lag-1 acf of each column (as gatenull2.acf1)."""
    xc = x - x.mean(axis=0)
    out: np.ndarray = (xc[1:] * xc[:-1]).sum(axis=0) / (xc * xc).sum(axis=0)
    return out


def top_share(x: np.ndarray, q: float = 0.05) -> np.ndarray:
    """Share of each column's variance (about its mean) carried by its top q of weeks."""
    z2 = (x - x.mean(axis=0)) ** 2
    k = max(1, int(len(x) * q))
    top = -np.sort(-z2, axis=0)[:k]
    out: np.ndarray = top.sum(axis=0) / z2.sum(axis=0)
    return out


def iaaft_batch(
    rng: np.random.Generator, x: np.ndarray, m: int, iters: int = 100
) -> tuple[np.ndarray, int]:
    """IAAFT surrogates (Schreiber and Schmitz 1996) of each column of x (n, s): returns
    (n, s, m) and the rounds used. Same algorithm as gatenull2.iaaft_surrogates, batched;
    stops when no rank order changes in any series or after `iters` rounds."""
    n, s = x.shape
    amp = np.abs(np.fft.rfft(x, axis=0)).T  # (s, nf)
    srt = np.sort(x, axis=0).T  # (s, n)
    perm = np.argsort(rng.random((s, m, n)), axis=2)
    cur = np.take_along_axis(np.broadcast_to(x.T[:, None, :], (s, m, n)), perm, axis=2)
    order = np.argsort(cur, axis=2)
    used = 0
    for rnd in range(1, iters + 1):
        used = rnd
        f = np.fft.rfft(cur, axis=2)
        cur = np.fft.irfft(amp[:, None, :] * np.exp(1j * np.angle(f)), n=n, axis=2)
        new = np.argsort(cur, axis=2)
        cur = np.empty_like(cur)
        np.put_along_axis(cur, new, np.broadcast_to(srt[:, None, :], (s, m, n)), axis=2)
        if np.array_equal(new, order):
            break
        order = new
    out: np.ndarray = np.transpose(cur, (2, 0, 1))
    return out, used


# ------------------------------------------------------------------ Part A: the outcome


@dataclass
class Design:
    """W58's gate rows and the index maps from rows to dose dates."""

    dates: list[date]  # the real dose's dates (synthetic values live here)
    y: np.ndarray  # (rows,)
    z: np.ndarray  # (rows, 5): constant + four controls
    wk: np.ndarray  # NW period index per row
    row_idx: np.ndarray  # dose-date index of each gate row
    shift_idx: list[np.ndarray]  # per k: dose-date index per row, -1 where missing
    first: date = field(default=date(1998, 7, 29))


def shift_index(dates: Sequence[date], rows: Sequence[date], k: int) -> np.ndarray:
    """For each row week w, the index of date w - 7k days among `dates` (-1 if absent)."""
    pos = {d: i for i, d in enumerate(dates)}
    return np.array([pos.get(w - timedelta(days=7 * k), -1) for w in rows])


def design_stats(
    d: Design, x: np.ndarray, y: np.ndarray | None = None
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """x (n_dates, s): (true t (s,), shifted t (s, 40), b (s,)) under W58's fit. y: (rows,)
    or (rows, s) to override the outcome (planted effects)."""
    yy = d.y if y is None else y
    s = x.shape[1]
    b, t0 = nw_t_cols(yy, d.z, x[d.row_idx], d.wk, 4)
    ts = np.empty((s, len(d.shift_idx)))
    for j, idx in enumerate(d.shift_idx):
        ok = idx >= 0
        yk = yy[ok] if yy.ndim == 1 else yy[ok]
        _, tk = nw_t_cols(yk, d.z[ok], x[idx[ok]], d.wk[ok], 4)
        ts[:, j] = tk
    return t0, ts, b


def surr_stats(d: Design, sur: np.ndarray, y: np.ndarray | None = None) -> np.ndarray:
    """sur (n_dates, s, m): (s, m) t of each surrogate on the gate rows."""
    n, s, m = sur.shape
    flat = sur[d.row_idx].reshape(len(d.row_idx), s * m)
    if y is None:
        yy: np.ndarray = d.y
    else:
        yy = np.repeat(y, m, axis=1) if y.ndim == 2 else y
    _, t = nw_t_cols(yy, d.z, flat, d.wk, 4)
    out: np.ndarray = t.reshape(s, m)
    return out


def load_design() -> tuple[Design, dict[date, float]]:  # pragma: no cover - needs the cache
    import harness
    import macro
    import wide11_events as w11
    import wide33b as w

    root = macro.cache_root()
    raw = w.read_pd((root / w.PD_CSV).read_text(), [*w.OLD.values(), *w.NEW.values()])
    x = w.dose(w.fails(raw[w.OLD["deliver"]], raw[w.NEW["deliver"]]))
    xd = sorted(x)
    hist = harness.load_history("train", syms=["TLT"])
    tlt = w11.Closes({b.date: b.close for b in hist["TLT"]})
    weeks = w.weeks_between(*w.GATE, xd)
    y = np.array([100.0 * w.outcome(tlt, wk) for wk in weeks])
    cols = [np.ones(len(weeks))]
    for back in w.CTRL_DAYS:
        cols.append(
            np.array([w11.past_return(tlt, wk + timedelta(days=w.ENTRY - 1), back) for wk in weeks])
        )
    z = np.column_stack(cols)
    if np.isnan(y).any() or np.isnan(z).any():
        raise ValueError("W58 rows have gaps")
    wk = np.array([round((d - w.BREAKS[0]).days / 7) for d in weeks])
    pos = {d: i for i, d in enumerate(xd)}
    des = Design(
        xd,
        y,
        z,
        wk,
        np.array([pos[d] for d in weeks]),
        [shift_index(xd, weeks, k) for k in SHIFTS],
        xd[0],
    )
    return des, x


# ------------------------------------------------------------------ Part A: cells


@dataclass
class Cell:
    name: str
    spec: DoseSpec | None  # None: IAAFT of the real dose (cell R)
    sims: int = 2000
    r2: float = 0.0
    sign: int = -1


def run_cell(
    d: Design, real: np.ndarray, cell: Cell, seed: int, batch: int = 50, iters: int = 100
) -> dict[str, np.ndarray]:  # pragma: no cover - exercised through the cache runs
    """Per simulation: true t, 40 shifted t, 40 IAAFT t, IAAFT rounds used."""
    rng = np.random.default_rng(
        [seed, sum(map(ord, cell.name)), round(cell.r2 * 1e4), cell.sign + 1]
    )
    widx = week_index(d.dates, d.first) + WINDOW
    n_path = int(widx[-1]) + 1
    out: dict[str, list[np.ndarray]] = {"t": [], "ts": [], "tu": [], "rounds": [], "acf": []}
    done = 0
    while done < cell.sims:
        s = min(batch, cell.sims - done)
        if cell.spec is None:
            x, _ = iaaft_batch(rng, real[:, None], s)
            x = x[:, 0, :]
        else:
            x = spike_doses(rng, cell.spec, n_path, widx, s)
        y = None
        if cell.r2 > 0:
            xr = x[d.row_idx]
            xr = (xr - xr.mean(axis=0)) / xr.std(axis=0)
            beta = cell.sign * math.sqrt(cell.r2 / (1 - cell.r2)) * float(d.y.std())
            y = d.y[:, None] + beta * xr
        t0, ts, _ = design_stats(d, x, y)
        sur, used = iaaft_batch(rng, x, N_SURR, iters)
        tu = surr_stats(d, sur, y)
        out["t"].append(t0)
        out["ts"].append(ts)
        out["tu"].append(tu)
        out["rounds"].append(np.array([used]))
        out["acf"].append(acf1_cols(x))
        done += s
    return {k: np.concatenate(v) for k, v in out.items()}


def summarise(r: dict[str, np.ndarray]) -> dict[str, float]:
    """The card's per-cell measures from run_cell's arrays (rates in %)."""
    t0, ts, tu = r["t"], r["ts"], r["tu"]
    o: dict[str, float] = {"sims": float(len(t0))}
    med = np.median(ts, axis=1)
    o["med_mean"] = float(med.mean())
    o["med_q05"], o["med_q95"] = (float(v) for v in np.quantile(med, [0.05, 0.95]))
    o["fam_sd"] = float(ts.std(axis=1, ddof=1).mean())
    o["fam_share2"] = float(100 * (np.abs(ts) >= 2).mean())
    o["t_sd"] = float(t0.std(ddof=1))
    o["t_share2"] = float(100 * (np.abs(t0) >= 2).mean())
    o["acf_mean"] = float(r["acf"].mean())
    for sg, lab in ((-1, "neg"), (1, "pos")):
        lean_n = (sg * ts >= 2).sum(axis=1) >= LEAN_N
        lean_m = sg * med >= LEAN_MED
        o[f"lean_n_{lab}"] = float(100 * lean_n.mean())
        o[f"lean_med_{lab}"] = float(100 * lean_m.mean())
        o[f"lean_both_{lab}"] = float(100 * (lean_n & lean_m).mean())
        tcond = sg * t0 >= 2
        r_sh = rank_pred(t0, ts, sg) <= 2
        r_su = rank_pred(t0, tu, sg) <= 2
        p_shift = tcond & r_sh
        p_both = p_shift & r_su
        o[f"rank_{lab}"] = float(100 * r_sh.mean())
        o[f"shift_{lab}"] = float(100 * p_shift.mean())
        o[f"both_{lab}"] = float(100 * p_both.mean())
        o[f"n_lean_{lab}"] = float(lean_n.sum())
        o[f"pass_lean_{lab}"] = float(100 * p_shift[lean_n].mean()) if lean_n.any() else math.nan
        o[f"pass_nolean_{lab}"] = float(100 * p_shift[~lean_n].mean())
    return o


# ------------------------------------------------------------------ runs (need the cache)


def real_report() -> str:  # pragma: no cover - needs the cache
    """W58 reproduced with the fast statistic against wide33b.fit."""
    import harness
    import wide11_events as w11
    import wide33b as w

    d, x = load_design()
    xa = np.array([x[k] for k in d.dates])[:, None]
    t0, ts, b = design_stats(d, xa)
    hist = harness.load_history("train", syms=["TLT"])
    tlt = w11.Closes({bb.date: bb.close for bb in hist["TLT"]})
    weeks = [d.dates[i] for i in d.row_idx]
    bw, tw, nw = w.fit(tlt, weeks, lambda q: x.get(q, math.nan))
    slow = [
        w.fit(tlt, weeks, lambda q, k=k: x.get(q - timedelta(days=7 * k), math.nan))[1]
        for k in SHIFTS
    ]
    err = max(abs(a - c) for a, c in zip(ts[0], slow, strict=True))
    lean = int((ts[0] <= -2).sum())
    lines = [
        "# gate-null-6: W58 reproduced with the vectorised statistic",
        "",
        f"wide33b.fit: b {bw:+.4f}, t {tw:+.4f}, rows {nw}. Vectorised: b {b[0]:+.4f}, "
        f"t {t0[0]:+.4f}, rows {len(d.row_idx)}. Largest gap over the 40 shifted t: {err:.2e}.",
        f"Shifted median {np.median(ts[0]):+.2f}; {lean} of 40 at or below -2; "
        f"lag-1 acf of the dose {acf1_cols(xa)[0]:+.3f}; top 5% of dose weeks carry "
        f"{100 * top_share(xa)[0]:.1f}% of its variance.",
    ]
    return "\n".join(lines) + "\n"


def calib_grid(
    targets: Sequence[float] = (0.55, 0.68, 0.78), draws: int = 500
) -> list[tuple[str, DoseSpec, float, float]]:  # pragma: no cover - needs the cache
    """Dose-only calibration: per cell, the (phi_b, A) whose mean acf and mean top-5% share hit
    the card's targets (grid search; no outcome, no t)."""
    d, _ = load_design()
    widx = week_index(d.dates, d.first) + WINDOW
    n_path = int(widx[-1]) + 1
    out: list[tuple[str, DoseSpec, float, float]] = []

    def feats(spec: DoseSpec) -> tuple[float, float]:
        rng = np.random.default_rng([99, spec.m, round(spec.phi * 1000), round(spec.amp * 100)])
        x = spike_doses(rng, spec, n_path, widx, draws)
        return float(acf1_cols(x).mean()), float(top_share(x).mean())

    phis = np.round(np.arange(0.0, 0.991, 0.01), 3)
    for tgt in targets:
        best = min(phis, key=lambda p: abs(feats(DoseSpec(0, float(p), 0.0))[0] - tgt))
        a, s = feats(DoseSpec(0, float(best), 0.0))
        out.append((f"G-{round(tgt * 100)}", DoseSpec(0, float(best), 0.0), a, s))
    for m in (2, 5):
        for tgt in targets:
            cands = []
            for amp in np.arange(2.0, 30.1, 1.0):
                lo, hi = 0.0, 0.99
                for _ in range(10):  # bisection on phi for the acf target at this amp
                    mid = (lo + hi) / 2
                    if feats(DoseSpec(m, mid, float(amp)))[0] < tgt:
                        lo = mid
                    else:
                        hi = mid
                spec = DoseSpec(m, round((lo + hi) / 2, 3), float(amp))
                a, s = feats(spec)
                cands.append((abs(a - tgt) / 0.03 + abs(s - 0.454) / 0.05, spec, a, s))
            _, spec, a, s = min(cands, key=lambda c: c[0])
            out.append((f"E{m}-{round(tgt * 100)}", spec, a, s))
    return out


# Calibrated on dose features only (results/gate-null-6-calib.md), before any t of Part A.
SPECS: dict[str, DoseSpec | None] = {
    "G-55": DoseSpec(0, 0.560, 0.0),
    "G-68": DoseSpec(0, 0.690, 0.0),
    "G-78": DoseSpec(0, 0.790, 0.0),
    "E2-55": DoseSpec(2, 0.375, 10.0),
    "E2-68": DoseSpec(2, 0.581, 10.0),
    "E2-78": DoseSpec(2, 0.737, 10.0),
    "E5-55": DoseSpec(5, 0.334, 7.0),
    "E5-68": DoseSpec(5, 0.554, 7.0),
    "E5-78": DoseSpec(5, 0.724, 7.0),
    "R": None,
}
SEED = 6006


def cells() -> list[Cell]:
    """The card's cells: ten null cells, P (pinned), four power cells."""
    out = [Cell(n, s) for n, s in SPECS.items()]
    pin = (PIN - date(1998, 7, 29)).days // 7 + WINDOW
    out.append(Cell("P", DoseSpec(2, 0.581, 10.0, pin=pin)))
    for n in ("R", "E2-68"):
        for sg in (-1, 1):
            out.append(Cell(f"{n}-pow{'+' if sg > 0 else '-'}", SPECS[n], 1000, 0.01, sg))
    return out


def sim_one(name: str, outdir: Path) -> None:  # pragma: no cover - needs the cache
    d, x = load_design()
    real = np.array([x[k] for k in d.dates])
    cell = next(c for c in cells() if c.name == name)
    r = run_cell(d, real, cell, SEED)
    outdir.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(outdir / f"{name}.npz", **r)  # type: ignore[arg-type]


def late_window(r: dict[str, np.ndarray], n_late: int = 6) -> dict[str, float]:
    """Cell P's descriptives: true-t quantiles, the mean shifted t at the last `n_late`
    shifts (k 95..105), the share (%) with >= 3 of them <= -2, and IAAFT rounds used."""
    t0, ts = r["t"], r["ts"]
    o = {
        "t_q05": float(np.quantile(t0, 0.05)),
        "t_q50": float(np.quantile(t0, 0.5)),
        "t_q95": float(np.quantile(t0, 0.95)),
        "late3": float(100 * ((ts[:, -n_late:] <= -2).sum(axis=1) >= 3).mean()),
        "rmin": float(r["rounds"].min()),
        "rmax": float(r["rounds"].max()),
    }
    for j, k in enumerate(SHIFTS[-n_late:]):
        o[f"k{k}"] = float(ts[:, len(SHIFTS) - n_late + j].mean())
    return o


def sim_report(raw: Path) -> str:  # pragma: no cover - needs the run files
    """Part A's tables from the per-cell arrays (sim1 runs)."""
    res = {}
    late: dict[str, dict[str, float]] = {}
    for c in cells():
        f = raw / f"{c.name}.npz"
        if f.exists():
            with np.load(f) as z:
                arrs = {k: z[k] for k in z.files}
            res[c.name] = summarise(arrs)
            late[c.name] = late_window(arrs)
    lines = [
        "# gate-null-6, Part A: crisis-dominated weekly doses against W58's real outcome",
        "",
        "Outcome: W58's 1,021 gate weeks (TLT 4-week log return from w + 9 days, four past-return",
        "controls, NW 4). Doses: synthetic, on the real dose's 1,348 dates (cells in the card;",
        "calibration in gate-null-6-calib.md). Per simulation: true t, 40 earlier-dose calendars",
        "(k 27..105 odd) and 40 IAAFT surrogates (100 rounds). Rates in %; 'neg' = a b < 0",
        "prediction, 'pos' = b > 0. Seed 6006.",
        "",
        "## The shifted family and the W58-like lean",
        "",
        "| Cell | sims | acf1 | shifted median: mean (5/95%) | family SD | family share abs(t)>=2 "
        "| lean 5 of 40: neg / pos | median beyond 0.30: neg / pos | both: neg / pos |",
        "|---|---:|---:|---|---:|---:|---|---|---|",
    ]
    nul = [n for n in res if "pow" not in n]
    for n in nul:
        o = res[n]
        lines.append(
            f"| {n} | {o['sims']:.0f} | {o['acf_mean']:.2f} | {o['med_mean']:+.2f} "
            f"({o['med_q05']:+.2f} / {o['med_q95']:+.2f}) | {o['fam_sd']:.2f} | "
            f"{o['fam_share2']:.1f} | {o['lean_n_neg']:.1f} / {o['lean_n_pos']:.1f} | "
            f"{o['lean_med_neg']:.1f} / {o['lean_med_pos']:.1f} | "
            f"{o['lean_both_neg']:.1f} / {o['lean_both_pos']:.1f} |"
        )
    lines += [
        "",
        "## False passes under no effect",
        "",
        "| Cell | true t SD | true abs(t)>=2 | rank-only neg / pos | current rule (shifted only) "
        "neg / pos (mean) | both (+ IAAFT) neg / pos (mean) | P(pass, lean) vs P(pass, no lean): "
        "neg | pos |",
        "|---|---:|---:|---|---|---|---|---|",
    ]
    for n in nul:
        o = res[n]

        def cond(lab: str, o: dict[str, float] = o) -> str:
            return (
                f"{o['pass_lean_' + lab]:.1f} (n {o['n_lean_' + lab]:.0f}) vs "
                f"{o['pass_nolean_' + lab]:.1f}"
            )

        lines.append(
            f"| {n} | {o['t_sd']:.2f} | {o['t_share2']:.1f} | {o['rank_neg']:.1f} / "
            f"{o['rank_pos']:.1f} | {o['shift_neg']:.1f} / {o['shift_pos']:.1f} "
            f"({(o['shift_neg'] + o['shift_pos']) / 2:.1f}) | {o['both_neg']:.1f} / "
            f"{o['both_pos']:.1f} ({(o['both_neg'] + o['both_pos']) / 2:.1f}) | {cond('neg')} | "
            f"{cond('pos')} |"
        )
    lines += [
        "",
        "## Cell P (pinned 2008-09-24 episode) and the late shifts k 95..105",
        "",
        "True t and the six latest shifted calendars (k 95, 97, .., 105 weeks: about two years",
        "earlier, where W58's lean sat; W58: true t +1.16, shifted t -2.15 / -2.44 / -2.03 /",
        "-1.63 / -2.12 / -2.04). IAAFT rounds: per batch of 50 doses (cap 100).",
        "",
        "| Cell | true t median (5/95%) | mean shifted t at k 95..105 | >= 3 of k 95..105 <= -2 "
        "| IAAFT rounds min-max |",
        "|---|---|---|---:|---|",
    ]
    for n in nul:
        q = late[n]
        lines.append(
            f"| {n} | {q['t_q50']:+.2f} ({q['t_q05']:+.2f} / {q['t_q95']:+.2f}) | "
            + " / ".join(f"{q[f'k{k}']:+.2f}" for k in SHIFTS[-6:])
            + f" | {q['late3']:.1f} | {q['rmin']:.0f}-{q['rmax']:.0f} |"
        )
    pw = [n for n in res if "pow" in n]
    if pw:
        lines += [
            "",
            "## Power (effect planted: the dose explains 1% of the outcome's variance)",
            "",
            "| Cell | sims | planted sign | shifted only | both |",
            "|---|---:|:-:|---:|---:|",
        ]
        for n in pw:
            o = res[n]
            lab = "neg" if n.endswith("-") else "pos"
            lines.append(
                f"| {n.rsplit('-pow', 1)[0]} | {o['sims']:.0f} | {n[-1]} | "
                f"{o['shift_' + lab]:.1f} | {o['both_' + lab]:.1f} |"
            )
    return "\n".join(lines) + "\n"


# Stored outcome of each single-series gate (gate-null.md's verdict table).
STORED = {
    "W19": "t -0.92: fail",
    "W20": "t +0.37: fail",
    "W22": "t +0.49: fail",
    "W23": "t -1.20 (wrong sign): fail",
    "W24": "t -0.75 (wrong sign): fail",
    "W25": "t -1.02 (wrong sign): fail",
    "W26": "t -0.48 (wrong sign): fail",
    "W27": "t -0.19 (wrong sign): fail",
    "W28": "t +1.44: fail",
    "W29": "t +1.63: fail",
    "W30": "t +1.68: fail",
    "W32": "t -3.71, rank 1: PASS (kill-only), killed by R32",
    "W33": "t +0.05: fail",
    "W35": "t -0.87: fail",
    "W36": "t -2.31, rank 1: PASS shifted-only (kill-only), killed by R36",
    "W43": "t +0.07 (wrong sign): fail",
    "W44": "t +0.24: fail",
    "W45": "t +3.50, ranks 2/2: PASS (kill-only), killed by R45",
    "W46": "t -1.09: fail",
    "W47": "t +0.80: fail",
    "W48": "t +0.58 (wrong sign): fail",
    "W49": "t -1.20: fail",
    "W51": "t -0.42: fail",
    "W58": "t +1.16 (wrong sign): fail",
}
OUT_OF_SCOPE = [
    ("W21", "rows 2019-2025, all after 2009 (n/a by the rule; not rebuilt)"),
    ("W34", "rows 1927-1963, all before 2009 (n/a by the rule; not rebuilt)"),
    ("W31, W37, W40, W18", "sparse event doses (out by the card)"),
    ("W38, W39, W41, W41n, W50, W53-W57, W59", "panel gates (out by the card)"),
]


@dataclass
class FlagRow:
    gid: str
    name: str
    sign: int
    dates: list[date]
    dose: np.ndarray
    y: np.ndarray
    rebuilt_t: float
    note: str = ""


def monthly_gate_rows() -> list[FlagRow]:  # pragma: no cover - needs the cache
    """W36, W44-W49 through gatenull4's loaders (card month = fit month - lag)."""
    import gatenull4 as g4

    out = []
    for g in g4.load_gates():
        card = g.months - g.lag
        dates = [date(int(m) // 12, int(m) % 12 + 1, 1) for m in card]
        x = g4._x(g.dose, g.months)
        _, t, _, _ = g4.gate_ts(g)
        out.append(FlagRow(g.gid, g.name, g.sign, dates, x, g.y, t))
    return out


def w58_rows() -> FlagRow:  # pragma: no cover - needs the cache
    d, x = load_design()
    xa = np.array([x[k] for k in d.dates])[:, None]
    t0, _, _ = design_stats(d, xa)
    rows = [d.dates[i] for i in d.row_idx]
    return FlagRow("W58", "settlement-fails", -1, rows, xa[d.row_idx, 0], d.y, float(t0[0]))


def flags_report() -> str:  # pragma: no cover - needs the cache
    rows = monthly_gate_rows() + [w58_rows()]
    missing: list[tuple[str, str]] = []
    try:
        import gatenull6_rows as old  # type: ignore[import-not-found]

        got, missing = old.load_old()
        rows += [
            FlagRow(r.gid, r.name, r.sign, r.dates, r.dose, r.y, r.rebuilt_t, r.note) for r in got
        ]
    except ImportError:
        missing.append(("W19-W35, W43, W51", "loader module absent"))
    rows.sort(key=lambda r: int(r.gid[1:]))
    sg = {1: "+", -1: "-", 0: "0"}
    lines = [
        "# gate-null-6, Part B: the regime-shift diagnostic over the single-series gates",
        "",
        "Descriptive only: no verdict flips, no count change. Delta = (mean on rows dated",
        f">= {CUT} minus mean before) / SD on the gate rows, for the dose (true calendar) and",
        "the outcome; r_break = p (1 - p) Delta_x Delta_y; favoured = sign(Delta_x Delta_y);",
        "FLAG when favoured = predicted and |Delta_x| >= 0.25 and |Delta_y| >= 0.10; n/a with",
        "fewer than 24 rows a side. Rows: each gate's own rows (multi-asset gates: all rows).",
        "",
        "| Gate | rows (pre / post) | rebuilt t | Delta_x | Delta_y | r_break | favoured | "
        "predicted | flag | stored |",
        "|---|---|---:|---:|---:|---:|:-:|:-:|---|---|",
    ]
    dry = ["", "## Dry-run lines (as a future gate would print them)", ""]
    for r in rows:
        f = regime_flag(r.dates, r.dose, r.y, r.sign)
        flag = "n/a" if f.flag is None else ("**FLAG**" if f.flag else "-")
        nums = (
            "- | - | - | -"
            if f.flag is None
            else f"{f.delta_x:+.2f} | {f.delta_y:+.2f} | {f.r_break:+.3f} | {sg[f.favoured]}"
        )
        lines.append(
            f"| {r.gid} `{r.name}` | {f.n_pre} / {f.n_post} | {r.rebuilt_t:+.2f} | {nums} | "
            f"{sg[r.sign]} | {flag} | {STORED.get(r.gid, '')} |"
        )
        dry.append(f"- {dry_run_line(r.gid, f, r.sign)}")
    lines += ["", "Not in the table:", ""]
    lines += [f"- {g}: {why}" for g, why in OUT_OF_SCOPE + missing]
    return "\n".join(lines + dry) + "\n"


def main(arg: str) -> None:  # pragma: no cover - needs the cache
    if arg == "flags":
        text = flags_report()
        (RESULTS / "gate-null-6-flags.md").write_text(text)
        print(text)
        return
    if arg == "simreport":
        text = sim_report(Path(sys.argv[2]))
        (RESULTS / "gate-null-6-sim.md").write_text(text)
        print(text)
        return
    if arg == "sim1":
        sim_one(sys.argv[2], Path(sys.argv[3]))
        return
    if arg == "real":
        text = real_report()
        (RESULTS / "gate-null-6-real.md").write_text(text)
    elif arg == "calib":
        rows = calib_grid()
        text = "\n".join(
            [
                "# gate-null-6: dose-only calibration (no outcome, no t)",
                "",
                "500 draws per grid point; mean lag-1 acf of x on the real dose dates and mean",
                "share of x's variance in its top 5% of weeks (W58: 0.683, 45.4%).",
                "",
                "| Cell | M | phi_b | A | mean acf1 | mean top-5% share |",
                "|---|---:|---:|---:|---:|---:|",
            ]
            + [
                f"| {n} | {s.m} | {s.phi:.3f} | {s.amp:.1f} | {a:.3f} | {100 * sh:.1f}% |"
                for n, s, a, sh in rows
            ]
        )
        (RESULTS / "gate-null-6-calib.md").write_text(text + "\n")
    else:
        raise SystemExit(
            "usage: gatenull6.py real | calib | sim1 <cell> <outdir> | simreport <outdir> | flags"
        )
    print(text)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
