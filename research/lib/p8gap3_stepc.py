"""Lane p8-gap-3, step C (custody scan, no numbers): run gate-power-custody's as-run audit
(`gpcustody_audit.py`) under the open-audit hook (`p8audit.py`) for every kept gate-power-2 / -3
row that no earlier audit covered, one capture module at a time (record research/p8-gap-3.md,
section 3, the method written before the run).

    uv run python -I research/lib/p8gap3_stepc.py <as-run tree 5c810d8e> <as-run tree 02cc8680>

Each run's JSON goes to `<cache>/p8-gap-3/audit/<module>[_<argv>]__<check>.json` (moved out of
gate-power-custody's audit folder, whose own files are restored from a copy taken before the
first run); the summary to `<cache>/p8-gap-3/stepC-summary.json`. A run that touches a P8-origin
path exits 3 (the hook), which the summary shows; per row only the index of its true fit among
the recorded calls, the later same-design calls and K are kept.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "src"))

GP2, GP3 = "gate-power-2", "gate-power-3"
# (module, argv, kept rows of the module's lane, as-run tree index, check); tree 0 = 5c810d8e
# (gate-power-2's captures, also the source of gate-power-3's W64, W114, R64 and R106), 1 = 02cc8680
SPECS: tuple[tuple[str, tuple[str, ...], str, int, str], ...] = (
    ("hhcredit1_r53", (), "R53", 0, GP2), ("insidertell1", (), "W107", 0, GP2),
    ("jstgates1", (), "W38,W39", 0, GP2), ("maturitywall1", (), "W116", 0, GP2),
    ("moneyasknown1", (), "R106b", 0, GP2), ("moneygrowth1", (), "W106", 0, GP2),
    ("newsunc1", (), "W111", 0, GP2), ("r111", (), "R111", 0, GP2),
    ("surveymfg1", (), "W113", 0, GP2), ("w41neg1", (), "W41n", 0, GP2),
    ("wide11_hp", (), "W22", 0, GP2), ("wide12_custody", (), "W23,W24", 0, GP2),
    ("wide12_spf", (), "W23,W24", 0, GP2), ("wide13", (), "W25,W26", 0, GP2),
    ("wide15", (), "W28", 0, GP2), ("wide17", (), "W29,W30", 0, GP2),
    ("wide21", (), "W35", 0, GP2), ("wide24", (), "W40", 0, GP2), ("wide25", (), "W41", 0, GP2),
    ("wide26", (), "W18,W43", 0, GP2), ("wide26_w18", (), "W18,W43", 0, GP2),
    ("wide27", (), "W44", 0, GP2), ("wide28", (), "W45,R45", 0, GP2),
    ("wide29", (), "W46", 0, GP2), ("wide30", (), "W47", 0, GP2),
    ("wide31", ("w49",), "W49", 0, GP2), ("wide33", (), "W57", 0, GP2),
    ("wide36", (), "W62", 0, GP2), ("wide38", (), "W65", 0, GP2), ("wide41", (), "W68", 0, GP2),
    ("wide42", (), "W69", 0, GP2), ("wide43", (), "W71", 0, GP2), ("wide44", (), "W72", 0, GP2),
    ("wide46", (), "W75", 0, GP2), ("wide48", (), "W77", 0, GP2),
    ("wide52", (), "W84,W85", 0, GP2), ("wide54", (), "W88", 0, GP2),
    ("wide56", (), "W89", 0, GP2), ("wide57", (), "W93", 0, GP2),
    ("wide62", (), "W103,W104", 0, GP2),
    ("wide37", (), "W64", 0, GP3), ("sentimenteu1", (), "W114", 0, GP3),
    ("reversal3rd1", (), "R64", 0, GP3), ("moneygrowth1", (), "R106", 0, GP3),
    ("beigebook1", ("real",), "W124", 1, GP3), ("cfosurvey1", (), "W112", 1, GP3),
    ("ecindustry1", (), "W117", 1, GP3), ("ecindustryrep1", (), "R117", 1, GP3),
    ("fedrecord1", ("real",), "W120", 1, GP3), ("fedtext1", ("real",), "W110", 1, GP3),
    ("ipasknown1", (), "W118", 1, GP3), ("polsurp1", ("real",), "W105", 1, GP3),
    ("polsurp2", ("real",), "W109", 1, GP3), ("spreadunseen1", ("real",), "W79", 1, GP3),
    ("tankanxc1", (), "W122", 1, GP3), ("sentimenteurep1", (), "R114", 1, GP3),
)  # fmt: skip


def main() -> None:  # pragma: no cover - needs the cache and the as-run checkouts
    from grimstrade.cache import cache_root

    trees = [Path(a).resolve() for a in sys.argv[1:3]]
    root = cache_root()
    aud = root / "gate-power-custody" / "audit"
    lane = root / "p8-gap-3"
    bak, out = lane / "audit-dir-before", lane / "audit"
    out.mkdir(parents=True, exist_ok=True)
    if not bak.exists():
        shutil.copytree(aud, bak)
    env = {k: v for k, v in os.environ.items() if k != "GRIMSTRADE_P8_REPRODUCE"}
    env.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    summ = []
    for mod, argv, gates, ti, chk in SPECS:
        tag = "_".join([mod, *argv])
        cmd = [sys.executable, "-I", str(HERE / "p8audit.py"), str(HERE / "gpcustody_audit.py"),
               str(trees[ti]), mod, *argv, "--gates", gates, "--check", chk]  # fmt: skip
        p = subprocess.run(cmd, cwd=REPO, env=env, capture_output=True, text=True, timeout=900)
        f = aud / f"{tag}.json"
        res = json.loads(f.read_text()) if f.exists() else {}
        if f.exists():
            shutil.move(f, out / f"{tag}__{chk}.json")
        if (bak / f"{tag}.json").exists():  # gate-power-custody's own file stays as it was
            shutil.copy2(bak / f"{tag}.json", f)
        rows = {
            g: (r["true_fit_index"], r["same_design_later"], r["K"])
            for g, r in res.get("rows", {}).items()
        }
        row = {"module": mod, "argv": list(argv), "check": chk, "tree": trees[ti].name,
               "exit": p.returncode, "calls": res.get("calls"),
               "err": str(res.get("err") or "")[:60],
               "cache_files_opened": res.get("cache_files_opened"),
               "refused": [x for x in p.stderr.splitlines() if x.startswith("p8audit:")],
               "rows": rows}  # fmt: skip
        summ.append(row)
        print(json.dumps(row), flush=True)
    (lane / "stepC-summary.json").write_text(json.dumps(summ, indent=1) + "\n")


if __name__ == "__main__":
    main()
