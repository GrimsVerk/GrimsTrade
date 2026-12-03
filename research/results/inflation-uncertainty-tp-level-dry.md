# W74 `inflation-uncertainty-tp-level`: run output

Lane affine-tp-1, card `research/cards/affine-tp-1.md`; produced by `research/lib/affinetp1.py` (dry run). Statistics only.

## Honesty checks H1-H4 (card; any failure: no gate)

| Country | months fitted | RMSE 2y / 5y / 10y (pp) | max abs eig Phi | short-rate R^2 on X | TP10 mean / SD (pp) |
|---|---|---|---:|---:|---|
| CA | 1986-01 .. 2025-09 (477; 0 outside the run) | 0.045 / 0.033 / 0.046 | 0.9915 | 0.998 | +1.69 / 1.28 |
| CH | 1988-01 .. 2025-07 (451; 0 outside the run) | 0.056 / 0.015 / 0.005 | 0.9937 | 0.988 | +1.11 / 1.06 |
| GB | 1985-01 .. 2025-09 (489; 0 outside the run) | 0.066 / 0.034 / 0.011 | 0.9908 | 0.999 | +1.24 / 1.24 |
| US | 1985-01 .. 2025-09 (489; 0 outside the run) | 0.015 / 0.008 / 0.007 | 0.9838 | 0.992 | +2.02 / 1.55 |

H2 (US vs published ACMTP10, levels): corr 0.972, mean difference (ours - ACM) +0.72 pp, 489 months; 12-month changes corr 0.942 (477 months).
H3 (NS-rule 1-month rate vs BoE's published 1-month, GB): RMSE 0.301 pp, mean -0.021, 190 months. Shown: NS rule vs US Svensson 1m RMSE 0.337; vs CH Svensson 1m 0.506; NS rule at 3m vs BoC 3m RMSE 0.215 pp.
H1 bar 0.2 pp, H2 bar 0.8, H3 bar 0.5 pp, H4 eig < 1: **all hold: True**.

## Dry run (counts; no dose-outcome number)

Gate rows 1636: CA 415 (1991-01 .. 2025-07), CH 391 (1992-11 .. 2025-05), GB 415 (1991-01 .. 2025-07), US 415 (1991-01 .. 2025-07).
Pooled within-country lag-1 acf of D on the gate rows 0.980: IAAFT gates: True. D SD 0.086. Outcome SD 0.622 pp.
Clean shifts (k = 61 .. 139): True.
