"""Lane held-rows-rebuild-1: rebuilt power rows for held gate-power rows (W82-rb, W83-rb, W90-rb).

Card: research/cards/held-rows-rebuild-1.md (pushed before any number). A rebuilt row is the held
gate's own design with the dose built from an open copy (Philadelphia Fed Real-Time Data Set
vintages); it is a NEW, separately labelled row, not a cure: the recorded row stays held, and the
rebuilt rows stay outside every aggregate.

Power the way gate-power-2 does it (`gatepower2`): the gate's own fit (`wide28.fit`) at k = 0 and
at each of its shifts is captured with `gatepower.dk_fit` wrapped; `gatepower2.build` turns the
k = 0 call into a panel and recovers the shift family; `panelpower1` draws (1,000, r grid
0 / 0.5 / 1 / 2 / 4%, seed [4417, crc32(label)]); rule (b) or (a), and rule (d) second.
Secondary `<label>-kf` (card step 6) only when fewer than 20 shifts are recovered.

Run every step under the P8 open audit, flag unset:

    uv run python -I research/lib/p8audit.py research/lib/heldrebuild1.py design   # -> cache
    uv run python -I research/lib/p8audit.py research/lib/heldrebuild1.py draw W82-rb b
    uv run python -I research/lib/p8audit.py research/lib/heldrebuild1.py report   # -> results/
"""

from __future__ import annotations

import json
import math
import pickle
import socket
import sys
import time
import zipfile
import zlib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import gatepower2 as gp2  # noqa: E402

RESULTS = HERE.parent / "results"
LANE = "held-rows-rebuild-1"
IP_FILE = f"{LANE}/phil/2026-12-09/iptMvMd.xlsx"
CPI_FILE = "dose-rebuild-1/phil/2026-12-08/pcpiMvMd.xlsx"
VINTAGE_DAY = 15
LABELS = ("W82-rb", "W83-rb", "W90-rb")
SIGN = {"W82-rb": -1, "W83-rb": -1, "W90-rb": 1}  # predicted side of the held gate (record)
HELD = {"W82-rb": "W82", "W83-rb": "W83", "W90-rb": "W90"}
KF = "-kf"


# ------------------------------------------------------------------ pure pieces


def monthly_vint(vint: Mapping[int, Mapping[int, float]], day: int = VINTAGE_DAY) -> Any:
    """{vintage month index: {obs month: value}} -> `wide51.Vint`; a vintage is dated the `day`-th
    of its month, its real-time period runs to the day before the next vintage (last open)."""
    from wide51 import INF_DAY, Vint

    vs = sorted(v for v in vint if vint[v])
    starts = [date(v // 12, v % 12 + 1, day) for v in vs]
    month, value, start, end = [], [], [], []
    for i, v in enumerate(vs):
        e = (starts[i + 1] - timedelta(days=1)).toordinal() if i + 1 < len(vs) else INF_DAY
        for obs, x in sorted(vint[v].items()):
            month.append(obs)
            value.append(x)
            start.append(starts[i].toordinal())
            end.append(e)
    return Vint(
        np.array(month, dtype=int),
        np.array(value),
        np.array(start, dtype=int),
        np.array(end, dtype=int),
    )


@dataclass
class Spec:
    """One rebuilt row: its rows, dose, fit spec, shifts and predicted side."""

    label: str
    rows: dict[int, Any]
    dose: dict[int, float]
    spec: Any
    shifts: tuple[int, ...]
    sign: int
    note: str


def capture(s: Spec) -> list[Any]:
    """The gate's own fit at k = 0 and every shift, with `gatepower.dk_fit` wrapped as in
    `gatepower2_capture`; returns `gatepower2.Call`s (NaN rows dropped as `gatepower2.calls_of`)."""
    import gatepower as gpw
    from wide28 import fit

    rec: list[Any] = []
    orig = gpw.dk_fit

    def dk(x: np.ndarray, y: np.ndarray, period: np.ndarray, lags: int, j: int) -> Any:
        res = orig(x, y, period, lags, j)
        x, y, p = np.array(x, float), np.array(y, float), np.asarray(period)
        ok = ~(np.isnan(x).any(axis=1) | np.isnan(y))
        rec.append(
            gp2.Call(x[ok], y[ok], p[ok], int(lags), int(j), float(res[1]), s.label, len(rec))
        )
        return res

    gpw.dk_fit = dk  # type: ignore[assignment]
    try:
        fit(s.rows, s.dose, s.spec)
        for k in s.shifts:
            fit(s.rows, s.dose, s.spec, k)
    finally:
        gpw.dk_fit = orig  # type: ignore[assignment]
    return rec


def build_kf(
    label: str,
    true: Any,
    dose: Mapping[int, float],
    placebo: Sequence[tuple[int, float]],
    sign: int,
) -> Any:
    """Card step 6: a one-market panel whose dose grid is the full open dose (every month with a
    value), shifts given directly; a shift is kept only if the adapter t equals the gate's own
    placebo t within `gp2.SHIFT_TOL`; k = 0 must equal the captured t within `gp2.FIT_TOL`."""
    import gatenull5 as g5

    x, y, per = true.x, true.y, true.p.astype(np.int64)
    sp = gp2.split_columns(x, true.j, per)
    if sp is None:
        raise RuntimeError("no constant in the design")
    mk, ctrl_cols = sp
    if int(mk.max()) != 0:
        raise RuntimeError("more than one market")
    ctrl_cols = [c for c in ctrl_cols if x[:, c].any()]
    q0, q1 = min(dose), max(dose)
    grid = np.full((q1 - q0 + 1, 1), np.nan)
    for m, v in dose.items():
        grid[m - q0, 0] = v
    mask = ~np.isnan(grid)
    flip = -1 if sign > 0 else 1
    panel = g5.Panel(
        markets=["0"],
        mk=mk,
        d=per,
        y=flip * y,
        ctrl=x[:, ctrl_cols].copy(),
        lags=int(true.lags),
        q0=int(q0),
        mask=mask,
    )
    x0 = g5.row_values(panel, grid[:, :, None], 0)
    if not np.array_equal(x0[:, 0], x[:, true.j][g5.sub(panel, 0).keep]):
        raise RuntimeError("dose grid does not give the captured dose column")
    t_ad = float(g5.dk_t(panel, 0, x0)[1][0]) * flip
    if not abs(t_ad - true.t) <= gp2.FIT_TOL * max(1.0, abs(true.t)):
        raise RuntimeError(f"adapter t {t_ad:+.6f} != captured {true.t:+.6f}")
    good, worst = [], 0.0
    for k, tk in placebo:
        xk = g5.row_values(panel, grid[:, :, None], k)
        tk_ad = float(g5.dk_t(panel, k, xk)[1][0]) * flip
        if abs(tk_ad - tk) <= gp2.SHIFT_TOL:
            good.append(k)
            worst = max(worst, abs(tk_ad - tk))
    dv = x[:, true.j][np.argsort(per)]
    note = f"known family: {len(good)} of {len(placebo)} shifts kept"
    return gp2.Built(
        label,
        panel,
        grid,
        False,
        tuple(good),
        flip,
        true.t,
        t_ad,
        len(y),
        len(set(per.tolist())),
        1,
        int(true.lags),
        gp2.n_eff_series(dv),
        note,
        worst,
    )


def placebo_ts(calls: Sequence[Any], shifts: Sequence[int]) -> list[tuple[int, float]]:
    """(k, t) of the captured shift fits, in capture order (call 0 is k = 0)."""
    return [(k, c.t) for k, c in zip(shifts, calls[1:], strict=True)]


# ------------------------------------------------------------------ designs (need the cache)


def _block_network() -> None:  # pragma: no cover - side effect
    def refuse(*_a: Any, **_k: Any) -> Any:
        raise OSError(f"{LANE}: network blocked (offline run)")

    socket.socket.connect = refuse  # type: ignore[method-assign]
    socket.create_connection = refuse  # type: ignore[assignment]
    socket.getaddrinfo = refuse  # type: ignore[assignment]


def cache(sub: str = "") -> Path:  # pragma: no cover - needs the cache
    from grimstrade.cache import cache_root

    c = cache_root() / LANE / sub if sub else cache_root() / LANE
    c.mkdir(parents=True, exist_ok=True)
    return c


def _wide51_market(root: Path) -> tuple[dict, dict, dict]:  # pragma: no cover
    from wide28 import parse_daily
    from wide51 import DAILY, FACTORS, LAST, parse_monthly

    with zipfile.ZipFile(root / FACTORS) as z:
        mkt, rf = parse_monthly(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / DAILY) as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"), LAST)
    return mkt, rf, daily


def spec_w82(root: Path, mkt: dict, rf: dict, daily: dict) -> Spec:  # pragma: no cover
    import gpcure1
    from wide51 import SHIFTS, SPEC82

    ur = gpcure1.load_open_ur(root)
    u, rows = gpcure1.w82_design(ur, mkt, rf, daily)
    return Spec(
        "W82-rb",
        rows,
        u,
        SPEC82,
        SHIFTS,
        SIGN["W82-rb"],
        f"RTDS unemployment rate, quarterly vintages ({gpcure1.RTDS_UR_FILE})",
    )


def spec_w83(root: Path, mkt: dict, daily: dict) -> Spec:  # pragma: no cover
    from datawide2 import read_xlsx_rows
    from doserebuild1 import parse_rtds
    from wide27 import mi
    from wide51 import LAST_DOSE, SHIFTS, SPEC83, asknown_dose, build_var, growth12, subset

    ip = monthly_vint(parse_rtds(read_xlsx_rows(root / IP_FILE), "IPT"))
    g, lag_g, _ = asknown_dose(ip, mi(1927, 1), LAST_DOSE, growth12)
    rows = subset(build_var(mkt, daily, SPEC83), lambda m: m in lag_g)
    return Spec(
        "W83-rb",
        rows,
        g,
        SPEC83,
        SHIFTS,
        SIGN["W83-rb"],
        f"RTDS industrial production, monthly vintages ({IP_FILE})",
    )


def spec_w90(root: Path) -> Spec:  # pragma: no cover
    import macro
    import wide55 as w
    from datawide2 import read_xlsx_rows
    from doserebuild1 import parse_rtds, rtds_raw
    from snaps import DATAHUB_GOLD_PIN
    from wide28 import Spec as WSpec

    vint = parse_rtds(read_xlsx_rows(root / CPI_FILE), "PCPI")
    cpi = macro.vintage_feature(
        macro.vintage_records("BLS CUSR0000SA0", raw=rtds_raw(vint)), macro.yoy
    )
    dgs = macro.market_feature(macro.market_records("H.15 RIFLGFCY10_N.B"), macro.last_value)
    dose: dict[int, float] = {}
    for m in range(w.mi(1966, 6), w.mi(2025, 8) + 1):
        a, b = dgs.at(w.m_end(m)), cpi.at(w.m_end(m))
        if not (math.isnan(a) or math.isnan(b)):
            dose[m] = a - b
    gold = w.parse_gold((root / f"{DATAHUB_GOLD_PIN}/monthly.csv").read_text())
    rows = w.gold_rows(gold, w.mi(1975, 1), w.mi(2025, 8))
    spec = WSpec(h=1, lags=2, ctrl=("c1", "c12", "v12"), first=0, last=10**9)
    return Spec(
        "W90-rb",
        rows,
        dose,
        spec,
        w.SHIFTS90,
        SIGN["W90-rb"],
        f"RTDS CPI, monthly vintages ({CPI_FILE}); H.15 10-year from the Board's copy",
    )


def designs() -> dict[str, Any]:  # pragma: no cover - needs the cache
    """Build each rebuilt row's design (and its known-family secondary when fewer than
    `gp2.MIN_SHIFTS` shifts are recovered); pickle them under the lane's cache; return a summary."""
    from grimstrade.cache import cache_root

    _block_network()
    root = cache_root()
    mkt, rf, daily = _wide51_market(root)
    specs = [spec_w82(root, mkt, rf, daily), spec_w83(root, mkt, daily), spec_w90(root)]
    out: dict[str, Any] = {}
    for s in specs:
        calls = capture(s)
        true = calls[0]
        b = gp2.build(s.label, true, calls, s.sign)
        info = summary_of(b, s)
        info["t_open"] = true.t
        out[s.label] = info
        (cache("designs") / f"{s.label}.pkl").write_bytes(pickle.dumps(b))
        if len(b.shifts) < gp2.MIN_SHIFTS:
            kf = build_kf(s.label + KF, true, s.dose, placebo_ts(calls, s.shifts), s.sign)
            out[s.label + KF] = {**summary_of(kf, s), "t_open": true.t}
            (cache("designs") / f"{s.label}{KF}.pkl").write_bytes(pickle.dumps(kf))
    (cache() / "designs.json").write_text(json.dumps(out, indent=1))
    return out


def summary_of(b: Any, s: Spec) -> dict[str, Any]:
    return {
        "label": b.gid,
        "held": HELD[s.label],
        "source": s.note,
        "sign": s.sign,
        "t": b.t_capture,
        "t_adapter": b.t_adapter,
        "n": b.n,
        "T": b.periods,
        "M": b.markets,
        "lags": b.lags,
        "K": len(b.shifts),
        "shifts": list(b.shifts),
        "n_eff": b.n_eff,
        "note": "; ".join([b.shift_note, *b.notes]).strip("; ") or "ok",
        "placebo_gap": b.placebo_check,
        "pmin": int(b.panel.d.min()),
        "pmax": int(b.panel.d.max()),
        "row_first": min(s.rows),
        "row_last": max(s.rows),
    }


# ------------------------------------------------------------------ draws and report


def load_design(label: str) -> Any:  # pragma: no cover - needs the cache
    return pickle.loads((cache("designs") / f"{label}.pkl").read_bytes())


def draw(label: str, rule: str, n: int = gp2.N_DRAWS) -> None:  # pragma: no cover
    """`gatepower2.run`'s loop unchanged, on this lane's design and cache folder."""
    import panelpower1 as pp

    _block_network()
    b = load_design(label)
    d = gp2.design_of(b)
    gi = zlib.crc32(label.encode())
    sy = pp.sd_y(d)
    out = cache(f"draws-{rule}")
    t0 = time.time()
    for bi, dz in enumerate(pp.outer_batches(d, "PS", n)):
        f = out / f"{label}-{bi:03d}.npz"
        if f.exists():
            continue
        w0 = pp.row0(d, dz)
        sw = pp.resid_sd(d.p, w0)
        betas = np.vstack([pp.beta_for(r, sy, sw) for r in gp2.R_GRID])
        if rule == "b":
            z = gp2.stats_b(d, dz, betas)
        else:
            z = pp.batch_stats(
                d,
                dz,
                betas,
                np.random.default_rng([gp2.SEED, gi, bi, 1]),
                np.random.default_rng([gp2.SEED, gi, bi, 2]),
                pp.N_IN,
            )
        np.savez(f, betas=betas, sd_w=sw, **z)
    print(f"{label} rule {rule}: {n} draws {time.time() - t0:.0f}s", flush=True)


def load_draws(label: str, rule: str) -> dict[str, np.ndarray] | None:  # pragma: no cover
    fs = sorted(cache(f"draws-{rule}").glob(f"{label}-[0-9][0-9][0-9].npz"))
    if len(fs) * gp2.BATCH < gp2.N_DRAWS:
        return None
    zs = [np.load(f) for f in fs]
    return {k: np.concatenate([z[k] for z in zs], axis=1) for k in zs[0].files if k != "sd_w"}


def row_figures(
    g: Mapping[str, Any], zb: Mapping[str, np.ndarray], zd: Mapping[str, np.ndarray] | None
) -> dict[str, Any]:
    """gate-power-2's per-row figures (`gatepower2.report`) from one row's draws."""
    k = int(g["K"])
    need = gp2.need_of(k)
    main_rule = "b" if k >= gp2.MIN_SHIFTS else "a"
    rr = gp2.gate_rates(zb, k, need)
    pw = rr[main_rule]
    yrs = gp2.years_of(g)
    return {
        **g,
        "need": need,
        "main_rule": main_rule,
        **rr,
        "main": pw,
        "d": gp2.rule_d_rates(zd, k, need) if zd is not None else None,
        "class": gp2.classify(pw[2], pw[4]),
        "r50": gp2.r_at(pw, 0.5),
        "r80": gp2.r_at(pw, 0.8),
        "years": yrs,
        "ir": gp2.ir_at(zb, yrs),
        "degenerate": rr["a"][4] <= rr["a"][0] + 0.01,
    }


def held_recorded(gid: str) -> dict[str, Any] | None:
    """The held row's figures as recorded (results/gate-power.json)."""
    js = json.loads((RESULTS / "gate-power.json").read_text())
    return next((g for g in js["gates"] if g["gid"] == gid), None)


def fmt_row(g: Mapping[str, Any], tag: str) -> str:
    pw, dd = g["main"], g.get("d")
    fam = f"{g['K']}/{g['need']}" if g["K"] else "none"
    flag = "" if g["main_rule"] == "b" else " (a)"
    ir = g["ir"][2]
    return (
        f"| {tag} | {g['n']:,} | {g['T']} | "
        + (f"{g['n_eff']:.0f}" if math.isfinite(g["n_eff"]) else "-")
        + f" | {fam} | "
        + " | ".join(gp2.pct(v) for v in pw)
        + f"{flag} | "
        + (" / ".join(gp2.pct(dd[i]) for i in (0, 2, 4)) if dd else "-")
        + " | "
        + f"{gp2.pct(g['bar_family'][2])} / {gp2.pct(g['bar_family'][4])} | "
        + (f"{ir:.2f}" if math.isfinite(ir) else "-")
        + f" | {gp2.rfmt(g['r50'])} | {gp2.rfmt(g['r80'])} | {g['class']} |"
    )


HEAD = (
    "| Row | N | T | N_eff | K/need | size r 0 | 0.5% | 1% | 2% | 4% | rule (d) r 0 / 1% / 4% "
    "| t >= 3.19 at 1% / 4% | IR at 1% | r50 | r80 | class |"
)


def report() -> str:  # pragma: no cover - needs the cache
    info = json.loads((cache() / "designs.json").read_text())
    rows: list[dict[str, Any]] = []
    for label, g in info.items():
        zb = load_draws(label, "b")
        if zb is None:
            continue
        rows.append({**row_figures(g, zb, load_draws(label, "d")), "gid": label})
    lines = [
        "# held-rows-rebuild-1: rebuilt power rows (outside every aggregate)",
        "",
        "Generated by `research/lib/heldrebuild1.py report` (card "
        "`research/cards/held-rows-rebuild-1.md`). A rebuilt row is a new, labelled row: the "
        "held gate's design on an open dose. Not a cure; the held row stays held; these rows "
        "enter no median, class count, expected-pass sum or re-test guard.",
        "",
        "## Rebuilt rows beside the held rows as recorded",
        "",
        HEAD,
        "|" + "---|" * 16,
    ]
    for g in rows:
        lines.append(fmt_row(g, f"**{g['gid']}** (open t {g['t_open']:+.3f})"))
        if not g["gid"].endswith(KF):
            rec = held_recorded(g["held"])
            if rec is not None:
                lines.append(fmt_row(rec, f"{g['held']} held, as recorded (t {rec['t']:+.3f})"))
    lines += [
        "",
        "## Designs",
        "",
        "| Row | source of the open dose | rows (first .. last) | T | lags | K | note |",
        "|---|---|---|---|---|---|---|",
    ]
    from wide27 import ym

    for label, g in info.items():
        lines.append(
            f"| {label} | {g['source']} | {g['n']} ({ym(g['row_first'])} .. "
            f"{ym(g['row_last'])}) | {g['T']} | {g['lags']} | {g['K']} | {g['note']} |"
        )
    text = "\n".join(lines) + "\n"
    (RESULTS / f"{LANE}.md").write_text(text)
    js = {"rows": rows, "r_grid": list(gp2.R_GRID)}
    (RESULTS / f"{LANE}.json").write_text(json.dumps(js, indent=1, default=str) + "\n")
    return text


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    if argv[0] == "design":
        print(json.dumps(designs(), indent=1, default=str))
    elif argv[0] == "draw":
        draw(argv[1], argv[2])
    elif argv[0] == "report":
        print(report())
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
