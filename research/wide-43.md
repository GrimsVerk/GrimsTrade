# Wide 43: W71 `contraction-prevalence` (share of economies with rising unemployment as a world bad-times dose) fails

Research run wide-43, 2026-12-02 (WIDER lane, from about 23:00 UTC). Branch `wide-43` (from
`main` 6e165ee), PR #304 into `main`. Research only: fake money, cached keyless data (JST R6,
new downloads 0 bytes), no change to the gym, the daily runner or the live strategies.

Task (run lead): card and gate wide-35's unpicked candidate K4 `contraction-prevalence`
(next-steps item 16(e)). Gate id **W71**: W70 is reserved for lane zc-curve-1 (#303, open);
W70 was still unused on `main` when this PR was opened and written, and this lane keeps W71.

Card [`cards/wide-43.md`](cards/wide-43.md) pushed before any value of the dose or the outcome
(39737c1, committed 23:08:16 UTC; before it only the presence of `unemp` and `eq_tr` by country was read:
first and last year, missing years). Code `research/lib/wide43.py` and seven offline tests
`tests/test_wide43.py` pushed before the first run (0a0bb2f, committed 23:10:28 UTC, pushed by 23:10:38). Result:
[`results/contraction-prevalence.md`](results/contraction-prevalence.md).

## Step 1. Design choices on the card (before any number)

- **Post-1950 gate.** JST `unemp` before 1913 covers at most 8-9 countries (5 before 1895),
  mostly union-based reconstructions; a pre-war gate would rest on about 21 rows. By the brief's
  fallback the gate is dose years 1951-2016 (16 countries with `unemp` by 1950: AUS, BEL, CAN,
  CHE, DEU, DNK, ESP, FIN, FRA, GBR, ITA, JPN, NLD, NOR, SWE, USA); the pre-war years 1905-1934
  are the replication R71, fixed on the card, run only on a pass.
- **Dose:** B(t) = share of the 16 whose unemployment rate rose (strictly) from t-1 to t,
  unbridged, at least 8 flags; used from mid t+1, outcome the mean JST world equity-over-bill log
  return over t+2..t+4; controls Y(t+1), Y(t), world GDP growth of t (W68 / W69's design);
  Newey-West 3 lags. Predicted b > 0.
- **Placebos:** ordinary earlier-dose calendars B(t - k), k = 3..42 (B exists from 1905), gating.
  Clean offsets: placebo k pairs a dose year s with outcome years s+k+2..s+k+4, which for k >= 3
  start after its own real window (s+2..s+4) ends; k = 1, 2 are excluded for that reason (a test
  checks this for every k and gate year). IAAFT surrogates of B over 1951-2016 gate only if acf1
  >= 0.8; phase surrogates shown.
- **Count (decided on the card):** counted under **W38's mechanism** (the countercyclical premium:
  bad times raise required equity returns), a third dose after W38 and W59. Not W51 / W68 (a
  credit stock with a crash sign), not W61 (persistence of one country's claims shocks), not W62
  (phase synchronisation). gate-null.md holds no other unemployment or recession dose except W35
  (sunspots) and W61 (persistence of US initial claims, its own mechanism). The card's phrase that
  widespread bad times "cannot be diversified across countries" borrows W62's diversification
  argument; the channel tested is W38's countercyclical premium, and the count is the same either
  way (W71 is not a new mechanism under either reading). Re-scored 4 (wide-35 gave 5; Power 0 for 66 overlapping rows and about six
  world recessions). The panel convention of #284 does not apply (single world series, NW t).

## Step 2. Dry run (2026-12-02 23:10:43 UTC; counts, screen, acf, echoes, regime and era lines; no b or t)

- 66 gate rows (dose years 1951-2016), 16 countries with a flag in every gate year; B defined
  without a gap from 1905; bridged years 0; every shifted placebo keeps 66 rows.
- B on 1951-2016: mean 0.464, SD 0.266, **lag-1 acf 0.38 (< 0.8): the shifted calendars gate
  alone; IAAFT is shown.** |end - start| / SD 0.23.
- Echo rho_k = corr(B(t), B(t-k)): inside -0.34 (k 24) .. +0.21 (k 26); no placebo is a near copy
  of the dose.
- Smoothing screen (first differences of unbridged `unemp`): 10 of 16 are `smoothed` in 1950-1984
  or 1985-2020 (BEL, DEU, ESP, FIN, FRA, GBR, ITA, JPN, NLD, SWE; mostly flags 1a/1c/3a: positive
  acf of annual changes, expected for unemployment, whose changes persist through a recession);
  CHE, FIN, GBR, JPN, SWE, USA are `stale` in 1950-1984 (repeated values in the low-unemployment
  1950s-60s, which also give flag 0 in those years). Shown cell 9 drops the ten (six left). Table
  in the result file.
- Regime line (`gatenull6.dry_run_line`, cut 2009): **n/a** (56 rows before, 10 from it).
- **Era line (descriptive, from annual-size-1's warning, #302; cut 1974, 12 rows a side): no
  flag.** Dose +0.26 SD from 1974, outcome +0.02 SD (r_break +0.001); era means: rows with first
  outcome year before 1974 21 (B 0.417, y +0.0456), from 1974 45 (B 0.486, y +0.0475). A
  change-based dose has no era step to speak of, and the outcome's era means are equal, so the
  annual-size-1 false-pass mechanism (a dose step matching an outcome era shift) does not operate
  here.

## Step 3. Result (one real run, 2026-12-02 23:10:50 UTC): fails. Dead; R71 not run.

**b +0.106 log points a year per unit of B (+2.83% a year per SD of 0.266), NW t +1.58, 66 rows
(predicted b > 0); rank of t 4 of 41 earlier-dose calendars (gating). Fails t >= 2 and the
rank.** Shown: rank 4 of 41 IAAFT surrogates (acf rule: shown), 11 of 41 phase surrogates.
Kill-only, so the fail closes the idea in this design. R71 (1905-1934) not run; no b or t on
those dose years was computed.

| Cell (log points a year per unit of B) | b | t | Rows |
|---|---:|---:|---:|
| **Gate** | **+0.106** | **+1.58** | **66** |
| 1. With the mean `eq_dp` of t+1 | +0.082 | +1.23 | 66 |
| 2. No controls | +0.093 | +1.96 | 66 |
| 3. One-year outcome Y(t+2) (NW 2) | +0.132 | +1.09 | 66 |
| 4. One-year outcome Y(t+1), controls Y(t), Y(t-1), gbar(t) (NW 2; 1-2 months of look-ahead in the dose and in gbar(t)) | +0.186 | +1.69 | 66 |
| 5. Dose: cross-country mean change of `unemp` (pp; b per pp) | +0.057 | +1.75 | 66 |
| 6. Dose: all 18 countries (PRT, IRL join) | +0.111 | +1.64 | 66 |
| 7. Without the gbar control | +0.112 | +2.08 | 66 |
| 8a. Dose years 1951-1983 | -0.077 | -0.96 | 33 |
| 8b. Dose years 1984-2016 | +0.241 | +3.53 | 33 |
| 9. Without the ten post-1950 screen-smoothed countries (6 left) | +0.070 | +1.13 | 66 |

Nulls (t): shifted SD 1.07, 8% past |2|, median -0.01, 5/95% -1.66/+1.62, extremes -2.65 (k 41) /
+2.75 (k 19); IAAFT SD 1.14, 2%, median +0.42, 5/95% -1.70/+1.82; phase SD 1.71, 28%, 5/95%
-2.27/+3.03. Channel check (dose years 1951-2016): corr(B(t), world GDP growth of t) **-0.53**
(the first link holds: rising-unemployment breadth goes with low world growth).

**Code fix to a shown cell after the run (disclosed).** The first real run printed cell 4 as b
+0.000, t +3.94: the code reused the gate's controls, which include Y(t+1), the cell's own
outcome (a regression of Y(t+1) on itself). The fix (committed with the result, 8a75074) moves the controls one year back (Y(t), Y(t-1), gbar(t)); the card named the cell but
not its controls. The script was re-run once; the gate line and every other number are identical
(deterministic). The cell decides nothing.

**Reading (no rule).** The sign is the predicted one and every cell but the early half is
positive, but the gate is small (+2.8% a year per SD of breadth over three years) and its t
(+1.58) is short of 2; three of 40 earlier-dose calendars beat it, in a centred, ordinary null
(SD 1.07). Two shown cells (not gating; not a lead) cross 2 (no gbar control +2.08; dose years 1984-2016 +3.53) and the
early half is negative (-0.96): the lean is a post-1984 one, where the 1990-93, 2001-03 and
2008-09 world recessions were each followed by multi-year equity recoveries; with about three
episodes in that half it is not a finding. Dropping world GDP growth raises t (the two doses share
the bad-times variance, corr -0.53), so the prevalence adds little beyond mean growth; the mean
change of unemployment (cell 5, t +1.75) does about as well as the prevalence count, so the
epidemiological form adds nothing over the mean. The rebound year t+1 (cell 4, with 1-2 months of
look-ahead in the dose and in gbar(t)) is not stronger than the gate. The dividend-price ratio absorbs part (t +1.23). As
for W38 (dead at the real-time lag), the countercyclical premium does not show in a real-time
world unemployment dose at the convention's power.

**Count after this run** (W71 counted under W38's mechanism; on `main` after W69, #300): **127
mechanisms, 29 tested by a strategy, none passed; 67 gates, four kill-only passes (W32, W36,
W45, W53), each killed by its replication; family bar p < 0.10 / 127 = 0.00079.** W67 is unused;
W70 (zc-curve-1, #303, counted under W24's mechanism) is in review; when it lands after W71 the
count reads 127 mechanisms, 29 tested by a strategy, none passed; 68 gates.

Do not redo: the share of JST economies whose unemployment rate rose (or its cross-country mean
change), as a world equity-over-bill dose at one- to three-year horizons on 1951-2016, with other
country sets or the gbar control dropped. R71 is closed: on a failed kill-only gate it would be a
post hoc look. Any pre-war version is a new card counted under W38, disclosing W71's numbers.

## Limits

- JST `unemp` is today's revised series (and pre-war union-based reconstructions), not
  vintages; "as-known" means a one-year publication lag. Definitional breaks (e.g. DEU 1991) move
  a level but rarely the sign of a one-year change.
- 66 overlapping annual rows (about 22 independent), about six world recessions: kill-only.
- The earlier-dose placebos for k >= about 10 use doses from 1909-1948 (fewer countries in some
  years, the wars, the 1930s); their null is still centred and of ordinary width.
- Ten of the 16 series are screen-flagged smoothed in a post-war period (persistent annual
  changes); without them the slope falls (t +1.13).
- Equal-weight world returns over a changing market set (16 equity markets post-war).

## Follow-ups (not run)

- WIDER: the same prevalence idea on a monthly, real-time panel (publisher A harmonised unemployment
  from the 1960s-1980s, keyless, with ALFRED vintages where they exist) against the 21-market
  French equity panel at 3-12 months, so the trough-to-rebound window the annual lag skips is
  inside the test; carded after W71 (Unseen 0, Not killed 0), counted under W38, panel convention
  of #284 applying.
- DEEPER (methods): W71's lean sits in 1984-2016 (t +3.53) after three world recessions; a size
  study of "one half of an annual post-war gate crosses 2 while the other is negative" under the
  gate's own earlier-dose and IAAFT nulls, to say how often a carded half-sample cell looks like
  this by chance (descriptive, no rule change).
