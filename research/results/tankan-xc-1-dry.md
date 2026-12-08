# tankan-xc-1 dry run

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
