# w66-capital-1: W66's capital part is not one episode by the card's rule (D 42%, A sign flip; family not common); post hoc, partly 2021-2023 short-rate repricing, not mostly (descriptive, no gate)

Lane `w66-capital-1` (DEEPER), 2026-12-02 (UTC, from about 22:10). Follow-up 2 of wide-40 (#294):
W66's wrong-side slope (b_y -6.24% per unit of D, DK t -1.59) is 97% relative capital (b_K
-6.04). Is that capital part the 2021-2023 policy repricing rather than anything premium-like?
Branch `w66-capital-1` (from `main` 708fde9), PR #296 into `main`. Research only: fake money,
keyless cached data (no new download, 0 bytes), no change to the gym, the daily runner or the
live strategies. Train only: no return and no CPI after 2025-09.

- Card [`cards/w66-capital-1.md`](cards/w66-capital-1.md), pushed before any number (e13c750,
  22:12:58 UTC). Its header says "about 22:20 UTC"; by the commit clock it was written about
  22:10 (the card is frozen and left unchanged).
- Code `research/lib/w66capital1.py` and offline tests `tests/test_w66capital1.py` (4) pushed
  before the run (8742816, 22:15:05 UTC); then the one run (16 seconds), no code change after
  it. `carry_capital` was first copied from #294's `wide40.py`; after #294 merged, the module
  imports it from `wide40` instead (review nit) and a rerun gave a byte-identical output.
- Output [`results/w66-capital-split.md`](results/w66-capital-split.md) (statistics only).

**Descriptive only: no gate id, no verdict change (W63 and W66 stay dead), no count change.**

## The split (defined on the card)

Each month's capital return of the par-bond rebuild is G(dL) = 100 (P(coupon y0, y0 + dL,
10 - 1/12) - 1), with the 10-year yield change dL = dr + ds (3-month rate change plus 10y-3m
spread change). Shapley split, both orders averaged: Kr = [G(dr) + G(dr+ds) - G(ds)] / 2,
Ks = [G(ds) + G(dr+ds) - G(dr)] / 2; Kr + Ks = capital exactly (max error 2e-14). Relative
across the seven countries and summed over m+3..m+14: K = Kr + Ks, so b_K = b_Kr + b_Ks on the
same 2,461 rows (checked). The pooled slopes are then attributed exactly (FWL weights of the
full gate fit) to the calendar year the return was earned and to the countries. Kr is the
realised policy path, Ks the curve (expected later policy plus any premium): accounting, not
identification.

## Result: dose D (W66), 2,461 rows

| Outcome | b | DK t | shifted rank | shared-phase pct | return months 2021-2023 (FWL) | 2020-2025 | 1991-2007 | 2008-2019 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| y | -6.236 | -1.59 | 40 (W66) | 7.0 (W66) | -2.769 | -4.471 | -1.452 | -0.314 |
| C | -0.201 | -0.34 | | | -0.255 | -0.605 | +0.464 | -0.060 |
| **K** | **-6.035** | -1.57 | | | **-2.514 (42%)** | -3.866 (64%) | -1.916 (32%) | -0.254 (4%) |
| Kr | -3.250 | -0.68 | 38 | 27.0 | -3.017 | -2.065 | -2.635 | +1.450 |
| Ks | -2.786 | -0.71 | 20 | 23.6 | +0.503 | -1.801 | +0.719 | -1.704 |

- By single year, K's largest pieces are 2023 -2.23 (Kr -2.60, Ks +0.37), 1992 -1.18, 1994
  -1.03, 2024 -0.90 (Kr +0.56, Ks -1.46); 2021 +0.13, 2022 -0.42.
- Leave-year-out refits (drop rows whose window touches Y), b_K (t): without 2021 -6.62
  (-1.60), 2022 -4.08 (-1.05), 2023 -2.06 (-0.57), **2021-2023 -2.30 (-0.59)**; there b_Kr
  +1.92, b_Ks -4.23.
- Episode refits (rows by row month), b_K (t): 1991-2007 **+3.20** (+0.56), 2008-2019 **+4.05**
  (+1.10), 2020-2024/07 **-6.13** (-0.74; Kr +5.12, Ks -11.26 t -4.17 on 384 rows, about 55
  months: DK t with 18 lags on so few months is not reliable). The two earlier episodes slope
  the other way; the full-sample negative is the late episode plus how the dose's level shifts
  between episodes line up with country returns under full-sample country dummies.
- Window yield changes (relative, points per unit of D): dR +0.40 (t +0.63), dS +0.33 (t
  +0.61), dL +0.73 (t +1.43).
- Per country (FWL contribution to b_K; Kr / Ks): CH -2.59 (-2.35 / -0.23; 2020-2025 returns
  -2.70), DE -1.65 (-0.19 / -1.46), SE -1.40 (-1.58 / +0.18; almost all before 2020), GB -1.22
  (-1.47 / +0.26; 2020-2025 -1.27), NO -0.28, JP +0.45 (+2.69 / -2.24), CA +0.65. Switzerland
  alone carries 43% of b_K, nearly all of it in 2020-2025 returns. **CH is a low-dose country**
  there (mean FWL weight of its rows -0.004 to -0.017 for row years 2020-2024): its piece is
  negative because its bonds did relatively *well* while its dose was below the others', not
  because its rates rose. DE, GB (from 2022) and SE (from 2022) are the high-dose side.

## Result: dose A (W63), same 2,461 rows

b_y -1.97 (t -0.70) = C -0.13 + K -1.83 (t -0.67); **b_Kr +2.74 (t +0.46, shifted rank 11,
shared-phase pct 63.7), b_Ks -4.57 (t -1.16, rank 32, pct 15.3)**. Return months 2021-2023
contribute K **-2.90 (158% of b_K)**: Kr -5.51, Ks +2.61 (2022 alone K -1.73, Kr -3.34). 2024-2025
returns +1.04 (Kr +4.10). Without rows touching 2021-2023: b_K **+1.10** (t +0.49; Kr +9.41 t
+1.92, Ks -8.31 t -2.14). Episode refits b_K: -4.31 (-1.56), +2.22 (+0.64), -2.28 (-1.08).

## W60 analogue (US, descriptive; not W60's own outcome)

US publisher A rebuild, local excess on the US own-detrended DFA dose, 403 rows: b_K -3.81 (NW t
-0.51) = Kr -9.91 (t -1.00) + Ks +6.11 (t +0.95). Return months 2021-2023: K -0.41 (11%),
Kr -7.35, Ks +6.95.

## Reading (card's rule, literal)

- **D (W66): "not one episode".** (i) 2021-2023 returns give 42% of b_K, below the half the
  rule needs; (ii) met (leave-2021-2023-out b_K -2.30, under half of 6.04). The source clauses
  apply only "in addition", so they are not reached; for the record, the rate clause would hold
  (b_Kr -3.25 at least half of b_K; 2021-2023 Kr -3.02 at least half of K's -2.51) and the
  spread clause would not (2021-2023 Ks +0.50, wrong sign).
- **A (W63): "not one episode" by the literal rule**: (i) met (158%), (ii) not met because
  without 2021-2023 b_K turns to **+1.10**, larger in size than half of 1.83. The rule did not
  foresee a sign flip; read post hoc, W63's small negative is gone without 2021-2023. Its
  full-sample rate part has the other sign (b_Kr +2.74), so the short-rate clause fails anyway.
- **Family: not common by the rule.**

**Post hoc reading** (beyond the card's rule), to the brief's question: **partly, not mostly.** 2021-2023 return months carry about two
fifths of W66's capital part (2023 alone 37%), and inside those years it is the realised
short-rate path (Kr -3.02 against Ks +0.50): the high-dose countries (DE, SE, GB) saw their
3-month rates rise relatively more and the low-dose ones (CH, JP, CA) less; 2023's rate piece
(-2.60) is spread over DE -0.66, SE -0.60, CH -0.46, JP -0.38, CA -0.33, GB -0.15.
Switzerland, below its usual dose, saw its 3-month rate rise less than the others in 2022-2023
(relative Kr summed over the year +8.25 and +2.34) and its bonds gain relatively (relative K
2023 +10.26); that low-dose side carries most of 2023's K piece (CH -2.11 of -2.23, mostly the
spread part in 2023: Kr -0.46, Ks -1.65). (Checked at review from the FWL weights of the run's
code; the first version of this record had Switzerland on the high-dose side, wrongly.) The rest is spread over 1991-2007 (32%, mostly the rate part) and 2024-2025
(16%, the spread part), and the full-sample split is about even (Kr -3.25, Ks -2.79), neither
part distinguishable from chance (shared-phase percentiles 27 and 24). Both earlier row
episodes slope positive. There is no premium-like signal to rescue on either side: the spread
part, where a premium would sit, is also negative.

**Common thread across the family (post hoc, descriptive):** in 2021-2023 the short-rate part
is negative for all three doses (D -3.02, A -5.51, US -7.35) and the spread part offsets it
(+0.50, +2.61, +6.95): where (or when) the inflation dose was high, realised short rates rose
more than the 10-year (relative curve flattening), and the net 2021-2023 capital piece is
negative in all three (-2.51, -2.90, -0.41). That is the 2021-2023 policy repricing the brief
suspected; it explains all of W63's small lean, two fifths of W66's and little of the US
analogue's.

## Guess against result

The card guessed: 2021-2023 > 70% of b_K for D (**wrong**: 42%); the leave-2021-2023-out refit
halves b_K (**right**: -2.30); b_Kr more negative than b_K with b_Ks positive (**wrong** over the
full sample, Kr -3.25 and Ks -2.79; right only inside 2021-2023); W63 the same lean but weaker
(**wrong**: stronger, 158% of its b_K and larger in points, -2.90); reading "episode +
short-rate" for D 45% (**not met**).

## Caveats

- The FWL attribution is exact accounting of one pooled slope; a year's or country's piece is
  not a slope of its own and depends on the full-sample residualised dose (episode refits are
  shown next to it and can disagree, as they do here).
- Kr is the change the bond would have had if its yield moved one-for-one with the realised
  3-month rate; in 2022-2023 short rates moved several points while 10-year yields moved less,
  so Kr and Ks are large and offsetting. The split is symmetric (Shapley) but still a choice; a
  duration-linear split would give nearly the same numbers (convexity is second order) and was
  not run.
- publisher A yields are monthly averages; the 3-month rate is interbank or call money (publisher B T-bill or
  discount rate in early years); Switzerland's policy-rate exit from negative rates in 2022-2023
  sits in the 3-month series. Everything else inherits W63's and W66's caveats (BIS CPI vintage
  with DE and JP rebasing, 0.1 rounding, the stale rule, seven countries).
- The US cell is an analogue on publisher A rebuild (W60's own H.15 RIFLGFCY10_N.B and French RF outcome is not
  in this cache), local, not relative.
- Shared-phase null re-implemented in #291 (from #284).

## Count

No gate: **126 mechanisms, 29 tested by a strategy, none passed; gates unchanged.** One
`tries.md` note row.

Do not redo: W66's or W63's capital part split into 3-month-rate and spread parts, by calendar
year of return, by episode (1991-2007, 2008-2019, 2020-2024), leave-2021/2022/2023-out, or by
country; the US DFA analogue of the same.

## Data size

No new download (0 bytes); `inflmemxc1.load()` (BIS CPI, publisher A long and short rates via P8 vintage).
Runtime 16 seconds.

## Follow-up ideas (not run)

- **DEEPER**: Switzerland, a low-dose country in 2020-2025, carries 43% of W66's b_K
  (its bonds gained relatively while its dose was low). A leave-CH-out
  version of the whole inflation family (W63, W66) and of the shared-phase null, to see how much
  of the family's wrong-side lean is one central bank's exit from negative rates.
- **WIDER**: the episode refits slope positive in 1991-2007 and 2008-2019 for W66 (K +3.20,
  +4.05). A descriptive "within-episode vs between-episode" decomposition of past slow panel
  gates (W53-W56, W63, W66) with full-sample dummies, to see how often a pooled slope comes from
  level shifts between episodes rather than from variation inside them.
