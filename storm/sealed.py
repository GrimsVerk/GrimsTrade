"""The one-time test on days nobody has looked at. Coordinator only.
usage: sealed.py FOLDER_OF_ZIPS WORK_FOLDER FIRST_DAY LAST_DAY MODEL_CUT [ASSETS]
Everything (rivals too) was tuned on data before MODEL_CUT <= FIRST_DAY. Prints one line per asset and horizon and writes WORK_FOLDER/result.json."""

import sys, os, json, subprocess, pickle

if __name__ == "__main__":
    folder, out, first, last, cut = sys.argv[1:6]
    assets = (sys.argv[6] if len(sys.argv) > 6 else "BTC,ETH,SOL,XRP").split(",")
    here = os.path.dirname(os.path.abspath(__file__))
    base = os.environ.get("STORM_DATA") or os.path.join(here, "..", "..", "storm-data")
    base = os.path.abspath(base)
    if os.environ.get("SEALED_STEP") != "2":
        sys.path.insert(0, here)
        import bars, pandas as pd, lock

        if os.environ.get("REHEARSAL") != "1":
            print("frozen files that match:", lock.check(cut, base))

        bars.merge(base, folder, out, list(dict.fromkeys(["BTC", "ETH"] + assets)), int(pd.Timestamp(first).timestamp() // 60))
        sys.exit(
            subprocess.run(
                [sys.executable, os.path.abspath(__file__)] + sys.argv[1:],
                env={**os.environ, "STORM_DATA": os.path.abspath(out), "SYNTH_SUBNET": f"{base}/ext/synth-subnet", "SEALED_STEP": "2"},
            ).returncode
        )
    from calib import *
    from board import board, run
    import rivals, report

    assert minute(cut) <= minute(first)
    end = minute(last) + 1440
    groups = report.groups(assets)
    R = {}
    for fmt in ("1h", "24h"):
        for tag, As in groups:
            if tag == "_eq" and fmt == "1h":
                continue  # the contest has no one-hour round for these
            m = Storm(fmt, cut, tag)
            P, S = states(As, m.season, end, minute(first) - 75 * 1440)
            for a in As:
                px = P[a]
                g = board(px, fmt, first, str(stamp(end))[:10], 60)
                bv = {b: bvol_state(b, px.t0, px.n) for b in ("BTC", "ETH")}
                sc = {"storm": run("storm", a, fmt, m.fn(m.prepare(a, g, S, bv, px)), px, g)}
                sc["sample"] = run("sample", a, fmt, rivals.sample_entry(a), px, g)
                for k in ("fixed", "ewma", "har", "har2"):
                    if not os.path.exists(f"{W}/rival_{k}_{a}_{fmt}_{cut}.pkl"):
                        continue
                    with open(f"{W}/rival_{k}_{a}_{fmt}_{cut}.pkl", "rb") as h:
                        q = pickle.load(h)
                    sc[k] = run(k, a, fmt, q.attach(px), px, g)
                R[f"{a} {fmt}"] = report.compare(g, sc)
                print(a, fmt, json.dumps(R[f"{a} {fmt}"]), flush=True)
    with open(f"{out}/result.json", "w") as h:
        json.dump(dict(first=first, last=last, cut=cut, results=R), h, indent=1)
