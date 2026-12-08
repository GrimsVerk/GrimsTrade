# bsv-turnover-1: measured turnover in place of PR #416's cost priors, and the re-score of `trend-plus-styles-ew` (card)

> Redaction note (2026-12-08, after the run): under the owner data rules of 05:36 UTC the premia set is named only as private dataset P4 ("P4" below), and the earlier lane it follows is referred to as PR #416; every earlier name was replaced accordingly. No other word changed; the card as fixed before any number is commit b35a893f.

Lane `bsv-turnover-1`, written 2026-12-08 about 05:50 UTC **before any turnover was measured
and before any new statistic of any P4 series was computed**. Branch `bsv-turnover-1` from
`origin/main` 8ef85805 with PR #416 (open) merged in for its code
. Research only, CPU, files already in the data cache, no network,
no Yahoo request, no FRED/ALFRED file and no module from `research/fred-exit-1.md` section 5
(PR #406, open; the lead's 01:00 UTC rule already bars FRED-origin folders).

What was seen before this card: PR #416's record, card, results and code (its z +3.80 for
`trend-plus-styles-ew` at 1x the cost priors, gross +5.50, 2x +1.86; post hoc no-seasonal
+3.49; break-even 0.48x / 1.33x); P4's own construction appendix (the cached P4 paper,
A.II: trend long or short by the sign of the 12-month measure, the other factors rank minus its
cross-sectional mean, positions sized by a 3-year volatility (BAB: beta) floored at the larger of
the class's 10% quantile and 2.5% (0.25), each factor-class book scaled to 10% ex-ante
volatility on a 10-year window; Table A.1: signal definitions); two published turnover figures
found by a text search of the cached papers (below). Of the instrument files: names, column
headers and first/last dates only. One slip to disclose: while reading the World Bank Pink
Sheet header, one data row (1960-01) was printed into this agent's context; nothing from it
was saved, used or committed.

## Question

PR #416 charged costs from priors (no turnover published). With the turnover of each
factor-class book **measured** on rebuilt signals where the cache allows, does
`trend-plus-styles-ew` still clear the mechanism bar against `trend-ew`, and does it clear the
pick bar? This is a **re-score of an existing variant with better costs**, not a new variant:
`robustness` rows, N unchanged, no new mechanism, no gate.

## Rebuilt books (fixed now)

Monthly, end of month, cut at 2016-12 (P4's end). Each panel and its instruments:

| Class | Source in the cache (pin) | Instruments | Return used for signals | Span (first possible) |
|---|---|---|---|---|
| EQ | insure-2's 24 Yahoo index files (`insure-2/raw-2026-11-18/yahoo/`) and `yahoo-1d/2026-11-12/^GSPC.json` (existing cached files, read as they are) | 25 price indices (AEX, AORD, ATX, BFX, BSESN, BVSP, FCHI, FTSE, FTSEMIB, GDAXI, GSPTSE, HSI, IBEX, JKSE, KLSE, KS11, MXX, N225, NZ50, OMX, SSMI, STI, TA125, TWII, GSPC) | local-currency price return of the last close of the month | about 1985-1998 by index |
| FI | zc-curve-1 (`zc-curve-1/2026-12-02`, central-bank curves via `zccurve1.curve`) | 10-year government bond of US, GB, CA, CH, JP, SE, NO, DE | 10-year bond return (zero: `zero_return` with roll-down; par: `bond_step`) minus the curve's shortest rate up to 1 year where present (DE: none, total return) | 1961 (US), others 1970s-1990s |
| COM | World Bank Pink Sheet (`manual-2026-12-07/worldbank/CMO-Historical-Data-Monthly.xlsx`, CC BY 4.0) | 25 futures-traded analogues: Brent, WTI, natural gas US, cocoa, coffee arabica, coffee robusta, soybeans, soybean oil, soybean meal, maize, wheat US SRW, wheat US HRW, rice Thai 5%, sugar world, cotton A, beef, aluminum, copper, lead, tin, nickel, zinc, gold, platinum, silver | spot price change of the monthly average price | 1960 |
| FX | Federal Reserve Board H.10 daily (`fed-ddp/h10-2026-12-08/H10.zip`) | G10 against the USD: AUD, CAD, CHF, DKK, EUR, GBP, JPY, NOK, NZD, SEK | USD return of holding the currency, spot only (no interest differential) | 1971 (EUR 1999) |

Signals rebuilt, mirroring P4's definitions (Table A.1) as far as these data allow:

- **Trend** (all four classes): sign of the 12-1 month return (months t-11..t-1 compounded,
  the latest month skipped, as PR #416's card describes P4's Trend).
- **Momentum** (all four): rank of the 12-1 month return.
- **Seasonal** (all four): rank of the mean return in the calendar month of t+1 over the last 20
  years (same calendar month, years -1..-20), at least 10 of those 20 present.
- **BAB** (all four): rank of minus beta, beta = OLS slope on the equal-weight class mean over
  the last 36 months (at least 24); P4 size BAB positions by the beta, floored at the larger of
  the class's 10% quantile and 0.25.
- **Value** (COM and FI only): COM minus the log of the price over the mean price 54-66 months
  earlier (AMP's 5-year reversal); FI the 10-year yield minus its mean 54-66 months earlier.
- **Carry** (FI only): 10-year minus 2-year yield (slope; the roll-down is left out), countries
  with a 2-year yield (not DE; NO from 2015).

**Not rebuilt** (no input in the cache): EQ value (book-to-market), EQ carry (implied dividend
yield minus the rate), COM carry (futures basis), FX value (PPP needs CPI), FX carry (no short
rate for most G10 currencies). For these the PR #416 card's **prior** turnover stays (Value 1,
Carry 2). A text search of every cached paper found no published turnover figure for these
signals; none is quoted from memory as deciding.

Construction of each book (P4 A.II): position = signal (trend: +1 / -1 / 0; cross-sectional:
rank minus its mean, at least 2 instruments) divided by the instrument's 36-month volatility
(at least 24 months; BAB: by its beta), floored at the larger of the class's 10% quantile that
month and 2.5% a year (beta 0.25); the book is then scaled so its ex-ante volatility, the SD of
its unscaled returns over the last 120 months (at least 36), is 10% a year, that SD floored at
1% a year. Books exist from the month they have their inputs; the first 12 months of each book
are dropped from the measurement.

## Turnover (fixed now)

**T = 12 x sum over months of sum over instruments of |w(i, t) - w(i, t-1)|, divided by the sum
over months of sum over instruments of |w(i, t)|**: traded notional (buys plus sells, an
instrument entering or leaving counts from or to 0) per unit of gross notional per year. Weight
drift between rebalances is ignored. One T per factor-class from each book's whole rebuilt span.
Cost c is charged on every unit traded, as PR #416's drag (T x c) already did; PR #416's
card called T "one-way", meaning this. Published checks found in the cache (cited, not used as
inputs): Garg, Goulding, Harvey and Mazzoleni (2024?, "Breaking bad trends", Financial
Analysts Journal, Table E.1, 1990-2022, futures, cached `survey-9/duke/P167`): a static
12-month trend book at 100% average gross leverage turns over 229% a year, T about 2.3; NBIM
(2014, "Momentum in futures markets", discussion note, Table 2, cached
`ls-trend-1/papers/nbim2014`): 12-month look-back, 1-month hold TSMOM two-way turnover of 34%
(equity), 145% (bond), 85% (currency) and 49% (commodity) a month, relative to capital at a
volatility target (not per unit gross, so not comparable without leverage, shown only).

## Costs and the ONE rule for the Sharpe drag (fixed now)

Cost per unit traded c and the gross-1 book volatility s stay **exactly PR #416's card**
(EQ 5 bps, FI 3, COM 10, FX 3 one-way, 1981-2016; x4 before 1981; s EQ 10%, FI 4%, COM 12%,
FX 6%). Only T changes:

**Sharpe drag of class series (f, c) in month m = T(f, c) x c(class, era of m) / s(class)**,
with T(f, c) the measured turnover of the rebuilt book where it was rebuilt, else PR #416's
prior. Converted to a return drag as PR #416 did (drag x the series' full-sample SD /
sqrt(12)); combinations carry their components' drags at the combination weights (PR #416's
`combine`). The same rule is applied to the comparator `trend-ew` (its four Trend drags use the
measured trend T). One T per (f, c) for all 1800-2016: the pre-1981 era differs only by c's x4
(mapping assumption, Limits).

## Statistic, bars and verdict (PR #416's, unchanged)

d = SR(`trend-plus-styles-ew`, net) - SR(`trend-ew`, net) on common months (1880-03..2016-12);
SE the larger of the paired stationary bootstrap (mean block 12, 2,000 draws, seed 20261208)
and Jobson-Korkie / Memmel; z = d / SE. **Pick bar z >= 4.72** (BAR.md, N_eff 539) with d > 0 in
both P4 sub-samples; **mechanism bar z >= 3.19** (0.10 / 138, main after #411; 3.19 also at
139 if PR #416's BAB mechanism is counted; PR #416 used 3.18 at 137). Verdict words as
PR #416: pass (pick bar and both sub-samples), near (mechanism bar only), fail.

**If it clears the pick bar, it is still not a pass of anything new**: it is a re-score of a
carded variant on paper long-short premia; the next step would be a tradable-series test
(`trend-styles-tradable-1`), recommended, not claimed.

## Shown, not deciding

- The post hoc **no-seasonal** variant (PR #416's, already logged as post hoc), re-scored
  with the same rule: shown and logged as post hoc `robustness`.
- Measured T per factor-class next to PR #416's priors, with each book's span and instrument
  count; T before and after 1981 where a book has both.
- Sensitivities: the not-rebuilt priors at 0.5x and 2x; the drag with s also measured on the
  rebuilt book (annual SD of its returns per unit mean gross); the break-even multiplier on c
  for each bar with the measured T; trend's T at 12-0 instead of 12-1.
- A century check of the trend signal's turnover on one long instrument: Shiller's US stock
  price (monthly averages, `shiller/2026-11-12/ie_data.xls` via `e4indep1_data.shiller_prices`),
  sign of 12-1, one instrument, T before and after 1981.

## Tries

Two `robustness` rows (`trend-plus-styles-ew` and the post hoc no-seasonal variant, measured
costs; Variant cell carries d, SE, z, sub-sample d and the bar cleared) and one `robustness`
row for the break-even multipliers. N unchanged (no `variant` row). No counting change.

## Limits known now

- Rebuilt signals differ from P4's: different instruments and spans (1960-2016 at most against
  P4's 1800-2016), spot and price-index returns instead of excess futures returns, monthly
  average prices for commodities (smoother, so trend and momentum turn over somewhat less),
  no roll-down in FI carry, approximations of P4's floors.
- Mapping assumption: a turnover measured mostly after 1960 is applied to 1800-1960; c's x4
  carries the whole era difference.
- Five of the 20 premia keep their priors (not rebuilt).
- c and s stay priors; only T is measured.
