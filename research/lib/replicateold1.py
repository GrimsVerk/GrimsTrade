"""Lane replicate-old-1: reproducibility audit of six older gate records.

No new statistic is decided here (no card, no tries rows). Each gate is re-run from its committed
driver and the shared cache, offline (every HTTP(S) proxy points at a dead local port, so any
request fails), one subprocess at a time, with the driver's output folder redirected to
`<cache_root>/replicate-old-1/out/<gate>/`. The new result file is then compared line by line with
the committed one in `research/results/`.

Gates (two before W40, two W40-W80, two W80-W100; no private dataset in the gate's inputs):
    W27 (+ W28, same driver)  wide15.py      congress-workload.md, refund-runoff.md
    W38 (+ W39, same driver)  jstgates1.py   jst-gates-1.md
    W45                       wide28.py      arms-fear.md
    W47                       wide30.py      payout-ratio.md
    W89                       wide56.py      wide-56.md
    W91                       wide55.py      duration-sink.md (the W91 half of wide55.main,
                                             re-assembled below line for line; W90's half reads the
                                             quarantined P8 vintages and is not run)

    uv run python -I research/lib/replicateold1.py run [GATE ...]   # re-run into the cache
    uv run python -I research/lib/replicateold1.py compare          # -> results/replicate-old-1.md

wide15 reads `research/data/bars/*.csv` (cached Yahoo-origin bars, gitignored, read as they
are): link `research/data` to the wide-15 lane worktree's own copy before running.
"""

from __future__ import annotations

import difflib
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
RESULTS = HERE.parent / "results"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "src"))

from snaps import FED_H41_PIN, FRENCH_PIN, SHILLER_PIN, YAHOO_1D_PIN  # noqa: E402

DEAD = "http://127.0.0.1:9"  # discard port: nothing listens, every request fails at once
THREADS = "2"  # lane CPU cap: at most 2 worker processes; runs are serial


@dataclass(frozen=True)
class Gate:
    key: str
    gates: str  # gate ids the driver produces
    record: str  # record file (research/<record>.md)
    module: str
    files: tuple[str, ...]  # result files written by the driver
    inputs: tuple[str, ...]  # cache-root-relative inputs (sha256 checked against manifest.jsonl)
    env: tuple[tuple[str, str], ...] = ()


GATES = (
    Gate("W27", "W27, W28", "wide-15", "wide15", ("congress-workload.md", "refund-runoff.md"),
         ("wide-15/voteview/2026-11-24/HSall_rollcalls.csv",
          "wide-15/dts-refunds/2026-11-24/page-01.json",
          "wide-15/dts-refunds/2026-11-24/page-02.json")),
    Gate("W38", "W38, W39", "jst-gates-1", "jstgates1", ("jst-gates-1.md",),
         ("data-long-4/jst/JSTdatasetR6.xlsx",)),
    Gate("W45", "W45 (+ R45)", "wide-28", "wide28", ("arms-fear.md",),
         ("wide-28/nics/2026-11-26/nics-firearm-background-checks.csv",
          f"{FRENCH_PIN}/F-F_Research_Data_Factors_CSV.zip",
          f"{FRENCH_PIN}/F-F_Research_Data_Factors_daily_CSV.zip")),
    Gate("W47", "W47", "wide-30", "wide30", ("payout-ratio.md",),
         (f"{SHILLER_PIN}/ie_data.xls",
          f"{FRENCH_PIN}/F-F_Research_Data_Factors_CSV.zip",
          f"{FRENCH_PIN}/F-F_Research_Data_Factors_daily_CSV.zip")),
    Gate("W89", "W89", "wide-56", "wide56", ("wide-56.md",),
         ("treasury/tic-wide-56/s1_globl.txt",
          f"{FRENCH_PIN}/F-F_Research_Data_Factors_CSV.zip",
          f"{FRENCH_PIN}/F-F_Research_Data_Factors_daily_CSV.zip")),
    Gate("W91", "W91", "wide-55", "wide55", ("duration-sink.md",),
         (f"{FED_H41_PIN}/H41.zip", f"{YAHOO_1D_PIN}/TLT.json",
          f"{YAHOO_1D_PIN}/IEF.json")),
)  # fmt: skip


def cache_root() -> Path:
    from grimstrade.cache import cache_root as cr

    return cr()


def out_dir(key: str) -> Path:
    return cache_root() / "replicate-old-1" / "out" / key


# ------------------------------------------------------------------ run


BOOT = """
import sys, os
from pathlib import Path
sys.path.insert(0, {lib!r}); sys.path.insert(0, {src!r})
key, out = sys.argv[1], Path(sys.argv[2])
if key == "W38":
    import replicateold1 as r
    import jstgates1 as m
    m.OUT = out / Path(m.OUT).name
    m.main([])
    r.run_w38_lags(out)
elif key in ("W91", "W45"):
    import replicateold1 as r
    if key == "W91":
        r.run_w91(out)
    else:
        import wide28 as m
        m.RESULTS = out
        m.main()
        r.run_r45_phase(out)
else:
    import importlib
    m = importlib.import_module({mod!r})
    if hasattr(m, "OUT"):
        m.OUT = out / Path(m.OUT).name
    m.RESULTS = out
    sys.argv = [sys.argv[0]]
    m.main(sys.argv[1:]) if {mod!r} == "jstgates1" else m.main()
"""


def run_one(g: Gate) -> dict[str, object]:
    out = out_dir(g.key)
    out.mkdir(parents=True, exist_ok=True)
    env = {k: v for k, v in os.environ.items() if k not in ("DRY", "GATE")}
    env.update({"http_proxy": DEAD, "https_proxy": DEAD, "HTTP_PROXY": DEAD,
                "HTTPS_PROXY": DEAD, "no_proxy": "", "NO_PROXY": "",
                "OMP_NUM_THREADS": THREADS, "OPENBLAS_NUM_THREADS": THREADS,
                "MKL_NUM_THREADS": THREADS, **dict(g.env)})  # fmt: skip
    code = BOOT.format(lib=str(HERE), src=str(REPO / "src"), mod=g.module)
    t0 = time.time()
    p = subprocess.run(
        [sys.executable, "-I", "-c", code, g.key, str(out)],
        env=env, cwd=str(REPO), capture_output=True, text=True, check=False,
    )  # fmt: skip
    (out / "stdout.txt").write_text(p.stdout)
    (out / "stderr.txt").write_text(p.stderr)
    info = {"key": g.key, "rc": p.returncode, "seconds": round(time.time() - t0, 1),
            "err_tail": p.stderr.strip().splitlines()[-3:] if p.returncode else []}  # fmt: skip
    (out / "run.json").write_text(json.dumps(info, indent=1))
    return info


def run_w91(out: Path) -> None:  # pragma: no cover - needs the cache
    """The W91 half of `wide55.main` (real run, not DRY), same statements, output to `out`."""
    import glob
    import zipfile
    from dataclasses import replace
    from datetime import date

    import wide55 as w

    root = w.macro.cache_root()
    lines91: list[str] = []
    xml = zipfile.ZipFile(root / w.H41_ZIP).read("H41_data.xml").decode()
    h41 = w.parse_h41(xml, (w.H41_LONG, w.H41_MID, w.H41_TOT))
    del xml
    pages = [
        json.loads(Path(p).read_text())
        for p in sorted(glob.glob(str(root / w.MSPD_DIR / "mspd1-p*.json")))
    ]
    mspd = w.parse_mspd(pages)
    dlong = {w.wed_key(x): v for x, v in w.share_dose(h41[w.H41_LONG], mspd).items()}
    weds = sorted(x for x in h41[w.H41_LONG] if x.weekday() == 2)
    k0 = min(dlong)
    first91 = next(
        x for x in weds
        if all(w.wed_key(x) - k in dlong for k in w.SHIFTS91) and w.wed_key(x) - 105 >= k0
    )  # fmt: skip
    tlt = w.yahoo(root, "TLT")
    spec91 = w.Spec(h=4, lags=4, ctrl=("rv4", "rv52", "c4", "c52"), first=0, last=10**9)
    rows91 = w.tlt_rows(tlt, weds, first91, date(2025, 9, 24))
    wday = {w.wed_key(x): x for x in weds}
    g91 = w.Gate("W91", "duration-sink", rows91, dlong, w.SEED91, w.SHIFTS91, spec91, -1,
                 lambda k: str(wday.get(k, k)), lambda k: wday[k])  # fmt: skip
    lines91 += w.dose_head(g91, (date(2015, 1, 1), date(2009, 1, 1)), ("c52", "rv4"))

    r91 = w.run_gate(g91)
    c91 = []
    rows_h13 = w.tlt_rows(tlt, weds, first91, date(2025, 7, 23), end=93)
    c91.append(
        f"1. horizon 13 weeks, NW 12: {w.cell(g91, rows_h13, spec=replace(spec91, lags=12))}"
    )
    c91.append(f"2. no controls: {w.cell(g91, spec=replace(spec91, ctrl=()))}")
    dtot = {w.wed_key(x): v for x, v in w.share_dose(h41[w.H41_TOT], mspd).items()}
    c91.append(f"3. all Treasuries held / marketable as dose: {w.cell(g91, dose=dtot)}")
    dmid = {w.wed_key(x): v for x, v in w.share_dose(h41[w.H41_MID], mspd).items()}
    c91.append(f"4. 5-10-year bucket as dose: {w.cell(g91, dose=dmid)}")
    kcut = w.wed_key(date(2015, 1, 1))
    pre = {k: v for k, v in rows91.items() if k < kcut}
    post = {k: v for k, v in rows91.items() if k >= kcut}
    c91.append(f"5. rows to 2014-12: {w.cell(g91, pre)}; rows from 2015-01: {w.cell(g91, post)}")
    a, z = w.wed_key(date(2008, 9, 1)), w.wed_key(date(2009, 6, 30))
    no_gfc = {k: v for k, v in rows91.items() if not a <= k <= z}
    c91.append(f"6. without 2008-09 .. 2009-06: {w.cell(g91, no_gfc)}")
    ief = w.yahoo(root, "IEF")
    c91.append(
        f"7. IEF in place of TLT: {w.cell(g91, w.tlt_rows(ief, weds, first91, date(2025, 9, 24)))}"
    )
    ch52 = {k: dlong[k] - dlong[k - 52] for k in dlong if k - 52 in dlong}
    c91.append(f"8. 52-week change of D as dose: {w.cell(g91, dose=ch52)}")

    g, r, head, cells = g91, r91, lines91, c91
    text = [f"# {g.gid} `{g.name}` (wide-55; card research/cards/wide-55.md)", "",
            "## Dry run (as pushed before the real run)", "", *[f"- {x}" for x in head], "",
            "## Gate", "", *[f"- {x}" for x in w.result_block(g, r)], "",
            "## Shown cells (not gating)", "", *[f"- {x}" for x in cells], "",
            "Earlier-dose t's: " + ", ".join(f"{x:+.2f}" for x in r["ts_shift"]),  # type: ignore[attr-defined]
            ""]  # fmt: skip
    (out / "duration-sink.md").write_text("\n".join(text))


def run_r45_phase(out: Path) -> None:  # pragma: no cover - needs the cache
    """The note appended by hand to results/arms-fear.md (R45 with 40 phase surrogates, seed
    2745) has no committed code path; this re-builds it from wide28's own pieces: the R45 rows
    (2000-01 .. 2008-05), the gate's dose, `gatenull2.surrogate_doses(dose, "phase", 40, 2745)`."""
    import csv as _csv
    import zipfile

    import gatenull2
    import wide28 as m

    root = cache_root()
    with (root / m.NICS).open(newline="") as f:
        nrows = list(_csv.DictReader(f))
    dose = m.dose_series(m.parse_nics(nrows))
    with zipfile.ZipFile(root / m.FACTORS) as z:
        mkt = m.parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / m.DAILY) as z:
        daily = m.parse_daily(z.read(z.namelist()[0]).decode("latin-1"))
    rsp = m.Spec(first=m.REP_FIRST, last=m.REP_LAST)
    rrows = {k: r for k, r in m.build(mkt, daily, rsp).items() if k in dose}
    rb, rt, rn = m.fit(rrows, dose, rsp)
    sur = gatenull2.surrogate_doses(dose, "phase", m.N_SURR, m.SEED)
    rr = m.rank_high(rt, [m.fit(rrows, x, rsp)[1] for x in sur])
    gsp = m.Spec()
    grows = {k: r for k, r in m.build(mkt, daily, gsp).items() if k in dose}
    gt = m.fit(grows, dose, gsp)[1]
    gr = m.rank_high(gt, [m.fit(grows, x, gsp)[1] for x in sur])
    (out / "r45-phase.txt").write_text(
        f"R45 phase surrogates: b {rb:+.3f}, t {rt:+.2f}, {rn} rows, rank {rr} of 41; "
        f"W45 gate t {gt:+.2f} among the same phase surrogates: rank {gr} of 41\n"
    )


def run_w38_lags(out: Path) -> None:  # pragma: no cover - needs the cache
    """The record's post hoc line (W38 dose of year t-1 t -0.57; lags 2 and 3 -0.04, -0.10) was a
    reviewer's re-run with no committed output; re-built with jstgates1's own `stat` on the gate's
    rows and design, dose lagged k = 1, 2, 3 years."""
    import jstgates1 as m

    jst = m.load_jst()
    y = m.excess(jst["eq_tr"], jst["bill_rate"])
    hyper = {i: m.hyper_years(c) for i, c in jst["cpi"].items()}
    dp = jst["eq_dp"]
    w38, _ = m.gates(jst)
    z = m.cons_dose(jst)
    rows = m.base_rows(w38.countries, w38.years, y, z, dp, None, hyper)
    des = m.Design(rows, dp, None)
    fits = [(k, m.stat(des, y, z, k)) for k in (0, 1, 2, 3)]
    (out / "w38-lags.txt").write_text(
        "W38 dose lag k (0 = gate): "
        + "; ".join(f"k {k}: b {f.b:+.4f}, t {f.t:+.2f}, rows {f.n}" for k, f in fits)
        + "\n"
    )


# ------------------------------------------------------------------ compare

NUM = re.compile(r"[-+]?\d[\d,]*\.?\d*(?:e[-+]?\d+)?")


def _decimals(tok: str) -> int:
    t = tok.split("e")[0]
    return len(t.split(".")[1]) if "." in t else 0


def _val(tok: str) -> float:
    return float(tok.replace(",", ""))


def line_class(old: str, new: str) -> tuple[str, float]:
    """'rounding' when the two lines differ only in numbers, each by at most one unit of its
    last printed digit; else 'differs'. Also returns the largest absolute number gap."""
    if NUM.sub("#", old) != NUM.sub("#", new):
        return "differs", float("nan")
    a, b = NUM.findall(old), NUM.findall(new)
    worst, ok = 0.0, True
    for x, y in zip(a, b, strict=True):
        if x == y:
            continue
        d = abs(_val(x) - _val(y))
        worst = max(worst, d)
        if d > 1.0001 * 10.0 ** -max(_decimals(x), _decimals(y)):
            ok = False
    return ("rounding" if ok else "differs"), worst


def compare_file(old_p: Path, new_p: Path) -> dict[str, object]:
    if not new_p.exists():
        return {"file": old_p.name, "status": "not produced", "lines": 0, "diff": []}
    old = old_p.read_text().rstrip("\n").splitlines()
    new = new_p.read_text().rstrip("\n").splitlines()
    if old == new:
        return {"file": old_p.name, "status": "exact", "lines": len(old), "diff": []}
    sm = difflib.SequenceMatcher(a=old, b=new, autojunk=False)
    ops = [o for o in sm.get_opcodes() if o[0] != "equal"]
    if len(ops) == 1 and ops[0][0] == "delete" and ops[0][2] == len(old):
        # the committed file only has extra lines at its end, written by hand after the run
        tail = "\n".join(old[ops[0][1] :])
        note = {"class": "hand note (not code output)", "old": tail, "new": ""}
        return {
            "file": old_p.name,
            "status": "exact + hand note",
            "lines": len(old),
            "diff": [note],
        }
    status, diff = "rounding", []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        if tag == "replace" and i2 - i1 == j2 - j1:
            for o, n in zip(old[i1:i2], new[j1:j2], strict=True):
                c, gap = line_class(o, n)
                diff.append({"class": c, "gap": gap, "old": o, "new": n})
                if c == "differs":
                    status = "differs"
        else:
            status = "differs"
            diff.append({"class": tag, "old": "\n".join(old[i1:i2]), "new": "\n".join(new[j1:j2])})
    return {"file": old_p.name, "status": status, "lines": len(old), "diff": diff}


def manifest_shas(root: Path, wanted: set[str]) -> dict[str, str]:
    out: dict[str, str] = {}
    with (root / "manifest.jsonl").open() as f:
        for line in f:
            if not any(w in line for w in wanted):
                continue
            r = json.loads(line)
            if r.get("path") in wanted:
                out[r["path"]] = r["sha256"]  # the last entry for a path wins
    return out


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def input_checks(g: Gate, root: Path) -> list[str]:
    man = manifest_shas(root, set(g.inputs))
    out = []
    for rel in g.inputs:
        p = root / rel
        if not p.exists():
            out.append(f"{rel}: MISSING")
            continue
        s = sha(p)
        m = man.get(rel)
        tag = (
            "no manifest entry" if m is None else ("matches manifest" if m == s else "SHA DIFFERS")
        )
        out.append(f"{rel}: {tag} ({s[:12]})")
    if g.key == "W27":
        for sym in ("SPY", "QQQ", "IWM", "BTC", "ETH"):
            for sub in ("bars", "adj"):
                p = REPO / "research" / "data" / sub / f"{sym}.csv"
                if p.exists():
                    out.append(f"research/data/{sub}/{sym}.csv (wide-15 lane copy): {sha(p)[:12]}")
    if g.key == "W91":
        n = len(list((root / "fiscaldata" / "wide-55").glob("mspd1-p*.json")))
        out.append(f"fiscaldata/wide-55/mspd1-p*.json: {n} pages present")
    return out


def compare() -> str:
    root = cache_root()
    md = [
        "# replicate-old-1: re-run of six older gates against their committed result files",
        "",
        "Generated by `research/lib/replicateold1.py compare` (statistics only). 'exact': the "
        "re-run file equals the committed one line for line; 'rounding': only numbers differ, "
        "each by at most one unit of its last printed digit; 'differs': anything else.",
        "",
    ]
    summary = []
    for g in GATES:
        od = out_dir(g.key)
        run = json.loads((od / "run.json").read_text()) if (od / "run.json").exists() else None
        md += [f"## {g.key} ({g.gates}; record `{g.record}.md`, driver `{g.module}.py`)", ""]
        if run is None:
            md += ["- not run", ""]
            summary.append((g.key, "not run", ""))
            continue
        md.append(f"- exit code {run['rc']}, {run['seconds']} s")
        for e in run["err_tail"]:
            md.append(f"  - stderr: `{e}`")
        md += [f"- input {x}" for x in input_checks(g, root)]
        stats = []
        if (od / "r45-phase.txt").exists():
            x = (od / "r45-phase.txt").read_text().strip()
            md.append(
                f"- hand-appended R45 note, re-built: `{x}`"
                " (committed note: b +4.947, t +0.54, 101 rows, rank 17 of 41;"
                " gate-null.md: phase surrogates would have ranked the gate 1)"
            )
        if (od / "w38-lags.txt").exists():
            x = (od / "w38-lags.txt").read_text().strip()
            md.append(
                f"- post hoc lag line, re-built: `{x}`"
                " (record: k 1 t -0.57; lags 2 and 3 t -0.04 and -0.10)"
            )
        for f in g.files:
            c = compare_file(RESULTS / f, od / f)
            n_r = sum(1 for d in c["diff"] if d.get("class") == "rounding")  # type: ignore[union-attr]
            n_d = len(c["diff"]) - n_r  # type: ignore[arg-type]
            md.append(f"- `{f}`: **{c['status']}** ({c['lines']} lines; {n_r} rounding-only, "
                      f"{n_d} other differing lines)")  # fmt: skip
            for d in c["diff"]:  # type: ignore[attr-defined,union-attr]
                md.append(f"  - {d['class']}: committed `{d['old']}`")
                md.append(f"    re-run `{d['new']}`")
            stats.append(str(c["status"]))
        worst = (
            "exact"
            if all(s.startswith("exact") for s in stats)
            else (
                "rounding" if all(s.startswith(("exact", "rounding")) for s in stats) else "differs"
            )
        )
        summary.append((g.key, worst if run["rc"] == 0 else "cannot run", ", ".join(stats)))
        md.append("")
    md += ["## Summary", "", "| Gate | Overall | Per file |", "|---|---|---|"]
    md += [f"| {k} | {s} | {p} |" for k, s, p in summary]
    text = "\n".join(md) + "\n"
    (RESULTS / "replicate-old-1.md").write_text(text)
    return text


def main(argv: list[str]) -> None:
    if not argv or argv[0] not in ("run", "compare"):
        raise SystemExit(__doc__)
    if argv[0] == "run":
        keys = argv[1:] or [g.key for g in GATES]
        for g in GATES:
            if g.key in keys:
                print(json.dumps(run_one(g)), flush=True)
        return
    print(compare())


if __name__ == "__main__":
    main(sys.argv[1:])
