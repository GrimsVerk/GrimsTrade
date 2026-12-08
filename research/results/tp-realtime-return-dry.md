# W78 `tp-realtime-return`: run output

Lane tp-rt-gate-1, card `research/cards/tp-rt-gate-1.md`; produced by `research/lib/tprtgate1.py` (dry run). Statistics only.

## Dry run (counts and dose checks)

| Country | RT TP10 | months abs RT > 5 pp | RT mean / SD (pp) | FS mean / SD | dose D | bond excess (publisher A) | gate rows |
|---|---|---:|---|---|---|---|---:|
| CA | 1995-12 .. 2025-09 | 2 | +0.88 / 1.43 | +1.21 / 1.07 | 1995-12 .. 2025-09 | 1955-02 .. 2025-09 | 344 (1995-12 .. 2024-07) |
| CH | 1997-12 .. 2025-07 | 0 | -0.25 / 0.87 | +1.00 / 0.93 | 1997-12 .. 2025-07 | 1972-02 .. 2025-08 | 319 (1997-12 .. 2024-06) |
| GB | 1994-12 .. 2025-09 | 2 | +0.49 / 1.55 | +0.80 / 1.04 | 1995-12 .. 2025-09 | 1960-02 .. 2025-09 | 344 (1995-12 .. 2024-07) |
| US | 1994-12 .. 2025-09 | 0 | +1.10 / 0.85 | +1.35 / 1.09 | 1995-12 .. 2025-09 | 1953-05 .. 2025-09 | 344 (1995-12 .. 2024-07) |

Gate rows 1351 (1995-12 .. 2024-07).
Pooled within-country lag-1 acf of D 0.883: IAAFT gates: True.
D on the gate rows: SD 0.946 pp.
Shifted (row, k) pairs with no dose: 10240 of 54040.
Correlation of the RT dose with the FS dose on the gate rows: +0.504 (1351).
Design check (>= 600 rows, every country has rows): ok.
