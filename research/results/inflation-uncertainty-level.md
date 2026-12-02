# wide-40: Wright's level claim on W66's panel, descriptive output (no gate)

Lane wide-40, card `research/cards/wide-40.md`; produced by `research/lib/wide40.py` (the one run). Statistics only, no levels.

## Descriptive cells (card: no gate; never a pass or kill)

W66 gate rows 2461; rows with S 2461, with C 2461, with K 2461, with dS 2461. D SD 0.077, L SD 0.189; pooled acf1 of S on the rows 0.927.

| Cell | dose | b | DK t | rows | shifted rank (1 = highest of 41) | shifted median t | shared-phase percentile | P(abs t >= 2) | 95% abs t |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A1 relative spread S at entry (% a year), dummies only | D | -0.408 | -0.57 | 2461 | 24 | -0.04 | 29.3 | 8.9% | 2.31 |
| A2 relative spread S at entry (% a year), dummies only | L | -0.355 | -1.34 | 2461 | 36 | -0.05 | 13.2 | 10.6% | 2.45 |
| B y (W66 outcome), m+3..m+14, gate spec | D | -6.236 | -1.59 | 2461 | 40 | +0.18 | 7.1 | 7.0% | 2.11 |
| B C relative carry, m+3..m+14, gate spec | D | -0.201 | -0.34 | 2461 | 24 | -0.01 | 37.2 | 11.9% | 2.59 |
| B K relative capital, m+3..m+14, gate spec | D | -6.035 | -1.57 | 2461 | 36 | +0.34 | 9.4 | 8.5% | 2.27 |
| B y (W66 outcome), m+3..m+14, gate spec | L | -0.712 | -0.40 | 2461 | 41 | +0.99 | 31.4 | 6.2% | 2.07 |
| B C relative carry, m+3..m+14, gate spec | L | -0.278 | -0.94 | 2461 | 31 | -0.41 | 24.4 | 15.8% | 2.67 |
| B K relative capital, m+3..m+14, gate spec | L | -0.434 | -0.23 | 2461 | 41 | +1.07 | 37.4 | 9.5% | 2.23 |
| C dS = S(m+14) - S(m+2), gate spec | D | +0.331 | +0.61 | 2461 | 29 | +0.86 | 75.7 | 3.3% | 1.83 |

Decomposition check (D): b_y -6.236 = b_C -0.201 + b_K -6.035 (sum -6.236; same rows: True).
Decomposition check (L): b_y -0.712 = b_C -0.278 + b_K -0.434 (sum -0.712; same rows: True).

Units: A in percentage points of relative spread per unit of dose; B and C in % over twelve months per unit (dS in points).

A1's panel diagnostic:

Descriptive diagnostic (docs/DECISIONS.md 2026-12-02; does not change the verdict):

| Cell | rows | true t | shifted median | SD | lean (SDs) | rank (1 = lowest of 41) | median move to 0 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base | 2461 | -0.57 | -0.04 | 0.84 | -0.05 | 18 | |
| Drop Japan 1990-98 | 2379 | -0.12 | +0.27 | 0.94 | +0.28 | 19 | -0.22 |

| k | t_k | rho_k within-market | rows |
|---:|---:|---:|---:|
| 25 | -0.76 | +0.49 | 2411 |
| 27 | -0.97 | +0.45 | 2407 |
| 29 | -1.11 | +0.41 | 2403 |
| 31 | -1.26 | +0.38 | 2399 |
| 33 | -1.42 | +0.35 | 2395 |
| 35 | -1.57 | +0.33 | 2391 |
| 37 | -1.71 | +0.31 | 2387 |
| 39 | -1.81 | +0.28 | 2383 |
| 41 | -1.86 | +0.26 | 2379 |
| 43 | -1.87 | +0.24 | 2375 |
| 45 | -1.83 | +0.22 | 2371 |
| 47 | -1.72 | +0.21 | 2367 |
| 49 | -1.56 | +0.19 | 2363 |
| 51 | -1.39 | +0.17 | 2359 |
| 53 | -1.25 | +0.16 | 2355 |
| 55 | -1.05 | +0.14 | 2351 |
| 57 | -0.81 | +0.13 | 2347 |
| 59 | -0.56 | +0.11 | 2343 |
| 61 | -0.33 | +0.10 | 2337 |
| 63 | -0.12 | +0.08 | 2331 |
| 65 | +0.03 | +0.06 | 2325 |
| 67 | +0.15 | +0.05 | 2319 |
| 69 | +0.22 | +0.04 | 2313 |
| 71 | +0.23 | +0.03 | 2307 |
| 73 | +0.23 | +0.01 | 2301 |
| 75 | +0.25 | -0.01 | 2295 |
| 77 | +0.33 | -0.02 | 2289 |
| 79 | +0.39 | -0.03 | 2283 |
| 81 | +0.40 | -0.03 | 2277 |
| 83 | +0.41 | -0.03 | 2271 |
| 85 | +0.41 | -0.04 | 2265 |
| 87 | +0.36 | -0.06 | 2259 |
| 89 | +0.31 | -0.07 | 2253 |
| 91 | +0.25 | -0.07 | 2247 |
| 93 | +0.18 | -0.08 | 2241 |
| 95 | +0.15 | -0.09 | 2235 |
| 97 | +0.15 | -0.10 | 2229 |
| 99 | +0.09 | -0.11 | 2222 |
| 101 | +0.12 | -0.12 | 2214 |
| 103 | +0.19 | -0.13 | 2206 |
