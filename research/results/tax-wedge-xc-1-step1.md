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
