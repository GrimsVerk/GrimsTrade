# bond-resource-1: reproduction check (statistics only)

Open copy on disk: no (`<cache root>/manual-2026-12-09/oecd-finmark`).

## Gates

| Gate | P8-origin input on the t path | recorded t, rows | t from P8 copy | rows | recorded matched | t P8 without publisher B | gap | t open copy | rows | gap | reproduces |
|---|---|---|---:|---:|---|---:|---:|---:|---:|---:|---|
| W63 | ten-year yield + short rate (bond excess) | -0.70, 2461 | -0.697463387871 | 2461 | True | -0.697463387871 (2461) | 0.00e+00 | - | - | - | - |
| W66 | ten-year yield + short rate (bond excess) | -1.59, 2461 | -1.592055148678 | 2461 | True | -1.592055148678 (2461) | 0.00e+00 | - | - | - | - |
| W70 | short rate (curve trade excess) | -2.49, 2471 | blocked: input missing (gen_B.csv) | - | - | - | - | - | - | - | - | - |
| W74 | none (BIS CPI dose, central-bank curves) | +0.54, 1636 | +0.543913475919 | 1636 | True | - | - | +0.543913475919 (no P8 read) | 1636 | 0.00e+00 | True |
| W76 | short rate (curve trade excess and carry) | +2.67, 1614 | +2.674230902731 | 1614 | True | +2.674230902731 (1614) | 0.00e+00 | - | - | - | - |
| R76 | short rate (curve trade excess and carry) | +1.25, 1616 | blocked: input missing (gen_B.csv) | - | - | - | - | - | - | - | - | - |
| W78 | ten-year yield + short rate (bond excess) | -0.35, 1351 | -0.349750645712 | 1351 | True | -0.349750645712 (1351) | 0.00e+00 | - | - | - | - |

## Short-rate sources on the P8 side (spans, `long_x_build.short_rate`)

- CA: INTGSTCAM193N 1950-01 .. 1955-12; IR3TIB01CAM156N 1956-01 .. 2025-09
- CH: IRSTCI01CHM156N 1972-01 .. 1999-06; IR3TIB01CHM156N 1999-07 .. 2025-09
- DE: INTDSRDEM193N 1950-01 .. 1959-12; IR3TIB01DEM156N 1960-01 .. 2025-09
- GB: INTDSRGBM193N 1959-01 .. 1963-12; INTGSTGBM193N 1964-01 .. 1977-12; IRSTCI01GBM156N 1978-01 .. 1985-12; IR3TIB01GBM156N 1986-01 .. 2025-09
- JP: INTDSRJPM193N 1953-01 .. 1955-03; INTGSTJPM193N 1955-04 .. 1985-05; INTDSRJPM193N 1985-06 .. 1985-06; IRSTCI01JPM156N 1985-07 .. 2002-03; IR3TIB01JPM156N 2002-04 .. 2025-09
- NO: IR3TIB01NOM156N 1979-01 .. 2025-09
- SE: IRSTCI01SEM156N 1955-01 .. 1981-12; IR3TIB01SEM156N 1982-01 .. 2025-09
