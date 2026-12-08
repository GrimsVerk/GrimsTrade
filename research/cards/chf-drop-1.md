# chf-drop-1 card: how much of the inflation family's wrong-side lean is one country? (descriptive, no gate)

Lane `chf-drop-1` (DEEPER), written 2026-12-02 (22:31 UTC), **before any number of this
lane was computed** (card pushed first). Follow-up 1 of w66-capital-1 (#296, open): that lane's
exact FWL attribution put **43% of W66's capital slope b_K on Switzerland** (CH -2.59 of -6.04,
nearly all of it in 2020-2025 return months and in the 3-month-rate part: the exit from negative
policy rates). **CH was flagged by #296 after its numbers were seen**, so this card does not
single it out: it drops every one of the seven countries in turn (a leave-one-country-out
table) and fixes the reading rule for all of them now.

Question: how much of the wrong-side lean of the inflation family on the 7-country bond panel,
**W63** (`inflation-memory`, DFA dose, b -1.97, DK t -0.70) and **W66** (`inflation-uncertainty`,
AR(4) residual-SD dose, b -6.24, DK t -1.59), comes from one country, in particular CH?

**Descriptive only: no gate id, no verdict change (W63 and W66 stay dead), no count change,
never a pass or a kill.** So there is no kill rule and no pass line; the reading rule below is
the only rule.

## Earlier work (searched `ideas.md`, `tries.md`, `gate-null.md`, records)

infl-memory-xc-1 (W63) and wide-39 (W66) show per-country single-series fits (local excess, own
dose, NW 18; CH t +1.73 and +2.92, both positive locally), a drop-Japan-1990-98 diagnostic (t
-0.64 and -1.30), and time cells (halves, without 2020-2023). w66-capital-1 (#296) gives the
exact FWL contribution of each country's rows to b_K, b_Kr, b_Ks for both doses. Nobody refitted
the panel without a country, nor reran the nulls (shifted calendars, IAAFT, shared-phase) on a
smaller panel. New here: the leave-one-country-out refit of both gates with their full null
families.

## Data, doses, rows (unchanged code paths)

`inflmemxc1.load()` (BIS CPI; publisher A 10-year yields and 3-month rates via the P8 vintage cache; no
new download). Own doses exactly as the gates built them: W63 `detrend(inflmemxc1.country_stats(
cpi, "dfa"))`, W66 `detrend(wide39.country_unc(cpi))`. `research/lib/wide39.py` and
`research/lib/inflmemxc1.py` are imported unchanged; a new module `research/lib/chfdrop1.py`
only loops over country sets and calls their functions.

## Cells (all fixed now)

Baseline first: the seven-country run must reproduce the published numbers (W63 b -1.966, t
-0.70, shifted rank 24, IAAFT rank 29; W66 b -6.236, t -1.59, ranks 40 and 36, shared-phase
percentile 7.0); if it does not, stop and report.

For each dose (W63, W66) and each dropped country X in CA, CH, DE, GB, JP, NO, SE:

1. **Primary: the panel without X (six countries).** Markets = the seven minus X. Dose
   `inflmemxc1.demean(own, markets)`, outcome `inflmemxc1.relative(ex, markets)` (own minus the
   other five's mean), rows `inflmemxc1.rows_for(rel, dose, 1991-01, 2024-07)`, fit
   `inflmemxc1.fit` (c12, c36, country dummies, DK 18 lags). Shown: b, DK t, rows; shifted
   calendars k = 25..103 step 2 (rank of t, 1 = highest of 41, and the family's median and
   5/95%); IAAFT, 40 surrogates per country (`hhcredit1.surrogates`, the gate's own seed: W63
   6363, W66 6666; rank of t and median; with fewer markets the generator's stream per country
   changes, so these are new draws); **shared-phase S null** (`wide39.to_grid`, `shared_phase`,
   `grid_dose`, 1,000 draws; seed 6668 for W66 as wide-39, 6870 for W63 as #296's dose A):
   percentile of the true t, P(|t| >= 2), mean t; pooled lag-1 acf of the dose.
2. **Secondary: X's rows dropped, seven-country benchmark kept.** The gate's own dose and
   relative outcome, fit on the gate rows minus X's rows: b, DK t, rows, shifted rank. Also the
   exact FWL contribution of X's rows to the full-panel b_y (dose residualised on c12, c36 and
   dummies over all gate rows; contributions sum to b_y, checked), as #296 did for b_K.
3. For CH only (the flagged country), also: without CH **and** without rows 2020-01..2023-12
   (`rows_for(.., drop=PANDEMIC)`), b and t, to see whether what is left is the
   episode of the other countries.

## Reading rule (fixed now; on the primary t, per dose)

With t_full the seven-country t (negative for both doses), a drop of X **"moves the lean
half-way"** if t_without_X >= t_full / 2 (that is, t moves at least half-way to 0 or past it;
W63: t >= -0.35; W66: t >= -0.795).

- **"CH carries the lean"** if dropping CH moves it half-way and no other single drop does.
- **"Shared"** if dropping CH and at least one other country each move it half-way (name them).
- **"Another country carries it"** if one or more other drops do and CH does not (name them).
- **"No single country carries it"** if no drop does.

**"The family's lean is Switzerland's"** if the reading is "CH carries the lean" for both W63
and W66. The secondary cells, the nulls and the CH-without-2020-2023 cell are shown, not read
by the rule. No reading changes W63's or W66's verdict (both dead) or any count.

## Guess (before any number)

W66: CH's FWL share of b_y is near 40% (b_K's 43%); dropping it moves t to about -1.0, short of
half-way (55%); W66 reading "CH carries the lean" 30%, "no single country" 45%. W63 (t -0.70,
small): at least one drop moves it half-way (70%), and more than one does (50%); W63 reading
"CH carries the lean" 20%. Family "Switzerland's" 10%. The shared-phase percentile of W66
without CH rises above 15 (50%).

## Count

No gate. Counts stay as on `main` (126 mechanisms, 29 tested by a strategy, none passed). One
or two `tries.md` note rows.
