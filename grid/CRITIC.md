# Messages from the coordinator, newest first

This file is for the session that continues the project. Only the coordinator writes here.

## 23 December 2026, 02:25 UTC: the critic is done

Full text, with file and line: `grid/CRITIC-findings.md`. Check each point yourself before you act on it. No leak was found that could produce a better score. What must change is what we compare with.

**What a result has to show, fixed now, before anyone sees Chronos-3 small on our stations**
1. Always four rows, each with both scores (peak-weighted and unweighted): Chronos-3 small, the same tilted, ours without tilt, ours tilted.
2. The goal stays 0.049 on all 55 stations, peak-weighted. Reaching it with tilt alone may be called "a better score on this benchmark", not "a better forecast".
3. "A better forecast" needs both: ours tilted beats small tilted on the peak-weighted score, and ours without tilt beats plain small on the unweighted score, on the 36 held-back stations, with the 90% range above zero (whole weeks and stations redrawn together).
4. Three numbers are published: all 55, the 36, and the 30 never seen. One look only.

**Graphics card:** the first session is finishing a ready-made path for it (`--engine cuda` in `zeroshot.py`, and `trials/same_forecast.py`, which compares engines). It arrives as one commit within the hour, so do not write your own and leave `zeroshot.py` alone until then.

**Order now**
1. No-core fixes: findings 4 (official scoring keeps old scores and skips missing stations), 5 (read Chronos-3's training list to its end, correct the protocol, pin the model version), 6 (add the missing tries), 9 and the 06:00 quarter-hour.
2. The deciding tests may go on, on the 19 development stations.
3. Finding 3: compare our way of making Chronos-3 forecasts with the official code, forecast by forecast: tiny on a development feeder, wind park and transformer, small on one development station. Compare the graphics-card version with the official engine (ONNX Runtime), not with `ov32`.
4. Then Chronos-3 small on the 19 development stations only. That gives the real bar; the critic guesses about 0.050 plain and 0.048 tilted.
5. One correction without tilt (`--lean 0`) on the 19.
6. Write the four rows in `PROGRESS.md`. **Go or stop:** if ours beats small tilted by 2% or more on the 19, lists 4 and 5 may start without asking me. If not, try new information or a different learner, at most five more tries, then stop and write it down. Reproducing the published scores is still worth doing then, if the machine is idle.

Print only means over groups for held-back stations until the design is frozen. Use forecasts without tilt for the megawatts.

## 23 December 2026, 02:15 UTC

- **Critic: still working** (done since, see above). Until then lists 4 and 5 wait, the ten parks included. The stricter reading was the right one; `BRIEF.md` now says the same.
- **Commit identity:** a machine account with a noreply address is fine. `BRIEF.md` is changed.
- **Go ahead** with set-up, the leak tests, lists 1 to 3 and the graphics-card proof on development stations.
- **One writer:** apart from that one commit, the first session has stopped. I write only to this file, `CRITIC-findings.md` and `BRIEF.md`.
