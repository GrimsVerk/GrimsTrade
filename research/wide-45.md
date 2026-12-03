# Wide 45: W73 `contraction-prevalence-monthly` passes kill-only (t +3.42, ranks 1/41 and 1/41, above the S null's 95% |t|) and is killed by its replication R73 (t +0.97, rank 11 of 41)

Research run wide-45, 2026-12-03 (WIDER lane, from about 02:40 UTC). Branch `wide-45` (from
`main` b4fc9fc), PR #311 into `main`. Research only: fake money, keyless data, no change to the
gym, the daily runner or the live strategies.

Task (run lead): wide-43's WIDER follow-up. W71's prevalence idea (the share of economies with
rising unemployment as a world bad-times dose) on a monthly, real-time panel: OECD harmonised
unemployment rates (ALFRED vintages where they exist) against the 21-market French equity panel
at 3-12 months, with the #284 panel convention. Gate id **W73** (W72 reserved for lane wide-44,
W74 for affine-tp-1), counted under W38's mechanism.

Card [`cards/wide-45.md`](cards/wide-45.md) pushed before any value of the dose or the outcome
(e32a30f). Code `research/lib/wide45.py` and offline tests `tests/test_wide45.py` pushed before
the first run (1462359). Results: [`results/contraction-prevalence-monthly.md`](results/contraction-prevalence-monthly.md)
(W73) and [`results/contraction-prevalence-monthly-r73.md`](results/contraction-prevalence-monthly-r73.md)
(R73). New downloads 7.0 MB (FRED/ALFRED CSVs, local cache `wide-45/`).

## Step 1. Design choices on the card (before any number)

- **Dose:** B(m) = share of 17 economies (AT, AU, BE, CA, DE, DK, ES, FI, FR, GB, IE, IT, JP, NL,
  NO, SE, US: every panel economy with a monthly OECD harmonised series) whose rate is strictly
  higher than twelve months earlier, both months from one vintage; at least 12 flags. Real time:
  from dose month 2013-06 the ALFRED vintage of the last day of m (L = its last month; flag
  undefined if more than 6 months old); before, the first vintage (2013-06-03; no earlier
  vintage exists) with a fixed lag L = m - 4.
- **Outcome: world, not relative.** B is common to all markets; with market dummies a relative
  outcome has a cross-market mean near zero every month, so a common dose cannot move it. The
  outcome is each market's USD log excess over the US bill over m+1..m+12, pooled over the 21
  markets with market dummies and own 12/36-month excess controls; Driscoll-Kraay t by month, 18
  lags. Predicted b > 0.
- **Nulls:** 40 earlier-dose calendars k = 13..52 months (clean offsets: outcome windows after
  the dose's own real window, input windows disjoint under the fixed lag; tested); 40 IAAFT
  surrogates of B (gating by the acf rule); the #284 shared-phase S null (1,000 draws; with one
  common series a rank-remapped phase surrogate of B, not demeaned by period) with its kill
  condition t > S 95% |t|.
- **Replication R73**, fixed: dose months 1971-05 .. 1983-05 (outcomes end before the gate's
  first outcome month), ten economies (harmonised rate for US, CA, JP, AU; OECD registered rate
  for AT, GB, DE, CH, DK, BE), vintage 2025-11-30 with L = m - 4, at least 6 flags; outcome the US
  market's excess over the bill (the French international panel starts 1975), NW 18, 40 IAAFT
  surrogates. Pass b > 0, t >= 2, rank <= 2 of 41.
- **Count:** W38's mechanism (countercyclical premium), as W59 and W71: the same dose concept as
  W71 measured monthly and in real time, a new gate, not a new mechanism.
- **Seen before:** W71's shown cell 8b (dose years 1984-2016, t +3.53) covers the same years as
  this gate; disclosed on the card as a prior, and the reason R73 sits before 1984.

## Step 2. Dry run (2026-12-03 03:10 UTC; counts, acf, rho_k, regime line; no b or t)

- **Fix after the dry run, before any b or t (disclosed, 7310a94):** the first dry run stopped on the card's "asserted contiguous" check.
  FRED did not update the OECD series between early 2014 and the autumn: the vintages of
  2014-07-31 .. 2014-09-30 all end in 2013-12 for every economy (and 9 of 17 in 2014-10), so the
  card's stale rule leaves B undefined in **2014-07 .. 2014-10** (a real-time reader then had no
  fresh data). Rows there drop as the card's rule says; for the IAAFT and S nulls, which need a
  contiguous series, B is carried forward over those four months on the surrogate grid only, and
  every fit keeps only months where B itself is defined (same rows as the true fit). The acf is
  computed on the filled grid. No rule of the gate changed. After the fix a separate, successful
  `DRY=1` run (03:10 UTC, the counts below; no b or t) preceded the one real run.
- As-known lag m - L over 2013-06 .. 2024-10 (17 economies): 1 month 182, 2 months 1,519, 3
  months 337, 4 months 164, 5 41, 6 21, 7-11 65 (the 2014 freeze; flags with lags over 6 are
  undefined). GB is usually at 4 months, NO at 3, the rest at 1-2: the fixed lag of 4 for the
  pre-2013 months is at or above the usual as-known lag of every economy but GB's tail.
- **482 gate months (1984-05 .. 2024-10, four undefined), 9,691 market-months, 21 markets**
  (AT from 1989, DK 1991, FI and NZ 1990, IE 1993: market starts plus 36 months of controls).
  Flags per month: 12 in 1985-1987, 13-16 in 1988-1994, 17 from 1995.
- B on the defined months: mean 0.382, SD 0.269; lag-1 acf **+0.960** (IAAFT gates), lag-12
  +0.342; |end - start| / SD 0.24.
- Clean offsets: true for every k = 13..52 (the test covers the fixed-lag regime only; see
  Limits for the as-known regime).
- Echo rho_k (within): +0.27 at k 13 falling to +0.01 at k 18, then -0.03 to -0.22 (k 19-52).
  Placebo rows 9,399 (k 13) to 8,775 (k 52).
- Regime line (cut 2009): dose +0.05 SD, outcome +0.01 SD, r_break +0.000: **no flag**.

## Step 3. Result (one real run, 2026-12-03 03:10 UTC): kill-only pass

**b +21.1% over twelve months per unit of B (+5.66% per SD of 0.269), DK t +3.42, 9,691 rows
(predicted b > 0); rank 1 of 41 earlier-dose calendars, rank 1 of 41 IAAFT surrogates (gating);
S null: true t at percentile 99.0, P(|t| >= 2) 20.9%, 95% |t| 2.93: t +3.42 > 2.93. All four
conditions hold: PASS (kill-only), which licenses only R73.**

Nulls (t): shifted SD 1.04, 38% past |2|, median **+1.46**, 5/95% -0.62/+2.68, extremes -1.13 /
**+2.75 (k 33)**; IAAFT SD 1.57, 20%, median -0.31, 5/95% -2.66/+2.59, extremes -3.53/+3.30; S
SD 1.56, 21%, median -0.04, 5/95% -2.52/+2.57, extremes -5.47/+4.31.

| Cell (% over the horizon per unit of B) | b | t | Rows |
|---|---:|---:|---:|
| **Gate** | **+21.06** | **+3.42** | **9,691** |
| 1. Horizon 3 months (DK 6) | +6.01 | +2.65 | 9,691 |
| 2. Horizon 6 months (DK 9) | +11.88 | +3.09 | 9,691 |
| 3. One world series (equal-weight), NW 18 | +20.81 | +2.94 | 482 |
| 4. Dose window 6 months | +20.61 | +3.19 | 9,755 |
| 5. Mean 12-month change of u (b per pp) | +7.21 | +3.01 | 9,691 |
| 6. Fixed 12 economies | +20.69 | +3.28 | 9,670 |
| 7. Vintage 2025-11-30, L = m - 4 throughout | +17.44 | +2.61 | 9,775 |
| 8. Fixed-regime lag 3 months | +19.85 | +3.32 | 9,707 |
| 9. As-known rows only (m >= 2013-06) | +12.20 | +2.43 | 2,793 |
| 10a. m 1984-05 .. 2004-07 | +16.29 | +1.53 | 4,672 |
| 10b. m 2004-08 .. 2024-10 | +23.96 | +3.34 | 5,019 |
| 11. No controls | +21.91 | +3.34 | 9,691 |
| 12. No market dummies | +21.39 | +3.47 | 9,691 |
| 13. Plus the world 12-month excess | +20.88 | +3.38 | 9,691 |
| 14. Relative variant (own flag - B, relative outcome; another claim) | -0.23 | -0.23 | 7,577 |

corr(B(m), world 12-month excess at m) +0.02 (482 months): the dose does not move with past
prices, and the price controls change nothing (cells 11, 13).

Diagnostic block (DECISIONS 2026-12-02, descriptive): dropping Japan 1990-98 leaves t +3.39 and
the shifted median +1.46. t_k rises from +1.15 (k 13) to **+2.75 (k 33)** and falls to -1.13 (k
52), while rho_k is -0.12 to -0.18 over k 26-40: the shifted calendars that come near the true t
are not echoes of the dose (wrong-sign rho_k); the shifted null is a slow wave off-centre toward
the predicted sign, as W53's and W54's (gate-null-5: ordinary for slow panel doses). The true t
still ranks first, by 0.67.

## Step 4. Replication R73 (run once, 2026-12-03 03:10 UTC, as fixed on the card): fails. W73 dead.

**145 monthly rows (dose months 1971-05 .. 1983-05), 8-10 flags a month, acf1 +0.917; b +17.97,
NW t +0.97 (predicted b > 0), rank 11 of 41 IAAFT surrogates: fails t >= 2 and the rank.**
IAAFT null SD 1.15, 5% past |2|, 5/95% -1.49/+1.45. By the card the gate is killed, as W53 by
R53.

## Reading (no rule)

The gate has the largest t of any panel gate so far (W53: -2.71) and every shown cell but the
early half and the relative variant is past t +2.4, so the post-1984 association is robust to
the dose's construction (window, mean versus share, fixed set, vintage, lag), to the controls
and to the outcome form (a single world series: t +2.94). Three things limit what it means:

1. **It is the seen half.** W71 had already shown a lean in dose years 1984-2016 (t +3.53 on the
   annual JST data, shown, not gating); this gate re-measured those years with another source
   and frequency. The first half of this gate (1984-2004) is t +1.53, the second (2004-2024)
   +3.34: the lean is again concentrated in the later downturns (2008-09, the euro-area
   2011-13, 2020), each followed by a world equity recovery within a year.
2. **The DK t is oversized for this dose.** Under the S null 20.9% of draws are past |2| (the
   "badly" line of panel-dk-size-1), the S 95% is 2.93 and the IAAFT null is as wide (SD 1.57);
   the true t clears both, by about 0.5. The shifted null leans +1.46 toward the predicted side.
3. **The replication does not confirm.** On 1971-1983 the slope has the same sign and a similar
   size (+18.0 against +21.1 per unit of B) but t +0.97 and rank 11: 145 US-only monthly rows,
   two downturns, registered rates for six economies. R73 is weak evidence either way, but it was
   fixed as the test, and the gate is dead under the house rule. A pre-1984 world outcome of the
   same breadth does not exist in this repo's keyless data.

As for W38, W59 and W71, the countercyclical premium in a world unemployment dose is not
established; the post-1984 association is a described regularity of three or four episodes,
not a finding.

**Count after this run** (W73 and R73 counted under W38's mechanism, R73 counted as a gate as
R45 and R53 were; on `main` after W74): **127 mechanisms, 29 tested by a strategy, none passed;
71 gates, five kill-only passes (W32, W36, W45, W53, W73), each killed by its replication;
family bar p < 0.10 / 127 = 0.00079.** W72 (wide-44, counted under W22's mechanism, so
mechanisms stay 127) adds its row when it lands (72 gates).

Do not redo: the share (or the mean change) of OECD economies with a higher harmonised
unemployment rate than a year earlier, real-time vintages from 2013 and the 2013 vintage with a
3-4 month lag before, as a dose for the 21-market French panel's absolute USD excess (or the
equal-weight world series) at 3-12 months on 1984-2024; R73 (1971-1983, US outcome) is closed.

## Limits

- Pre-2013 doses come from the 2013 vintage with a fixed lag, not from the releases of the time
  (as-known only: t +2.43 on 2,793 rows; latest vintage: +2.61).
- The card said the placebo dose's input months are disjoint for k >= 13; that holds under the
  fixed lag (tested). In the as-known regime (2013-2024, lags 1-6) a placebo at k 13-17 can read
  the month that the true flag uses as its base month (L - 12): a shared input month, not a
  re-pairing with the outcome. The direction: the shared month is the true flag's base u(L - 12)
  and the placebo flag's end month, so it enters the two flags with opposite signs (a high value
  lowers the true flag and raises the placebo's). That pushes those placebo doses away from the
  true one, so it can only lower their t_k and slightly flatter the true rank. Only k 13-17, only
  the 2013-2024 rows; those t_k are +1.15 to +1.25 (rho_k +0.27 to +0.05), far below the true
  +3.42 and below the shifted maximum +2.75 (k 33), so the rank does not depend on them.
- One common dose: about 40 years and five world downturns; the 21 markets add little.
- R73: US outcome only, registered unemployment for six economies, latest vintage, 145 rows.

## Follow-ups (not run)

- WIDER: an out-of-sample read on months after 2025-10 only (the dose is monthly and keyless),
  carded now with W73's exact rule and a fixed horizon date, as a hold-out rather than a gate.
- DEEPER (methods): the size of the "rank 1 in both families plus above the S 95%" rule for a
  common (non-demeaned) world dose against a world outcome (S draws of B as the null dose, each
  scored by the full rule, including the shifted family): W73 is the first common-dose panel
  gate under #284, and the shifted null leaned +1.46.
