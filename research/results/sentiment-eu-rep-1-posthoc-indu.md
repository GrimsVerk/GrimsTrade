# sentiment-eu-rep-1: POST HOC industry-confidence cell (not gating)

Code: `research/lib/sentimenteurep1.py posthoc-indu`. Statistics only.

## POST HOC shown cell (not carded, not gating, no verdict): EC industry confidence as the dose

Added after the one real run at the lead's request (sibling gate W117, ec-industry-1, passed
kill-only on W114's 11 countries). R114's card was already pushed and is unchanged; this cell
decides nothing.

Rows 2873, countries 16; b -0.450 % a month per SD, DK t -2.02; rank of t 15 of 41 (calendar median -0.80); joint null percentile 15.9% (5% quantile -3.27, 95% |t| 3.95); Regime-step check (rule (b), DECISIONS.md 2026-12-08): monthly rows, 12-month outcome, 228 rows (36 before / 192 from 2009-01-01), dose acf1 0.924: in scope; STEP yes (Delta_x -1.13 SD, dose break 2008-12-01, -1 months from the cut, window +-24); FLAG yes (Delta_y +0.52 SD, favours b < 0, predicted b < 0); verdict: (b) does not act.
Would-be conditions under W114's rule (for reading only): 1 True; 2 True; 3 False; 4 False; 5 True.

| Cell | b per SD | b per 2 SD | DK t | rows |
|---|---:|---:|---:|---:|
| industry, k = 1 | -0.42 | -0.84 | -1.47 | 3075 |
| industry, k = 6 | -0.51 | -1.03 | -1.96 | 2981 |
| industry, k = 24 | -0.29 | -0.58 | -2.00 | 2669 |
| industry, no controls, all 18 | -0.58 | -1.15 | -2.35 | 3923 |

Countries with b < 0 (each alone, >= 36 rows): 13 of 16.
