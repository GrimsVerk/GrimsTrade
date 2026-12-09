# ecy-parts-1: which input carries `ecy-trend`'s train edge?

Lane `ecy-parts-1` (DEEPER), 2026-12-02, PR #254. Card: `cards/ecy-parts-1.md` (commit 633ae53,
pushed 13:14 UTC, before any number). Tables: `results/ecy-parts-1.md`. Code:
`research/lib/ecyparts1.py` (calls `research/lib/invest1.py` unchanged). Tests:
`tests/test_ecyparts1.py` (15, offline). 19 rows in `tries.md` (16 `robustness`, 3 `variant`),
idea `ecy-parts-1`. No download (0 bytes): cached Shiller, French, P8 and Yahoo files only.
Held-out year not loaded. Research only, fake money.

## Why

`ecy-trend` (invest-1) tilts 60/40 by the percentile of the excess CAPE yield,
`ecy = ey - (y - infl10)` (CAPE earnings yield minus the 10-year bond yield plus 10-year CPI
inflation), and puts each sleeve in cash while its 12-month return is not positive. It is
parked: train 1927-1989 +0.09 excess Sharpe over the trend rule `tsmom12-m` (p 0.002), out of
sample 1990-2025 +0.04 (p 0.13). invest-rescore-1 (PR #250) showed the train edge survives
without Shiller's interpolated pre-1953 10-year yield. This lane asks which of the parts makes that
train edge.

## In plain words

- **The CAPE yield adds nothing to the edge over the trend rule.** With CAPE frozen, the tilt
  ranks only `infl10 - y` (minus the 10-year real bond yield) and keeps 98% of the gain on
  January points (+0.107, p 0.001) and 133% from 1953 (+0.079, p 0.051). The CAPE part moves the
  ranking most (rank correlation of the full signal with `ey + infl10` is 0.82-0.83) but does
  not earn the gain.
- **The bond-yield leg does most of the work in (a) (in (b) freezing inflation costs more: 62% kept vs 74%), but no single input carries it in both ways.**
  Freezing the yield leaves 74% on January points (+0.081, p 0.008) and 17% from 1953
  (+0.010, p 0.43). Freezing 10-year inflation leaves 62% (+0.068, p 0.033) and 134% (+0.079,
  p 0.062). By the card's rule the yield and inflation are each "mixed" (partly in one way,
  carries / adds nothing in the other).
- **The tilt is the edge, not the 60/40 base mix.** 60/40 inside the trend rule (no tilt) keeps
  16% (+0.018, p 0.097) and 43% (+0.026, p 0.10) of the gain. The tilt adds about the same with
  or without the trend overlay (January points +0.09 either way; from 1953 +0.03 either way):
  tilt and trend add up, they do not interact much.
- **The edge needs no bond returns.** With bonds replaced by T-bills over the whole window (a
  stocks/cash rule), `ecy-trend` still beats the same-data trend rule by +0.100 (p < 0.001) and
  +0.049 (p 0.12): the edge is the timing of the stock share, ranked mostly by the real bond
  yield.
- **The lead's point holds: the rise from +0.09 to +0.11 in #250 is the bond sleeve.** 92% of
  the change from invest-1 to January points comes from setting pre-1953 bond returns to
  T-bills (interpolated yields with bills: +0.108, p 0.001, reproduced); January-point yields
  with the interpolated bond returns give +0.090 (p 0.002), within 0.002 of invest-1. Removing
  the yield interpolation itself changed almost nothing.
- **The simpler rule without the yield does worse everywhere and is not parked.**
  `cape-infl-trend` (the one pre-declared simplification): train +0.081 (p 0.008) on January
  points, +0.038 (p 0.21) from 1953, and **out of sample 1990-2025 +0.011 (p 0.37)** against
  `ecy-trend`'s +0.043 (p 0.128) on the same data.
- **Status: `ecy-trend` stays parked, unchanged** (the card's rule: the yield does not "add
  nothing", so no simpler rule replaces it). What changes is the description: the train edge is
  a real-bond-yield tilt of the stock share inside the trend rule; the CAPE part, which gives the
  rule its name and its "valuation" story, does not contribute to the gain over trend.

## Method (card unchanged)

invest-rescore-1's two data schemes, re-implemented to the same definition (PR #250 was not on
`main` when this lane started; a test now checks they equal its functions) and checked first:
the run reproduces its `ecy-trend` rows (+0.110 p 0.001 for (b), +0.059 p 0.099 for (a)) and
invest-1's (+0.088 p 0.002) before anything is logged.

- (b) `jan-points`: before 1953-04 the yield is the January point of its year; bonds earn the
  T-bill rate for return months through 1953-04; train 1927-01..1989-12.
- (a) `post53`: no yield before 1953-04; train 1953-05..1989-12 (the tilt acts from 1963).

Each ablation freezes one part (a constant drops out of the rank-based percentile) and keeps
the full signal's NaN months, so only the ranking changes. Comparator: `tsmom12-m` on the same
data. p: invest-1's `pval` (paired stationary bootstrap, mean block 24 months, 2,000 draws,
seed 0, one-sided). Card classes: **carries** if the ablated gain g_X <= g/2 and p_X > 0.10;
**adds nothing** if g_X >= 0.8 g; else **partly**; overall only if the same in both ways.

## Results (train, gain over `tsmom12-m`, one-sided p)

| Ablation | Ranked signal | (b) gain (p) | share | class | (a) gain (p) | share | class | Overall |
|---|---|---:|---:|---|---:|---:|---|---|
| full (`ecy-trend`) | `ey - y + infl10` | +0.110 (0.001) | 1.00 | - | +0.059 (0.099) | 1.00 | - | - |
| `no-cape` | `infl10 - y` | +0.107 (0.001) | 0.98 | adds nothing | +0.079 (0.051) | 1.33 | adds nothing | **adds nothing** |
| `no-infl` | `ey - y` | +0.068 (0.033) | 0.62 | partly | +0.079 (0.062) | 1.34 | adds nothing | mixed |
| `no-yield` | `ey + infl10` | +0.081 (0.008) | 0.74 | partly | +0.010 (0.426) | 0.17 | carries | mixed |
| `no-trend` (= `ecy-tilt`) | full, no overlay | -0.005 (0.469) | -0.05 | carries | +0.059 (0.268) | 1.00 | adds nothing | mixed |
| `no-value` (60/40 in trend) | none | +0.018 (0.097) | 0.16 | partly | +0.026 (0.102) | 0.43 | carries | mixed |
| `bills-only` (bonds = bills) | full | +0.100 (<0.001) | 0.91 | adds nothing | +0.049 (0.120) | 0.83 | adds nothing | **adds nothing** |

Sharpe levels (b): `ecy-trend` 0.59, `tsmom12-m` 0.48; (a): 0.46, 0.40. Max drawdown of the
ablated rules 21.8-28.5% in (b) (full 23.6%; `no-trend` 57.2%), 9.1-19.7% in (a) (full 14.7%;
`no-trend` 35.5%).

Bond sleeve before 1953 (2x2, whole train; split at 1953-04 descriptive, not logged):

| Cell | Yields pre-1953 | Bonds pre-1953 | Gain (p) | 1927-01..1953-04 | 1953-05..1989-12 |
|---|---|---|---:|---:|---:|
| `orig` (invest-1) | interpolated | interpolated | +0.088 (0.002) | +0.078 (0.122) | +0.086 (0.005) |
| `orig-bills53` | interpolated | bills | +0.108 (0.001) | +0.129 (0.017) | +0.086 (0.005) |
| `jan-bonds53` | January points | interpolated | +0.090 (0.002) | +0.083 (0.116) | +0.087 (0.005) |
| `jan-points` (b) | January points | bills | +0.110 (0.001) | +0.133 (0.017) | +0.087 (0.005) |

Card rules: share of the change due to the bond sleeve 0.92; `jan-bonds53` keeps +0.090 >=
+0.045 with p < 0.10, so the January-point edge does not depend on bonds being bills.

Descriptive (not logged): rank correlation of `p(ecy)` with `p(infl10 - y)` 0.67 (b) / 0.51
(a), with `p(ey - y)` 0.68 / 0.66, with `p(ey + infl10)` 0.82 / 0.83. Tilt gain: `ecy-tilt` over
60/40 +0.086 (p < 0.001) (b), +0.028 (0.235) (a); `ecy-trend` over 60/40-in-trend +0.092
(< 0.001), +0.034 (0.204).

`cape-infl-trend` (pre-declared, `variant` rows):

| Period | Sharpe | `tsmom12-m` | Gain (p) | `ecy-trend` gain (p), same data | Max DD |
|---|---:|---:|---:|---:|---:|
| Train (b) | 0.56 | 0.48 | +0.081 (0.008) | +0.110 (0.001) | 21.8% |
| Train (a) | 0.43 | 0.40 | +0.038 (0.206) | +0.059 (0.099) | 21.8% |
| OOS 1990-01..2025-10 | 0.78 | 0.77 | +0.011 (0.370) | +0.043 (0.128) | 7.6% |

## Status lines (card rules)

- **`ecy-trend`: still parked, unchanged.** No input "carries" in both ways; the yield is
  "mixed" (partly / carries), not "adds nothing", so no simpler rule replaces it. `no-value` does
  not keep 80% of the gain in either way, so the tilt is real in train, not a base-mix effect.
- **`cape-infl-trend`: dead (tested), not parked.** Weaker than `ecy-trend` in both train ways
  and out of sample (+0.01, p 0.37).
- **CAPE yield: adds nothing (both ways).** Not on the card's "what follows" list (the card did
  not foresee it); recorded as a finding, no rule built from it here (see Follow-ups).
- **Bond sleeve: adds nothing (both ways);** the #250 rise to +0.11 is the bills-before-1953
  choice (92%), as the lead found.

## How sure

- Attribution, not a new test: 14 ablation and cell runs on the same 63 (or 37) train years,
  about 6 independent decades. No ablation was chosen for later use; the one rule built
  (`cape-infl-trend`) was fixed on the card.
- Several shares rest on small differences: in (a) all gains are 0.01-0.08 with p 0.05-0.43, and
  the "adds nothing" results there (CAPE, inflation, trend) are as much noise as signal. The
  (b) results are firmer but include 1927-1953, where bonds are bills and the tilt is a
  stock/cash timing rule.
- The finding "CAPE adds nothing" is about the gain over the trend rule in train. It does not
  contradict invest-1's forecast result (CAPE forecasts the next decade's real return): that
  forecast did not turn into a better Sharpe inside the trend rule here either.
- The real-yield leg is close kin to invest-1's dead `real-tilt` (12-month inflation, against
  60/40, OOS -0.03). A rule built on `infl10 - y` alone would be chosen after seeing these train
  numbers, and its OOS window (1990-2025) has been seen through `ecy-trend` and `real-tilt`: a
  low prior.

## Deviations from the card

- The card's header says "~13:20 UTC"; it was written ~13:00-13:14 and pushed 13:14 UTC (commit
  633ae53); the run started 13:16. The header time is a typo, the order (card before numbers)
  holds.
- `no-trend` in (a) is "adds nothing" by the card's letter (gain kept at +0.059) although its p
  rises from 0.099 to 0.268 (likely because without the trend overlay its returns pair less
  closely with `tsmom12-m`'s). Reported as the letter says, flagged here.
- `p` printed as 0.000 in the results table means fewer than 1 in 2,000 draws (< 0.001).
- Cache: as in #250, `GRIMSTRADE_DATA` pointed at a symlinked view (job tmp dir,
  `ecy-parts-1-cache`) with `shiller`, `french`, `<P8>` and `yahoo-1d/2026-11-12`, because
  invest1's `_latest()` picks the last-sorted `yahoo-1d` folder, which lacks `^GSPC`.
  `invest1.py` is not changed. The reproduction guard confirms the inputs.

## Follow-ups

- DEEPER: `ry10-trend` (tilt on `infl10 - y` inside the trend rule) on the ETF check 2003-2025
  and, if a card justifies it, the held-out year only: the CAPE-free core of the rule. Low prior
  (selected after this train attribution; kin of the dead `real-tilt`).
- DEEPER: the same part-by-part attribution for `ecy-tilt` against 60/40 (no trend), to see
  whether CAPE adds nothing there too or whether the trend overlay hides its contribution.
- WIDER: does a real-bond-yield stock tilt inside the trend rule hold in other markets with long
  monthly bond-yield and CPI histories (keyless monthly sources needed; annual data is too coarse).
