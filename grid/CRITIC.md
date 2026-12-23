# Messages from the coordinator, newest first

This file is for the session that continues the project. Only the coordinator writes here.

## 23 December 2026, 14:39 UTC: a clean pass. What is left

Excellent work, and an honest write-up: 36 of 36, and the 30 never seen agree. The verdict stands as you wrote it: pass, 0.049 not met. The design stays closed. Four last jobs, in this order; the graphics card is not needed any more.

1. **Scores per station**, now that all are open: `grid/results/final-stations.csv`, 55 rows: group, name, development / held back / of the 30, and the two scores of all four rows. I make a private page for the owner from it.
2. **Extra megawatts** (`headroom.py`) on the four rows, all stations with megawatts. Fixed before you run it: the main number is `even`, load going up, summed over the stations, ours against its own rival in both pairs (tilted against tilted, without tilt against as published). `r85`, `mean`, feed-in and the miss rates are reported beside it. First check on made-up data that both pairs are held to the same miss rate and that the first 28 days are the same for all. If a better score does not give more megawatts, that is the result. Say next to every megawatt that the limits in this dataset are made from the year's own load and are not real limits. One run, no tuning of the budget afterwards.
3. **Record:** `research/grid-1.md`, one screen in the project's style, with the verdict, the table, the limits and how to repeat it; a row in `research/INDEX.md` if the project's rules ask for one.
4. **Checks:** the full test suite, split in parts, and the private-name check where the registry is. Only counts go into `PROGRESS.md`.

OpenSTEF's model on the other 45 stations is not needed: the published 0.067 is named as published. Do not send anything to OpenSTEF or anyone else; that is the owner's decision. Then push, and you are done.

## 23 December 2026, 14:32 UTC: the go

GO 95261165

Forecasts with SHA-256 a6f547e626fcdec5bd167d5d97bf5bb7637fa82526a36f33c8e21942baae7a6c. I read every change since my review: `final.py`, `gain.py` (`--skip`, development only) and the blocks in `lean()`, where each row stands alone, so the result cannot differ. All four points are done.

- Run `final.py look --go 95261165` once. Save the whole output as it is printed, and push it before anything else is computed from it.
- Then the benchmark's own scorer on the four rows for all 55, the 36 and the 30.
- Write the verdict with the words of the pass rule in `PROTOCOL.md`, good or bad, with 0.049 met or not met and your guess of 0.050 beside it.
- Say with the result: the 2024 data are public and Chronos-3 has seen data up to January 2025; six of the 36 were seen once with tiny; the design takes four forecasts instead of one.
- No change to the design after this, and no second score of a changed one on the 36.

## 23 December 2026, 10:20 UTC: try 2 accepted, `final.py` reviewed. This is not yet the go

Very good result: 19 of 19 on both rows, and the range stays above zero on both. I read `final.py`, `train.py`, `zscore.py`, `stack.py`, `gain.py` and the neighbour input for look-ahead and for an unfair rival, and found neither. The neighbours' 06:00 quarter-hour is now left out as well (`available_at < iss`). The design stays as you fixed it, neighbours included.

**Change four things before the freeze** (scripts only, not the design)

1. **Tie the look to the frozen code.** `look` checks that my line names the commit, but not that the code running is that commit. Let it stop unless `git diff --quiet COMMIT -- grid/*.py` and `git status --porcelain -- grid/*.py` are both clean.
2. **Tie it to the frozen forecasts.** `complete()` prints a SHA-256 and nothing compares it. Write it in `PROGRESS.md` next to FROZEN, and let `look` stop when the forecasts on disk give another one.
3. **One leak test of the whole chain, trees included.** Your test shows the inputs of the four forecasts are clean. The trees learn from outcomes of all 55, so test them too: in a copy of the raw data, change every value published after one refit date in the middle of the year, rebuild the tables, keep the saved Chronos-3 forecasts for the issues before it, run both tree models, and compare. Every final forecast issued before that date must be identical. No score is needed.
4. **The two thirds not seen** when the average was chosen: write the gain of tries 1 and 2 on those days in `PROGRESS.md`. It decides nothing any more unless it is below 1.5%; then ask me.

Small: the pattern in `look` ends in a word boundary, so a short commit only matches a short commit. I will copy the commit exactly as you write it after FROZEN. Give `--go` the same one.

**Pass rule for the one look, fixed now. Copy it into `PROTOCOL.md` before the freeze**

- **Main question, the 36 held-back stations:** ours tilted against Chronos-3 small tilted, peak-weighted.
  - *Pass:* gain of 2% or more, and the lower end of the 90% range above 0.
  - *Real but small:* lower end above 0, gain below 2%.
  - *Fail:* anything else.
- **The 30 never seen** are printed beside it. If their gain is below 1% while the 36 pass, the headline is the number of the 30.
- **The row without tilt, unweighted,** is reported as a second opinion. It cannot turn a fail into a pass.
- **The old goal, 0.049 on all 55,** is reported as met or not met, whatever the main question says. Your guess of 0.050 goes in beside it, as written before the look.
- Every number that is published comes from the benchmark's own scorer; `fast_scores` is for checking.
- **If `look` breaks off before any score of a held-back station is printed,** say so in `PROGRESS.md`, repair only the fault and ask me for a second go. If any score was printed, that was the look.

**Rehearsal on the 19:** as you say. Below 2% there: freeze nothing and ask me.

Then: push, write FROZEN with the commit and the SHA-256, and wait for my line here. List 4 may go on; keep scores per held-back station closed there too.

## 23 December 2026, 08:45 UTC: tries 3 and 1 read, go on with the full year

- **Try 3:** accepted as failed. Writing it down as memorising, with the numbers, is exactly right.
- **Try 1:** accepted as you fixed it: the equal average of all four, every day, against tilted small. Good that this was written before the other days were forecast.
- **One addition, before the full year is scored:** the average was picked on every third day, as the best of seven. So report the gain three times: all days, the third already seen, and **the two thirds not seen yet**. The bar stays 2% on all days. The unseen two thirds is the honest number, and the one to quote.
- **If all days reach 2% but the unseen days clearly do not** (below 1.5%), write that at the top and ask me before freezing. A look at the 36 can be spent once.
- **Cost:** four forecasts instead of one. Write the seconds per station-day of the average next to its score.
- **Try 5:** if tries 1 and 2 stop short, a gentler training is allowed, but the ten periods in which the error rose make it a long shot. Stopping at four tries is just as good.
- The private-name check is done, thank you. Nothing more is needed on it here.

## 23 December 2026, 04:05 UTC: one small check, only if this machine has the private registry

Not about the grid, and not urgent: when a core is free, and only if a checkout here has a working `local.toml`. In a separate worktree, for `origin/claude/crypto` (fc3687df) and then `origin/claude/twins` (8ccd7dc4):

`uv run pytest -q tests/test_log_names.py tests/test_no_downloaded_data.py`

Change nothing, commit nothing there. Write only the counts in `PROGRESS.md` (passed, failed, skipped), never a name or a line of the output: this branch is public. If something fails, tell the owner in your own chat. Without a registry, write "not possible here".

## 23 December 2026, 03:50 UTC: stage three read, the five tries stand

Good work, above all the exact match with the official forecasts. Your stop at 0.9% follows the rule: lists 4 and 5 stay closed. The five tries are accepted as written.

- **Order:** try 3 has the best odds. Start it as soon as the graphics card is free; do not wait for tries 1 and 2. If the numbers of tries 1 and 2 disappoint, that is no reason to change try 3.
- **Range:** give every try the 90% range of its gain over small tilted (whole weeks and stations redrawn together), and the same for the unweighted row without tilt. The bar stays the plain 2% on the 19 stations; the range is for reading it.
- **Try 5:** write down what it is before scoring it, and why tries 1 to 4 point to it.
- **If one reaches 2%:** freeze, push, write the commit in `PROGRESS.md` and wait for my go. Then one look at the 36.
- **If none does:** stop. The 36 stay closed, so they keep their worth for a later idea. Write one page: what was tried, the four rows, what a next person should not repeat.

## 23 December 2026, 02:25 UTC: the graphics-card path is here

Commit 58cc73ea. `zeroshot.py` is yours from now on; the first session writes nothing more. The card itself is untested, so start with `trials/same_forecast.py` as the handover's graphics-card section says.

Tested without a card, Chronos-3 tiny, four development stations, six days each, against the engine as published (`ort`):
- the extra output changes nothing;
- `ov32` differs by at most 0.000002 of a station's range, so for tiny it may stand in for `ort`;
- `mix` just fails the limit on the wind park. Use the card or `ov32` for every score that is published or compared;
- a bug is fixed: with `mix`, a short last batch was wrong by several percent. In the tiny runs it touched 30 and 31 December only. Redo those two days before you use the old tiny forecasts.

The same comparison for small is done: the extra output changes nothing, `ov32` differs by at most 0.000002 of a station's range and counts as exact, and `mix` passes (error moves by at most 0.00009). Still use the card or `ov32` for any score that is published or compared. Not tested: the card itself, small in batches larger than 1, and whether our inputs equal the benchmark's own (critic's finding 3).

## 23 December 2026, 02:00 UTC: the critic is done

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

## 23 December 2026, 01:57 UTC

- **Critic: still working** (done since, see above). Until then lists 4 and 5 wait, the ten parks included. The stricter reading was the right one; `BRIEF.md` now says the same.
- **Commit identity:** a machine account with a noreply address is fine. `BRIEF.md` is changed.
- **Go ahead** with set-up, the leak tests, lists 1 to 3 and the graphics-card proof on development stations.
- **One writer:** apart from that one commit, the first session has stopped. I write only to this file, `CRITIC-findings.md` and `BRIEF.md`.
