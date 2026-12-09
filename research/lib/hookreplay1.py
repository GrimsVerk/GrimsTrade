"""hook-replay-1: replay recorded numbers under the open-audit hook (card
`research/cards/hook-replay-1.md`, pushed before any replay).

Two jobs, both one process at a time:

    uv run python -I research/lib/hookreplay1.py run <item> [--backup <rel> ...] -- <script> [args]
        runs `p8audit.py <script> [args]` with GRIMSTRADE_P8_REPRODUCE unset (or `--flag <gate>`),
        logs exit code, refusals and time, saves `git diff` of research/results/ and restores it.
    uv run python -I research/lib/hookreplay1.py capture gp2|gp3 [module ...]
        re-captures each stored gate-power capture under the hook into
        `<cache>/hook-replay-1/<gp2|gp3>/` and compares it with the stored pickle.

Logs and the run list (`runs.jsonl`) go to `<cache root>/hook-replay-1/`; nothing in the repo
changes (a rewritten results file is restored from git after its diff is saved). Never opens a
P8-origin file itself: stored captures whose path is P8-origin are skipped and listed. Statistics
only: the logs hold what the replayed scripts print (results tables, never raw rows).
"""

from __future__ import annotations

import json
import os
import pickle
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
ENV = "GRIMSTRADE_P8_REPRODUCE"
SUBS = {"gp2": "gate-power-2/capture", "gp3": "gate-power-3/capture"}


def root() -> Path:  # pragma: no cover - needs local.toml
    sys.path.insert(0, str(REPO / "src"))
    from grimstrade.cache import cache_root

    return cache_root()


def lane_dir(*sub: str) -> Path:  # pragma: no cover - needs local.toml
    d = root().joinpath("hook-replay-1", *sub)
    d.mkdir(parents=True, exist_ok=True)
    return d


def child_env(flag: str | None) -> dict[str, str]:
    """The environment of a replay: the reproduction flag unset unless named; one thread."""
    env = {k: v for k, v in os.environ.items() if k != ENV}
    if flag:
        env[ENV] = flag
    for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        env[k] = "1"
    return env


def refusals(stderr: str) -> list[str]:
    """The hook's summary lines (`p8audit: N P8-origin path(s) refused: ...`)."""
    return [ln for ln in stderr.splitlines() if ln.startswith("p8audit:")]


def compare_calls(old: list[dict[str, Any]], new: list[dict[str, Any]]) -> dict[str, Any]:
    """Two capture call lists: same length, keys and arrays; the largest t gap."""
    out: dict[str, Any] = {"n_old": len(old), "n_new": len(new), "equal": len(old) == len(new)}
    gap = 0.0
    for a, b in zip(old, new, strict=False):
        if set(a) != set(b):
            out["equal"] = False
            continue
        for k in a:
            va, vb = a[k], b[k]
            if isinstance(va, np.ndarray) or isinstance(vb, np.ndarray):
                xa, xb = np.asarray(va), np.asarray(vb)
                same = xa.shape == xb.shape and (
                    np.array_equal(xa, xb, equal_nan=True)
                    if xa.dtype.kind in "fc"
                    else np.array_equal(xa, xb)
                )
                if k in ("ts",) and xa.shape == xb.shape and xa.dtype.kind == "f":
                    d = np.abs(xa - xb)
                    gap = max(gap, float(np.nanmax(d)) if d.size else 0.0)
            elif isinstance(va, float) and isinstance(vb, float):
                same = va == vb or (np.isnan(va) and np.isnan(vb))
                if k == "t":
                    gap = max(gap, abs(va - vb))
            else:
                same = va == vb
            if not same:
                out["equal"] = False
    out["t_gap"] = gap
    return out


def log_run(rec: dict[str, Any]) -> None:  # pragma: no cover - needs the cache
    with (lane_dir() / "runs.jsonl").open("a") as f:
        f.write(json.dumps(rec) + "\n")


def run(item: str, flag: str | None, backup: list[str], cmd: list[str]) -> int:  # pragma: no cover
    r = root()
    for rel in backup:
        src = r / rel
        dst = lane_dir("before", item) / Path(rel).name
        if src.exists() and not dst.exists():  # the first copy is the one before any replay
            shutil.copy2(src, dst)
    t0 = time.time()
    p = subprocess.run(
        ["uv", "run", "python", "-I", str(HERE / "p8audit.py"), *cmd],
        cwd=REPO, env=child_env(flag), capture_output=True, text=True,
    )  # fmt: skip
    secs = time.time() - t0
    tag = f"{item}-{len(list(lane_dir('logs').glob(item + '-*.out')))}"
    (lane_dir("logs") / f"{tag}.out").write_text(p.stdout)
    (lane_dir("logs") / f"{tag}.err").write_text(p.stderr)
    res = REPO / "research" / "results"
    diff = subprocess.run(["git", "diff", "--", str(res)], cwd=REPO, capture_output=True,
                          text=True).stdout  # fmt: skip
    new = subprocess.run(["git", "ls-files", "--others", "--exclude-standard", str(res)],
                         cwd=REPO, capture_output=True, text=True).stdout.split()  # fmt: skip
    (lane_dir("logs") / f"{tag}.diff").write_text(diff)
    changed = subprocess.run(["git", "diff", "--name-only", "--", str(res)], cwd=REPO,
                             capture_output=True, text=True).stdout.split()  # fmt: skip
    if changed:
        subprocess.run(["git", "checkout", "--", *changed], cwd=REPO, check=True)
    for f in new:  # a results file the script created: kept in the lane dir, not in the repo
        shutil.move(str(REPO / f), str(lane_dir("logs") / f"{tag}-{Path(f).name}"))
    rec = {"item": item, "tag": tag, "cmd": cmd, "flag": flag or "", "exit": p.returncode,
           "refusals": refusals(p.stderr), "secs": round(secs, 1), "changed": changed,
           "created": new}  # fmt: skip
    log_run(rec)
    print(json.dumps(rec, indent=1))
    return p.returncode


def capture_one(kind: str, module: str, argv: list[str]) -> None:  # pragma: no cover
    """In a child under the hook: one capture, written to the lane dir instead of the stored one."""
    sys.path.insert(0, str(HERE))
    out = lane_dir(kind, "capture")
    if kind == "gp2":
        import gatepower2_capture as cap

        cap.cache_dir = lambda: out  # type: ignore[assignment]
        cap.run(module, argv)
    else:
        import gatepower3 as g3

        g3.cache_dir = lambda sub="": out if sub else out.parent  # type: ignore[assignment,misc]
        g3.capture(module, argv)


def capture_all(kind: str, only: list[str]) -> None:  # pragma: no cover - needs the cache
    sys.path.insert(0, str(HERE))
    import snaps

    r = root()
    stored = r / SUBS[kind]
    out = lane_dir(kind, "capture")
    for f in sorted(os.listdir(stored)):
        rel = f"{SUBS[kind]}/{f}"
        if snaps.p8_origin(rel):
            log_run({"item": kind, "file": f, "skipped": "P8-origin stored capture"})
            continue
        with (stored / f).open("rb") as fh:
            old = pickle.load(fh)
        if only and old["module"] not in only:
            continue
        t0 = time.time()
        p = subprocess.run(
            ["uv", "run", "python", "-I", str(HERE / "p8audit.py"), str(Path(__file__)),
             "capone", kind, old["module"], *old["argv"]],
            cwd=REPO, env=child_env(None), capture_output=True, text=True,
        )  # fmt: skip
        newf = out / f
        rec: dict[str, Any] = {"item": kind, "file": f, "module": old["module"],
                               "argv": old["argv"], "exit": p.returncode,
                               "refusals": refusals(p.stderr),
                               "secs": round(time.time() - t0, 1)}  # fmt: skip
        if newf.exists():
            with newf.open("rb") as fh:
                new = pickle.load(fh)
            rec.update(compare_calls(old["calls"], new["calls"]))
            rec["err_old"], rec["err_new"] = old["err"][:120], new["err"][:120]
            rec["err_equal"] = _err_key(old["err"]) == _err_key(new["err"])
        else:
            rec["missing"] = True
            (lane_dir("logs") / f"{kind}-{f}.err").write_text(p.stderr[-4000:])
        log_run(rec)
        print(json.dumps({k: v for k, v in rec.items() if k not in ("argv",)}))


def check_on_recaptures(kind: str) -> None:  # pragma: no cover - needs the cache
    """`gatepower2.check` / `gatepower3.check` on this lane's re-captures (the stored captures and
    the stored check.json are not touched); writes `<lane>/<kind>/check.json` and compares it,
    row by row, with the stored `check.json` of the original lane."""
    sys.path.insert(0, str(HERE))
    import gatepower2 as g2

    lane2 = lane_dir("gp2")
    g2.cache_dir = lambda sub="": lane_dir("gp2", sub) if sub else lane2  # type: ignore[assignment,misc]
    # gatepower2.load raises at the first P8-built gate (p8_guard, flag unset) and stops the whole
    # check; here a refusal by the reader's own guard becomes that row's "not re-run" reason.
    import snaps

    o_load = g2.load

    def load(gid: str) -> Any:
        try:
            return o_load(gid)
        except snaps.P8QuarantineError as e:
            return None, f"refused by p8_guard: {str(e)[:60]}"

    g2.load = load  # type: ignore[assignment]
    if kind == "gp2":
        g2.check()
        stored = root() / "gate-power-2" / "check.json"
    else:
        import gatepower3 as g3

        lane3 = lane_dir("gp3")
        g3.cache_dir = lambda sub="": lane_dir("gp3", sub) if sub else lane3  # type: ignore[assignment,misc]
        g3.check()
        stored = root() / "gate-power-3" / "check.json"
    new = json.loads((lane_dir(kind) / "check.json").read_text())
    old = json.loads(stored.read_text())
    keys = ("ok", "t", "n", "T", "M", "lags", "K", "n_eff")
    for gid in sorted(set(old) | set(new)):
        a, b = old.get(gid, {}), new.get(gid, {})
        same = all(a.get(k) == b.get(k) for k in keys)
        rec = {"item": f"{kind}-check", "gid": gid, "same": same, "ok_old": a.get("ok"),
               "ok_new": b.get("ok"), "t_old": a.get("t"), "t_new": b.get("t"),
               "why_new": str(b.get("why", ""))[:160]}  # fmt: skip
        log_run(rec)
        print(json.dumps(rec))


def _err_key(err: str) -> str:
    """An error text without machine paths (a FileNotFoundError names the full path)."""
    return err.split(":")[0]


def main(argv: list[str]) -> None:  # pragma: no cover - needs the cache
    if argv[0] == "run":
        i = argv.index("--")
        opts, cmd = argv[2:i], argv[i + 1 :]
        backup = [opts[j + 1] for j in range(len(opts)) if opts[j] == "--backup"]
        flag = next((opts[j + 1] for j in range(len(opts)) if opts[j] == "--flag"), None)
        raise SystemExit(run(argv[1], flag, backup, cmd))
    if argv[0] == "capture":
        capture_all(argv[1], argv[2:])
    elif argv[0] == "check":
        check_on_recaptures(argv[1])
    elif argv[0] == "capone":
        capture_one(argv[1], argv[2], argv[3:])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
