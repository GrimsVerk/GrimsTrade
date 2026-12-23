"""The one locked test (terms.py). Coordinator only, once, when all 100 days exist.
usage: sealed.py FOLDER_OF_ZIPS WORK_FOLDER
rehearsal on practice days: sealed.py FOLDER WORK rehearse FIRST LAST CUT ASSETS
Stops if anything is missing or changed. Scores are saved one by one, so a stopped run carries on where it was."""

import os, sys, json, pickle, subprocess

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    import terms

    folder, out = sys.argv[1:3]
    base = os.path.abspath(os.environ.get("STORM_BASE") or os.environ.get("STORM_DATA") or f"{here}/../../storm-data")
    reh = sys.argv[3:4] == ["rehearse"]
    first, last, cut = sys.argv[4:7] if reh else (terms.FIRST, terms.LAST, terms.CUT)
    assets = sys.argv[7].split(",") if reh else list(terms.MAIN + terms.SIDE)
    if os.environ.get("SEALED_STEP") != "2":
        import bars, lock

        need = list(dict.fromkeys(["BTC", "ETH"] + assets))
        gone = bars.missing(folder, need, first, last)
        if gone:
            raise SystemExit(f"not started, {len(gone)} price files missing, first: {gone[0]}")
        if not reh:
            print("frozen items that match:", lock.check(cut, base))
        bars.merge(base, folder, out, need, first, last)
        env = {**os.environ, "STORM_BASE": base, "STORM_DATA": os.path.abspath(out), "SYNTH_SUBNET": f"{base}/ext/synth-subnet", "SEALED_STEP": "2"}
        sys.exit(subprocess.run([sys.executable, os.path.abspath(__file__)] + sys.argv[1:], env=env).returncode)
    from states import *
    from board import board, run
    import rivals, report

    end = minute(last) + 1440
    if minute(cut) > minute(first) or end > minute(cal.END):
        raise SystemExit("the test starts before the models' cut or runs past the news calendar")

    def score(k, a, fmt, fn, px, g):
        f = f"{DATA}/scores/{k}_{a}_{fmt}.npz"
        if os.path.exists(f) and np.array_equal(np.load(f)["g"], g):
            return
        run(k, a, fmt, fn(), px, g)

    for fmt in ("1h", "24h"):
        for tag, As in report.groups(assets):
            if tag == "_eq" and fmt == "1h":
                continue  # the contest has no one-hour round for these
            m = Storm(fmt, cut, tag)
            P, S = states(As, m.season, end, minute(first) - 75 * 1440)
            for a in As:
                px = P[a]
                g = board(px, fmt, first, str(stamp(end))[:10], terms.EVERY[fmt])
                bv = {b: bvol_state(b, px.t0, px.n) for b in ("BTC", "ETH")}
                score("storm", a, fmt, lambda: m.fn(m.prepare(a, g, S, bv, px)), px, g)
                score("sample", a, fmt, lambda: rivals.sample_entry(a), px, g)
                for k in terms.RIVALS[1:]:
                    with open(f"{W}/rival_{k}_{a}_{fmt}_{cut}.pkl", "rb") as h:
                        q = pickle.load(h)
                    score(k, a, fmt, lambda: q.attach(px), px, g)
    R = report.table(assets)
    with open(f"{DATA}/result.json", "w") as h:
        json.dump(dict(first=first, last=last, cut=cut, results=R), h, indent=1)
    if not reh:
        x = R["all | main"]
        print(f"MAIN NUMBER: gain {x[0]}%, 90% range {x[1]} to {x[2]}:", "PASSED" if x[1] > 0 else "NOT PASSED", "| the 5% goal: missed")
