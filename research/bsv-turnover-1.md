# bsv-turnover-1: with measured turnover, PR #416's "trend plus all styles" falls below the mechanism bar (z +2.86, from +3.80); the cost priors were too low for momentum, value and seasonality

Lane `bsv-turnover-1`, 2026-12-08 (UTC). Branch `bsv-turnover-1` from `main` 8ef85805 with
PR #416 (open) merged in for its code; PR #424. Research only, CPU, no
network, 0 bytes downloaded, no Yahoo request (existing cached Yahoo files read as they are),
no FRED/ALFRED file and no module of fred-exit-1's section 5 list. Premia data: Baltussen, G., Swinkels, L., and Van Vliet, P. (2021),
"Global factor premiums", JFE 142(3), 1128-1154 ("BSV"), dataset CC BY 4.0; the authors ask
for explicit consent for commercial use, and this is non-commercial research (CoS ruling
2026-12-08 05:42 UTC: free and open for our use; its files are never committed). Licensed data: code read
the files; this record shows statistics only.

- Card [`cards/bsv-turnover-1.md`](cards/bsv-turnover-1.md), pushed before any number
  (b35a893f, 05:31 UTC; the card's "about 05:50" was a wrong estimate of the clock). (Between the
  05:36 and 05:42 UTC data rulings a redacted copy was pushed; the card is back to its
  pre-number text, b35a893f.)
- Code `research/lib/premiaturnover1.py` (pushed 7f1d922c before the run as `bsvturnover1.py`, renamed after it to a neutral name; one loader fix after a
  load error and before any number: the Pink Sheet header marks some names with "**"), tests
  `tests/test_premiaturnover1.py` (11, offline). One run: `uv run python -I
  research/lib/premiaturnover1.py --log` (about 15 s).
- Tables: [`results/bsv-turnover-1.md`](results/bsv-turnover-1.md); every number in
  `results/bsv-turnover-1.json`.
- Disclosure: while reading the Pink Sheet header one data row (1960-01) was printed into the
  agent's context; nothing from it was saved, used or committed.

## In plain words

PR #416 found that an equal mix of trend and 20 published style returns beat trend alone by
enough to clear the project's "real effect" bar, but only if trading costs were close to its
guesses. Here the guesses for how much each style trades were replaced by measurements: the
same kinds of signals were rebuilt on stock indices, government bonds, commodities and
currencies held in the cache, and their trading counted month by month. Trend trades a bit
less than guessed; momentum, value and above all seasonality trade more (seasonality about 14
times its size a year, against 10 guessed). With those numbers the mix's edge over trend shrinks
from z +3.80 to **+2.86: below the "real effect" bar (3.19), far below the pick bar (4.72)**.
Without seasonality (a check chosen after PR #416 saw its numbers) z is +3.10, also below.
And if the volatility of each rebuilt book is measured too instead of guessed, the edge all
but disappears (z +0.28). PR #416's "near" result does not survive realistic costs. No pick,
no tradable-series follow-up recommended on this evidence.

## Method (the card's, as run)

Rebuilt books mirror BSV's construction (its paper's appendix A.II): trend long or short by the
sign of the 12-1 month return; momentum, seasonality (same calendar month over 20 years), BAB
(minus beta on the class mean, 36 months), value and carry by rank minus the mean; positions
divided by a 36-month volatility (BAB: beta) floored at max(10% quantile, 2.5% / 0.25); each
book scaled to 10% ex-ante volatility on 120 months. Panels, cut at 2016-12: EQ 25 index price
series (cached Yahoo files; GSPC from 1928, the rest 1985-1998 on), FI 10-year bonds of 8
countries from the zc-curve-1 central-bank curves (US from 1961), COM 25 Pink Sheet commodities
(monthly average prices, 1960 on, CC BY 4.0), FX 10 G10 currencies from the Board's H.10 (1971
on). Value rebuilt for COM (5-year price reversal) and FI (5-year yield change); carry for FI
(10y minus 2y slope). Not rebuilt (no input): EQ value, EQ carry, COM carry, FX value, FX
carry: PR #416's priors kept.

T = 12 x sum |w(t) - w(t-1)| / sum |w(t)| (traded notional per unit gross per year). The one
drag rule: Sharpe drag = T(f, c) x c(class, era) / s(class), c and s PR #416's card (c x4
before 1981), applied to candidate and comparator alike; PR #416's statistic unchanged.
Check: with the priors in place of T the code reproduces PR #416's z +3.80 (d +0.375).

## Results

Measured T against PR #416's priors (full table with spans, instrument counts and the
pre/post-1981 split in the results file):

| Factor | EQ | FI | COM | FX | Prior |
|---|---:|---:|---:|---:|---:|
| Trend | 2.46 | 2.38 | 2.80 | 2.72 | 3 |
| Momentum | 5.02 | 5.52 | 4.37 | 4.75 | 4 |
| Value | prior | 2.41 | 2.32 | prior | 1 |
| Carry | prior | 2.58 | prior | prior | 2 |
| Seasonal | 14.41 | 14.09 | 13.66 | 15.94 | 10 |
| BAB | 1.47 | 1.10 | 2.11 | 1.15 | 2 |

- **Trend's T agrees with published and long checks**: 2.3-2.8 here; Garg, Goulding, Harvey and
  Mazzoleni ("Breaking bad trends", FAJ, Table E.1, futures 1990-2022) report 229% a year at
  100% gross for static 12-month trend (T 2.29); Shiller's US stock price 1871-2016 gives 2.29
  (2.44 before 1981, 1.87 after). Trend at 12-0 instead of 12-1: 2.3-2.8, no change.
- Pre-1981 T, where a book has it, is close to the post-1981 T for trend, momentum, value and
  seasonality (lower for BAB EQ and FI); the era mapping is not what moves the result.

Re-score (1880-03..2016-12, 1,642 months; c and s as PR #416):

| Candidate vs `trend-ew` | SR | SR `trend-ew` | d | SE | z | d new | d repl | Bar |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `trend-plus-styles-ew` | 1.41 | 1.13 | +0.28 | 0.098 | **+2.86** | +0.27 | +0.33 | below the mechanism bar |
| no-seasonal (post hoc) | 1.41 | 1.13 | +0.28 | 0.089 | +3.10 | +0.25 | +0.37 | below the mechanism bar |

PR #416 at the priors: z +3.80 (no-seasonal +3.49). Gross z +5.50 (unchanged).

Shown, not deciding: not-rebuilt priors at 0.5x z +2.99, at 2x z +2.61 (the five unmeasured
premia do not decide it); trend at 12-0 z +2.85; **s measured on the rebuilt books** (vol per
unit gross: 2.4-13% against the priors 4-12%, cross-sectional books far below) z **+0.28**;
break-even multiplier on c with measured T: pick bar 0.32x, mechanism bar 0.89x.

## Verdict

**Fail at both bars for the re-scored variant.** `trend-plus-styles-ew` against `trend-ew`
with measured turnover: z +2.86 (< 3.19), d positive in both sub-samples. PR #416's "near"
rested on turnover priors that were too low for momentum (about 1.2x), value (about 2.4x) and
seasonality (about 1.4x); with them measured, it no longer clears the mechanism bar, and with
the book volatility measured as well the edge is gone. The post hoc no-seasonal variant (z
+3.10) is also below. A `robustness` re-score of an existing variant: N unchanged.
**`trend-styles-tradable-1` is not recommended on this evidence** (it would need costs under
0.89x PR #416's per-trade cost priors just to clear the mechanism bar, and the measured-s
check removes the edge).

## Limits

- **Rebuilt signals differ from BSV's**: other instruments (25 indices, 8 bond markets, 25
  commodities, 10 currencies; BSV uses its own sets), shorter spans (1928/1960/1971 on, against
  1800 on), price-index and spot returns instead of excess futures returns, monthly average
  prices for commodities (smoother: trend and momentum turnover a little understated, book
  volatility understated), no roll-down in FI carry, simplified floors and minimums.
- **Mapping assumption**: one T per factor-class, measured mostly after 1960, applied to all
  1800-2016 months; c's x4 before 1981 carries the whole era difference. The pre/post-1981 split
  and the Shiller century check suggest the signal's turnover is stable across eras.
- **Five of 20 premia keep priors** (EQ value, EQ and COM and FX carry, FX value); halving or
  doubling them moves z by -0.25 to +0.13.
- **c and s stay priors**; the measured-s check says the s priors were generous for
  cross-sectional books, so the carded result is if anything optimistic.
- Weight drift between rebalances is ignored (it adds turnover for every book).
- The NBIM (2014) turnover table (TSMOM, per unit capital at a volatility target) is not
  comparable per unit gross and was not used.
- Ends 2016; paper long-short premia, not holdable in the paper book.

## Counts

None change: two `robustness` rows (the re-score and the post hoc no-seasonal re-score) and one
`robustness` row with the break-even multipliers; no `variant` row, no mechanism, no gate.
Main after #416 (lead's call: BAB new): 139 mechanisms, 30 tested by a strategy, none passed;
105 gates; mechanism bar 0.10 / 139, z 3.19 (the card's 3.19 holds).

**Lead's calls (Desktop lead 2026-12-07, after review, reversible by the owner).** PR #416's
near result for `trend-plus-styles-ew` (z +3.80 at the cost priors) does **not** survive
measured costs (z +2.86, below the mechanism bar 3.19). `trend-styles-tradable-1` is
**dropped** from the queue. Lesson for every future trend-plus-styles test: measure turnover
**and** book volatility from the start; take neither from priors. Counts unchanged (robustness
rows only): 139 mechanisms, 30 tested by a strategy, none passed; 105 gates. `tries.md`
carries a `note` row.

## Follow-ups

- None for the "trend plus styles" book on BSV premia. If the idea is pursued at all, a
  tradable-series test must carry measured turnover and measured book volatility from the
  start (WIDER, low priority).
- DEEPER (cheap, optional): carry turnover for FX on short rates from a primary source, to
  close the last unmeasured cells; the sensitivity shows it cannot change the verdict.
- The measured T table is reusable by any lane that charges costs on BSV-style premia.
