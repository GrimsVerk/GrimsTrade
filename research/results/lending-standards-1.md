# lending-standards-1 gate `W115` `lending-standards` (statistics only)

Rows: 243 (141 US, 102 Japan).
**Gate:** b -1.021 (% next-quarter excess return per country-SD of net tightening), DK t -1.31; joint earlier-dose calendar rank 2 of 41 (most negative = 1; placebo t median +0.32, min -1.43, max +2.25); joint block bootstrap one-sided p 0.113 (t* 5% quantile -1.82). SQ conditions not all hold; rule (b) kills: none. **Verdict: FAIL.**

Per-country lines (#272 regime, #360 pre-window, rule (b)):
- US: W115 US regime check: dose post-2008 shift -0.10 SD, outcome +0.24 SD, r_break -0.006; favours b < 0, predicted b < 0: no flag. Pre-window check (descriptive): dose gap n/a (0 dose values in the 47 periods before the window); shifted median t +0.33, window-rotation median t +nan (0 rotations); shifted median against the side the regime shifts favour. Regime-step check (rule (b), DECISIONS.md 2026-12-08): monthly rows, 3-month outcome, 141 rows (74 before / 67 from 2009-01-01), dose acf1 0.859: out of scope (dose acf1 0.859 < 0.9); STEP no (Delta_x -0.10 SD, dose break 2020-02-03, +133 months from the cut, window +-24); FLAG no (Delta_y +0.24 SD, favours b < 0, predicted b < 0); verdict: out of scope.
- Japan: W115 Japan regime check: dose post-2008 shift +0.63 SD, outcome +0.31 SD, r_break +0.044; favours b > 0, predicted b < 0: no flag. Pre-window check (descriptive): dose gap n/a (0 dose values in the 47 periods before the window); shifted median t +0.19, window-rotation median t +nan (0 rotations); shifted median on the side the regime shifts favour. Regime-step check (rule (b), DECISIONS.md 2026-12-08): monthly rows, 3-month outcome, 102 rows (35 before / 67 from 2009-01-01), dose acf1 0.737: out of scope (dose acf1 0.737 < 0.9); STEP no (Delta_x +0.63 SD, dose break 2015-01-22, +72 months from the cut, window +-24); FLAG no (Delta_y +0.31 SD, favours b > 0, predicted b < 0); verdict: out of scope.

## Shown cells (not gating)
1. US alone: b -1.525 per SD, t -1.09, n 141, calendar rank 3 of 41
1. Japan alone: b -0.568 per SD, t -0.58, n 102, calendar rank 5 of 41
2. US from the January 1997 survey: b -1.584 per SD, t -0.92, n 114, calendar rank 6 of 41
3. US 2012 Q1 on: b +1.613 per SD, t +0.86, n 54 (calendar ranks not computed: 54 rows)
4. Pooled, no controls: b -0.525 per SD, t -0.67, n 243, calendar rank 6 of 41
5. US with French Mkt-RF (outcome and c12; rv from JKP daily): b -1.240 per SD, t -1.13, n 141, calendar rank 4 of 41
6. Pooled without crisis windows (2008-09..2009-06, 2020-02..2020-06): b -0.808 per SD, t -1.26, n 230, calendar rank 1 of 41
7. US small firms + Japan large: b -1.064 per SD, t -1.23, n 243, calendar rank 2 of 41
7. US large + Japan medium-sized: b -0.861 per SD, t -1.11, n 243, calendar rank 5 of 41
7. US large + Japan small: b -0.947 per SD, t -1.25, n 243, calendar rank 3 of 41
8. Horizon 12 months, DK 4 lags: b -0.789 per SD, t -0.56, n 237, calendar rank 11 of 41

Checks: {"fed_pages": 123, "fed_rules": {"update": 68, "due+60": 1, "quarter": 54}, "fed_quarters_dated": 120, "fed_late_vs_rule": 0, "us_q1997_undated": 0, "boj_rounds": 107, "boj_list": 107, "boj_quarter_match": 107, "us_rounds": 147}
