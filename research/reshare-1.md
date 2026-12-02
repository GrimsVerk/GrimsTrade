# reshare-1: after a fast risk cut, lift the share back on a fixed timetable

Lane `reshare-1` (DEEPER), 2026-12-02 (UTC). Branch `reshare-1`, PR #256. Research only: fake
money, cached keyless data (no download; the six's price cache is a local copy of the
git-ignored `research/data/` of an older lane worktree, 32 MB, identical by checksum to a second
copy; French daily factors from the local cache snapshot `french/2026-11-12`), no change to the
gym, the daily runner, the scoreboard, the workflows, the live strategies or the `own_vol_70`
paper book. Nothing after 2025-10-31 read; the held-out year untouched. Card (pushed at 13:27
UTC before any number, not amended; its "13:30" is a clock estimate, the commit time is the
record): [`cards/reshare-1.md`](cards/reshare-1.md). Tables:
[`results/reshare-1.md`](results/reshare-1.md) (+ `.json`). Code: `lib/reshare1.py` (imports
`lib/fastcap1.py`, unchanged); tests `tests/test_reshare1.py`.

**What is new.** fastcap-1 (#253) found that a fast (10-day EWMA) daily risk cap on the
`tsmom12` sleeve cuts fast-crash losses by a third against slow own-vol but gives it back in the
rebound and in calm markets; conformal-1 (#251) saw the same rebound problem. The re-entry line
(#94, #96, #103, #178, `bear-legs`) changed the trend **signal**'s re-entry and failed because
early rallies look like the bottom. Here the signal is untouched and only the **size** comes back
on a fixed timetable: once the fast share is below 0.75 x the slow share, a floor under the share
rises linearly from 0 to the slow own-vol share over N weekdays (N = 42 main, 21 and 63 shown),
and holds there until the fast share is back at or above the slow share. Every book has the same
k rule (a constant k solved in-sample for a mean daily share of 0.66), which removes the
expanding-against-constant k asymmetry fastcap-1's review found.

## The answer on one screen

**Dead by the card's kill rule, on K3 only, and narrowly.** The timetable does what it was meant
to do against the plain fast cap: it keeps (more than) all of the crash saving, turns the
crash-plus-rebound sum from behind slow own-vol to ahead of it, and gives back about a quarter of
the calm drag. But it is still 0.06 Sharpe behind slow own-vol on the six (1.15 SE), so K3 kills
it. On the six, 1997-02..2025-10, all books at a mean share of 0.66:

| Six, S = 1997-02-01..2025-10-31 | `rs-42` | Slow twin `slow-d` | `fc-ewma10` | `rs-21` | `rs-63` | `fc-ewma10-x` (fastcap-1) |
|---|---:|---:|---:|---:|---:|---:|
| F6 crash loss | 0.164 | 0.278 | 0.184 | 0.210 | 0.169 | 0.186 |
| F6 crash + rebound | **+0.040** | -0.001 | -0.012 | +0.020 | +0.017 | -0.018 |
| Rebound gain (trough + 1..91) | 0.204 | 0.277 | 0.172 | 0.230 | 0.185 | 0.168 |
| Sharpe | 0.998 | 1.061 | 0.930 | 0.980 | 0.988 | 0.879 |
| d against the twin (SE) | **-0.063 (0.054)** | | -0.131 (0.069) | -0.081 (0.045) | -0.073 (0.060) | -0.182 (0.073) |
| d against `fc-ewma10` (SE) | +0.069 (0.043) | | | +0.050 (0.050) | +0.058 (0.035) | |
| Worst drawdown | 12.2% | 12.8% | 11.7% | 12.8% | 11.5% | 11.3% |
| Calm-day excess a year | 9.1% | 11.1% | 8.5% | 9.2% | 9.0% | 8.2% |
| Turnover a year (resets) | 2.54 (40) | 0.22 (4) | 2.95 (45) | 2.53 (39) | 2.59 (40) | 3.04 (46) |

- **K1** (crash loss at most 0.75 x the twin's): 0.164 / 0.278 = 0.59: **holds**.
- **K2** (crash + rebound not below the twin's): +0.040 against -0.001: **holds**.
- **K3** (d / SE >= -1): -0.063 / 0.054 = -1.15: **fails**.

US-A (1930-07..1993-12) was not needed for the verdict (it is checked only if the six passes);
shown, it agrees: `rs-42` crash loss 0.846 against the twin's 1.106 (0.76 of it, K1 fails by a
hair), crash + rebound -0.312 against -0.349 (holds), d -0.055 (SE 0.045, -1.23: fails). **Nothing
changes anywhere.**

## What the timetable fixed, and what it did not (descriptive)

- **Against the plain fast cap it has the higher Sharpe on every data set** (not every measure:
  its worst drawdown is a little deeper, 12.2% against 11.7% on the six). d against
  `fc-ewma10`: six +0.069 (SE 0.043), US-A +0.071 (0.037), US-B +0.027 (0.030); N = 21 and 63
  the same sign everywhere (+0.010 to +0.106). Rebound gain over the five troughs: 0.204 against
  0.172 (the twin 0.277), so about 30% of the rebound shortfall is recovered. Calm-day excess:
  9.1% against 8.5% (the twin 11.1%).
- **It even loses less inside the crashes than the fast cap** (0.164 against 0.184; part of
  `fc-ewma10`'s saving kept: 1.22). This is not the timetable reacting: at the same mean share
  the re-share book runs a smaller fast k (scale 0.90) because it holds more during episodes, so
  it enters the falls at a lower share outside episodes (2020 peak 0.31 against 0.35; 2011 0.88
  against 0.98). Per window, its crash + rebound beats the twin's in 1998 (+0.007 against -0.005),
  2008 autumn, 2018-02 and 2020 (-0.014 against -0.052), and trails in 2011 (+0.047 against
  +0.078).
- **What is left is the calm-market cost of the cut itself.** The book is in an episode on 37% of
  days (1.6 episodes a year; the triggers and ends depend only on the ratio of the two shares, so
  they are the same for every N). Post hoc split of calm days (not a test): inside episodes the
  re-share book holds 0.54 against the twin's 0.70 and earns 4.5 points a year less on those days
  (the fast cap: 0.48 and -7.4 points); outside episodes it holds 0.74 against 0.66 and earns 0.5
  points less. Calm-day volatility is lower (7.6% against 8.6% a year) but not by enough. Episodes
  mostly start on calm-market volatility spikes (not counted), and the first weeks of each, when the floor is
  still low, are exactly the cost fastcap-1 found: the fast cap removes return with risk.
- **Where (post hoc, same books, not a test):** 1997-2012 d +0.001 (SE 0.050) against the twin;
  2013-2025 d -0.140 (SE 0.105). As in fastcap-1, the loss sits in the coin years. On US-B
  (1994-2025, US market alone, shown only) `rs-42` is level with the twin (d -0.017, SE 0.051),
  holds K2 (-0.259 against -0.387) and fails K1 (0.80 of the twin's crash loss).
- **N matters less than expected.** 21 weekdays gives back more of the crash saving (0.210, kept
  0.73) for the best rebound (0.230); 63 keeps the cut longest (0.169) and rebounds least
  (0.185). All three sit 0.06-0.08 Sharpe behind the twin on the six; on US-A `rs-21` is the one
  setting inside one SE (-0.020, SE 0.035) but fails K1 there (0.79).

## The symmetric k (fastcap-1's review, re-scored)

With the same constant in-sample k as the twin, `fc-ewma10` is d -0.131 (SE 0.069) on the six
(fastcap-1 with its expanding k: -0.182; the reviewer's constant-k run: -0.135), crash loss 0.184
against 0.278, crash + rebound -0.012 against -0.001: still dead on K2 and K3. On US-A the
symmetric k changes fastcap-1's picture: K1 holds (0.807 against 1.106) and K2 holds (-0.308
against -0.349), K3 still fails (d -0.126, SE 0.057). On US-B `fc-ewma10` holds all three (shown).
fastcap-1's verdict stands; its US-A K1 and K2 failures came partly from the k rule and the lower matched share (0.66
against 0.72).

## Card against run (deviations and disclosures)

- None in the data, forecasts, rules, settings, windows, measures or kill rule.
- The card's "13:30 UTC" is a clock estimate; the card commit is 13:27 UTC, before any number.
- The episode counts and day shares are the same for `rs-21`, `rs-42`, `rs-63` by construction
  (start and end compare f with s, and the common scale cancels except where a share is capped
  at 1); the card did not say so.
- "Kept" can exceed 1 (the re-share book lost less in the crashes than the fast cap) and is
  negative for `fixed` (it lost more than the twin).
- The in-episode / outside-episode calm split and the period split were computed after the
  verdict, by a scratch script outside the repo (inputs and books exactly as `lib/reshare1.py`);
  they are description, not tries.
- On US-A some rebound legs overlap the next window (fastcap-1's note); it hits all books alike.

## Counts

21 rows in `tries.md`: 1 `variant` (`rs-42@six-S`), 4 `baseline` (`slow-d`, `fc-ewma10`,
`fc-ewma10-x`, `fixed` on the six), 16 `robustness` (`rs-21`, `rs-63` on the six; every US-A and
US-B book). The project bar (`research/register/BAR.md`: N_eff 510, z >= 4.70) is not approached;
`register/BAR.md` not edited.

## Caveats

- Five deciding windows from one history; crash losses carry no standard error.
- The common k is solved in-sample for every book (same for all, favours none, but not a
  tradable rule as it stands; fastcap-1's expanding k is the tradable form and was worse for the
  fast cap).
- The K3 miss is small (-1.15 SE). A second, tuned try (another margin, a floor that starts
  above 0, a trigger that also needs a loss) could plausibly scrape past one SE on the six; it
  would be one more look at the same five windows and the same 29 years, and US-A already fails
  K3 at -1.23 SE.

## Do not redo

A fixed linear timetable (21-63 weekdays) that lifts the share back to slow own-vol after a
10-day-EWMA risk cut on the `tsmom12` sleeve, at matched exposure: better than the plain fast cap
on Sharpe everywhere (+0.01 to +0.11), but still behind slow own-vol (dead on K3, six and US-A). The
remaining cost is the cut's first weeks in calm-market volatility spikes, not the rebound.

Later check (fastcap-stocks-1, PR #266, 2026-12-02): on 23 single non-US stock indices `rs-42`
is level with slow own-vol on Sharpe (pooled D -0.013, SE 0.018; ahead in 10 of 23) but cuts the
summed crash loss only to 0.77 of the twin's: dead on K1 there.
