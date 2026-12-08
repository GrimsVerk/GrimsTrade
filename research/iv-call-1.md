# iv-call-1: a implied-volatility-call overlay on `tsmom12`

Lane iv-call-1, 2026-11-24 (night). Branch `iv-call-1`, PR #167. Research only: fake money,
keyless public data (insure-3's cache, nothing new fetched), no change to the gym, the daily
runner or the live strategies. Card: [`cards/iv-call-1.md`](cards/iv-call-1.md) (pushed
before any number). Tables: [`results/iv-call-1.md`](results/iv-call-1.md). Code:
`lib/ivcall1.py` (reuses `lib/insure3.py` and `lib/insure4.py`), tests
`tests/test_ivcall1.py`. Train data only (nothing after 2025-10-31 parsed).

## The answer on one screen

**A implied-volatility-call overlay covers the fast crashes trend misses (it is the best cover tested so far),
but over 2006-2025 it did not pay for itself even with 2020 (23 log pts behind trend, Sharpe d
-0.09); 2020 is the only fall that comes near paying for it. Take out 2020 and it costs about
4 points of growth a year against `tsmom12` (Sharpe d -0.31, z -2.32). By the card: "rests on
one crash" (kill 4), for both forms. Not a pick (z -0.42 against the bar's 4.70).**

The overlay is tail-hedge index (P10 h)'s implied-volatility-call sleeve: tail-hedge index (P10 h)'s daily return minus the S&P 500 total return's
(tail-hedge index (P10 h) holds about 1% in one-month 30-delta US equity implied-volatility index (P10 a) calls when US equity implied-volatility index (P10 a) is 15-30, 0.5% at 30-50, none
otherwise). V1 adds it to `tsmom12` every session; V2 holds tail-hedge index (P10 h) while trend is in and bills
while out (insure-4's shape, US equity implied-volatility index (P10 a) calls in place of puts).

| 2006-04..2025-10 | CAGR | Sharpe above bills (SE) | Worst loss | 2020 fall | Mean loss avoided, 6 trend-missed falls | G vs trend, log pts | G without 2020 | Sharpe d vs trend (z) | d without 2020 (z) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Hold S&P 500 TR | 11.0% | 0.55 (0.24) | 55% | -33.8% | 0 | - | - | - | - |
| `tsmom12` (bills) | 9.5% | 0.61 (0.25) | 27% | -19.8% | +6.9 | - | - | - | - |
| tail-hedge index (P10 h) | 10.3% | 0.58 (0.24) | 43% | +27.6% | +15.7 | - | - | - | - |
| **V1: `tsmom12` + implied-volatility-call leg** | **8.2%** | **0.52 (0.24)** | **27%** | **+49.2%** | **+21.9** | **-23.2** | **-85.3** | **-0.09 (-0.42)** | **-0.31 (-2.32)** |
| **V2: tail-hedge index (P10 h) while in, bills out** | **8.1%** | **0.60 (0.25)** | **19%** | **+24.0%** | **+18.3** | **-25.6** | **-69.2** | **-0.01 (-0.04)** | **-0.20 (-2.02)** |
| A1: `tsmom12` at 82% (V1's cost) | 8.2% | 0.61 (0.25) | 22% | -16.4% | +10.2 | -23.2 | -27.4 | 0.00 | 0.00 |
| A2: puts at V1's cost (= protective-put index (P10 g)) | 8.3% | 0.54 (0.24) | 42% | -11.8% | +10.6 | -21.4 | -30.9 | -0.07 | -0.13 |

G = total log growth minus `tsmom12`'s. "Without 2020": the 23 sessions of the 2020 fall (peak
2020-02-19 to trough 2020-03-23) dropped from every series. Trend-missed falls (fixed by trend
alone: in at the peak, share avoided below 0.5): 2010, 2011, 2018, 2020, 2022 H1, 2025.

- **Cover: yes, and better than the matched-cost alternatives.** In the six falls trend missed,
  V1 avoided 21.9 log points per fall against trend's 6.9, A1's (less equity at the same growth
  cost) 10.2 and the puts' 10.6. It gained in 2020 (+49% while holding lost 34%), lost 2% in
  2010 (trend -16%), 8% in 2025 (trend -17%), 13% in 2011 (trend -19%). It did not help in the
  slow 2022 bear (-18.5% against trend's -14.4%: no US equity implied-volatility index (P10 a) spike, the calls bled). Kills 1, 2, 3 and
  5 do not fire.
- **Cost: above what it adds, even with 2020; far above without it.** Over the window V1 gave
  up 23 log points of growth against trend (1.3 points of CAGR a year) while gaining 110 inside
  the falls: premium against trend P_T 1.21 (above 1: it cost more outside the falls than it paid inside them, net).
  The 2020 fall alone added +62 log points, and still did not close the gap. Without it G is
  -85 log points (about -4.4 a year) and the Sharpe difference -0.31 (z -2.32). Leaving out any
  other single fall changes G by at most 20 points; leaving out 2020 changes it by 62. That is
  kill 4: what cover the overlay buys rests on one crash, and even that crash did not pay its
  bill.
- **V2** (calls only while trend is in) is the same story with a smaller bill and a smaller
  payoff: Sharpe 0.60 against trend's 0.61 (z -0.04), worst loss 19% (the smallest here), 2020
  +24%; without 2020, d -0.20 (z -2.02). Also kill 4.
- **Size and cost robustness.** Doubling the sleeve (V1@x2) roughly doubles the bleed: CAGR
  5.4%, Sharpe 0.27, worst loss 44% (the leg's losses in calm years compound against it). A
  0.50-point-a-year allowance for US equity implied-volatility index (P10 a) option bid-ask (V1@cost50) takes Sharpe to 0.48; trend's
  cash at 0 (V1@cash0) to 0.50. None is near trend.
- **Matched cost.** V1's growth cost against trend is c = 1.29 points a year. A1 holds trend at
  exposure 0.823 for the same CAGR: Sharpe unchanged (0.61), worst loss 22%, but 2020 -16%. A2
  (trend mixed with protective-put index (P10 g) at the same CAGR) cannot get that dear: even all protective-put index (P10 g) (w = 0, clipped as
  the card allowed) costs less growth (CAGR 8.31% against V1's 8.21%), so A2 is protective-put index (P10 g) alone, and
  still covers the trend-missed falls less than V1.

## How sure

- **One crash.** The window holds one named fast crash (2020) and six trend-missed falls in all,
  of which 2020 is the only one where US equity implied-volatility index (P10 a) went from a calm level (15 or below at the peak, where
  tail-hedge index (P10 h) holds no calls) to above 50 within weeks. The card said this is
  kill-only; it is. The kill is robust in direction: with 2020 left out, every overlay form is
  behind trend by 69-185 log points.
- **Post-hoc check (computed after the run, no row; `lib/ivcall1_posthoc.py` reproduces
  it):** the cut of 2020 stops at the trough; the
  calls' fall in value after it is still counted. Extending the cut by 21 / 63 / 126 sessions
  after the trough moves V1's G without 2020 from -85.3 to -85.3 / -84.2 / -81.9: the result
  does not come from where the cut is placed. Also post hoc: the leg's log return was about
  -2.5 points a year while trend was in and +0.7 while trend was out (the 2008 spike came while
  trend was already out of the market).
- **Additive overlay.** V1 adds the leg to trend's daily return (a constant sleeve sized against
  the whole portfolio, held in bills too). Its growth cost (1.3 points a year against trend) is
  larger than tail-hedge index (P10 h)'s gap to holding (0.7): adding the leg to trend's returns is not the same as
  holding tail-hedge index (P10 h) in place of the index, and the difference was not decomposed. The obvious
  candidate, the leg running while trend sits in bills (17% of sessions), does not fit the
  post-hoc split (the leg earned +0.7 log points a year while trend was out, -2.5 while in).
  Another candidate, not checked: tail-hedge index (P10 h)'s level ratio to the index includes a cross term (the leg
  pays on days the index falls) that a sleeve added to trend's returns does not get in full. A
  real overlay would be reset at each monthly US equity implied-volatility index (P10 a) expiry rather than held as a daily sleeve; not
  measured.
- **tail-hedge index (P10 h) is an index, and partly a backfill.** No fees, no bid-ask on the US equity implied-volatility index (P10 a) calls (the
  0.50-point robustness is a rough allowance, not a model). Its weight bands (none above US equity implied-volatility index (P10 a) 50)
  were set with knowledge of 2008; its launch date was not checked here.
- **Turnover column** in tries.md: 13.63 for A2 adds trend's flips to protective-put index (P10 g)'s 12 rolls; with
  w = 0 A2 is protective-put index (P10 g) alone (12 a year). Not corrected in the written-once row.
- **No look-ahead.** Trend's state is insure-3's `tsmom12` (decided at a Friday's close,
  applied from the next session); the leg is the index's own published return on the same
  session. Tests: a zero leg gives `tsmom12`; V2 with the index in place of tail-hedge index (P10 h) is `tsmom12`
  (also asserted on the real data in the run); changing every level after a decision Friday
  leaves the positions through the next Friday and the returns up to it unchanged.
- **Order of steps.** Card pushed (5d349d1), then script and tests pushed (5ab2acc), then the
  one run (017fc6f). The post-hoc check above was run after and is labelled so. Review fix
  (after the run): the results file's US equity implied-volatility index (P10 a) levels at each fall's peak are now shown as tail-hedge index (P10 h)'s
  weight bands, not raw closes (P10 terms); the script was re-run for that, every other line of
  the results file is unchanged and no tries row was added.
- **Data and terms.** As insure-3: raw P10 and Yahoo levels stay in the git-ignored cache; only
  statistics are committed.

## Count and bar

- `tries.md`: 7 rows, idea `iv-call-1`: V1 and V2 `variant`; V1@x2, V1@cost50, V1@cash0
  `robustness`; A1, A2 `control`. Sharpe there in the file's convention (daily calendar, zero
  rate).
- Bar (BAR.md, rows through 2026-11-24 20:01): 3,855 tries, N 1,083 for a new pick, N_eff 500,
  z >= 4.70, Bonferroni p <= 1.0e-04. V1 z -0.42, V2 z -0.04: far from it, and not reachable
  with one fast crash in twenty years.

## For the live rule

Nothing changes (options are outside the paper broker in any case). The record can now say:
US equity implied-volatility index (P10 a) calls are the only insurance tested that covers the fast crashes trend misses better than
holding less at the same cost, but in 2006-2025 they paid off only in the 2020 fall, and still
cost about 1.3 points a year net over the window; outside that one crash they cost about 4
points of growth a year on top of trend. Buying them is a bet
on the next fast crash from a calm level, not an edge.

## Next (not started)

1. A longer implied-volatility-call history would need US equity implied-volatility index (P10 a) option prices before 2006 (US equity implied-volatility index (P10 a) options start
   2006-02), so the episode count cannot grow on this kind of data; the only extension is
   forward time. No further tries in this family on tail-hedge index (P10 h) are worth the count.
