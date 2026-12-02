# ownvol-invested-1: own-vol's sigma from the weeks the sleeve is held

Lane `ownvol-invested-1` (DEEPER, risk sizing; follow-up of calm-drag-2, #269), 2026-12-02
(UTC). Branch `ownvol-invested-1`, PR #271. Research only: fake money, cached keyless data, no
download (the six's price cache is a local copy of the git-ignored `research/data/` of an older
lane worktree, 32 MB, identical by checksum to a second copy; French daily files from the cache
snapshot `french/2026-11-12`; pooled-1's index files from `insure-2/raw-2026-11-18/yahoo/`), no
change to the gym, the daily runner, the scoreboard, the workflows, the live strategies or the
`own_vol_70` paper book. Nothing after 2025-10-31 read; the held-out year untouched. Card
(pushed at 17:48 UTC before any number; its clock estimate set to "~17:45" at 17:49, still
before any code ran): [`cards/ownvol-invested-1.md`](cards/ownvol-invested-1.md). Tables:
[`results/ownvol-invested-1.md`](results/ownvol-invested-1.md) (+ `.json`). Code:
`lib/ownvolinv1.py` (imports `fastcap1.py`, `kfair1.py`, `reshare1.py`, `volreset1.py`,
`pooled1.py`, `pooled1_core.py`, none edited); tests `tests/test_ownvolinv1.py`. One logged run
(about one minute). Post hoc, uncarded: `lib/ownvolinv1_posthoc.py`,
[`results/ownvol-invested-1-posthoc.md`](results/ownvol-invested-1-posthoc.md).

**What is new.** Every own-vol lane sized the `tsmom12` sleeve by sigma52, the std of its 52
weekly sums, with the weeks the trend rule sits in cash counted as returns of 0. calm-drag-2's
post hoc check found that this depresses sigma52 just after a re-entry (realised vol 1.7-1.8
times sigma52 after its spikes, which mostly followed flat spells). Nobody had sized by a sigma
of the invested weeks only. A search of `tries.md`, `ideas.md` and `next-steps.md` found no
earlier run.

**k convention.** Lead 2's decision of 2026-12-02 (adopted from kfair-1): headline numbers use
rule X (k re-solved monthly from the book's own past sigmas, `kfair1.expanding_k_x`, target mean
share 0.66); both books of every pair use the same k rule; the crash and drawdown conditions
carry an exposure statement (judged per unit of mean share, with the in-sample constant-k pair,
rule C, beside them); the count is reported under both rules.

## The answer on one screen

**Dead on all three kill conditions, under both k rules. Sizing by an invested-weeks sigma
lowers return per risk, deepens drawdowns and worsens crash losses per unit of exposure. The
flat-week zeros in sigma52 are not a defect to fix. They raise the share for about six months
after each re-entry, and those months have paid about twice the sleeve's usual return per unit
of risk.**

| `inv52` (last 52 invested weeks) minus `slow-d` (sigma52), rule X | d | SE | Condition |
|---|---:|---:|---|
| K1: pooled-41, mean per-market weekly Sharpe (needs z >= 1.28) | -0.010 | 0.016 | **kills** (z -0.66) |
| K2: US-A 1930-07..1993-12 (needs d > 0) | **-0.092** (post-review -0.094) | 0.031 | **kills** (-3.0 SE) |
| K3: US-A crash loss per unit mean share (kills above 1.05 x twin) | 2.25 vs 1.97 | | **kills** (ratio 1.14; rule C 1.99 vs 1.68, ratio 1.19; post-review 1.15 and 1.19) |
| shown: US-B 1994..2025 | -0.022 | 0.036 | |
| shown: the six 1997-02..2025-10 | +0.010 | 0.026 | (rule C -0.009, SE 0.029; weekday-flag check +0.020, SE 0.028) |
| shown: pooled-41 under rule C | -0.019 | 0.018 | |
| shown: `inv-cal` (invested weeks of the trailing 52 only), pooled-41 / US-A / six | -0.007 / -0.082 / +0.014 | 0.013 / 0.031 / 0.016 | reference, not selectable |

- **Breadth:** 15 of 41 markets ahead under rule X, 13 under rule C (half is 21, so the count is
  6-8 short of half under both rules). By group (rule X): US industries -0.025 (z -1.48),
  developed indices -0.004, wider indices -0.003, ETFs -0.011.
- **Drawdowns:** US-A max drawdown 35.1% against 32.2% (per unit share 0.456 against 0.426);
  US-B 16.5% against 13.5%; the six 13.6% against 11.8%; pooled-41 median +0.9 points (+0.026
  per unit share), rule C +2.3 points.
- **Crashes:** US-A crash + rebound over 25 fast falls -0.95 against -0.61; the six's F6 crash
  loss per unit share 0.450 against 0.405.
- **Reproduction gate (card):** the twin under rule X reproduces kfair-1 to the printed digits
  (six 1.0285, US-A 0.7942, pooled-41 mean 0.4844), and the lane's own sigma52 equals the frame's
  and vol-reset-1's session sigma52 in every frame and market. These were checked in a separate
  run (`--check`) that printed only the twin, before any variant number was printed.

## The mechanism (carded description; one post hoc table)

**The direction in the brief was reversed.** A week the trend rule sits out adds a 0 to the
sleeve's sigma52, which lowers sigma52. It never adds the crash's volatility. So sigma52 is too
*low* after a re-entry, and the share is too *high*, not over-shrunk. The invested-weeks sigma
is higher there (median 1.28-1.29 times sigma52 on the days the two differ; six 1.73). It
remembers the volatile weeks just before the exit.

| | US-A | pooled-41 (mean) | six |
|---|---:|---:|---:|
| Re-entries (first invested week after >= 4 flat weeks) in the scored window | 26 | 23.6 a market (967 in all) | 4 |
| Scored days on which the two sigmas differ | 53% | 64% | 21% |
| Realised vol / forecast, 182 days after re-entry: sigma52, inv52 | 1.39, 0.80 | 1.45, 0.82 | 2.11, 0.37 |
| ... other invested days: sigma52, inv52 | 0.89, 0.85 | 1.00, 0.94 | 1.04, 1.00 |
| Share after re-entry, `slow-d` -> `inv52` (rule X) | 0.85 -> 0.73 | 0.83 -> 0.68 | 0.94 -> 0.44 |
| Share on other invested days, `slow-d` -> `inv52` | 0.72 -> 0.82 | 0.64 -> 0.73 | 0.60 -> 0.66 |

- **As a risk forecast, neither is right after re-entry.** sigma52 is about 40% too low, as
  calm-drag-2 found. The invested-weeks sigma is about 20% too high: it carries the pre-exit
  volatility into a calmer new trend (on the six, with 4 re-entries, far too high). Elsewhere
  the two are close.
- **What the variant does to exposure.** It cuts the share after re-entries (0.83 to 0.68
  pooled). Rule X re-solves k for the same mean share, so it raises the share on the other
  invested days (0.64 to 0.73). The long late-trend spells are where the fast falls hit. That is
  why crash loss and drawdown per unit of exposure rise.
- **Why it costs return per risk (post hoc, uncarded, written after the verdict;
  `results/ownvol-invested-1-posthoc.md`).** The sleeve's own annualised mean / vol on invested
  days:

  | | 182 days after re-entry | other invested days |
  |---|---:|---:|
  | US-A | 1.55 (24.9% / 16.1%) | 0.55 (7.0% / 12.8%) |
  | US-B | 1.31 | 0.59 |
  | pooled-41, mean of markets | 0.82 | 0.48 (phase higher in 35 of 41 markets) |
  | the six (333 phase days only) | 0.88 | 0.98 |

  The first half-year of a new trend after a flat spell, typically the rebound after a bear
  market, has earned about twice the sleeve's usual return per unit of risk. sigma52's zeros
  put more money in those months. The invested-weeks sigma takes it out and moves it to the late
  trend. This fits calm-drag-2 (returns after spikes are not lower, and highest after weak-trend
  spikes) and fastcap-1 (cutting after spikes gives up return). It is a description of the same
  data that killed the variant, not a test.

## Card against run (deviations and disclosures)

- **Deviation in the estimator (found in the PR review, fixed after the verdict).** The card
  says a week is invested if the sleeve held a position on at least one *return* day. On the US
  calendar grid the first run flagged weeks by the gross on any calendar day
  (`us_frames`, `fr.gross`). So the week of a Friday entry counted as invested through its
  Saturday and Sunday, although no session was held in it. That affected 55 weeks over US
  1926-2025. `us_frames` now masks `held` to session days (`us_sessions`). The post-review run
  (`ownvolinv1.py --review`, tables in
  [`results/ownvol-invested-1-review.md`](results/ownvol-invested-1-review.md), 8 new tries rows
  marked "post-review"; the first run's rows are not edited) gives US-A `inv52` d **-0.094** (SE
  0.031) against the first run's -0.092, and crash loss per share 2.257 against 1.967 (ratio
  1.15; rule C 1.19). US-B: -0.023 (SE 0.037). The verdict does not change. Pooled-41 is
  unaffected: its position array is per session. The PR reviewer measured the same US-A number
  independently (0.700, d -0.094).
- **The same weekend issue on the six's grid (post-review check).** There the gross is carried
  over weekends, when only the coins trade, so a Friday entry into ETFs only also made its week
  invested. The six's definition is unchanged. As a check, a weekday-only flag changes 12 weeks
  and gives the six's `inv52` d +0.020 (SE 0.028) against +0.010 (rule C +0.007, SE 0.030). The
  six were never deciding.
- All headline tables above and the post hoc return-per-risk table are from the first run (the
  post hoc split also uses the first run's US flag). Numbers marked "post-review" come from the
  second run. Otherwise there is no deviation in the data, books, k rules, measures or kill rule.
- The card's first clock estimate ("~18:00") was wrong; it was set to "~17:45" in a second
  commit at 17:49 UTC, before any code was written. The first commit time (17:48) is the record.
- Run order: offline tests, then one `--check` run that printed only the twin's reproduction
  numbers (the variants were computed but not printed or written), then the one logged run. No
  code changed between them except removing a per-market print of d before the check.
- The post hoc return-per-risk table is not on the card: it explains the verdict, it does not
  enter it, and it has one `note` row.
- US-A's start index for the invested flags is the first weekday with a position (the US frame's
  gross is on a calendar grid). The lane's sigma52 equals the frame's on every day (asserted),
  so the week alignment is the earlier lanes'.

## Counts

28 rows in `tries.md`: 1 `variant` (`inv52-X@pooled-41`), 1 `baseline` (`slow-d-X@pooled-41`,
kfair-1's `ov-d-X66` re-scored), 12 `robustness` (rule C pair on pooled-41; `slow-d` and
`inv52` under X on US-A, US-B, the six and under C on US-A and the six), 4 `note` for the
`inv-cal` reference (pooled-41, US-A, US-B, the six), 2 `note` for the mechanism and the post hoc
table; then 8 post-review rows (5 `robustness`, 3 `note`: `inv52` X and C and `inv-cal` on US-A
and the six, `inv52` X and `inv-cal` on US-B). Pooled Sharpe cell = mean per-market weekly Sharpe. The project bar
(`research/register/BAR.md`) is not approached; `register/BAR.md` not edited.

## Caveats

- Re-entries are few per market (US-A 26 in 63 years; the six 4). The pooled 967 re-entries
  share crash calendars (1929-32, 1973-74, 2000-02, 2008), so the effective count is far
  smaller. The joint 52-week block bootstrap keeps that correlation in K1's SE. The US-A
  d (-3.0 SE) rests on 26 episodes.
- The phase definition (>= 4 flat weeks, 182 days) is the card's and was not varied.
- On the six the sleeve holds up to six assets and is rarely fully flat (4 re-entries), so the
  invested-weeks sigma mostly equals sigma52 there. Partial exposure (one asset of six held)
  still depresses sigma52; this lane does not address that.
- Price indices in local currency with cash at 0 on pooled-41 (pooled-1's caveats).

## Do not redo

Own-vol (`tsmom12` x min(1, k / sigma)) with sigma from the last 52 invested weeks, or from the
invested weeks of the trailing 52 (at least 13, else the last 13), against sigma52 with flat
weeks counted as 0. Daily, lag 2, band 0.05, rule X and rule C at 0.66, on pooled-1's 41
markets, US 1930-1993 and 1994-2025, and the six: dead on K1 (pooled D -0.010, SE 0.016;
15 of 41 ahead), K2 (US-A -0.092, SE 0.031) and K3 (US-A crash loss per unit share x1.14).
After re-entries sigma52 under-forecasts risk by about 40% and the invested-weeks sigma
over-forecasts it by about 20%. The six months after a re-entry earn about twice the usual
return per unit of risk (post hoc), so sigma52's higher share there pays.

## Follow-ups (not run)

- DEEPER: test the post hoc reading directly on data this lane did not use. Does the six-month
  phase after a re-entry carry higher return per risk on the pre-1927 stock markets
  (ownvol-indep-1's P4) and on pooled-2's bonds and currencies? Only if it holds there: an
  explicit re-entry lean (for example, the full slot for 26 weeks after a re-entry) as a carded
  variant. This idea came from this lane's data, so it may not be judged on pooled-41 or US-A.
- WIDER: the estimator the brief's wording described, a sigma of the asset's own returns over
  all weeks (crash weeks included while the sleeve is flat). The expected direction from this
  lane: it would cut the share after re-entries even more, so the prior is low.
