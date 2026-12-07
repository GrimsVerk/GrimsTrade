# R64 (reversal-3rd-1): skip-year country reversal on eight emerging markets, results

Run 2026-12-07 10:14 UTC, `research/lib/reversal3rd1.py`, card `research/cards/reversal-3rd-1.md`. Yahoo index closes (insure-2's cache) and BIS CPI / FX. Statistics only.

Return years read 1997-2024; rows 175 market-years, 22 outcome years (2003-2024), 8 markets (BR, ID, IL, IN, KR, MX, MY, TW). Dose SD 0.284 log points; outcome SD within year 0.147.

Data checks: BR: jump 1999-01-15 +0.288; BR: hyperinflation drop 1994; ID: hyperinflation drop 1998; MX: hyperinflation drop 1995

## Gate (USD price returns, dose s-5..s-2)

- b -0.039, DK t -0.96: condition 1 not met
- permutation percentile of t 46.6% (null 5th percentile -2.86): condition 2 not met
- book mean -0.0053, Sharpe -0.03, z -0.25 (bootstrap SE 0.0211): condition 3 not met
- **FAIL (skip-year lead closed)**

## Cells

| Cell | rows | markets | b | t | perm. pct of t | book mean | book Sharpe | z |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Gate: USD, s-5..s-2** | 175 | 8 | -0.039 | -0.96 | 46.6% | -0.0053 | -0.03 | -0.25 |
| Local real (CPI), s-5..s-2 | 153 | 7 | -0.049 | -1.30 | - | -0.0115 | -0.15 | -0.75 |
| Local nominal, s-5..s-2 | 175 | 8 | +0.026 | +0.63 | - | -0.0619 | -0.59 | -2.51 |
| W64's gate dose s-4..s-1 (USD) | 183 | 8 | -0.023 | -0.49 | 65.0% | +0.0013 | +0.01 | +0.05 |
| No market dummies | 175 | 8 | -0.016 | -0.40 | 48.4% | -0.0053 | -0.03 | -0.25 |
| Without Malaysia | 153 | 7 | -0.027 | -0.54 | - | -0.0133 | -0.08 | -0.52 |
| Outcome years 2003-2012 | 79 | 8 | -0.156 | -3.41 | 8.3% | -0.0097 | -0.05 | -0.26 |
| Outcome years 2013-2024 | 96 | 8 | -0.117 | -1.92 | 27.4% | -0.0016 | -0.01 | -0.07 |

Fama-MacBeth: mean yearly slope -0.007, NW 2 t -0.16.

Null (1,000 calendar-year permutations, seed 3764): mean b -0.035, mean t -0.89, SD 1.17, 5th percentile -2.86, share t <= -2 16.3%; real b at percentile 46.3; book mean at percentile 39.1; median rows per draw 169.

Book: 22 years, mean -0.0053, SD 0.1574, worst year 2024 (-0.318), positive in 45% of years, turnover 0.42. Yearly: 2003:+0.189 2004:-0.135 2005:-0.095 2006:-0.036 2007:-0.225 2008:+0.297 2009:-0.270 2010:+0.060 2011:-0.065 2012:+0.183 2013:+0.100 2014:+0.000 2015:-0.111 2016:+0.209 2017:-0.038 2018:-0.027 2019:-0.066 2020:+0.053 2021:+0.033 2022:+0.161 2023:-0.017 2024:-0.318
