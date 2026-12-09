# tax-wedge-xc-1 step 1: dose-side statistics (no return read)

Run 2026-12-09 UTC: `uv run python -I research/lib/p8audit.py research/lib/taxwedgexc1_step1.py`
(code at e1740e96; the run before the lint-only edit gave byte-identical output). Inputs: eight
Tax Foundation editions (`<cache>/tax-wedge-xc-1/2026-12-09/raw/`, sha256 in `manifest.jsonl`) and
the JKP country file's coverage columns only (`location`, `date`, `freq`, `n_stocks`, presence of
`ret`). No return value was parsed. Power: P = Phi(IR x sqrt(N_eff) / 1.08 - z), z = 3.2106
(0.10 / 151). Card: `research/cards/tax-wedge-xc-1.md` (pushed at 8601fc1e, before this run).

## Editions

| Edition | Markets | Values | Data years | Max rate (%) |
|---:|---:|---:|---|---:|
| 2019 | 222 | 5,644 | 1980-2019 | 75 |
| 2020 | 225 | 5,899 | 1980-2020 | 75 |
| 2021 | 226 | 6,407 | 1980-2021 | 75 |
| 2022 | 226 | 6,657 | 1980-2022 | 75 |
| 2023 | 226 | 6,980 | 1980-2023 | 75 |
| 2024 | 226 | 7,205 | 1980-2024 | 75 |
| 2025 | 227 | 7,431 | 1980-2025 | 75 |
| 2026 | 227 | 7,657 | 1980-2026 | 75 |

Non-numeric cells skipped: 1 (2019 edition; a mid-year change written as two rates). The 2019
edition's duplicated 1996 column: 0 disagreements.

## Revisions (dose side)

- First-edition value against the 2026 edition: **107 of 7,431** (market, year) values differ
  (1.4%), **84 by more than 1 percentage point**.
- Consecutive editions: 114 differing values in 46,218 comparisons (0.25%).
- Data years 2019+: 8 of 1,801 values were first published in a later edition than their own
  year's (R moves later for those, by the card's rule).

## Coverage and N_eff on the dose (rows = JKP market-years with the dose and full return years)

Dose = CIT(t) - CIT(t - L), both from the first edition holding t, same-year mean removed.
The card's dose is **L = 3**; L = 1 and L = 5 are the shown alternatives.

| L | Set | Markets | Rows | Return years | Mean pair corr | Eff. markets | acf1 | Years x eff. | Cap | **N_eff** | Zero-change rows | P IR 0.15 | **P IR 0.30** | P IR 0.50 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | whole panel | 90 | 2,337 | 41 | 0.011 | 46.1 | 0.570 | 1,890 | 640 | **640** | 54.9% | 0.619 | **1.000** | 1.000 |
| 3 | untouched leg | 89 | 1,110 | 25 | 0.036 | 21.3 | 0.492 | 533 | 378 | **378** | 53.2% | 0.305 | **0.986** | 1.000 |
| 3 | touched years | 87 | 1,227 | 16 | 0.021 | 31.4 | 0.523 | 503 | 385 | 385 | 56.3% | 0.313 | 0.987 | 1.000 |
| 1 | whole panel | 90 | 2,358 | 41 | 0.045 | 18.1 | -0.072 | 744 | 2,358 | 744 | 77.0% | 0.718 | 1.000 | 1.000 |
| 1 | untouched leg | 89 | 1,127 | 25 | 0.070 | 12.5 | -0.096 | 312 | 1,127 | 312 | 75.7% | 0.224 | 0.955 | 1.000 |
| 5 | whole panel | 90 | 2,305 | 39 | -0.003 | 90.0 | 0.693 | 3,510 | 419 | 419 | 41.5% | 0.356 | 0.993 | 1.000 |
| 5 | untouched leg | 89 | 1,083 | 23 | -0.008 | 89.0 | 0.606 | 2,047 | 265 | 265 | 40.9% | 0.172 | 0.905 | 1.000 |

Dose markets with any value: 226; JKP markets: 95; overlap with rows: 90.

Rows per return year (L = 3): 1984-1987: 1-2; 1988: 21; 1990: 25; 1995: 38; 2000: 59; 2002: 62;
2003-2018: 65-84; 2019-2024: 77-83. Untouched leg = 625 rows in 1984-2002 (2019-compiled values)
+ 485 rows in 2019-2024 (first prints).

## Event-count check (a stricter reading of a sparse dose)

The dose is mostly zero (most market-years have no rate change), so the formula's N_eff may
overstate the information. Counting each rate change as one observation instead:

| Set | Rows with a one-year change | P at IR 0.15 / 0.30 / 0.50 | Rows with a non-zero three-year change | P at IR 0.15 / 0.30 / 0.50 |
|---|---:|---|---:|---|
| whole panel | 543 | 0.510 / 0.999 / 1.000 | 1,055 | 0.903 / 1.000 / 1.000 |
| untouched leg | 274 | 0.181 / 0.917 / 1.000 | 519 | 0.481 / 0.999 / 1.000 |

## Re-test guard if counted under W124

TW1's untouched leg 0.986 at IR 0.30 (event check 0.917) >= 0.70 and >= 2 x 0.125: **passes**.

## Step 1b: simulated power of TW1's actual statistic (card amendment 1; no return read)

Run 2026-12-09 UTC: `uv run python -I research/lib/p8audit.py research/lib/taxwedgexc1_step1.py
step1b` (code 65c7899e, card amendment pushed first at 380aeb68), one process, single-threaded
BLAS. Untouched leg: 1,110 rows, 89 markets, 25 return years 1984-2024 (2003-2018 empty), real
dose z-scored; synthetic y, r0, r1; exact two-way projection; DK t by return year, 2 Bartlett
lags; z 3.211; 2,000 draws per cell; seeds 131001 / 131002 plus IR x 100.

| Noise | IR | **P(b > 0, t >= 3.211)** | P(t >= 2) | P(\|t\| >= 1.96) | Mean t | SD t | Mean t / sqrt(25) |
|---|---:|---:|---:|---:|---:|---:|---:|
| central | 0 (null) | 0.0110 | 0.0625 | 0.1260 | -0.020 | 1.317 | -0.004 |
| central | 0.15 | 0.9180 | 0.9905 | 0.9910 | 5.789 | 2.082 | 1.158 |
| central | **0.30** | **0.9995** | 1.0000 | 1.0000 | 11.468 | 3.316 | 2.294 |
| i.i.d. (shown) | 0 (null) | 0.0085 | 0.0600 | 0.1210 | 0.032 | 1.279 | 0.006 |
| i.i.d. (shown) | 0.15 | 0.9290 | 0.9940 | 0.9950 | 5.645 | 1.923 | 1.129 |
| i.i.d. (shown) | 0.30 | 1.0000 | 1.0000 | 1.0000 | 11.295 | 3.081 | 2.259 |

**Guard (central, IR 0.30): 0.9995 >= 0.70: met.**

**Size:** under the null the DK t is liberal. The share with t >= 3.211 is 1.1%, against a nominal
0.066%. The share with |t| >= 1.96 is 12.6%, against 5%. The SD of t is 1.32 with 25 year sums.
The gate's calendar-rank and #284 conditions are its size controls; they are not simulated here.

**Effect-size scale:** the planted IR is per row. IR 0.30 corresponds to a mean t / sqrt(25) of
2.3 per return year. That is a very large country-panel effect, and IR 0.15 is still 1.2 per year.
The simulation shows the statistic can see such effects. It does not make them likely.

## Step 1b, pooled scale (card amendments 2 and 3; CoS scale ruling; no return read)

Run 2026-12-09 UTC: `... taxwedgexc1_step1.py step1b_pooled` (code 79a3f12d, amendments 2 and 3
pushed first), and the post hoc shown cell `... step1b_direct` (code cfb6c0a9). Same 1,110 rows,
real dose, statistic and noise models as above; 2,000 draws per cell; one process.

**The design's own null (central noise, 20,000 draws, seed 133001):** SD of t **1.299**; share
of draws with t >= 3.211 **0.97%** (nominal 0.066%). Quantiles of t: 0.95 **2.107**, 0.99
**3.191**, 1 - 0.10 / 151 **4.812**. **4.812 is the design's simulated critical value.**

**Guard row (amendment 2: per-row IR = pooled IR / 7.65):**

| Noise | Pooled IR | Per-row IR | **P(b > 0, t >= 3.211)** | P(t >= 4.812) | P(t >= 2) | Mean t | SD t | Mean direct IR_pool |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| central | 0.15 | 0.0196 | 0.0425 | 0.0070 | 0.1730 | 0.800 | 1.355 | 0.132 |
| central | **0.30** | 0.0392 | **0.1090** | 0.0135 | 0.3350 | 1.505 | 1.365 | 0.247 |
| i.i.d. (shown) | 0.15 | 0.0196 | 0.0345 | 0.0060 | 0.1485 | 0.708 | 1.329 | 0.117 |
| i.i.d. (shown) | 0.30 | 0.0392 | 0.1005 | 0.0145 | 0.3235 | 1.481 | 1.371 | 0.244 |

**Guard (central, pooled IR 0.30): 0.109 < 0.70: not met.**

**Conversion check (shown).** The direct per-year portfolio IR of the simulated portfolio is lower
than mean t / sqrt(25). At per-row IR 0.30 the direct IR_pool is 1.148, against 2.294 for mean
t / sqrt(25). The two differ because the years have unequal sizes: 1984-1987 have 1-2 rows, the
others 21-83. The direct IR is also not linear in the per-row IR. With k = 7.65, pooled 0.30 plants
a direct IR of 0.247, slightly less than intended. A post hoc cell, chosen after that check was
seen, uses k = 1.148 / 0.30 = 3.83. That overshoots, to a direct IR of 0.48:

| Noise | Pooled IR (k 3.83) | Per-row IR | P(b > 0, t >= 3.211) | P(t >= 4.812) | P(t >= 2) | Mean t | SD t | Mean direct IR_pool |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| central | 0.15 | 0.0392 | 0.1025 | 0.0150 | 0.3455 | 1.532 | 1.356 | 0.255 |
| central | 0.30 | 0.0784 | 0.4170 | 0.1120 | 0.7525 | 3.022 | 1.482 | 0.481 |
| i.i.d. | 0.15 | 0.0392 | 0.0985 | 0.0170 | 0.3145 | 1.496 | 1.355 | 0.245 |
| i.i.d. | 0.30 | 0.0784 | 0.3855 | 0.0990 | 0.7435 | 2.953 | 1.461 | 0.470 |

A direct IR_pool of exactly 0.30 lies between the two central rows (per-row IR about 0.048).
Interpolated power there is about 0.18 at t >= 3.211. Even the overshooting cell reaches only
0.42. **No calibration reaches 0.70.** At the design's own critical value of 4.81, power at pooled
0.30 is 0.01-0.11.

Note: the i.i.d. check is a real i.i.d. run. It matches the central 1.148 because, at a large
planted effect, the direct IR is set by the unequal year sizes, not by the noise.

- **Precision of the critical value:** the simulated critical value of 4.81 rests on about 13 tail
  draws out of 20,000. DECISIONS (#575) asks for at least 100,000 draws for a guard. The stop does
  not depend on this value: the guard fails at 3.211 already.
- **Two readings of "pooled IR".** On this design the direct portfolio IR saturates as the planted
  effect grows: 0.247, 0.481 and 1.148 at per-row IR 0.039, 0.078 and 0.30. The lead's review puts
  the ceiling near 1.4. This happens because 1984-1987 have only 1-2 rows a year, while later years
  have 21-83. So "mean t / sqrt(T)" and the direct portfolio Sharpe are different scales. Power at
  pooled IR 0.30 under each:
  (a) mean t / sqrt(T) (k = 7.65, as fixed in amendment 2): **0.109**;
  (b) direct portfolio Sharpe of 0.30 (between per-row 0.039 and 0.078): **about 0.18**
  interpolated, and at most 0.42.
  **The stop holds under both.**
