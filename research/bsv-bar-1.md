# bsv-bar-1: no published global factor premium beats trend on its own instruments over 1800-2016; 20 of 25 single premia are strong cleaner negatives; only "trend plus all styles" clears the mechanism bar (z +3.80), not the pick bar, and only at the stated costs

Lane `bsv-bar-1`, 2026-12-08 (UTC). Branch `bsv-bar-1` from `main` 8c30be30, PR #416.
Research only, CPU, no network: the cached BSV workbook (data-wide-3, #401), 0 bytes downloaded,
no Yahoo request. Licensed data: code read the file; this record and the results show
statistics only; no raw row was printed, logged or committed.

- Card [`cards/bsv-bar-1.md`](cards/bsv-bar-1.md), pushed before any number (ca9b7379).
- Code `research/lib/bsvbar1.py` and offline tests `tests/test_bsvbar1.py` (10), pushed before
  the run (80b4e509). One run: `uv run python -I research/lib/bsvbar1.py --log` (about 5 s).
- Post hoc checks `research/lib/bsvbar1_posthoc.py` (pushed before it ran).
- Tables: [`results/bsv-bar-1.md`](results/bsv-bar-1.md); every number in
  `results/bsv-bar-1.json` and `results/bsv-bar-1-posthoc.json`.
- Data: Baltussen, G., Swinkels, L., and Van Vliet, P. (2021), "Global factor premiums",
  Journal of Financial Economics 142(3), 1128-1154, doi 10.1016/j.jfineco.2021.06.030; dataset
  doi 10.25397/eur.14237024.v1 (CC BY 4.0; the authors ask for consent for commercial use;
  this is non-commercial research).

## In plain words

Two centuries of published long-short "style" returns (momentum, value, carry, seasonality and
betting-against-beta, in stock indices, government bonds, commodities and currencies) were each
set against the trend rule on the same markets, after costs. Trend wins against every one of
them: no single style earns a better risk-adjusted return than trend on its own markets, and for
20 of the 25 the data are precise enough to rule out any edge over trend at all. What does help
is **adding** the styles to trend: an equal mix of trend and all 20 style returns beats trend
alone by enough to clear the project's easier bar for "there is a real effect" (z +3.80 against
3.18), but not the bar for a new pick (4.72). That gain comes from spreading over many weakly
related returns, it shrinks fast as costs rise (gone at the pick bar above half the assumed
costs, gone at the easier bar above 1.33 times), and these are paper portfolios with shorts that
the paper book cannot hold. No pick; a cleaner negative for single styles, and a case for one
diversified-book follow-up on tradable data.

## Question and method (the card's, as run)

28 candidates against BSV's own Trend series of the same block (the `tsmom12` analogue on the
same instruments: long-short, 12-1 months): 20 class premia (Momentum, Value, Carry, Seasonal,
BAB x EQ, FI, COM, FX), BSV's 5 non-trend multi-asset (MA) composites against MA Trend, and 3
combinations of the 20 class premia (`combo-ew`, `combo-iv` against `trend-ew` / `trend-iv`;
`trend-plus-styles-ew`, all 24 class series equal-weight, against `trend-ew`). Costs: a
constant Sharpe drag T x c / s per series (card table; c x4 before 1981), gross and 2x beside.
d = SR(candidate) - SR(comparator) on common months; SE the larger of a paired stationary
bootstrap (mean block 12, 2,000 draws) and Jobson-Korkie / Memmel; z = d / SE. Pick bar z 4.72
(BAR.md, N_eff 539), mechanism bar z 3.18 (0.10 / 137). Pass also needs d > 0 in BSV's new
sample (1800-1980 and 2012-2016) and in the replication sample (1981-2011).

## Results (1x costs decide)

| Group | Candidates | Pass | Near (3.18 <= z < 4.72) | Fail | Strong cleaner negative (d + 1.645 SE < 0) | Cleaner negative (< +0.31) | Undecided |
|---|---:|---:|---:|---:|---:|---:|---:|
| Class premia | 20 | 0 | 0 | 20 | 16 | 3 | 1 (Carry FX) |
| MA composites | 5 | 0 | 0 | 5 | 4 | 1 (Carry MA) | 0 |
| Combinations | 3 | 0 | 1 (`trend-plus-styles-ew`) | 2 | 0 | 1 (`combo-iv`) | 2 |

- **Comparators (1x)**: Trend EQ 0.78, FI 0.47, COM 0.54, FX 0.34, MA 0.90; `trend-ew` 1.12
  and `trend-iv` 1.07 (1880-2016).
- **Single premia**: 22 of 25 have d < 0 (Carry FX, Seasonal FI and Carry FI have d > 0). The closest: Carry FX d +0.12 (z +1.04), Seasonal FI
  +0.05 (z +0.42; gross z +1.93, so costs decide it, and its replication-sample d is -0.61),
  Carry FI +0.01, Momentum COM -0.04, Carry MA -0.07 (SR 0.83 against Trend MA 0.90). The
  furthest: BAB MA -0.69 (z -7.18), Value MA -0.65, Value EQ -0.58. Every MA composite loses to
  MA Trend.
- **Combinations** (1880-03..2016-12, 1,642 months; see Limits for why 1880):
  - `combo-ew` SR 1.29 against `trend-ew` 1.12: d +0.17, z +1.29 (gross +2.85, 2x -0.36). Fail.
  - `combo-iv` SR 1.01 against `trend-iv` 1.07: d -0.06, z -0.46. Fail, cleaner negative.
  - `trend-plus-styles-ew` SR 1.49 against `trend-ew` 1.12: d +0.37, SE 0.098, **z +3.80**
    (gross +5.50, 2x +1.86); d +0.38 in the new sample, +0.35 in the replication sample;
    correlation with `trend-ew` 0.63. **Near**: clears the mechanism bar, not the pick bar.
- **Alpha form** (reported, not deciding): every combination adds to its trend comparator by a
  wide margin (alpha IR +0.75 to +1.01, Newey-West t +7.5 to +9.7). Of the 25 single premia, 9
  add with t above 3.18: carry in EQ, FI, FX and MA (Carry MA IR +0.75, t +9.7; correlation with
  trend 0.05-0.10), seasonality in EQ, FI and MA, value in COM and MA. Momentum (correlation 0.3
  to 0.7 with trend) mostly does not, nor does BAB (t at most +2.4). The styles are diversifiers
  of trend, not substitutes: the difference form (the bar) asks for a substitute.

## Post hoc (after the carded run was seen; describe, never decide; logged as `robustness`)

- **Without the Seasonal premia** (BSV's own one-month-lag check removes seasonality, survey-4):
  `trend-plus-styles-ew` without Seasonal d +0.31, z +3.49 (gross +4.18, 2x +2.73), d +0.29 new
  and +0.38 replication; `combo-ew` without Seasonal z +0.69. So the near result does not rest on
  seasonality, and without its turnover it is less cost-fragile.
- **Break-even costs** of `trend-plus-styles-ew`: z falls to 4.72 at **0.48x** the card's cost
  priors and to 3.18 at **1.33x**. The pick bar is cleared only if costs were under half the
  priors, the mechanism bar only if they were at most a third above them.

## Verdict

**Fail at the pick bar for all 28 candidates.** No BSV premium, single or combined, beats
trend on the same instruments by the pick bar's margin over 1800-2016 net of the stated costs.
One combination, trend plus all styles in equal weight, is **near** (z +3.80, positive in both
sub-samples): informational, not a pick (long-short paper portfolios, owner decision B7; data
end 2016; cost priors, not measured turnover). 20 of 25 single premia are strong cleaner
negatives (the data rule out any Sharpe edge over trend), 4 more are cleaner negatives.

## Limits

- **Survivorship of markets**: the 1800-1900 universe is the markets whose data survived (mostly
  a few large European markets and the US); markets that failed in wars and hyperinflations are
  missing or cut short. That flatters all premia alike, trend included; the difference form
  partly cancels it.
- **Data splicing and stale prices**: early series splice several historical sources (survey-9
  row 6); averaged or stale prices raise autocorrelation, which flatters trend and momentum
  most. If trend is flattered, the single-premium negatives are less clean than the bound says.
- **Look-ahead in BSV's construction**: cannot be checked from the premia; BSV's one-month-lag
  check keeps trend and carry and removes seasonality (survey-4). The post hoc no-seasonal row
  shows the near result does not depend on seasonality.
- **Comparator**: BSV's long-short 12-1 trend, not the repo's long-or-cash `tsmom12`; the
  repo's own rule cannot be rebuilt from premia.
- **Costs are priors**: no turnover is published; the near result's margin over the mechanism
  bar is within the cost uncertainty (break-even 1.33x).
- **Breadth**: `trend-plus-styles-ew` (24 series) is compared with a 4-series trend book; its
  edge is the breadth of a multi-factor book (a known result), not a better single signal.
- **Combination start 1880**: the card's "at least 4 entered series" rule makes `trend-ew`
  (only 4 class trend series) start when the commodity trend has 24 months (1880-03); the
  combinations therefore cover 137 years, not 217. A consequence of the carded rule, not a
  choice after seeing a number.
- **Not new for BSV**: the whole sample is BSV's published sample; the new-sample / replication
  split is new only for the original single-asset-class papers.
- **Overlap with `xs-century-1`'s book (#170)**: not measured here (follow-up); after 1926 the
  momentum and value legs overlap in spirit, not in series.
- Ends 2016: no overlap with the live record or the held-out year.

## Counts (proposal; the lead decides)

Main before this lane: 137 mechanisms, 29 tested by a strategy, none passed; 103 gates (after
R99, r99-1); bar 0.10 / 137 = 0.00073 (`gate-null.md`, counted on main after merging it). Proposal: mechanisms per
premium family: trend is `tsmom12` (none), momentum and value are `xs-century-1`'s style book,
carry is `ts-carry`'s, seasonality is `seasonal-20y`'s; **BAB (low-beta / leverage-constraint
premium) is new: +1 mechanism, tested by a strategy, failed**: 138 mechanisms, 30 tested by a
strategy, none passed; gates unchanged (103; this is not a gate test); bar 0.10 / 138 =
0.00072. Register: 28 `variant`, 7 `baseline`, 9 `robustness` rows added (the register counts
them at its next run; the pick bar used is BAR.md's at N 1,189, N_eff 539).

**Lead's calls (Desktop lead 2026-12-07, after review, reversible by the owner).** The family
mappings stand as proposed. BAB: the mechanism register (`gate-null.md`, `register/`,
`SUMMARY.md`) has no low-risk, low-beta or defensive mechanism; low volatility and BAB appear
only as `screen` rows of `multi-signal-screen` and `breadth-screen` (and a `live-check` of
low-vol funds in survey-6), none counted as a mechanism, so **BAB counts new**. Recounted on
main after #411 (W106 new, R106 one gate: 138 mechanisms, 105 gates): **139 mechanisms, 30
tested by a strategy, none passed; 105 gates (unchanged, not a gate test), six kill-only passes
(W32, W36, W45, W53, W73, W99), all six killed by their replications; family bar p < 0.10 / 139
= 0.00072 (one-sided z 3.19)**. The near result (z +3.80) clears it too. Counted on the
merged head; `tries.md` carries the count note.

## Follow-ups (queued by the lead, in this order)

- DEEPER `bsv-turnover-1` first: measure turnover where BSV's signals can be rebuilt (carry and
  trend; equity and bond carry) to replace the cost priors. It decides whether the near result
  survives (it falls below the mechanism bar above 1.33x the priors).
- WIDER `trend-styles-tradable-1`, **only if the near result survives** `bsv-turnover-1`: the
  "trend plus diversified styles" book on tradable series (futures 1985- or the repo's long
  panels), carded in the difference form against the repo's own `tsmom12`, with measured
  turnover, long-only and long-short variants.
- DEEPER: overlap of BSV's post-1926 premia with `xs-century-1`'s book (correlation of the
  sleeves), measured before the two century tests are counted as independent evidence.
- AQR Century and JKP (data-wide-3 items 2-3) give a second published source for the same
  question; `jkp-bar-1` is queued by data-wide-3.
