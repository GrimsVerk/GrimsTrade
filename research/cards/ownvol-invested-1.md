# ownvol-invested-1: own-vol's sigma from the weeks the sleeve is held, not from all weeks

Lane `ownvol-invested-1` (DEEPER, risk sizing; follow-up of calm-drag-2, #269), card written
2026-12-02 ~17:45 UTC **before any number of this lane was computed** (no trial run of any book
or table below; the commit time is the record). Seen before writing: the records, cards and
code of calm-drag-2 (#269, with its post hoc forward-vol check), kfair-1 (#267), vol-reset-1
(#263), fastcap-1 (#253), fastcap-stocks-1 (#266), reshare-1 (#256), pooled-1 (#142), the live
`own_vol_70` strategy (`src/grimstrade/strategies/own_vol.py`), and a search of `tries.md`,
`ideas.md` and `next-steps.md` for own-vol, sigma52, invested and flat weeks. Research only:
fake money, cached keyless data (no download), no change to the gym, the daily runner, the
scoreboard, the workflows, the live strategies or the `own_vol_70` paper book. Nothing after
2025-10-31 is read; the held-out year is not touched.

## What was tried before, and what is new here

- Every own-vol lane so far (risk-menu-3 #110, pooled-1, pooled-2, ownvol-anatomy-1,
  ownvol-indep-1, conformal-1, fastcap-1, reshare-1, vol-reset-1, fastcap-stocks-1, kfair-1,
  calm-drag-2) sized the `tsmom12` sleeve by **sigma52**: the sample std of the sleeve's 52
  weekly return sums, where a week the sleeve sits in cash counts as a return of 0. They varied
  the reset frequency (#263), the k rule (#267), fast forecasts and caps (#253, #256, #266,
  #269) and the data, never which weeks enter sigma. The search found no run of an
  invested-weeks sigma: **this variant has not been run.**
- calm-drag-2's post hoc check (`results/calm-drag-2-posthoc.md`) is the reason for this lane:
  on the days a fast-vol spike fired, the sleeve had been invested only 45% of the past year
  (85% on other days), and the sleeve's realised vol over the next one to three months was
  1.7-1.8 times sigma52. Its reading: sigma52 is depressed by the zeros of the flat weeks, so
  many "spikes" are the sleeve's first weeks back in the market.

**Mechanism, stated with its direction (this corrects the brief's wording).** The lead's brief
said out-of-trend weeks are often the high-volatility crash weeks, so an all-weeks sigma may
*over*-shrink positions right after re-entry. For the **sleeve's** sigma52 that is the other way
round: while the trend rule is out, the sleeve's return is 0 in those crash weeks, so the crash
volatility never enters sigma52; the flat weeks add zeros, which *lower* sigma52. Right after a
re-entry, sigma52 is therefore too low and the share too *high* (calm-drag-2: forward vol 1.7-1.8
times sigma52). An invested-weeks sigma drops the zeros: it is higher after re-entry (it
remembers the risk of the weeks the sleeve last held, often the volatile weeks just before the
exit) and so cuts the share after re-entry. The brief's "over-shrink" would describe a sigma of
the **asset's** own returns over all weeks (crash weeks included while the sleeve is flat); that
is a different estimator, not run here (named as a follow-up).

**What could make it help:** after re-entry the sleeve's risk is really higher than sigma52 says
and (calm-drag-2, Part A) its return per unit of time is about normal, so its return per unit of
risk is lower there; sizing by a sigma that sees that risk spends less risk on those weeks and,
with k re-solved for the same mean share, more on the rest. **What could make it fail:** the
books differ only in the year after a flat spell (in a long invested spell the two sigmas are
the same weeks), re-entries are few (tens per market, about a dozen on US 1930-1993), and
fastcap-1/calm-drag-2 found that cutting risk that is not followed by lower returns gives up
return. **Prior: low to moderate (about 15-20%)** for a Sharpe gain that clears the bar below;
the expected size is a few thousandths of a Sharpe point per market.

## Data (all already in the local cache)

- **The six** (sighting and live-book context, not deciding): fastcap-1's frame
  (`fastcap1.six()`: the six's `tsmom12` sleeve as risk-menu-3 and conformal-1 built it, daily
  excess over T-bills on a calendar-day grid), scored 1997-02-01 .. 2025-10-31, crash windows
  fastcap-1's `F6` (deciding there) and `SHOWN`. Price cache: a local copy of the git-ignored
  `research/data/` of an older lane worktree (checksums equal to a second copy).
- **US-A** (deciding, independent of the six): fastcap-1's US frame (`fastcap1.us()`: paper
  `tsmom12` on Ken French's daily US market, cash at the bill rate, 2 bps a side), scored
  1930-07-01 .. 1993-12-31; crash windows fastcap-1's `fast_falls` (15% below the 92-day high)
  with fastcap-1's inclusion rule. **US-B** (1994-01-01 .. 2025-10-31) shown only.
- **Pooled-41** (deciding, independent of the six): pooled-1's 41 markets (`pooled1.load_all`:
  10 US industries from 1926, 13 developed and 10 wider stock indices, 8 other ETFs), each on
  its own sessions with pooled-1's `tsmom12` (`pooled1_core.run_market`), scored as vol-reset-1
  and kfair-1 scored them (from the first session with a sigma52, plus the lag). Price indices,
  cash at 0. pooled-1's 23 non-US indices are part of it; fastcap-stocks-1's daily-grid version
  of them is not run again.

## The books (everything except the sigma is the existing `slow-d` book)

- **Invested week:** a Monday-Sunday week in which the sleeve held a position over at least one
  day's return (`held > 0` on at least one return day of the week; `held` = the position that
  earns that day's return: the frame's gross on the US-A grid and on the pooled sessions, the
  previous day's gross on the six's grid, where the gross is dated at the decision). A
  partially invested week (entry or exit inside the week) counts as invested.
- **Twin `slow-d`:** `min(1, k / sigma52(D))`, sigma52 as every earlier lane (all 52 weeks,
  flat weeks 0; `fastcap1.sig52_series` on the grids, `volreset1.session_sigma52` on sessions).
- **Variant `inv52` (the one selectable book):** the same with `sigma_inv(D)` = sample std
  (ddof 1) x sqrt 52 of the sums of the **last 52 invested weeks** completed by D (the window
  reaches back as far as needed, so it always has 52 weeks, like sigma52). Until 52 invested
  weeks exist after the sleeve's first invested day, `sigma_inv` = sigma52 (the books are then
  identical). Same week sums as sigma52, so on a market that was never flat the two are equal.
- **Reference `inv-cal` (shown, `note` row, never selectable, cannot pass):** the invested weeks
  inside the trailing 52 calendar weeks only (the literal "drop the zeros" reading), if there
  are at least 13 of them; otherwise the last 13 invested weeks; sigma52 until 13 invested weeks
  exist. It shows whether the answer depends on how far back the window reaches after a long
  flat spell.
- **Settings for every book:** decided every day, information through D, applied from D + 2
  (fastcap-1's lag, on sessions two sessions), no-trade band 0.05, 5 bps a reset on the traded
  notional (`fastcap1.overlay`), as `slow-d` in vol-reset-1, kfair-1 and calm-drag-2.

## k rule and exposure statement (lead 2's convention, 2026-12-02, adopted from kfair-1)

- **Headline numbers use rule X:** k re-solved at the first step of each calendar month from the
  book's own earlier sigmas only (`kfair1.expanding_k_x`, target mean share **0.66**, one year
  of warm-up at 0.66), for **both** books of every compared pair. k rules are never mixed
  inside a pair. The twin under X is kfair-1's `slow-d X66` (reproduction check: its Sharpe on
  the six and US-A, and the pooled-41 `ov-d X66` mean Sharpe, must match kfair-1 to the printed
  digits before any variant number is read).
- **Rule C (one constant k per book, matched in-sample to a mean daily share of 0.66,
  `reshare1.match`) is run as a labelled secondary check only** for the exposure-sensitive
  conditions (crash loss, drawdown) and for the count.
- **Exposure statement:** under rule X the realised mean share drifts and can differ between the
  two books (inv52's sigmas are higher after re-entries, so its k is solved on a different set
  of sigmas). The crash condition (K3) is therefore judged **per unit of mean share** (crash
  loss / mean share over the scored window), and the rule-C matched pair is shown beside it.
  Drawdowns are shown both raw and per unit of mean share. Sharpe is scale-free.
- **Count condition:** the number of pooled-41 markets with d > 0 is reported under both rules,
  with its margin to half (21 of 41); it is shown, not deciding.

## Measures

fastcap-1's `measures` on the grids (share, Sharpe, max drawdown, turnover, crash loss, crash +
rebound, calm-day excess); paired stationary bootstrap of the Sharpe difference
(`fastcap1.sharpe_diff`, mean block 20 days, 2,000 draws, seed 0). Pooled-41: per-market weekly
Sharpe (`pooled1_core.sharpe` of `weekly` returns) and pooled D = mean over markets of
d = Sharpe(inv52) - Sharpe(slow-d), SE by pooled-1's joint circular block bootstrap (52-week
blocks, 2,000 draws, seed 0); per-market max drawdown of the daily book.

**Mechanism description (carded, no test, no selection):** per frame and pooled market,
(a) the share of scored days on which the two sigmas differ and the median ratio
`sigma_inv / sigma52` on those days; (b) the number of re-entries (first invested week after at
least 4 flat weeks) in the scored window: the number of episodes the result rests on; (c)
forecast calibration as calm-drag-2's post hoc check measured it: on invested days D, the
sleeve's realised vol over D + 2 .. D + 92 (sd of daily excess x sqrt 365 on the grids; x sqrt
252 of session returns on pooled-41) divided by each sigma, median, split into **re-entry
phase** (D within 182 days after a re-entry) and other invested days; (d) the mean share of each
book in the re-entry phase and elsewhere.

## Kill rule (`inv52` against `slow-d`, both rule X at 0.66; each condition kills alone)

- **K1 (return per risk, deciding, independent):** pooled-41 D / SE < 1.28 (the protocol's
  "beats its twin at p < 0.10", one-sided, normal approximation).
- **K2 (US confirmation):** US-A d <= 0.
- **K3 (crash insurance, per unit of exposure):** US-A crash loss per unit of mean share
  (summed over the counted fast-fall windows) more than 5% above the twin's.

If none kills: "pass, **description only**" (a risk-sizing detail; no live change in this lane:
`own_vol_70` is a monthly, frozen-k book on the six, and any change to it would be a new paper
book clearing `research/register/BAR.md`, which a risk dial of this size cannot). If K3 holds
under X but fails under the rule-C check, the pass is reported as "crash condition depends on
the k rule". Shown, never deciding: the six (d, F6 crash loss, drawdown), US-B, `inv-cal`,
groups of pooled-41 (US10, DEV13, WIDE10, ETF8), the count under X and C, drawdowns, the
mechanism tables, rule-C Sharpe pairs.

## Counting (`tries.md`, appended by the run with `--log`, first run only)

`inv52@pooled-41` (rule X) = `variant`; `slow-d@pooled-41` (rule X, kfair-1's `ov-d X66`
re-scored) = `baseline`; `inv52` and `slow-d` under X on US-A, US-B and the six, and both books
under rule C on pooled-41, US-A and the six = `robustness`; `inv-cal` under X on pooled-41,
US-A and the six = `note` (reference, not selectable). Pooled Sharpe cell = mean per-market
weekly Sharpe. One `note` row for the mechanism description.

## Tests (offline, synthetic, `tests/test_ownvolinv1.py`)

- On a sleeve that is never flat, `sigma_inv` equals sigma52 exactly (grid and session forms).
- Inserting flat weeks (zeros) lowers sigma52 but leaves `sigma_inv` at the value of the 52
  invested weeks.
- `sigma_inv` at D does not change when returns or positions after D change.
- The invested-week flag: a week with one held return day counts; a week with only a flip cost
  on an exit day and no held day does not.
- `inv-cal` uses only the trailing 52 calendar weeks when at least 13 are invested, and the last
  13 invested weeks otherwise.
- The grid and session forms give the same `sigma_inv` on the same daily data.
