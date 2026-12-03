# spread-unseen-1 real run (W79 `term-spread-unseen`)

## US: fails

b +3.415% over twelve months per pp of spread (+3.201% per SD of 0.937 pp), NW t +1.70, 457 rows; rank 1 of 41 shifted, 7 of 41 IAAFT (gating, acf1 0.917).

Shifted t: median -0.46, SD 0.61, share > +2 0.00, share |t| >= 2 0.00. IAAFT t: median -0.04, SD 1.22, share > +2 0.07.

Shifted t by k: 25:-0.82, 27:-1.17, 29:-1.29, 31:-1.65, 33:-1.97, 35:-1.89, 37:-1.53, 39:-1.34, 41:-1.33, 43:-1.36, 45:-1.32, 47:-1.18, 49:-1.08, 51:-0.92, 53:-0.66, 55:-0.42, 57:-0.16, 59:-0.16, 61:-0.07, 63:-0.11, 65:-0.12, 67:-0.10, 69:-0.21, 71:-0.30, 73:-0.54, 75:-0.61, 77:-0.55, 79:-0.56, 81:-0.51, 83:-0.29, 85:-0.09, 87:-0.12, 89:-0.33, 91:-0.31, 93:-0.17, 95:-0.08, 97:-0.01, 99:+0.10, 101:+0.19, 103:+0.27

W79 US regime check: n/a (457 rows before 2009-01-01, 0 from it; needs 24 a side).

## JP: passes

b +3.457% over twelve months per pp of spread (+2.546% per SD of 0.737 pp), NW t +3.16, 458 rows; rank 1 of 41 shifted, 1 of 41 IAAFT (gating, acf1 0.976).

Shifted t: median +0.44, SD 0.52, share > +2 0.00, share |t| >= 2 0.00. IAAFT t: median +0.20, SD 1.67, share > +2 0.20.

Shifted t by k: 25:+1.04, 27:+1.26, 29:+1.35, 31:+1.22, 33:+1.14, 35:+1.15, 37:+1.05, 39:+0.86, 41:+0.74, 43:+0.79, 45:+0.91, 47:+0.92, 49:+0.77, 51:+0.73, 53:+0.62, 55:+0.46, 57:+0.30, 59:+0.18, 61:+0.11, 63:-0.03, 65:-0.14, 67:-0.18, 69:-0.20, 71:-0.26, 73:-0.34, 75:-0.38, 77:-0.23, 79:-0.19, 81:-0.25, 83:-0.19, 85:-0.06, 87:+0.11, 89:+0.09, 91:+0.12, 93:+0.26, 95:+0.42, 97:+0.55, 99:+0.59, 101:+0.62, 103:+0.61

W79 JP regime check: dose post-2008 shift -1.02 SD, outcome -0.45 SD, r_break +0.110; favours b > 0, predicted b > 0: FLAG (easy side).

## W79: fails (US fail, JP pass)

| Cell (% over twelve months per pp of spread) | b | t | rows |
|---|---:|---:|---:|
| **US gate** | +3.415 | **+1.70** | 457 |
| US 1. Outcome m+1 .. m+12 | +3.526 | +1.85 | 457 |
| US 2. Dose y5 - y1 | +5.818 | +2.39 | 457 |
| US 3a. Rows to 1970-12 | -0.359 | -0.22 | 228 |
| US 3b. Rows from 1971-01 | +4.076 | +1.73 | 229 |
| US 4. + c12 | +5.246 | +2.89 | 457 |
| US 5. One month (m+2), NW 3 | +0.214 | +0.85 | 457 |
| US 8. Excess over the 1-year zero (JP's cash) | +3.314 | +1.66 | 457 |
| US 9. rho_k of S | k 25: -0.02, k 49: -0.22, k 73: -0.16, k 97: -0.01 | | |
| **JP gate** | +3.457 | **+3.16** | 458 |
| JP 1. Outcome m+1 .. m+12 | +3.701 | +3.41 | 458 |
| JP 2. Dose y5 - y1 | +5.909 | +4.29 | 458 |
| JP 3a. Rows to 2004-12 | +3.394 | +1.64 | 222 |
| JP 3b. Rows from 2005-01 | +2.393 | +2.05 | 236 |
| JP 4. + c12 | +4.135 | +3.43 | 446 |
| JP 5. One month (m+2), NW 3 | +0.473 | +2.85 | 458 |
| JP 6. Without rows 1986-07 .. 1990-12 | +3.355 | +4.07 | 404 |
| JP 9. rho_k of S | k 25: +0.47, k 49: +0.18, k 73: -0.03, k 97: +0.12 | | |
| 7. Two-country stack (country dummy, NW 18 on month sums) | +3.431 | +2.62 | 915 |
