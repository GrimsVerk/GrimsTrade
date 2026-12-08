# tankan-xc-1 results

Code `research/lib/tankanxc1.py`. Statistics only. Source: Bank of Japan (BOJ Time-Series Data Search API: "This service uses the API provided by the "Bank of Japan Time-Series Data Search." The Bank of Japan does not guarantee the content of the service."); Ministry of Finance JGB yields; Ken French's international country files.
## Dry run (diagnostics only; no fit, no dose-outcome number)

Data file sha256 matches tankan-api-1's manifest: True.
DI surveys 1974 Q2 .. 2026 Q3 (210); trailing dose from 1979 Q2 (190 surveys).
Surveys dated by the archive: 91; by the conservative rule: 119 (of which from 2004 Q1 on: 0).
Gate rows (k = 12): 527, dose months 1981-02 .. 2024-12; surveys behind them 177 (1980 Q4 .. 2024 Q4); non-overlapping 12-month windows 43.9.
Rows whose trailing window crosses the 2004 break: 120; rows on old-basis surveys 278, new-basis 249.
Dose acf1: quarterly 0.934, monthly (held, gate rows) 0.978; n_eff of the quarterly dose 24.2 surveys (of 177).
Calendar rows (all 40 shifts exist): 443.
corr(z dose, z control) on gate rows: dp -0.07, term -0.41, str +0.25

Rule (b) (sq_both unknown in the dry run): Regime-step check (rule (b), DECISIONS.md 2026-12-08): monthly rows, 12-month outcome, 527 rows (335 before / 192 from 2009-01-01), dose acf1 0.978: in scope; STEP no (Delta_x -0.11 SD, dose break 1992-01-01, -204 months from the cut, window +-24); FLAG no (Delta_y +0.31 SD, favours b < 0, predicted b < 0); verdict: (b) does not act.

## The run

Primary (k = 12, three controls, constant, NW 12 lags): **b -0.325 % a month per SD (2-SD units -0.650), t -1.30, 527 rows** (dose months 1981-02 .. 2024-12).
Earlier-dose calendars s = 25..103 (40) on the calendar rows (443 rows from 1988-02): true t there -0.91 (b -0.269); rank 19 of 41 (most negative = 1); calendars median -0.72, 5% -1.78, 95% +2.63.
Phase-surrogate null (1,000, seed 8112): percentile of t 19.2%; 5% quantile -2.62; 95% abs t 3.10; SD 1.56; P(abs t >= 2) 0.197.
Rule (b): Regime-step check (rule (b), DECISIONS.md 2026-12-08): monthly rows, 12-month outcome, 527 rows (335 before / 192 from 2009-01-01), dose acf1 0.978: in scope; STEP no (Delta_x -0.11 SD, dose break 1992-01-01, -204 months from the cut, window +-24); FLAG no (Delta_y +0.31 SD, favours b < 0, predicted b < 0); verdict: (b) does not act.

| Condition | Met |
|---|---|
| 1. b < 0 | yes |
| 2. NW t <= -2 | no |
| 3. calendar rank <= 2 of 41 | no |
| 4. phase null 5% and 95% abs | no |
| 5. rule (b) does not kill | yes |

**TK1: FAIL.**

## Shown cells (never gating)

| Cell | b per SD | b per 2 SD | t | rows |
|---|---:|---:|---:|---:|
| k = 1 (NW 2 lags) | -0.324 | -0.647 | -1.19 | 538 |
| k = 6 (NW 6 lags) | -0.432 | -0.864 | -1.83 | 533 |
| k = 24 (NW 24 lags) | -0.161 | -0.323 | -0.80 | 515 |
| No controls | -0.352 | -0.705 | -1.63 | 527 |
| Dividend yield only | -0.325 | -0.649 | -1.57 | 527 |
| W117's exact analogue: DI level | -0.344 | -0.688 | -1.51 | 557 |
| Old basis (surveys to 2003 Q4), trailing dose | -0.439 | -0.878 | -1.43 | 278 |
| New basis (surveys from 2004 Q1), trailing dose | +0.017 | +0.034 | +0.06 | 249 |
| Old basis, level dose (own constant) | -0.489 | -0.979 | -1.61 | 308 |
| New basis, level dose (own constant) | -0.014 | -0.027 | -0.05 | 249 |
| Without dose months 1986-01..1991-12 | -0.260 | -0.520 | -1.04 | 455 |
| Without 2008-01..2009-12 | -0.329 | -0.658 | -1.35 | 503 |
| Without 2020-01..2021-12 | -0.327 | -0.655 | -1.23 | 503 |
| Dollar returns | -0.665 | -1.330 | -2.63 | 527 |
| F2: past 12-month and 1-month return added | -0.336 | -0.672 | -1.34 | 527 |
| W117's years: rows 2006-01..2024-12 | -0.220 | -0.441 | -1.07 | 228 |
