"""Lane gate-power-custody, step 2 (audit, no numbers): did a gate-power-2 / -3 capture open a
P8-origin path at run time, and before or after the row's own fits?

Re-runs one gate module's capture step exactly as gate-power-2 / -3 ran it (the module as
`__main__` from a checkout of the code AS RUN, `gatepower.dk_fit` and `wide11_events.ols_dk`
wrapped, network blocked, repo writes sent to a scratch sink, at most 400 recorded calls), in a
fresh process, under an audit hook that BLOCKS every P8-origin open (`snaps.p8_origin` of the
current tree; the hook raises before any byte is read; folder listings are noted, not
blocked). No P8-origin value is read, no
draw is made, no statistic is computed: per call only its t, its row count, its column count,
lags and dose column are kept, to tell whether the row's true fit (the t and rows of
gate-power-2's / -3's `check.json`) and its shifted fits were reached before the first P8 touch.

    uv run python -I research/lib/gpcustody_audit.py <old tree> <module> [argv ...] \
        --gates W32,R32 --check <gate-power-2 or -3>

Prints a summary with P8 series as public keys (`snaps.p8_key`), never P8's own names or
folders: a copy without a public key is shown as an opaque hash. Cached inputs are untrusted
downloads: run with `python -I`. The JSON goes to `<cache>/gate-power-custody/audit/`.
"""

from __future__ import annotations

import argparse
import ast
import builtins
import hashlib
import io
import json
import os
import re
import runpy
import socket
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
MAX_CALLS = 400
T_TOL = 1e-6
DATED = ("19", "20")


class Enough(Exception):
    """Raised inside the gate once MAX_CALLS calls are recorded."""


class P8Blocked(PermissionError):
    """Raised by the audit hook on a P8-origin open or listing (nothing read)."""


def match_true(calls: list[dict[str, Any]], t: float, n: int) -> int | None:
    """Index of the first recorded call whose t (or one of its ts) equals `t` within T_TOL,
    preferring one on `n` rows (the adapter's row count can be smaller), else None."""
    hits = [i for i, c in enumerate(calls) if any(abs(x - t) < T_TOL for x in c["ts"])]
    same_n = [i for i in hits if calls[i]["n"] == n]
    return (same_n or hits or [None])[0]


def same_design(calls: list[dict[str, Any]], i: int) -> int:
    """Number of later calls with the true fit's row count, column count, lags and dose column
    (the candidates gate-power-2 searched for shifted fits)."""
    c0 = calls[i]
    key = (c0["n"], c0["k"], c0["lags"], c0["j"])
    return sum(1 for c in calls[i + 1 :] if (c["n"], c["k"], c["lags"], c["j"]) == key)


def label_parts(parts: tuple[str, ...], dirnames: tuple[str, ...], key: Any) -> str:
    """Public label of a P8 path: the public key of each non-date part below the P8 folder, or
    an opaque hash for a part without one. Never returns a P8 folder name or own id."""
    out = []
    seen = False
    for p in parts:
        if any(p == n or p.startswith(n + "-") for n in dirnames):
            seen = True
            continue
        if not seen or p[:2] in DATED and p[4:5] == "-":
            continue
        stem = p.rsplit(".", 1)[0] if "." in p else p
        pub = key(stem)
        opaque = "unkeyed#" + hashlib.sha256(stem.encode()).hexdigest()[:8]
        out.append(pub if pub != stem else opaque)
    return "/".join(out) or "P8 folder listing"


def rebuild(gid: str) -> None:  # pragma: no cover - needs the cache and an old checkout
    """Review check (gate-power-custody, after review of #550): build ONE row's gate from the
    as-run module's own functions, without the module's other gates or shown cells, and run its
    `run_gate` (true fit, shifted fits, surrogates). Mirrors the as-run `main()` lines of that
    gate (wide-58 W95, wide-59 W98, wide-60 W99 / W100, wide-61 W101) and nothing else."""
    import zipfile

    from grimstrade.cache import cache_root

    root = cache_root()
    mod = {"W95": "wide58", "W98": "wide59", "W99": "wide60", "W100": "wide60", "W101": "wide61",
           "W59": "wide34"}  # fmt: skip
    m = __import__(mod[gid])
    if gid == "W59":  # p8-gap-3: wide34.main's gate lines; not its counts or W55-dose correlation
        h = m.h
        rels = m.load_rels()
        first = next(r for r in rels if r.name == m.hv.FIRST_RELEASE)
        dose = h.demean(m.doses(rels, first))
        rets_all, _rf = h.load_rets(0)
        e = m.excess(m.hv.restrict(rets_all))
        spec = h.Spec()
        rows = h.base_rows(e, dose, spec)
        h.fit(rows, dose, spec)
        for k in h.SHIFTS:
            h.fit(rows, dose, spec, k)
        for s in h.surrogates(dose, seed=m.SEED):
            h.fit(rows, s, spec)
        safe = h.demean(m.doses(rels, first, extra={c: m.SAFE_EXTRA for c in m.FLAGGED}))
        h.fit(h.base_rows(e, safe, spec), safe, spec)
        return
    if gid == "W95":  # publisher B gold holdings, the gold price; no French factor file here
        from grimstrade import privdata

        dose = m.vault_dose(m.parse_pubb((root / privdata.text("P13", "gold_world")).read_text()))
        gold = m.parse_gold((root / m.GOLD_FILE).read_text())
        spec = m.Spec(h=1, lags=2, ctrl=("c1", "c12", "v12"), first=0, last=10**9)
        g = m.Gate(gid, gid, m.gold_rows(gold, m.mi(1975, 1), m.mi(2025, 8)), dose, m.SEED95,
                   m.SHIFTS, spec, 1, m.m_label, lambda k: m.m_end(k))  # fmt: skip
        m.run_gate(g)
        return
    with zipfile.ZipFile(root / m.FACTORS) as z:
        mkt = m.parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / m.DAILY) as z:
        daily = m.parse_daily(z.read(z.namelist()[0]).decode("latin-1"))
    if gid == "W98":
        from datawide2 import read_xlsx_rows

        dose = m.asknown(m.parse_vintages([r for r in read_xlsx_rows(root / m.PHIL) if r]))
        spec = m.Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=m.ROWS98[0], last=m.ROWS98[1])
        seed, sign = m.SEED98, -1
    elif gid == "W101":
        from datawide2 import read_xlsx_rows

        inv = m.parse_vintages([r for r in read_xlsx_rows(root / f"{m.PHIL}/rinvbfQvQd.xlsx") if r])
        out = m.parse_vintages(
            [r for r in read_xlsx_rows(root / f"{m.PHIL}/routputQvQd.xlsx") if r]
        )
        dose = m.invest_asknown(inv, out)
        spec = m.Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=m.ROWS101[0], last=m.ROWS101[1])
        seed, sign = m.SEED101, -1
    else:
        import p8sub

        # the series ids exactly as the as-run main() names them (read from its source, so
        # this file names no P8 id): the first tuple is W99's, the second W100's
        src = Path(m.__file__).read_text()
        tup = re.search(r"safe_ids, nc_ids = (\(.*?\)), (\(.*?\))  #", src, re.S)
        assert tup is not None
        ids = ast.literal_eval(tup.group(1) if gid == "W99" else tup.group(2))
        ser = {s: m.monthly(m.parse_p8_csv(p8sub.read_copy(root, f"{m.P8}/{s}.csv")), 10**9)
               for s in ids}  # fmt: skip
        fn = m.safe_share if gid == "W99" else m.noncore_share
        dose = m.gap_dose(m.combine(ser, fn))
        lo, hi = m.ROWS99 if gid == "W99" else m.ROWS100
        spec = m.Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=lo, last=hi)
        seed, sign = (m.SEED99, 1) if gid == "W99" else (m.SEED100, -1)
    rows = m.build(mkt, daily, spec)
    g = m.Gate(gid, gid, rows, dose, seed, m.SHIFTS, spec, sign, m.m_label,
               lambda k: m.m_end(k + 1))  # fmt: skip
    m.run_gate(g)


def main() -> None:  # pragma: no cover - needs the cache and an old checkout
    ap = argparse.ArgumentParser()
    ap.add_argument("tree")
    ap.add_argument("module")
    ap.add_argument("argv", nargs="*")
    ap.add_argument("--gates", required=True)
    ap.add_argument("--check", required=True, choices=["gate-power-2", "gate-power-3"])
    ap.add_argument("--rebuild", action="store_true", help="build only the one gate in --gates")
    a = ap.parse_args()
    tree = Path(a.tree).resolve()

    # current tree: the P8 classifier and labels (private names resolved here, never printed)
    sys.path[:0] = [str(HERE), str(REPO / "src")]
    import snaps  # noqa: I001
    from grimstrade.cache import cache_root

    root = cache_root()
    dirnames = snaps._p8_dir_names()
    snaps._p8_ids()
    p8_origin, p8_key = snaps.p8_origin, snaps.p8_key
    check = json.loads((root / a.check / "check.json").read_text())
    targets = {g: (float(check[g]["t"]), int(check[g]["n"])) for g in a.gates.split(",")}
    out_dir = root / "gate-power-custody" / "audit"
    out_dir.mkdir(parents=True, exist_ok=True)
    sink = root / "gate-power-custody" / "sink" / a.module
    sink.mkdir(parents=True, exist_ok=True)
    secret = [n for n in dirnames if not n.startswith("<")]

    def scrub(s: str) -> str:
        for n in secret:
            s = s.replace(n, "<P8>")
        return s

    # switch to the old tree's code
    for m in [m for m in sys.modules if m == "snaps" or m.split(".")[0] == "grimstrade"]:
        del sys.modules[m]
    sys.path[:] = [str(tree / "research" / "lib"), str(tree / "src")] + [
        p for p in sys.path if p not in (str(HERE), str(REPO / "src"))
    ]
    os.chdir(tree)

    calls: list[dict[str, Any]] = []
    touches: list[dict[str, Any]] = []
    opened: set[str] = set()
    listings: set[str] = set()

    def hook(event: str, args: tuple[Any, ...]) -> None:
        if event not in ("open", "os.listdir", "os.scandir") or not args:
            return
        f = args[0]
        if not isinstance(f, (str, os.PathLike)):
            return
        p = os.path.abspath(os.fspath(f))
        why = p8_origin(p)
        if why is None:
            if p.startswith(str(root) + os.sep):
                opened.add(os.path.relpath(p, root))
            return
        lab = label_parts(Path(p).parts, dirnames, p8_key) if why == "raw" else f"draws of {why}"
        if event != "open":  # a folder listing reads no value: noted, not blocked
            listings.add(lab)
            return
        touches.append({"event": event, "series": lab, "after_calls": len(calls)})
        raise P8Blocked("gate-power-custody audit: P8-origin path blocked")

    def refuse(*_a: Any, **_k: Any) -> Any:
        raise OSError("gate-power-custody: network blocked")

    socket.socket.connect = refuse  # type: ignore[method-assign]
    socket.create_connection = refuse  # type: ignore[assignment]
    socket.getaddrinfo = refuse  # type: ignore[assignment]
    orig_open = io.open

    def guarded(file: Any, mode: str = "r", *x: Any, **k: Any) -> Any:
        if isinstance(file, (str, os.PathLike)) and any(c in mode for c in "wax+"):
            p = os.path.abspath(os.fspath(file))
            if p.startswith(str(tree) + os.sep):
                q = sink / os.path.relpath(p, tree)
                q.parent.mkdir(parents=True, exist_ok=True)
                file = str(q)
        return orig_open(file, mode, *x, **k)

    builtins.open = guarded
    io.open = guarded  # type: ignore[assignment]
    import gatepower as gpw
    import numpy as np
    import wide11_events as e11

    o_dk, o_ols = gpw.dk_fit, e11.ols_dk

    def dk(x: Any, y: Any, period: Any, lags: int, j: int) -> Any:
        res = o_dk(x, y, period, lags, j)
        xx = np.asarray(x)
        calls.append({"f": "dk", "n": int(xx.shape[0]), "k": int(xx.shape[1]), "lags": int(lags),
                      "j": int(j), "ts": [float(res[1])]})  # fmt: skip
        if len(calls) >= MAX_CALLS:
            raise Enough
        return res

    def ols(cols: Any, y: Any, week: Any, lags: int) -> Any:
        res = o_ols(cols, y, week, lags)
        calls.append({"f": "ols", "n": int(len(y)), "k": len(cols), "lags": int(lags), "j": -1,
                      "ts": [float(v) for v in np.asarray(res[1]).ravel()]})  # fmt: skip
        if len(calls) >= MAX_CALLS:
            raise Enough
        return res

    gpw.dk_fit = dk  # type: ignore[assignment]
    e11.ols_dk = ols  # type: ignore[assignment]
    sys.addaudithook(hook)
    err = ""
    sys.argv = [a.module, *a.argv]
    stdout = sys.stdout
    sys.stdout = io.StringIO()  # the gate's own report is not needed (and may print numbers)
    try:
        if a.rebuild:
            rebuild(a.gates)
        else:
            runpy.run_module(a.module, run_name="__main__", alter_sys=True)
    except Enough:
        err = "stopped at MAX_CALLS"
    except (Exception, SystemExit) as e:  # noqa: BLE001 - a gate's failure is data here
        err = scrub(f"{type(e).__name__}: {str(e)[:200]}")
    finally:
        sys.stdout = stdout
    first = touches[0]["after_calls"] if touches else None
    rows = {}
    for g, (t, n) in targets.items():
        i = match_true(calls, t, n)
        rows[g] = {
            "true_fit_index": i,
            "same_design_later": None if i is None else same_design(calls, i),
            "K": int(check[g].get("K", 0)),
            "before_first_p8": None if i is None else (first is None or i < first),
        }
        if i is None and calls:  # reproduction diagnostic: the closest recorded call
            gaps = [(min(abs(x - t) for x in c["ts"]), k) for k, c in enumerate(calls)]
            gap, k = min(gaps)
            rows[g]["nearest"] = {"index": k, "n": calls[k]["n"], "n_true": n, "t_gap": gap}
    res = {"module": a.module, "argv": a.argv,
           "calls": len(calls), "err": err, "p8_touches": touches[:20],
           "p8_touch_count": len(touches), "first_p8_after_calls": first,
           "p8_listings": sorted(listings),
           "cache_files_opened": len(opened), "rows": rows}  # fmt: skip
    tag = "_".join([a.module, *a.argv] + (["rebuild", a.gates] if a.rebuild else []))
    (out_dir / f"{tag}.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res))


if __name__ == "__main__":
    main()
