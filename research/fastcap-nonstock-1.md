# fastcap-nonstock-1: the fast cap and the re-share timetable on single bond, FX and commodity markets, pooled

Lane `fastcap-nonstock-1` (DEEPER, Lane queue item 11, open (a)), 2026-12-07 (UTC). Branch
`fastcap-nonstock-1`, PR #347. Research only: fake money, cached keyless data, no download
(pooled-2's P8 vintage daily Treasury yields, bills and H.10 rates from the data-long-3 cache; 23
dividend-adjusted ETF closes copied into the git-ignored `research/data/adj/` from an older lane
worktree, 9.6 MB), no change to the gym, the daily runner, the scoreboard, the workflows, the live
strategies or the `own_vol_70` paper book. Nothing after 2025-10-31 read; the held-out year
untouched. Card (pushed at 09:52 UTC before any number; its clock line was corrected from
"~10:10" to "~09:50" in a second commit at the same time, still before any number):
[`cards/fastcap-nonstock-1.md`](cards/fastcap-nonstock-1.md). Tables:
[`results/fastcap-nonstock-1.md`](results/fastcap-nonstock-1.md) (+ `.json`). Code:
`lib/fastcap_nonstock1.py` (imports `fastcap1.py`, `reshare1.py`, `kfair1.py`,
`fastcap_stocks1.py`, `pooled2.py`, none edited); tests `tests/test_fastcap_nonstock1.py`. One
run (with `--log`); before it, one loader check that printed only each series' first day, last
day and length.

**What is new.** fastcap-stocks-1 (#266) put the fast (10-day EWMA) cap and the 42-weekday
re-share on 23 single non-US stock indices (dead narrowly) and could not say whether the six's
larger cost came from coins or from a multi-asset sleeve: no bond, FX or commodity market had
been tried alone. This lane runs the same books on **26 single non-stock markets with daily
data** (3 US Treasuries in excess of the bill, 8 floating currencies with carry, 3 euro
government bond ETFs, 12 single-commodity ETFs), each with **its own crash calendar** (the
15%-below-the-92-day-high rule with the drop scaled to the market's volatility: 0.15 x
sigma_m / 0.16), under the adopted k convention (rule X headline, rule C as a labelled check,
K1/K2 per unit of mean share).

## The answer on one screen

**Dead by the card's kill rule, both books.** The fast cap does on bonds, FX and commodities what
it did on stocks: it cuts the crash loss per unit of exposure to 0.61 of slow own-vol's and loses
less than its twin through the rebound. But it gives up more Sharpe here (pooled D -0.062, SE 0.035,
-1.78 SE: **K3 kills**). The re-share timetable holds more in the falls (**K1 kills**, 0.88) and
is also behind on Sharpe (**K3**, -1.51 SE). The fast cap's verdict **turns on the k rule**:
under the in-sample constant k (rule C, the labelled check) it passes all four conditions (D
-0.015, SE 0.030; 16 of 26 ahead). Most of the cost is on government bonds, above all the **US
Treasuries** (-0.24 a market, 0 of 3 ahead, under both k rules; about 45% of the summed d under
X). All books target a mean daily share of 0.66; 26 markets, 292
own-calendar crash windows, 1964-2025 (the ETFs from 2007-2015):

| Non-stock 26 (`ns26`, deciding, rule X) | `fc-ewma10` | `rs-42` | Slow twin `slow-d` | `plain` (full slot, shown) |
|---|---:|---:|---:|---:|
| Mean daily share | 0.640 | 0.727 | 0.685 | 1.000 |
| Crash loss per unit share, summed over 292 windows | 8.27 | 11.97 | 13.57 | |
| Ratio to the twin (K1 needs <= 0.75) | **0.61** | **0.88** | | |
| Crash + rebound per unit share, summed | -7.22 | -10.38 | -11.83 | |
| Crash loss raw (ratio) | 5.26 (0.57) | 8.67 (0.93) | 9.29 | 20.82 |
| Pooled D against the twin (SE, joint bootstrap) | -0.062 (0.035) | -0.023 (0.016) | | |
| D / SE (K3 needs >= -1) | **-1.78** | **-1.51** | | |
| SE with the 260-day block (shown) | 0.044 | 0.012 | | |
| Median per-market d | -0.026 | -0.011 | | |
| Markets with d > 0 (K4 needs >= 10 of 26) | 11 | 11 | | |
| Mean Sharpe per market | 0.155 | 0.194 | 0.218 | 0.262 |
| Calm-day excess a year (mean) | 2.5% | 3.6% | 4.0% | 7.2% |
| Median worst drawdown | 12.4% | 22.1% | 23.7% | 36.1% |
| Turnover a year | 1.86 | 1.58 | 0.18 | 0 |

- `fc-ewma10`: K1 holds (0.61), K2 holds, **K3 kills** (-1.78 SE), K4 holds (11 of 26; rule C
  16). 13 of 26 markets pass K1-K3 on their own.
- `rs-42`: **K1 kills** (0.88), K2 holds, **K3 kills** (-1.51 SE), K4 holds (11 of 26; rule C 10).
  2 of 26 pass on their own.
- **Rule C check (labelled, not deciding):** `fc-ewma10` D -0.015 (SE 0.030, -0.49 SE), K1 0.66,
  16 of 26: no condition kills. `rs-42` D -0.024 (SE 0.018, -1.31 SE): K3 kills under C too.
- **Unscaled 15% calendar (shown):** the same verdicts (`fc-ewma10` K3 only, K1 0.56; `rs-42` K1
  0.87 and K3).

**Nothing changes anywhere.** A pass would have been description only (the live book holds coins,
where the cap failed, and a risk dial cannot clear `register/BAR.md`).

## What it shows (descriptive)

- **The crash side carries over from stocks, and is stronger.** Per unit of exposure the fast cap
  loses 39% less than slow own-vol in each market's own fast falls (stocks, #266: 28% less, raw)
  and keeps most of that through the rebound (crash + rebound -7.2 against -11.8). Its median
  worst drawdown is about half the twin's (12.4% against 23.7%). The re-share timetable gives
  most of that back (crash ratio 0.88): after its 42 weekdays it is back at the slow share, and
  it runs at a higher mean share (0.73) than either.
- **The calm-day drag carries over too, and decides.** On calm days the fast cap earns 1.5 points
  a year less than the twin (2.5% against 4.0%), the channel fastcap-1, fastcap-stocks-1 and
  calm-drag-2 found: it cuts after vol spikes whose following returns are not lower.
- **By class (shown, set on the card; rule X):**

  | Class | Markets | `fc-ewma10` D (SE) | ahead | `rs-42` D (SE) | ahead | fc crash ratio per share |
  |---|---:|---:|---:|---:|---:|---:|
  | US Treasuries (`usb3`) | 3 | -0.243 (0.055) | 0 | -0.102 (0.025) | 0 | 0.74 |
  | euro govt bond ETFs (`egb3`) | 3 | -0.087 (0.072) | 2 | -0.059 (0.055) | 1 | 0.80 |
  | currencies (`fx8`) | 8 | -0.020 (0.035) | 3 | +0.005 (0.016) | 5 | 0.55 |
  | commodities (`com12`) | 12 | -0.039 (0.064) | 6 | -0.014 (0.026) | 5 | 0.60 |
  | bonds (`usb3` + `egb3`) | 6 | -0.165 (0.048) | 2 | -0.080 (0.031) | 1 | 0.75 |

  On currencies and commodities alone the fast cap would pass K1-K4 (fx8, com12: K3 within one
  SE, crash ratio 0.55-0.60); on bonds it fails K3 by over 3 SE. The bond cost is large on the
  US Treasuries under both k rules (UST2 -0.29 / -0.28, UST10 -0.27 / -0.16, UST30 -0.17 / -0.07,
  X / C) and on the short euro ETF IBGS (-0.30 / -0.54); the US Treasury ETFs (shown: SHY, IEF,
  TLT, 2004-2025) agree (-0.13 to -0.27). Bond sleeves have the highest Sharpe here (0.49-0.52
  for the twin) and the fast cap halves it on the US Treasuries (0.25).
- **Post hoc (not on the card, no SE):** without the three US Treasuries the mean d is -0.039
  under X (11 of 23 ahead) and +0.006 under C (16 of 23); on currencies and commodities only
  (20 markets) -0.032 under X and +0.029 under C. So outside bonds the sign of the fast cap's
  Sharpe effect depends on the k rule.
- **Rule C against rule X moves this pair more than kfair-1 saw anywhere.** Same rule on both
  sides, yet `fc-ewma10 - slow-d` is -0.015 under C and -0.062 under X (a 0.047 gap; kfair-1's
  largest same-rule gap was 0.026). The fast book's own Sharpe drops 0.068 from C to X, the
  twin's 0.020. Two visible reasons: under X the fast book runs below the twin (share 0.64
  against 0.685; under C both are 0.66), and the 12 commodity ETFs have short histories
  (10-19 scored years) whose first year runs at the target and whose expanding k then rests on
  few sigmas (CORN +0.228 under C, -0.025 under X; CPER +0.159 / -0.075). Not decomposed here
  (follow-up). Under the adopted convention X decides.
- **Own-vol itself costs here (shown).** The full-slot sleeve (`plain`) has a higher mean Sharpe
  (0.262) than the slow twin (0.218 under X, 0.238 under C), in line with pooled-2's
  `vt-own-70-x` (-0.010 on bonds and currencies).
- **The answer to fastcap-stocks-1's open question.** The fast cap's Sharpe cost is not a coin
  effect alone: on single non-stock markets it is -0.06 a market under rule X (stocks: -0.03),
  and it is largest on government bonds, where it also only just reaches or misses the quarter
  crash cut (per share: US Treasuries 0.74, euro ETFs 0.80, the six together 0.75, just over).

## Card against run (deviations and disclosures)

- None in the data, sleeve, forecasts, books, k rules, calendar rule, measures, pooling or kill
  rule. No market was dropped (all 34 have at least 5 scored years and were invested), so K4's
  threshold stayed 10 of 26; every test market has at least one counted window (1 for PPLT to 30
  for UST10).
- The own-vol calendar fires far more often on bonds than the unscaled rule (UST2 16 windows
  against 0) and far less often on commodities (UNG 3 against 29): that was the purpose. sigma_m
  uses the whole scored window (a measuring device, the same for every book of a market).
- Rebound legs can overlap the next window, so some days count twice in K2 (as in fastcap-1 and
  fastcap-stocks-1); this hits every book alike.
- Return conventions differ by source: US Treasuries and currencies are excess over the US bill
  (pooled-2's levels), the ETFs use the bill rate 0 (fastcap-stocks-1's rule). The one-day
  publication lag of H.15 and H.10 is not added beyond fastcap-1's 2-day lag; all books alike.
- The commodity products hold futures or bullion (roll yield included); the euro bond ETFs are
  in euros, the rest in US dollars.
- The per-unit-of-share division is a linear approximation of exposure (the convention's point
  3); the raw sums are beside it and give the same K1/K2 outcomes on `ns26`.
- The run was started from the uncommitted module; while it ran (after the module was loaded),
  three lines of `lib/fastcap_nonstock1.py` were reformatted for the linter (a ternary and two
  line breaks, no change in logic) and the code was committed (09:54 UTC); the run wrote its
  tables and tries rows at 09:56. A re-run of the committed code by the lead's reviewer is
  byte-identical.
- `judged()` (the per-share K1/K2 pooling) has an offline test of each kill condition alone,
  added after the review (`tests/test_fastcap_nonstock1.py`).

## Counts

25 rows in `tries.md`: 2 `variant` (`fc-ewma10@ns26`, `rs-42@ns26`), 1 `baseline`
(`slow-d@ns26`), 22 `robustness` (`plain@ns26`; the three rule-C books `*-C@ns26`; the three books
on `usb3`, `fx8`, `egb3`, `com12`, `baskets`, `us-etf`). Sharpe cell = mean per-market Sharpe,
total and drawdown = per-market medians. No new mechanism, no gate; the project bar is not
approached; `register/BAR.md` not edited.

## Caveats

- Markets share shocks (the dollar, the 1979-81 and 2022 rate shocks, 2008, 2020): 26 markets are
  far fewer independent samples. The joint bootstrap keeps that correlation; crash sums carry no
  SE.
- The commodity ETFs cover only 2007-2025 (scored starts 2007-2015) and the euro bond ETFs
  2010-2025; the long histories are the US Treasuries
  (from 1964-1982) and the currencies (from 1975-1981), so the older years weigh on few markets.
- `fc-ewma10`'s kill is on K3 at -1.78 SE under rule X; under rule C it passes. The convention
  decides (X), and the record does not reverse it; the k-rule sensitivity is itself a finding.
- Single-market sleeves (Sharpe 0.1-0.5) are not the six's book.

## Do not redo

fastcap-1's 10-day EWMA cap, with or without reshare-1's 42-weekday re-share, on 26 single
non-stock daily markets (3 US Treasuries, 8 floating currencies, 3 euro govt bond ETFs, 12
single-commodity ETFs; baskets and US bond ETFs shown) with volatility-scaled own crash
calendars, rule X at 0.66: dead (fast cap K3, D -0.062, -1.78 SE, though it passes under rule C;
re-share K1 0.88 and K3). Crash loss per unit share 0.61 of slow own-vol's and less lost than
the twin through the rebound; Sharpe cost concentrated in government bonds (US Treasuries -0.24, 0 of 3 ahead).

## Follow-ups

- DEEPER: why rule C and rule X differ by 0.047 on this same-rule pair (fast book's realised
  share 0.64 against 0.685; short ETF histories): decompose by class and by the warm-up years;
  if it is the realised-share drift, a share-matched rule-X twin (reentry-placebo-1's design)
  would settle it. Methods check only, no new variant.
- DEEPER (low prior): a fast cap on currencies and commodities only would pass under rule C and
  has D -0.032 under X: that subset was chosen after seeing the classes, so any test needs new
  markets (e.g. more currencies with daily data, or futures data with roll) and its own card.
- Noted: on government bonds the fast cap costs about a quarter of a Sharpe unit on the US
  Treasuries; with own-vol already behind the full slot on these markets, no sizing dial on
  single bond sleeves is a candidate.
