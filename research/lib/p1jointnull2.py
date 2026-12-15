"""p1-joint-null-2: #456's joint nulls on #571's stale-price-filtered P1 equity index.

    GRIMSTRADE_DATA=<cache root> uv run python -I research/lib/p8audit.py \
        research/lib/p1jointnull2.py run [--log] [--worlds N] [--workers K]
    ... p1jointnull2.py report [--log]     # re-render from the cached worlds

Card: research/cards/p1-joint-null-2.md. Data: private dataset P1 (never named in this public
repo; paths from the private registry, as `p1stocks1`). The filtered index (pairs whose start and
end months both show trading, A4z fill) is `p1staleownvol1`'s (PR #571), the joint nulls JAR1 /
JBB and the record's AR1 / BB are `p1jointnull1.draw` (PR #456), the statistics, falls, rotations
and clusters are the records' code; all unchanged. Only statistics leave the cache.
"""

from __future__ import annotations

import hashlib
import json
import multiprocessing as mp
import sys
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import harness  # noqa: E402
import insure1709 as i17  # noqa: E402
import p1bonds1 as yb  # noqa: E402
import p1jointnull1 as jn  # noqa: E402
import p1staleownvol1 as so  # noqa: E402

IDEA = "p1-joint-null-2"
WORLDS = jn.WORLDS
OUT = harness.RESEARCH / "results" / "p1-joint-null-2.md"
CACHE = "p1-joint-null-2/worlds.json"  # under the cache root; our own statistics only
PRIMARY = "robust-d0.20"
ORDER_KEYS = (PRIMARY, "robust-d0.25", "base-d0.20")
RECORD = jn.ORDER[2]  # #571's robust primary: "Holds, timing beyond autocorrelation"
TAIL = " (not exposure only)"
# #571's recorded values for the robust primary (3 decimals): the plumbing check.
REC571 = {"g": 0.277, "gcl": 0.269, "p_boot_cl": 0.000, "p_ar1": 0.000, "p_bb": 0.000}
REC571_CL = {"ar1": 0.001, "bb": 0.001}


# --- verdict rules (card; pure) ---


def base_verdict(v: str) -> str:
    """A verdict text without its '(not exposure only)' tail (#577's fix)."""
    return v[: -len(TAIL)] if v.endswith(TAIL) else v


def final_verdict(record: str, joint: str) -> str:
    return jn.weaker(base_verdict(record), base_verdict(joint))


def wording(p_j: float, p_jcl: float, p_boot_cl: float) -> str:
    """#456 / #577 wording outcome: A, B or C (same thresholds as the joint verdict)."""
    return jn.bond_wording(p_j, p_jcl, p_boot_cl)


def wording_note(res: dict[str, object], p_j: float, p_jcl: float, p_boot_cl: float) -> str:
    """Card: if JBB's median falls a cluster is not above BB's, the construction failed its
    purpose on this index and no wording changes, whatever the p values; otherwise the wording
    outcome is the p rule's (A, B or C)."""
    if jn.valid(res):
        return f"validity check passed: wording outcome ({wording(p_j, p_jcl, p_boot_cl)}) applies."
    return "**validity check failed: no wording change** (card)."


def plumbing_ok(obs: dict[str, float], p_ar1: float, p_bb: float, pc: dict[str, float]) -> bool:
    """The record's own nulls and observed values reproduce #571 at 3 decimals."""
    vals = {"g": obs["g"], "gcl": obs["gcl"], "p_boot_cl": obs["p_boot_cl"]}
    vals |= {"p_ar1": p_ar1, "p_bb": p_bb}
    if any(round(vals[k], 3) != v for k, v in REC571.items()):
        return False
    return all(round(pc[k], 3) == v for k, v in REC571_CL.items())


# --- runs ---


def runs() -> list[jn.Run]:
    c = so.setup()
    out: list[jn.Run] = []
    for which in ("robust", "base"):
        lv = so.levels_of(c.pairs(so.MODES[which]))
        segs = so.segs_of(lv)
        if which == "robust":
            cnts = yb.fall_counts(segs)
            if abs(cnts[yb.choose(cnts)].d - 0.20) > 1e-9:
                raise AssertionError("the robust ladder no longer picks d 20%: stop (card)")
        yb.attach_raw(segs, lv, 0)
        for d in (0.20, 0.25) if which == "robust" else (0.20,):
            key = f"{which}-d{d:.2f}"
            label = f"{so.LABEL[which]}, d {d:.0%}" + (" (deciding)" if key == PRIMARY else "")
            out.append(jn.Run(key, label, segs, d, 0, key == PRIMARY))
    return out


def compute(worlds: int, workers: int) -> dict[str, dict[str, object]]:
    jn._RUNS.clear()
    for r in runs():
        jn._RUNS[r.key] = r
    jobs = [
        (k, kind, worlds)
        for k, r in jn._RUNS.items()
        for kind in (("ar1", "bb", "jar1", "jbb") if r.deciding else ("jar1", "jbb"))
    ]
    out: dict[str, dict[str, object]] = {
        k: {"label": r.label, "d": r.d, "deciding": r.deciding, "obs": jn.observed(r).__dict__}
        for k, r in jn._RUNS.items()
    }
    with mp.get_context("fork").Pool(workers) as pool:
        for key, kind, ws in pool.imap_unordered(jn._job, jobs):
            out[key][kind] = ws
            print(key, kind, "done", flush=True)
    return out


# --- report ---


def verdict_lines(data: dict[str, dict[str, object]]) -> list[str]:
    res = data[PRIMARY]
    o = jn.Obs(**res["obs"])  # type: ignore[arg-type]
    pa = jn.p_of(jn.worlds_of(res, "ar1"), o.g, "g")
    pb = jn.p_of(jn.worlds_of(res, "bb"), o.g, "g")
    pc = {k: jn.p_of(jn.worlds_of(res, k), o.gcl, "gcl") for k in ("ar1", "bb")}
    if not plumbing_ok(res["obs"], pa, pb, pc):  # type: ignore[arg-type]
        raise SystemExit("plumbing check failed: the record's nulls do not reproduce #571 (card)")
    a, c = jn.pj(res, o, "g"), jn.pj(res, o, "gcl")
    joint = jn.stock_verdict(a, c, o.p_boot_cl)
    lines = [
        "## Verdict (card rules, kill-only)",
        "",
        f"- Plumbing: observed G {o.g:+.3f}, G_cl {o.gcl:+.3f}, p_boot_cl {o.p_boot_cl:.3f}; "
        f"record's nulls p G {pa:.3f} / {pb:.3f}, p G_cl {pc['ar1']:.3f} / {pc['bb']:.3f}: "
        "reproduce #571.",
        f"- Validity (JBB median falls a cluster above BB's): {jn.valid(res)}.",
        f"- Robust index, d 20%: p_J G {a:.3f}, p_J G_cl {c:.3f}, p_boot_cl {o.p_boot_cl:.3f}. "
        f"Joint verdict: {joint}; record: {RECORD}; final (weaker): "
        f"**{final_verdict(RECORD, joint)}**. Wording outcome by the p rule "
        f"({wording(a, c, o.p_boot_cl)}); {wording_note(res, a, c, o.p_boot_cl)}",
    ]
    for k in ORDER_KEYS[1:]:
        r = data[k]
        ok = jn.Obs(**r["obs"])  # type: ignore[arg-type]
        lines.append(
            f"- Description, {r['label']}: p_J G {jn.pj(r, ok, 'g'):.3f}, p_J G_cl "
            f"{jn.pj(r, ok, 'gcl'):.3f} (no verdict change)."
        )
    return [*lines, ""]


def report(data: dict[str, dict[str, object]]) -> list[str]:
    head = [
        "# p1-joint-null-2: the filtered P1 equity index's timing against joint nulls",
        "",
        "Card: `cards/p1-joint-null-2.md`. Written by `lib/p1jointnull2.py`. Data: private dataset "
        "P1 (London equities 1869-1926; raw data never committed). Index: p1-stale-ownvol-1's "
        "(pairs with both ends traded, A4z fill; base = unfiltered A4z). Nulls: p1-joint-null-1's "
        "(JAR1 seed 20, JBB seed 21; AR1 seed 0, BB seed 1 as the record). G = fall-weighted "
        "timing gap, G_cl = cluster-weighted gap; p = share of worlds with the statistic at least "
        "the observed; p_J = larger of JAR1 and JBB.",
        "",
    ]
    body = jn.report(data)[4:]  # the summary and distribution tables, #456's layout
    return head + verdict_lines(data) + body


def note_row(data: dict[str, dict[str, object]], now: str) -> str:
    """The joint-null `note` row as the code writes it now. It no longer regenerates the row
    logged at 2026-12-15 15:17: that row was written by the first version, which named the p
    rule's wording outcome without the card's validity consequence. `tries.md` is append-only,
    so that row stays as logged and an appended note row records the consequence; a re-run with
    `--log` would add this form as a new row (the de-duplication matches the third cell only)."""
    res = data[PRIMARY]
    o = jn.Obs(**res["obs"])  # type: ignore[arg-type]
    a, c = jn.pj(res, o, "g"), jn.pj(res, o, "gcl")
    joint = jn.stock_verdict(a, c, o.p_boot_cl)
    return (
        f"| {now} | {IDEA} | joint-resampling null (card, kill-only, re-scoring, not a try) of "
        f"p1-stale-ownvol-1's robust index (stocks, both ends traded, d 20%): G {o.g:+.3f} p_J "
        f"{a:.3f}, G_cl {o.gcl:+.3f} p_J_cl {c:.3f}, p_boot_cl {o.p_boot_cl:.3f} (larger of JAR1 "
        f"and JBB, {len(res['jbb'])} worlds each); joint verdict {joint}; final "  # type: ignore[arg-type]
        f"{final_verdict(RECORD, joint)} (record: {RECORD}); wording outcome "
        f"({wording(a, c, o.p_boot_cl)}) by the p rule; validity check (JBB clusters more than "
        f"BB) {'passed' if jn.valid(res) else 'failed, so no wording change'}; "
        "research/p1-joint-null-2.md"
        " | note | train | - | - | - | - | - | - |\n"
    )


def main(argv: Sequence[str]) -> None:
    worlds = int(argv[argv.index("--worlds") + 1]) if "--worlds" in argv else WORLDS
    workers = int(argv[argv.index("--workers") + 1]) if "--workers" in argv else 3
    if not argv or argv[0] not in ("run", "report", "time"):
        print(__doc__)
        return
    if argv[0] == "time":  # code path and run time only: nothing is printed or kept
        t0 = datetime.now(UTC)
        compute(worlds, workers)
        print("seconds:", round((datetime.now(UTC) - t0).total_seconds()))
        return
    path = i17.cache_root() / CACHE
    if argv[0] == "run":
        data = compute(worlds, workers)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data))
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        (path.parent / "MANIFEST.sha256").write_text(f"{digest}  {path.name}\n")
    data = json.loads(path.read_text())
    data = {k: data[k] for k in ORDER_KEYS}
    text = report(data)
    OUT.write_text("\n".join(text) + "\n")
    print("\n".join(text))
    if "--log" in argv:
        now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
        row = note_row(data, now)
        body = harness.TRIES.read_text()
        if row.split(" | ")[2][:90] not in body:
            with harness.TRIES.open("a") as f:
                f.write(row)
            print("rows logged: 1")


if __name__ == "__main__":
    main(sys.argv[1:])
