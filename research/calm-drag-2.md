# calm-drag-2: fast-volatility spikes outside crashes, the trend state, and a trend-gated fast cap

Lane `calm-drag-2` (DEEPER, risk sizing; descriptive with one carded test), 2026-12-02 (UTC).
Branch `calm-drag-2`, PR #269. Research only: fake money, cached keyless data (no download:
pooled-1's 23 Yahoo index files from insure-2's cache snapshot and the French 10 industries from
the local cache), no change to the gym, the daily runner, the scoreboard, the workflows, the live
strategies or the `own_vol_70` paper book. Nothing after 2025-10-31 read; the held-out year
untouched. Card (pushed at 17:04 UTC before any number; the card's own clock estimate was fixed
to "~17:00" at 17:05, also before any number; the real-data run at 17:12): [`cards/calm-drag-2.md`](cards/calm-drag-2.md).
Tables: [`results/calm-drag-2.md`](results/calm-drag-2.md) (+ `.json`). Code:
`lib/calmdrag2.py` (imports `fastcap1.py`, `reshare1.py`, `fastcap_stocks1.py`, `pooled1.py`,
all unchanged); tests `tests/test_calmdrag2.py`. One run (about 6 minutes, one process). Post hoc,
uncarded, review-requested check: `lib/calmdrag2_posthoc.py`, tables
[`results/calm-drag-2-posthoc.md`](results/calm-drag-2-posthoc.md).

**What is new.** fastcap-1 (#253), reshare-1 (#256) and fastcap-stocks-1 (#266) found that a
fast (10-day EWMA) cap on the `tsmom12` sleeve dies on "calm-day drag" (about 2-3 points a year
of calm-day excess against slow own-vol) and read it as cuts after volatility spikes that are not
followed by losses. Nobody had measured that directly, or asked whether the trend state at the
spike tells the false alarms apart. calm-drag-1 (#203) split a different drag (the trend
signal's whipsaw exits against holding), not the size of a risk cap.

## The answer on one screen

**After a fast-volatility spike the sleeve's next 1, 3 and 6 months are not worse than after
other days; they are, if anything, better, and most so when the trend is weak: the opposite of
what a gate would need. The carded trend-gated cap dies on G1** (it ties slow own-vol instead of
beating it). The risk after a spike is really higher (post hoc, below); the return is not lower,
so cutting gives up return: a return-per-risk story, not a forecasting error.
Non-US 23 markets (deciding), spike = sleeve `ewma10 / sigma52 >= 1.5` (14% of
scored days), weak trend = 12-month index log return below half the index's 52-week sigma:

| Non-US 23, spike minus non-spike days (pooled, SE) | 1 month | 3 months | 6 months | 3-month forward vol, level (see below) |
|---|---:|---:|---:|---:|
| Calm days (the question as asked; hindsight label) | +0.44% (0.22) | +0.53% (0.60) | -0.15% (1.04) | +0.69 pts (0.41) |
| ... within weak trends | +0.68% (0.24) | **+1.73% (0.64)** | +1.67% (1.28) | +1.63 pts (0.51) |
| ... within strong trends | +0.40% (0.26) | +0.25% (0.67) | -0.67% (1.10) | +0.63 pts (0.41) |
| ... weak minus strong (interaction) | +0.29% (0.29) | **+1.48% (0.59)** | +2.33% (1.11) | |
| All days (ex ante, no hindsight) | +0.34% (0.31) | +0.46% (0.67) | +0.36% (1.07) | +1.39 pts (0.38) |
| ... within weak trends | +0.32% (0.35) | +1.15% (0.70) | +1.36% (1.17) | +2.38 pts (0.46) |
| ... within strong trends | +0.39% (0.32) | +0.31% (0.72) | +0.03% (1.13) | +1.35 pts (0.43) |
| ... interaction | -0.07% (0.25) | +0.84% (0.53) | +1.33% (0.92) | |

- **Lower after spikes? No.** No cell is lower by more than one SE; at 3 months 9 of 23 markets
  are lower after calm spikes, 14 higher. On the US industries (shown) spikes are followed by
  clearly *higher* returns: calm days +0.82%, +1.74%, +3.02% at 1, 3, 6 months (SE 0.19, 0.51,
  0.80), lower in 0 of 10 industries at every horizon.
- **Does the trend state matter? Yes, but the wrong way for a gate.** By the card's reading
  (interaction more than one SE from 0) it does at 3 and 6 months on calm days (+1.48%, 2.5 SE;
  +2.33%, 2.1 SE) and at 6 months ex ante (+1.33%, 1.4 SE; 3 months +0.84%, 1.6 SE): spikes in
  weak trends are followed by *more* gain than non-spike days in weak trends, not less. The
  weak-trend non-spike days are the poor ones (calm 3 months +1.47% against +3.20% after a
  weak-trend spike). On the US industries the interaction is about zero or negative (calm 3
  months -0.30%, SE 0.71; ex ante 6 months -1.23%, SE 1.06).
- **Why a fast cap costs: risk really rises, the return does not fall.** (Post hoc, uncarded,
  asked for by the PR review; `results/calm-drag-2-posthoc.md`, mean over markets of per-market
  medians.) The forward-vol *levels* in the table (calm 14.6% after spikes against 13.9%)
  mislead: spike days have a much lower sigma52 (7.8% against 12.7%). Relative to the forecasts
  on the day, after calm spikes the sleeve's realised vol is 1.73 times sigma52 over the next
  month and 1.80 times over three months (non-spike days 0.97 and 1.02), and 0.87 and 0.90 of
  ewma10: the fast forecast is roughly right about risk (10-15% high), the slow one far too low.
  A cut sized to the forward vol would be about 40%, about what the fast cap does. Since the
  return after spikes is not lower, that cut gives up return at about the normal rate per unit
  of risk avoided: that is the calm drag. Ex ante and on the US industries the same (1.58-1.70
  times sigma52, 0.82-0.86 of ewma10).
- **Where the low sigma52 comes from (post hoc, same check):** on calm spike days the sleeve had
  been invested on average only 45% of the past 364 days (non-spike days 85%), and the index's
  own 52-week sigma is only a little higher (16.2% against 14.1%). The sleeve's sigma52 counts
  flat weeks as zero returns, so many "spikes" are the sleeve's first weeks back in the market
  after a flat spell: slow own-vol then runs a high share against a sigma52 that understates the
  sleeve's risk, and those re-entry weeks have paid normal returns.

**Part B, the one carded test (`gc-ewma10`: the fast cap only when a spike meets a weak trend,
else slow own-vol; constant in-sample k, mean share 0.66):**

| Non-US 23 | `gc-ewma10` | Twin `slow-d` | `sc-ewma10` (spike-only, ref.) | `fc-ewma10` (plain, ref.) |
|---|---:|---:|---:|---:|
| Pooled D against the twin (SE, joint bootstrap) | **-0.004 (0.015)** | | -0.012 (0.025) | -0.029 (0.032) |
| D / SE (G1 needs >= +1.28) | **-0.29** | | -0.48 | -0.89 |
| Markets with d > 0 (G2 needs >= 9 of 23) | 13 | | 9 | 8 |
| Crash loss, summed over 429 windows | 25.29 | 26.47 | 24.05 | 19.00 |
| Crash + rebound, summed (G3: not below the twin) | -18.29 | -18.79 | -17.66 | -14.29 |
| Calm-day excess a year (mean over markets) | 8.65% | 8.89% | 8.20% | 6.72% |
| Mean Sharpe per market | 0.465 | 0.470 | 0.457 | 0.441 |
| Median worst drawdown | 26.0% | 29.5% | 26.1% | 22.9% |
| Turnover a year | 1.37 | 0.23 | 2.31 | 3.39 |
| Days the cap is active | 4.9% | | 14.2% | all |

- **G1 kills** (-0.29 SE against the +1.28 needed); G2 holds (13 of 23); G3 holds (-18.29
  against -18.79). 260-day block SE 0.016 (same). **Dead.**
- **Tradable k sensitivity:** with an expanding k (both books, mean share 0.72) D -0.003 (SE
  0.013), 12 of 23 ahead: the same tie.
- **Reproduction check:** `fc-ewma10` gives fastcap-stocks-1's numbers to the digit (D -0.029,
  SE 0.032, 8 of 23, crash 19.00, crash + rebound -14.29).

**Nothing changes anywhere.** The gate removes the calm drag (0.24 points a year against 2.2 for
the plain cap) by removing most of the cap: it fires on 5% of days and keeps only a 4% cut of
the crash loss (25.29 against 26.47). What is left is slow own-vol with a slightly shallower
median drawdown (26.0% against 29.5%) at equal Sharpe and six times the turnover.

## What it shows (descriptive)

- **The calm drag is a return-per-risk effect.** After a spike the sleeve's risk is really about
  1.7-1.8 times sigma52 for the next one to three months (post hoc), and the fast cap cuts about
  that much; but the return after spikes is not lower (Part A), so the risk cut costs return.
  On these markets no trend split finds spikes after which returns are lower.
- **The trend split points the other way.** Spikes in weak trends (12-month return small against
  the year's vol) are followed by the best relative returns: a sharp shake-out in a weak market
  tends to rebound. A gate that cut only those (the card's) is cutting the wrong spikes, and it
  survives on Sharpe only because it fires so rarely. Cutting only strong-trend spikes (the
  mirror gate) is a post-hoc idea; Part A gives it nothing either (strong-trend spikes are not
  lower: +0.25% and +0.31% at 3 months, SE 0.67 and 0.72). Not run, not recommended.
- **Regions (shown):** DEV13 `gc-ewma10` D -0.002 (SE 0.016, 8 of 13 ahead), WIDE10 -0.007 (SE
  0.016, 5 of 10). US industries (shown): +0.009 (SE 0.009, 7 of 10 ahead), crash + rebound
  -19.42 against -19.08 (G3 would fail there); `sc-ewma10` +0.019 (SE 0.020).
- **The spike-only cap is half-way** between the two: D -0.012, calm drag 0.7 points a year,
  crash loss 0.91 of the twin's.

## Card against run (deviations and disclosures)

- None in the data, definitions, books, k rule, measures, pooling or kill rule.
- The card's "~17:15 UTC" was a clock estimate; it was corrected to "~17:00" in a second commit
  at 17:05, before any number (the code was not yet written). The first commit time (17:04) is
  the record.
- Before the real run the full pipeline was run once on four synthetic random-walk markets (no
  real data) to catch errors; the real data were run once, with `--log`.
- The expanding-k books end at a mean share of 0.72, not 0.66: the expanding solve targets 0.66
  over the past sigma values of each day, not the realised share of the scored window. Both books
  of the pair are at 0.72, so the comparison stays matched.
- Every market had at least 20 days in each compared group: all 23 (and all 10 US industries)
  enter every Part A cell.
- Part A forward windows overlap (up to 182 days); the 365-day block bootstrap keeps that and the
  cross-market correlation, but the SEs are approximate. The forward vol was measured only over
  three months (the card's choice). The ratios of forward vol to the forecasts (one and three
  months) are post hoc, uncarded and review-requested (`lib/calmdrag2_posthoc.py`): a
  description, no test, no tries row of kind `variant`.

## Counts

15 rows in `tries.md`: 1 `variant` (`gc-ewma10@nonus23`), 1 `baseline` (`slow-d@nonus23`), 8
`robustness` (the expanding-k pair on `nonus23`; `gc-ewma10` and `slow-d` on `dev13`, `wide10`,
`us10`), 5 `note` (the two reference books, not selectable, the two Part A rows, and the post
hoc forward-vol check added after the review). The
project bar (`research/register/BAR.md`) is not approached; `register/BAR.md` not edited.

## Caveats

- Stock markets share crash and spike dates; 23 markets are far fewer independent samples. The
  joint bootstraps keep that correlation.
- Price indices in local currency, cash at 0 (pooled-1's and fastcap-stocks-1's caveats); the
  sleeve's forward return is its price return.
- The calm label is hindsight: a spike that became a 15% fall is inside a window and excluded, so
  the calm cells lean toward "false alarm" by construction. The ex-ante cells, which a rule could
  use, tell the same story with wider SEs.
- One spike threshold (1.5) and one trend cut (0.5) were set on the card; no other was tried.

## Do not redo

Forward `tsmom12` sleeve returns after 10-day EWMA / sigma52 >= 1.5 spikes on pooled-1's 23
non-US stock indices and the 10 US industries, split by 12-month trend strength: not lower after
spikes at 1, 3 or 6 months (higher on the US industries), highest relative to other days in weak
trends. Post hoc: forward vol after spikes is 1.6-1.8 times sigma52 and 0.82-0.90 of ewma10 (the
fast forecast is roughly right; the sleeve's sigma52 is depressed by flat weeks before
re-entry). A fast cap gated on spike AND weak trend: dead on G1 (D -0.004, SE 0.015; ties slow
own-vol; fires on 5% of days). The calm drag is the return given up by cutting real risk whose
return is not lower, not a lack of a trend gate.
