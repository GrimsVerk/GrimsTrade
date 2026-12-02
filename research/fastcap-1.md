# fastcap-1: a fast, daily risk forecast as a loss cap on `tsmom12`, against slow own-vol

Lane `fastcap-1` (DEEPER), 2026-12-02 (UTC). Branch `fastcap-1`, PR #253. Research only: fake
money, cached keyless data (no download; the six's price cache copied from the conformal-1
worktree, 32 MB, git-ignored; French daily factors from the local cache snapshot
`french/2026-11-12`), no change to the gym, the daily runner, the scoreboard, the workflows, the
live strategies or the `own_vol_70` paper book. Nothing after 2025-10-31 read; the held-out year
untouched. Card (pushed at 13:01 UTC before any number, not amended; its "~13:20" is a wrong
clock estimate, the commit time is the record): [`cards/fastcap-1.md`](cards/fastcap-1.md).
Tables: [`results/fastcap-1.md`](results/fastcap-1.md) (+ `.json`). Code: `lib/fastcap1.py`;
tests `tests/test_fastcap1.py`.

**What is new.** conformal-1 (#251) found the slow 52-week forecast is why own-vol (and its
conformal cousin) misses fast crashes. Earlier fast-volatility tries were different rules:
`vol-target` (20-day RMS cap per asset on **equal weight**, weekly, absolute target),
`trend-vol` (60-bar EWMA per asset), and on/off switches (`vol-calm`, `vol-echo`,
`turbulence`). Nobody had sized the **`tsmom12` sleeve daily by a fast forecast of its own
risk against slow own-vol at the same exposure, scored inside fast crashes**. That is this lane.
No conformal layer: conformal-1 showed its quantile is near-constant noise around the forecast,
and with k matched to exposure a constant multiplier changes nothing (card).

## The answer on one screen

**Dead by the card's kill rule (K2 and K3), for both selectable forecasts.** A 10-day EWMA of
the sleeve's daily returns (`fc-ewma10`) or a Garman-Klass/Yang-Zhang range forecast from the
six's daily OHLC (`fc-range10`), used daily as a loss cap (share = min(1, k / sigma), k from an
expanding window for a 0.70 mean share, 0.05 no-trade band, fill one day after the decision,
5 bps a reset) **does cut the loss inside the five fast crashes by about a third (half of that
because it enters them at a lower share), but gives all of it back in the three months after the troughs, and costs Sharpe in calm markets.** On
the six, 1997-02..2025-10, against daily sigma52 own-vol matched to the same mean share (0.66):

| Six, S = 1997-02-01..2025-10-31 | `fc-ewma10` | Slow twin | `fc-range10` | Slow twin | `own_vol_70` | Fixed 0.66 |
|---|---:|---:|---:|---:|---:|---:|
| F6 crash loss (minus summed log growth) | 0.186 | 0.278 | 0.203 | 0.278 | 0.298 | 0.406 |
| F6 crash + rebound (peak to trough + 91 d) | -0.018 | -0.001 | -0.017 | -0.000 | -0.025 | -0.037 |
| Sharpe | 0.879 | 1.061 | 0.820 | 1.061 | 1.014 | 0.916 |
| d against the twin (SE) | -0.182 (0.073) | | -0.241 (0.097) | | | |
| Worst drawdown | 11.3% | 12.8% | 10.8% | 12.8% | 15.4% | 23.4% |
| Calm-day excess a year | 8.2% | 11.1% | 7.9% | 11.1% | 11.0% | 13.0% |
| Turnover a year (resets a year) | 3.04 (46) | 0.22 (4) | 1.54 (20) | 0.22 (4) | 0.26 (11) | 0.15 (46) |
| Reset cost a year | 0.15% | 0.01% | 0.08% | 0.01% | 0.01% | 0.01% |

- **K1** (crash loss at most 0.75 x the twin's): 0.186 / 0.278 = 0.67 (EWMA), 0.73 (range):
  **holds** for both.
- **K2** (crash + rebound not below the twin's): -0.018 against -0.001, -0.017 against -0.000:
  **fails** for both.
- **K3** (d / SE >= -1): -2.48 and -2.48: **fails** for both.

US-A (1930-07..1993-12, independent; confirmation, not needed for the verdict) agrees and is
worse: `fc-ewma10` crash loss 0.993 against 1.251 (0.79 of it, K1 fails too), crash + rebound
-0.502 against -0.461, d -0.119 (SE 0.058). **Nothing changes anywhere.**

## Why (descriptive, post hoc)

- **Half of the crash saving is not a reaction: the fast book enters the falls at a lower
  share.** On the sleeve's excess returns the fast book lost 0.195 log points over the five
  windows against the twin's 0.286. Had each book kept its share of the peak day, they would
  have lost 0.260 and 0.307: about half of the 0.091 saving is the share they started with
  (fast 0.34 against 0.51 at the 2020 peak, 0.16 against 0.25 in 2018-02, 0.41 against 0.96 in
  2008: the sleeve, coins included, was already volatile), half is the cut during the fall,
  mostly in 1998 (the share halved on 1998-08-29, two days before the trough). In 2020 the share
  halved only on 2020-03-14, after the sleeve had taken its whole window loss.
- **Then it stays cut through the rebound.** The high fast sigma keeps the share low after the
  trough: summed over the five rebounds (trough + 1..91) the fast book gains 0.168 against the
  twin's 0.277 (range 0.186). The crash saving (0.09) and the rebound shortfall (0.11) about
  cancel, the project's known pattern: early rallies look like the fall (#94, #96, #103), and
  volatility stays high in both.
- **The calm-market drag is the larger cost, and it is not trading cost.** On calm days (outside
  every crash window and its rebound, and outside 2008 and 2022) the fast book earns 2.9 points
  a year less than the twin (8.2% against 11.1%) while reset costs are 0.15% a year (0.46% at
  15 bps, `fc-ewma10-c15`, d -0.22). At about the same calm-day share (0.66 against 0.67) it
  cuts calm-day volatility by 15% (7.4% against 8.6% a year) but calm-day return by 26%: it cuts
  after volatility spikes in calm markets, and the sleeve's return after them is not lower, so
  it removes return along with risk (the slow forecast's gain is the opposite, a risk-only
  channel, #172).
- **Where (post hoc split of the same books, not a test):** 1997-2012 d -0.07 (SE 0.07), calm
  drag -0.9 points a year; 2013-2025 d -0.27 (SE 0.14), calm drag -5.5 points a year (range
  -0.41, SE 0.19). The loss sits in the coin years: the coin sleeves' trends pay while they are
  volatile, so a fast cap cuts exactly their best weeks (as own-vol does on commodity currencies,
  #172). On the plain US market over the same calendar (US-B, shown only) the fast cap passes
  all three conditions: crash loss 0.505 against 0.677, crash + rebound -0.206 against -0.314,
  d -0.030 (SE 0.061). It is not deciding, was seen after the verdict, and US-A (64 years of the
  same market) does not back it.
- **Faster is worse, slower converges to the twin.** Half-life 5 days: crash loss 0.175 (best),
  d -0.24 (SE 0.08), turnover 7.2 a year. Half-life 21: crash loss 0.216 (K1 fails), d -0.12
  (SE 0.06). Weekly resets of the 10-day forecast (`fc-ewma10-w`): 0.182 and d -0.15. The
  optimistic same-day fill (`lag1`) or no band change nothing material. Every speed fails K3 on
  the six and on US-A.
- **The range forecast adds nothing over the EWMA.** Its share follows the EWMA's (both
  correlate 0.58-0.64 with the twin's share); it trades half as much (1.54 against 3.04) but
  loses more Sharpe (-0.24 against -0.18) and cuts the crash loss less (0.73 against 0.67).

## Per window (six; log growth in the window / to trough + 91)

| Window | `fc-ewma10` | Slow twin | `fc-range10` | `own_vol_70` |
|---|---:|---:|---:|---:|
| 1998-07-17..08-31 | -0.080 / -0.016 | -0.096 / -0.005 | -0.090 / -0.030 | -0.099 / -0.002 |
| 2008-09-19..11-20 | +0.005 / +0.005 | -0.011 / -0.010 | +0.004 / -0.002 | -0.010 / -0.009 |
| 2011-07-07..08-08 | -0.022 / +0.032 | -0.032 / +0.078 | -0.023 / +0.046 | -0.029 / +0.070 |
| 2018-01-26..02-08 | -0.018 / -0.003 | -0.028 / -0.012 | -0.014 / +0.002 | -0.024 / -0.007 |
| 2020-02-19..03-23 | -0.072 / -0.036 | -0.112 / -0.051 | -0.079 / -0.032 | -0.135 / -0.077 |
| 2018-09-20..12-24 (shown) | -0.048 / -0.022 | -0.006 / +0.006 | -0.051 / -0.025 | -0.006 / +0.006 |

The fast book loses less in each of the five deciding falls, and less in 2018-02 and 2020 even
after the rebound, but 2011's rebound (+0.032 against +0.078) and 1998's (-0.016 against
-0.005) take the saving back. The slow 2018 Q4 fall, outside the deciding set, goes the other
way: the fast book entered it at a higher share (0.56 against 0.21) after a calm summer.

## Robustness (stated on the card, never deciding)

| Six, S | Share | Crash loss | Crash + rebound | d against its twin (SE) | Turnover/yr |
|---|---:|---:|---:|---:|---:|
| `fc-ewma10-w` (weekly resets) | 0.66 | 0.182 vs 0.274 | -0.012 vs -0.002 | -0.153 (0.073) | 2.25 |
| `fc-ewma10-lag1` (same-day fill) | 0.66 | 0.193 vs 0.280 | -0.025 vs -0.003 | -0.190 (0.074) | 3.04 |
| `fc-ewma10-noband` | 0.67 | 0.186 vs 0.285 | -0.008 vs -0.009 | -0.169 (0.075) | 4.95 |
| `fc-ewma10-c15` (15 bps) | 0.66 | 0.188 vs 0.278 | -0.024 vs -0.001 | -0.221 (0.073) | 3.04 |
| `fc-ewma5` | 0.66 | 0.175 vs 0.278 | -0.002 vs -0.001 | -0.237 (0.084) | 7.22 |
| `fc-ewma21` | 0.66 | 0.216 vs 0.276 | -0.040 vs -0.001 | -0.121 (0.058) | 1.15 |

`fc-ewma10-noband` is the one setting on the six whose crash + rebound is not behind (-0.008
against -0.009); its Sharpe is still -0.17 (SE 0.08) behind. US-A: every setting fails K3; only
`fc-ewma5` holds K1 (0.914 against 1.234). US-B: `fc-ewma10`, `-w`, `-lag1`, `-noband` hold
all three; `-c15` and `fc-ewma5` fail K3.

## Side observation (post hoc, not a try, not deciding)

Daily sigma52 own-vol (the twin) against the frozen monthly `own_vol_70` at nearly the same share
(0.659 against 0.656): d +0.047 (SE 0.022) on the six, +0.014 (0.034) on US-A, +0.014 (0.026)
on US-B. conformal-1 saw the same for weekly resets (+0.045, SE 0.029). The twin's k is matched
in-sample and US-A does not confirm: not a lead, but if reset frequency of own-vol is ever
studied, this is where to start.

## Card against run (deviations and disclosures)

- Review note (2026-12-02): the fast books get an expanding k but the twin a constant in-sample
  k, which gives the twin more than matched exposure. With a constant in-sample k for the fast
  forecasts too (reviewer's run): d -0.135 (SE 0.069) EWMA and -0.188 (SE 0.092) range, so K3
  still fails; about a quarter of the gap comes from this asymmetry. On the US 1930-1993 set
  some rebound legs overlap the next crash window (1931-02, 1937-08, 1941-09), so K2 counts some
  days twice there; this follows the card's definition and hits both books alike.

- None in the data, forecasts, rules, settings, windows, measures or kill rule.
- US windows: the card's rule merges overlapping 92-day legs, so several US "fast" windows are
  long bear-market stretches (1931-02-24..1932-01-05, 1934-02..07, 1946-06..11, 1974-04..10;
  US-B 2000-09..2001-04, 2002-04..10, 2007-10..2008-03, 2008-08..2009-03), and the 1987 window
  runs to the episode's lowest day, 1987-12-04, not 10-19. A window was used for a data set only
  if its peak lies inside the window and its trough + 91 days before its end (not stated on the
  card; it drops 1929-09 and 1930-04 from US-A, which start before 1930-07-01). 25 windows in
  US-A, 14 in US-B (lists in the tables).
- One US-A rebound dominates K2 there: after the 1933-01 window the slow twin gains +0.347 to
  trough + 91 against the fast book's +0.096 (the spring 1933 rally, with the fast share halved
  on 1933-04-12). Without it US-A's K2 would hold; K1 and K3 fail regardless.
- The per-window "part of the sleeve's loss before the half-cut" reads 100% where the share
  never halved (the whole loss was taken at the peak share) and over 100% where the sleeve rose
  after the cut.
- The fast books' k is solved from an expanding window (no look-ahead, mean share 0.66 against
  the 0.70 aim, as risk-menu-3 found for own-vol); the twins' k is matched in-sample to that
  share (helps the twin, disclosed on the card).
- Data: the range forecast uses `research/data/adj/` OHLC for the ETFs and `bars/` for the
  coins; early coin bars with high = low give a range of zero (a higher share) until the EWMA
  fills. Correlations for the range forecast treat an ETF's non-trading days as 0 returns.

## Counts

69 rows in `tries.md`: 2 `variant` (`fc-ewma10@six-S`, `fc-range10@six-S`), 17 `baseline` (the
six's twins and fixed shares for every setting, `own_vol_70` on S), 50 `robustness` (the six
robustness settings on the six, and every US-A and US-B book). The project bar
(`research/register/BAR.md`: N_eff 510, z >= 4.70) is not approached; `register/BAR.md` not
edited.

## Caveats

- Five deciding windows from one history; crash losses and drawdowns carry no standard error.
  The 25% margin of K1 was met (33% and 27%); the verdict rests on K2 and K3.
- The six's sleeve mixes stocks, bonds, gold and coins; a fast cap on stocks alone (US-B) looks
  better than on the mix, but US-A does not confirm that and it was seen after the verdict.
- The ETF fills are approximated by a one-day delay (lag 2); the same-day bound (lag 1) gives
  the same verdict.

## Do not redo

A fast (5-21-day EWMA or OHLC range) volatility forecast as a daily (or weekly) size cap on the
`tsmom12` sleeve, at matched exposure against own-vol: dead on the six and on US 1930-1993. A
different estimator of the same speed will meet the same rebound and calm-market cost.

Later check (reshare-1, PR #256, 2026-12-02): reshare-1 re-scored `fc-ewma10` with the same
constant in-sample k as the twin (both at mean share 0.66). Six: d -0.131 (SE 0.069), verdict
unchanged. US 1930-1993: K1 (0.807 against 1.106) and K2 (-0.308 against -0.349) then hold; K3
still fails (d -0.126, SE 0.057). The US-A K1/K2 failures above depend on the k rule and the
matched share (0.72 there); "dead on US 1930-1993" stands on K3.

Later check (vol-reset-1, PR #263, 2026-12-02): with k rule, lag, band and costs held equal,
daily vs monthly resets show no effect (US 1930-1993 +0.005, SE 0.013; pooled-41 -0.003, SE
0.003; six -0.011, SE 0.018). The side note's +0.047 splits, post hoc and in one order, into
+0.023 frozen-book lag/band/warm-up, +0.035 in-sample constant k (not tradable), -0.011 daily
resets.

Later check (fastcap-stocks-1, PR #266, 2026-12-02): on 23 single non-US stock indices (pooled,
same constant k rule as reshare-1) `fc-ewma10` cuts the crash loss to 0.72 of slow own-vol's
and keeps a net gain through the rebounds, but pooled D is -0.029 (SE 0.032) and it is ahead in
only 8 of 23 markets: dead on that lane's breadth rule. The US-1994 sighting above does not
carry to the 10 US industries 1928-2025 either (D -0.034, SE 0.029).

Later check (kfair-1, PR #267, 2026-12-02, methods check): the twin's in-sample constant k (the
fast books had an expanding k) moved d by -0.035 (SE 0.017) on the six for both forecasts. With
an expanding k for the twin too, d is -0.147 (SE 0.070) EWMA and -0.206 (SE 0.092) range on the
six, -0.113 (SE 0.059) on US-A: the verdict stands (K2, K3 on the six).
