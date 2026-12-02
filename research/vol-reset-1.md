# vol-reset-1: does own-vol's reset frequency matter (daily or weekly against monthly)?

Lane `vol-reset-1` (DEEPER, risk sizing; `next-steps.md` item 11(a)), 2026-12-02 (UTC). Branch
`vol-reset-1`, PR #263. Research only: fake money, cached keyless data, no download (the six's
price cache is a local copy of the git-ignored `research/data/` of an older lane worktree, 32 MB,
identical by checksum to a second copy; French daily files from the cache snapshot
`french/2026-11-12`, 1.4 MB; pooled-1's index files from `insure-2/raw-2026-11-18/yahoo/`,
20 MB), no change to the gym, the daily runner, the scoreboard, the workflows, the live
strategies or the `own_vol_70` paper book. Nothing after 2025-10-31 read; the held-out year
untouched. Card (pushed at 16:28 UTC before any number, not amended):
[`cards/vol-reset-1.md`](cards/vol-reset-1.md). Tables:
[`results/vol-reset-1.md`](results/vol-reset-1.md) (+ `.json`). Code: `lib/volreset1.py`
(imports `fastcap1.py`, `reshare1.py`, `pooled1.py`, `pooled1_core.py`, all unchanged); tests
`tests/test_volreset1.py`. One run.

**What is new.** fastcap-1 (#253) and conformal-1 (#251) saw, as side notes, that daily or weekly
sigma52 own-vol beat the frozen monthly `own_vol_70` on the six by about +0.05 Sharpe. Both
comparisons mixed the reset frequency with the k rule (constant in-sample against expanding),
the fill lag, the no-trade band and (conformal-1) the exposure. Here only the reset frequency
changes: same sigma52, same constant in-sample k for a mean daily share of 0.66 (reshare-1's
rule), lag 2, band 0.05, 5 bps a reset; tested on independent data (US 1930-1993 and
pooled-1's 41 markets), with the six as the original sighting only.

## The answer on one screen

**Not confirmed: all three pass conditions fail, for daily and for weekly resets. Reset
frequency is not a Sharpe lever on own-vol. The +0.047 sighting was not about frequency: with
the k rule, lag and band held equal, daily resets are slightly behind monthly ones even on the
six (-0.011, SE 0.018).**

| `ov-d` minus `ov-m` (card's primary contrast) | d | SE | d/SE | Pass condition |
|---|---:|---:|---:|---|
| P1: US-A, 1930-07..1993-12 | +0.005 | 0.013 | +0.36 | >= 1: **fails** |
| P2: pooled-41 (mean per-market weekly Sharpe) | -0.003 | 0.003 | -0.90 | >= 1: **fails** |
| P3: the six, 1997-02..2025-10 (sighting) | -0.011 | 0.018 | -0.64 | d > 0: **fails** |
| shown: US-B, 1994..2025 | -0.001 | 0.011 | -0.08 | |
| shown: pooled, before 1994 (15 markets) | +0.013 | 0.010 | +1.43 | |

Secondary (`ov-w` minus `ov-m`): US-A +0.002 (SE 0.012), pooled -0.006 (SE 0.004, z -1.45), six
-0.009 (SE 0.016): fails all three as well. **Nothing changes anywhere.**

## Where the +0.047 came from (tie-back, descriptive, post hoc: not on the card)

On the six, `ov-d` is reshare-1's `slow-d` exactly (Sharpe 1.061 in both), and `ov-d` minus the
frozen `own_vol_70` reproduces fastcap-1's side note: **+0.047 (SE 0.022)**. The split below is
post hoc (the card did not plan it) and uses **one order of three steps**; other orders split
the total differently. Sharpe, with each step's paired-bootstrap SE (the k step's pair,
`ov-m` minus `ov-m-x`, was added to the code after the verdict and re-run; no other number
changed and no tries rows were added):

| Step on the six | Sharpe | Change (SE) |
|---|---:|---:|
| `own_vol_70` (monthly, expanding k from 24 monthly sigmas, lag 1, no band) | 1.014 | |
| `ov-m-x` (monthly, expanding k from daily sigmas, 1-year warm-up, lag 2, band 0.05) | 1.037 | +0.023 (0.017) |
| `ov-m` (monthly, constant in-sample k) | 1.072 | +0.035 (0.017) |
| `ov-d` (daily, constant in-sample k) | 1.061 | -0.011 (0.018) |

In this order, the sighting splits into the in-sample constant k (+0.035: k matched over the
whole window, not tradable) plus the frozen book's lag, band and warm-up details (+0.023, not
split further), with daily resets taking a little away. The k step also moves the aimed share
from 0.70 to the matched 0.66; on the six that is negligible (realised 0.656 against 0.660).
The same walks on the US frames:

- US-A: 0.778 (`own_vol_70`) -> 0.783 (details +0.005, SE 0.005) -> 0.798 (constant k +0.015,
  SE 0.035, mixed with a share change from 0.79 to 0.66) -> 0.802 (daily +0.005, SE 0.013).
- US-B: 0.623 -> 0.642 (details +0.020, SE 0.021) -> 0.643 (constant k +0.001, SE 0.003) ->
  0.643 (daily -0.001, SE 0.011).

The US tie-backs differ from fastcap-1's side note (US-A +0.014 there, +0.024 here for `ov-d`
minus `own_vol_70`) because fastcap-1's twin was matched to its fast book's share (0.72 on
US-A), not to 0.66.

## Why frequency hardly matters here (descriptive)

- **sigma52 moves slowly and only once a week.** It is a 52-week window of weekly sums, so the
  share target changes by little from week to week; a monthly book's sigma is at most four weeks
  older than a daily book's. The daily book differs from the weekly one mainly by trading back
  to target when the drifted share leaves the 0.05 band (card's mechanism note), and a little in
  information: the daily book acts on a new sigma52 on the Monday after the week closes, the
  weekly (Friday) book up to five days later.
- **Turnover and costs are tiny at every frequency.** With the band, turnover a year is 0.22
  (daily), 0.21 (weekly), 0.20 (monthly) on the six; 0.24 / 0.25 / 0.22 on US-A; mean over the
  41 markets 0.25 / 0.25 / 0.23. Reset cost is about 0.01% a year at 5 bps, 0.07% at 30 bps.
  Costs change no sign: at 15 and 30 bps the contrasts move by at most 0.001 (frames) and 0.0007
  (pooled).
- **Without the band, daily resets lose.** `-b0` (trade to target at every decision): the daily
  book trades 200-300 times a year on the frames, and daily resets lose on the six, US-B and
  pooled (-0.028, SE 0.016; -0.011, SE 0.009; -0.007, SE 0.0035; z -1.68 / -1.22 / -2.00), flat on
  US-A (-0.001, SE 0.011). A guess, not tested: rebalancing the drift back to target every day
  trims the trend sleeve's winners a little; it costs more in Sharpe than in fees.
- **Crash windows:** on US-A the daily and weekly books lose a little less in the 25 fast falls
  (crash loss 1.106 / 1.117 against 1.168 monthly; crash + rebound -0.349 / -0.330 against
  -0.493) and earn a little less on calm days (8.00% / 8.03% against 8.38% a year), so Sharpe is
  level. On the six the crash measures are level (0.278 / 0.274 / 0.282).
- **Pooled groups (post hoc, eight looks: four groups x two contrasts, daily and weekly, at the
  base settings; not a test):** developed indices -0.015 (z -2.39), ETFs
  +0.012 (z +1.91), US industries and wider indices about 0; 16 of 41 markets have daily ahead.
  The before-1994 subset (+0.013, z +1.43) leans the other way from the full pool; with SEs of
  0.003-0.010 these are all within a few hundredths of a Sharpe point, far below anything that
  could matter for a risk dial.

## Power

The pooled SE (0.0033) is about a fifth of pooled-1's SE for own-vol against `tsmom12` (0.016):
the books at different frequencies are almost the same book. A per-market gain of +0.012 for
daily resets would have given z >= 2.5 most of the time; the six's sighted +0.047 is four times
that. The test can see the effect that was sighted, and it is not there.

## Card against run (deviations and disclosures)

- None in the data, books, k rule, settings, measures or pass rule.
- The card's "~16:30 UTC" is a clock estimate; the card commit is 16:28 UTC, before any code
  ran.
- Pooled-41: a market's own-vol books are scored from the first session with a sigma52 + 2
  (about a year after pooled-1's start for `tsmom12`), so the before-1994 subset holds 15
  markets with at least 260 weeks (pooled-1: 17).
- The pooled `-x` (expanding k) books were not run (the card listed the sensitivity settings
  but not where; `expanding_k` re-solves on calendar 1sts, which session arrays lack). `-x` is
  shown on the six and US frames.
- On US-A the frozen `own_vol_70` runs at share 0.80 (its expanding k), not 0.66, so `ov-d`
  minus `own_vol_70` there (+0.024, SE 0.036) mixes exposure; it is a tie-back only.
- Crash windows and calm days follow fastcap-1 (`F6` on the six; `fast_falls` on the US, with its
  inclusion rule); they are description here, not part of the pass rule.

## Counts

177 rows in `tries.md`: 2 `variant` (`ov-d@pooled-41`, `ov-w@pooled-41`; Sharpe cell = mean
per-market weekly Sharpe), 4 `baseline` (`ov-m` on the six, US-A, US-B and pooled-41), 171
`robustness` (the sensitivity books on the three frames and pooled-41, and `ov-d`, `ov-w`, `ov-m`
on each of the 41 markets). `ov-d` with the base settings on the six and US frames is
reshare-1's `slow-d` and `own_vol_70` is fastcap-1's: neither is logged again. The project bar
(`research/register/BAR.md`: z >= 4.70) is not approached; `register/BAR.md` not edited.

## Caveats

- The k rule is in-sample (constant, matched to a mean share of 0.66) for every main book: fair
  between frequencies, not tradable. The tradable `-x` books agree (six -0.011, US-A +0.003,
  US-B -0.002 for daily minus monthly).
- Only the sigma52 estimator was tested. A faster estimator would make frequency matter more,
  but fastcap-1 (#253) closed fast forecasts as a size cap on this sleeve.
- The pooled markets share crash calendars (pooled-1); the joint year-block bootstrap keeps that
  correlation in the SE.
- P1 and P2 are not fully independent of each other: pooled-41 includes the ten US industries
  from 1928, which overlap US-A's 1930-1993 market. Both fail, so the overlap does not change the
  verdict.

## Do not redo

Daily or weekly resets of sigma52 own-vol on the `tsmom12` sleeve against monthly, with the k
rule, mean share, lag, band and costs held equal: no effect on US 1930-1993 (+0.005, SE 0.013),
on pooled-1's 41 markets (-0.003, SE 0.003) or on the six (-0.011, SE 0.018); without the band
daily resets lose on the six, US-B and pooled (z -1.68 / -1.22 / -2.00), flat on US-A (-0.001,
SE 0.011). fastcap-1's +0.047 side note splits (post hoc, in one order) into the in-sample
constant k (+0.035) and the frozen book's lag/band/warm-up details (+0.023), not reset frequency
(-0.011).
