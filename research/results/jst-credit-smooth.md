# jst-credit-smooth-1 results (run 2026-12-02 22:10 UTC)

Card: `research/cards/jst-credit-smooth-1.md`. Code: `research/lib/jstcreditsmooth1.py`.
JST R6 (CC BY-NC-SA 4.0): statistics only. BIS via FRED (cached 2026-12-02, latest
vintage). Annual BIS = Q4 unless stated. Credit/GDP in % of GDP.

## 1. Linearity: share of years that are interpolated years (near-linear runs >= 2)

tol 0.001 relative (levels, ratio; level also >= 2 rounding units) or 0.001 in
logs. Cells: share (years with a value); transforms that fire in brackets (L level, G ln, R ratio).

| Country | tloans 1881-1913 | tloans 1914-1949 | tloans 1950-1984 | tloans 1985-2017 | gdp 1881-2017 |
|---|---|---|---|---|---|
| AUS | 0% (33) | 0% (34) | 0% (35) | 0% (33) | 0% (137) |
| CAN | 0% (33) | 0% (36) | 0% (35) | 6% (33) [G] | 0% (137) |
| CHE | 0% (33) | 0% (36) | 6% (35) [R] | 0% (33) | 0% (137) |
| DEU | 0% (33) | 0% (28) | 0% (35) | 0% (33) | 0% (136) |
| DNK | 0% (33) | 0% (36) | 0% (35) | 0% (33) | 0% (137) |
| FIN | 0% (33) | 0% (36) | 0% (35) | 0% (33) | 0% (137) |
| GBR | 0% (33) | 0% (36) | 0% (35) | 0% (33) | 1% (137) |
| ITA | 0% (33) | 0% (36) | 6% (35) [R] | 0% (33) | 0% (137) |
| JPN | 0% (33) | 0% (36) | 0% (35) | 0% (33) | 0% (136) |
| NOR | 0% (33) | 0% (36) | 0% (35) | 0% (33) | 0% (131) |
| SWE | 0% (33) | 0% (36) | 0% (35) | 0% (33) | 0% (137) |
| USA | 0% (33) | 0% (36) | 0% (35) | 0% (33) | 0% (137) |

Interpolated stretches of tloans (years, transform):

- AUS: none
- CAN: 2004-2005 G
- CHE: 1964-1965 R
- DEU: none
- DNK: none
- FIN: none
- GBR: none
- ITA: 1967-1968 R
- JPN: none
- NOR: 2018-2019 L
- SWE: none
- USA: none

Chance baseline: the same statistic on BIS (H + N) annual Q4 credit to GDP (ratio and ln ratio), and on JST tloans/gdp's ratio and ln transforms over the same years.

| Country | overlap | BIS share | JST (ratio, ln) share same years |
|---|---|---:|---:|
| AUS | 1977-2020 | 0% | 0% |
| CAN | 1969-2020 | 0% | 4% |
| CHE | 1999-2020 | 0% | 0% |
| DEU | 1970-2020 | 0% | 0% |
| DNK | 1994-2020 | 0% | 0% |
| FIN | 1970-2020 | 0% | 0% |
| GBR | 1976-2020 | 0% | 0% |
| ITA | 1960-2020 | 0% | 3% |
| JPN | 1964-2017 | 0% | 0% |
| NOR | 1975-2020 | 0% | 0% |
| SWE | 1980-2020 | 0% | 0% |
| USA | 1947-2020 | 0% | 0% |

## 2. Screens: wide-38's (bridged, JST alone) and matched (same years, JST vs BIS)

| Country | Period | wide-38 screen (bridged) | JST matched | BIS matched (Q4) | BIS matched (4-quarter mean) |
|---|---|---|---|---|---|
| AUS | 1881-1913 | smoothed (1c; acf1 +0.38; n 33) | short (0) | short (0) | short (0) |
| AUS | 1914-1949 | smoothed (1c; acf1 +0.31; n 36) | short (0) | short (0) | short (0) |
| AUS | 1950-1984 | raw (-; acf1 +0.00; n 35) | short (7) | short (7) | short (6) |
| AUS | 1985-2017 | raw (-; acf1 +0.32; n 33) | raw (-; acf1 +0.32; n 33) | smoothed (1a 1b 1c 3a; acf1 +0.63; n 33) | smoothed (1a 1b 1c 3a; acf1 +0.70; n 33) |
| CAN | 1881-1913 | raw (-; acf1 -0.22; n 33) | short (0) | short (0) | short (0) |
| CAN | 1914-1949 | raw (-; acf1 +0.31; n 36) | short (0) | short (0) | short (0) |
| CAN | 1950-1984 | raw (-; acf1 +0.13; n 35) | short (15) | short (15) | short (15) |
| CAN | 1985-2017 | smoothed (1b 1c; acf1 +0.41; n 33) | smoothed (1b 1c; acf1 +0.41; n 33) | raw (-; acf1 +0.13; n 33) | raw (-; acf1 +0.31; n 33) |
| CHE | 1881-1913 | raw (-; acf1 -0.23; n 33) | short (0) | short (0) | short (0) |
| CHE | 1914-1949 | smoothed (1c; acf1 +0.27; n 36) | short (0) | short (0) | short (0) |
| CHE | 1950-1984 | raw (-; acf1 +0.41; n 35) | short (0) | short (0) | short (0) |
| CHE | 1985-2017 | raw (-; acf1 +0.17; n 33) | short (18) | short (18) | short (17) |
| DEU | 1881-1913 | raw (-; acf1 +0.19; n 33) | short (0) | short (0) | short (0) |
| DEU | 1914-1949 | smoothed (1a 1b 1c 1d 3a; acf1 +0.55; n 36) | short (0) | short (0) | short (0) |
| DEU | 1950-1984 | mild (3a; acf1 +0.20; n 35) | short (14) | short (14) | short (13) |
| DEU | 1985-2017 | smoothed (1c; acf1 +0.09; n 33) | smoothed (1c; acf1 +0.09; n 33) | smoothed (1c; acf1 +0.16; n 33) | smoothed (1c; acf1 +0.39; n 33) |
| DNK | 1881-1913 | smoothed (1b 3a; acf1 +0.49; n 33) | short (0) | short (0) | short (0) |
| DNK | 1914-1949 | raw (-; acf1 +0.01; n 36) | short (0) | short (0) | short (0) |
| DNK | 1950-1984 | mild (3a; acf1 +0.30; n 35) | short (0) | short (0) | short (0) |
| DNK | 1985-2017 | smoothed (1a 1b 1c 3a; acf1 +0.65; n 33) | smoothed (1a 1b 1c 3a; acf1 +0.67; n 23) | smoothed (1c; acf1 +0.28; n 23) | smoothed (1a 1b 1c 3a; acf1 +0.62; n 22) |
| FIN | 1881-1913 | raw (-; acf1 -0.06; n 33) | short (0) | short (0) | short (0) |
| FIN | 1914-1949 | raw (-; acf1 +0.30; n 36) | short (0) | short (0) | short (0) |
| FIN | 1950-1984 | raw (-; acf1 +0.16; n 35) | short (14) | short (14) | short (13) |
| FIN | 1985-2017 | smoothed (1a 1b 1c 3a; acf1 +0.61; n 33) | smoothed (1a 1b 1c 3a; acf1 +0.61; n 33) | raw (-; acf1 +0.26; n 33) | smoothed (1a 1b 1c; acf1 +0.53; n 33) |
| GBR | 1881-1913 | raw (-; acf1 -0.08; n 33) | short (0) | short (0) | short (0) |
| GBR | 1914-1949 | raw (-; acf1 +0.28; n 36) | short (0) | short (0) | short (0) |
| GBR | 1950-1984 | raw (-; acf1 +0.34; n 35) | short (8) | short (8) | short (8) |
| GBR | 1985-2017 | smoothed (1a 1b 1c 3a; acf1 +0.69; n 33) | smoothed (1a 1b 1c 3a; acf1 +0.69; n 33) | smoothed (1a 1b 1c 3a; acf1 +0.59; n 33) | smoothed (1a 1b 1c 3a; acf1 +0.76; n 33) |
| ITA | 1881-1913 | smoothed (1b 1c; acf1 +0.43; n 33) | short (0) | short (0) | short (0) |
| ITA | 1914-1949 | raw (-; acf1 +0.32; n 36) | short (0) | short (0) | short (0) |
| ITA | 1950-1984 | smoothed (1a 1b 1c 3a; acf1 +0.59; n 35) | smoothed (1b 1c 3a; acf1 +0.48; n 24) | smoothed (1a 1b 1c 3a; acf1 +0.50; n 24) | smoothed (1a 1b 1c 3a; acf1 +0.68; n 23) |
| ITA | 1985-2017 | smoothed (1b 1c 3a; acf1 +0.40; n 33) | smoothed (1b 1c 3a; acf1 +0.40; n 33) | smoothed (1b 1c 3a; acf1 +0.41; n 33) | smoothed (1a 1b 1c 3a; acf1 +0.69; n 33) |
| JPN | 1881-1913 | raw (-; acf1 -0.16; n 33) | short (0) | short (0) | short (0) |
| JPN | 1914-1949 | raw (-; acf1 +0.33; n 36) | short (0) | short (0) | short (0) |
| JPN | 1950-1984 | mild (3a; acf1 +0.44; n 35) | raw (-; acf1 +0.34; n 20) | raw (-; acf1 +0.20; n 20) | short (19) |
| JPN | 1985-2017 | raw (-; acf1 +0.28; n 33) | raw (-; acf1 +0.28; n 33) | smoothed (1a 1b 1c 3a; acf1 +0.50; n 33) | smoothed (1a 1b 1c 3a; acf1 +0.65; n 33) |
| NOR | 1881-1913 | raw (-; acf1 +0.28; n 33) | short (0) | short (0) | short (0) |
| NOR | 1914-1949 | raw (-; acf1 +0.28; n 36) | short (0) | short (0) | short (0) |
| NOR | 1950-1984 | raw (-; acf1 -0.24; n 35) | short (9) | short (9) | short (9) |
| NOR | 1985-2017 | raw (-; acf1 +0.21; n 33) | raw (-; acf1 +0.21; n 33) | raw (-; acf1 +0.24; n 33) | mild (3a; acf1 +0.43; n 33) |
| SWE | 1881-1913 | raw (-; acf1 +0.17; n 33) | short (0) | short (0) | short (0) |
| SWE | 1914-1949 | raw (-; acf1 -0.04; n 36) | short (0) | short (0) | short (0) |
| SWE | 1950-1984 | raw (-; acf1 +0.18; n 35) | short (4) | short (4) | short (3) |
| SWE | 1985-2017 | smoothed (1a 1b 1c 3a; acf1 +0.60; n 33) | smoothed (1a 1b 1c 3a; acf1 +0.60; n 33) | raw (-; acf1 +0.48; n 33) | smoothed (1a 1c; acf1 +0.54; n 33) |
| USA | 1881-1913 | raw (-; acf1 -0.18; n 33) | short (0) | short (0) | short (0) |
| USA | 1914-1949 | smoothed (1a 3a; acf1 +0.57; n 36) | short (2) | short (2) | short (1) |
| USA | 1950-1984 | smoothed (1b 1c; acf1 +0.34; n 35) | smoothed (1b 1c; acf1 +0.34; n 35) | smoothed (1c; acf1 +0.03; n 35) | smoothed (1c; acf1 +0.20; n 35) |
| USA | 1985-2017 | smoothed (1a 1b 1c 3a; acf1 +0.76; n 33) | smoothed (1a 1b 1c 3a; acf1 +0.76; n 33) | smoothed (1a 1b 1c 3a; acf1 +0.75; n 33) | smoothed (1a 1b 1c 3a; acf1 +0.83; n 33) |

Whole overlap, matched years (card statistic 2's shown cell; added after review of #287):

- AUS 1977-2020: JST smoothed (1b 1c 3a; acf1 +0.42; n 43); BIS Q4 smoothed (1a 1b 1c 3a; acf1 +0.62; n 43)
- CAN 1969-2020: JST smoothed (1b 1c 3a; acf1 +0.45; n 51); BIS Q4 raw (-; acf1 +0.25; n 51)
- CHE 1999-2020: JST raw (-; acf1 -0.14; n 21); BIS Q4 raw (-; acf1 -0.18; n 21)
- DEU 1970-2020: JST raw (-; acf1 +0.18; n 50); BIS Q4 raw (-; acf1 +0.21; n 50)
- DNK 1994-2020: JST smoothed (1a 1b 1c 3a; acf1 +0.70; n 26); BIS Q4 smoothed (1c; acf1 +0.19; n 26)
- FIN 1970-2020: JST smoothed (1a 1b 1c 3a; acf1 +0.58; n 50); BIS Q4 raw (-; acf1 +0.19; n 50)
- GBR 1976-2020: JST smoothed (1a 1b 1c 3a; acf1 +0.62; n 44); BIS Q4 smoothed (1b 1c 3a; acf1 +0.44; n 44)
- ITA 1960-2020: JST smoothed (1b 1c 3a; acf1 +0.41; n 60); BIS Q4 smoothed (1b 1c 3a; acf1 +0.42; n 60)
- JPN 1964-2017: JST raw (-; acf1 +0.31; n 53); BIS Q4 smoothed (1b 1c 3a; acf1 +0.42; n 53)
- NOR 1975-2020: JST raw (-; acf1 +0.14; n 45); BIS Q4 raw (-; acf1 +0.26; n 45)
- SWE 1980-2020: JST smoothed (1a 1b 1c 3a; acf1 +0.58; n 40); BIS Q4 raw (-; acf1 +0.46; n 40)
- USA 1947-2020: JST smoothed (1a 1b 1c 3a; acf1 +0.52; n 73); BIS Q4 smoothed (1b 1c 3a; acf1 +0.43; n 73)

## 3. Agreement over the overlap (annual Q4; tloans vs BIS H + N)

| Country | overlap | corr level | corr dln | SD ratio J/B | corr J(t),B(t+1) | corr J(t),B(t-1) | acf1 J | acf1 B | corr dln 1985-2017 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| AUS | 1977-2020 | +0.98 | +0.39 | 1.60 | +0.26 | +0.38 | +0.41 | +0.61 | +0.46 |
| CAN | 1969-2020 | +0.96 | +0.79 | 1.21 | +0.16 | +0.31 | +0.46 | +0.27 | +0.78 |
| CHE | 1999-2020 | +0.86 | +0.43 | 0.84 | -0.22 | +0.06 | -0.15 | -0.18 | +0.33 |
| DEU | 1970-2020 | +0.91 | +0.54 | 1.25 | +0.34 | +0.24 | +0.19 | +0.23 | +0.45 |
| DNK | 1994-2020 | +0.96 | +0.65 | 0.81 | +0.50 | +0.56 | +0.68 | +0.21 | +0.76 |
| FIN | 1970-2020 | +0.95 | +0.40 | 1.13 | +0.58 | +0.29 | +0.57 | +0.20 | +0.46 |
| GBR | 1976-2020 | +0.96 | +0.76 | 1.09 | +0.47 | +0.54 | +0.62 | +0.47 | +0.81 |
| ITA | 1960-2020 | +0.93 | +0.84 | 0.97 | +0.39 | +0.37 | +0.43 | +0.44 | +0.68 |
| JPN | 1964-2017 | +0.94 | +0.70 | 1.41 | +0.32 | +0.23 | +0.30 | +0.42 | +0.62 |
| NOR | 1975-2020 | +0.97 | +0.68 | 1.18 | +0.09 | +0.28 | +0.14 | +0.27 | +0.71 |
| SWE | 1980-2020 | +0.91 | +0.76 | 1.11 | +0.53 | +0.40 | +0.57 | +0.45 | +0.76 |
| USA | 1947-2020 | +0.87 | +0.77 | 1.41 | +0.31 | +0.43 | +0.54 | +0.44 | +0.70 |

Shown: thh vs BIS H and tbus vs BIS N (17 countries with a cached BIS series).

| Country | thh overlap | corr level | corr dln | acf1 J/B | tbus overlap | corr level | corr dln | acf1 J/B |
|---|---|---:|---:|---|---|---:|---:|---|
| AUS | 1977-2020 | +0.99 | +0.43 | +0.12/+0.49 | 1977-2020 | +0.69 | +0.46 | +0.50/+0.57 |
| CAN | 1969-2020 | +0.98 | +0.82 | +0.52/+0.48 | 1969-2020 | +0.60 | +0.59 | +0.32/+0.30 |
| CHE | 1999-2020 | +0.95 | +0.57 | -0.03/+0.25 | 1999-2020 | +0.12 | +0.63 | +0.04/-0.16 |
| DEU | 1970-2020 | +0.82 | +0.60 | +0.37/+0.63 | 1970-2020 | +0.35 | +0.25 | +0.12/+0.05 |
| DNK | 1994-2020 | +0.98 | +0.86 | +0.48/+0.65 | 1994-2020 | +0.94 | +0.33 | +0.59/-0.03 |
| FIN | 1970-2020 | +1.00 | +0.75 | +0.10/-0.09 | 1970-2020 | +0.79 | +0.28 | +0.04/-0.09 |
| GBR | 1966-2020 | +0.95 | +0.58 | +0.37/+0.49 | 1976-2020 | +0.88 | +0.66 | +0.49/+0.30 |
| ITA | 1960-2020 | +0.98 | +0.61 | +0.34/+0.18 | 1960-2020 | +0.75 | +0.82 | +0.21/+0.39 |
| JPN | 1964-2020 | +0.85 | +0.71 | +0.59/+0.52 | 1964-2020 | +0.91 | +0.74 | +0.37/+0.44 |
| NOR | 1978-2020 | +0.91 | +0.58 | -0.03/+0.45 | 1978-2020 | +0.85 | +0.54 | +0.54/+0.10 |
| SWE | 1980-2020 | +1.00 | +0.90 | +0.63/+0.52 | 1980-2020 | +0.33 | +0.71 | +0.53/+0.42 |
| USA | 1947-2020 | +0.86 | +0.79 | +0.59/+0.58 | 1947-2020 | +0.89 | +0.71 | +0.43/+0.39 |
| BEL | 1980-2020 | +0.99 | +0.78 | +0.47/+0.57 | 1980-2020 | -0.62 | +0.54 | -0.04/+0.27 |
| ESP | 1980-2020 | +0.99 | +0.72 | +0.69/+0.73 | 1980-2020 | +0.86 | +0.79 | +0.71/+0.74 |
| FRA | 1977-2020 | +0.99 | +0.54 | +0.48/+0.24 | 1977-2020 | +0.76 | +0.61 | +0.16/+0.47 |
| IRL | 2002-2020 | +0.93 | +0.78 | +0.55/+0.65 | 2002-2020 | -0.39 | +0.10 | +0.57/+0.23 |
| NLD | 1990-2020 | +0.95 | +0.70 | +0.53/+0.70 | 1990-2020 | +0.40 | +0.13 | +0.39/+0.31 |

## 4. Labels per country-period (card rules; change corr on the period's overlap)

| Country | 1881-1913 | 1914-1949 | 1950-1984 | 1985-2017 |
|---|---|---|---|---|
| AUS | undetermined | undetermined | not smoothed (corr -0.59) | not smoothed (corr +0.46) |
| CAN | not smoothed | not smoothed | not smoothed (corr +0.91) | partly interpolated; JST-specific smoothing (corr +0.78) |
| CHE | not smoothed | undetermined | partly interpolated; not smoothed | not smoothed (corr +0.33) |
| DEU | not smoothed | undetermined | not smoothed (corr +0.50) | both persistent, series disagree (corr +0.45) |
| DNK | undetermined | not smoothed | not smoothed | real persistence (corr +0.76) |
| FIN | not smoothed | not smoothed | not smoothed (corr -0.24) | JST-specific smoothing (corr +0.46) |
| GBR | not smoothed | not smoothed | not smoothed (corr +0.76) | real persistence (corr +0.81) |
| ITA | undetermined | not smoothed | partly interpolated; real persistence (corr +0.97) | real persistence (corr +0.68) |
| JPN | not smoothed | not smoothed | not smoothed (corr +0.94) | not smoothed (corr +0.62) |
| NOR | not smoothed | not smoothed | not smoothed (corr +0.50) | not smoothed (corr +0.71) |
| SWE | not smoothed | not smoothed | not smoothed (corr +0.94) | JST-specific smoothing (corr +0.76) |
| USA | not smoothed | undetermined | real persistence (corr +0.78) | real persistence (corr +0.70) |

## 5. BIS (H + N) quarterly native screen, 1985Q1-2017Q4 (shown)

- AUS: smoothed (1b 1c 3a; acf1 +0.38; n 132)
- CAN: smoothed (1c 2 3a; acf1 +0.29; n 132)
- CHE: raw (-; acf1 +0.04; n 72)
- DEU: raw (-; acf1 +0.17; n 132)
- DNK: smoothed (1b 1c 3a; acf1 +0.30; n 92)
- FIN: smoothed (1b 1c 3a; acf1 +0.48; n 132)
- GBR: smoothed (1c 3a; acf1 +0.27; n 132)
- ITA: stale (2; acf1 -0.32; n 132)
- JPN: smoothed (1b 1c 3a; acf1 +0.41; n 132)
- NOR: smoothed (1c 3a; acf1 +0.29; n 132)
- SWE: smoothed (1b 1c 3a; acf1 +0.38; n 132)
- USA: smoothed (1a 1b 1c 3a; acf1 +0.64; n 132)

## 6. Consequence: dose cells touching an interpolated year

| Gate | series | cells | touch share | label | by country (share) |
|---|---|---:|---:|---|---|
| R53 | thh/gdp, s and s-3 | 415 | 3% | no | BEL 17%, GBR 9% |
| R54 | tbus/gdp, s and s-3 | 364 | 1% | no | JPN 8% |
| W65 d(t) 1952-2017 | ln(tloans/gdp), t and t-5 (+ bridged years) | 792 | 2% (interp. only 2%) | no | AUS 2%, CAN 6%, CHE 6%, ITA 6% |
| W65 d(t) 1910-2017 | ln(tloans/gdp), t and t-5 (+ bridged years) | 1296 | 3% (interp. only 1%) | no | AUS 4%, CAN 4%, CHE 4%, DEU 15%, ITA 4%, JPN 2%, NOR 10% |

### 6b. Post hoc (review of #287): touches counted over what each dose actually reads

The card's cells above count only a country's own values. W65's dose is one order parameter r(t) per year built from all 12 countries' phases, which read L(t-30..t) (5-year change, 10-year trend, 15-year SD window, one-year velocity); R53/R54's dose is demeaned across countries, so each cell reads every country's x at s (values at s and s-3). A touched value enters with weight about 1/N (1/12 in W65), and each stretch is 2 years, so a touch is a small share of the dose.

| Gate | what is read | dose units | touched (interpolated) | touched (+ W65 bridged) |
|---|---|---:|---:|---:|
| W65 | all 12 countries' L(t-30..t) | 66 dose years | 49 (74%) | 61 (92%) |
| R53 | every country's thh/gdp at s and s-3 (demean) | 415 cells | 118 (28%; via BEL, GBR) | n/a |
| R54 | every country's tbus/gdp at s and s-3 (demean) | 364 cells | 24 (7%; via JPN) | n/a |

Interpolated years of thh and tbus (all transforms), 17 countries:

- thh GBR: 1959-1962
- thh SWE: 1872-1873
- thh BEL: 1965-1966
- tbus DEU: 1983-1984
- tbus JPN: 1974-1975

## 7. Shown after the first run (post hoc, not on the card, not used for any label)

(a) JST tloans/gdp screened **without** wide-38's bridge (gaps stay gaps):

| Country | 1881-1913 | 1914-1949 | 1950-1984 | 1985-2017 |
|---|---|---|---|---|
| AUS | smoothed (1c; acf1 +0.38; n 33) | smoothed (1c; acf1 +0.30; n 33) | raw (-; acf1 +0.00; n 35) | raw (-; acf1 +0.32; n 33) |
| CAN | raw (-; acf1 -0.22; n 33) | raw (-; acf1 +0.31; n 36) | raw (-; acf1 +0.13; n 35) | smoothed (1b 1c; acf1 +0.41; n 33) |
| CHE | raw (-; acf1 -0.23; n 33) | smoothed (1c; acf1 +0.27; n 36) | raw (-; acf1 +0.41; n 35) | raw (-; acf1 +0.17; n 33) |
| DEU | raw (-; acf1 +0.19; n 33) | smoothed (1b 1c; acf1 +0.33; n 26) | mild (3a; acf1 +0.20; n 35) | smoothed (1c; acf1 +0.09; n 33) |
| DNK | smoothed (1b 3a; acf1 +0.49; n 33) | raw (-; acf1 +0.01; n 36) | mild (3a; acf1 +0.30; n 35) | smoothed (1a 1b 1c 3a; acf1 +0.65; n 33) |
| FIN | raw (-; acf1 -0.06; n 33) | raw (-; acf1 +0.30; n 36) | raw (-; acf1 +0.16; n 35) | smoothed (1a 1b 1c 3a; acf1 +0.61; n 33) |
| GBR | raw (-; acf1 -0.08; n 33) | raw (-; acf1 +0.28; n 36) | raw (-; acf1 +0.34; n 35) | smoothed (1a 1b 1c 3a; acf1 +0.69; n 33) |
| ITA | smoothed (1b 1c; acf1 +0.43; n 33) | raw (-; acf1 +0.32; n 36) | smoothed (1a 1b 1c 3a; acf1 +0.59; n 35) | smoothed (1b 1c 3a; acf1 +0.40; n 33) |
| JPN | raw (-; acf1 -0.16; n 33) | raw (-; acf1 +0.07; n 34) | mild (3a; acf1 +0.44; n 35) | raw (-; acf1 +0.28; n 33) |
| NOR | raw (-; acf1 +0.28; n 33) | raw (-; acf1 +0.23; n 29) | raw (-; acf1 -0.24; n 35) | raw (-; acf1 +0.21; n 33) |
| SWE | raw (-; acf1 +0.17; n 33) | raw (-; acf1 -0.04; n 36) | raw (-; acf1 +0.18; n 35) | smoothed (1a 1b 1c 3a; acf1 +0.60; n 33) |
| USA | raw (-; acf1 -0.18; n 33) | smoothed (1a 3a; acf1 +0.57; n 36) | smoothed (1b 1c; acf1 +0.34; n 35) | smoothed (1a 1b 1c 3a; acf1 +0.76; n 33) |

(b) Linearity sensitivity: share of tloans years in near-linear runs at looser tolerances (all periods 1881-2017).

| Country | tol 0.1% | tol 0.5% | tol 1% | tol 1% on the BIS overlap, ratio only: BIS / JST | tol 1%: stretches (all transforms) |
|---|---:|---:|---:|---|---|
| AUS | 0% | 4% | 10% | 1977-2020: 14% / 5% | 1969-1970, 1994-1997, 1999-2000, 2004-2005, 2013-2014, 2017-2018 |
| CAN | 1% | 3% | 12% | 1969-2020: 19% / 4% | 1909-1911, 1933-1934, 1977-1978, 1991-1993, 2001-2002, 2004-2005, 2012-2013, 2017-2019 |
| CHE | 1% | 7% | 32% | 1999-2020: 0% / 23% | 1889-1890, 1898-1900, 1907-1909, 1927-1928, 1938-1939, 1941-1942, 1950-1955, 1962-1968, 1975-1978, 1984-1987, 1991-1992, 1996-1997, 2002-2006 |
| DEU | 0% | 9% | 26% | 1970-2020: 16% / 22% | 1877-1880, 1884-1887, 1896-1897, 1904-1905, 1909-1910, 1961-1965, 1978-1980, 1983-1984, 1987-1988, 1997-1998, 2001-2005, 2014-2019 |
| DNK | 0% | 8% | 28% | 1994-2020: 0% / 11% | 1889-1890, 1899-1900, 1929-1930, 1934-1935, 1946-1947, 1951-1954, 1961-1962, 1964-1965, 1967-1969, 1974-1981, 1988-1989, 1991-1992, 2005-2006, 2013-2016, 2018-2019 |
| FIN | 0% | 3% | 7% | 1970-2020: 10% / 0% | 1910-1911, 1947-1948, 2006-2007, 2015-2019 |
| GBR | 0% | 1% | 10% | 1976-2020: 0% / 4% | 1887-1888, 1975-1977, 1983-1984, 2002-2004, 2011-2012, 2015-2016 |
| ITA | 1% | 7% | 13% | 1960-2020: 10% / 11% | 1881-1882, 1896-1897, 1908-1910, 1954-1955, 1966-1968, 1975-1976, 2001-2003, 2017-2018 |
| JPN | 0% | 7% | 20% | 1964-2017: 7% / 19% | 1911-1912, 1929-1930, 1964-1965, 1974-1975, 1977-1979, 1981-1983, 1994-1996, 2000-2003, 2011-2016 |
| NOR | 0% | 3% | 18% | 1975-2020: 0% / 0% | 1880-1881, 1892-1894, 1907-1909, 1928-1929, 1947-1949, 1956-1957, 1962-1966, 1972-1973, 2005-2006, 2017-2019 |
| SWE | 0% | 4% | 20% | 1980-2020: 17% / 15% | 1889-1893, 1912-1913, 1935-1936, 1962-1966, 1974-1977, 1983-1984, 1998-1999, 2010-2011, 2014-2019 |
| USA | 0% | 6% | 18% | 1947-2020: 19% / 18% | 1905-1906, 1912-1913, 1958-1961, 1963-1964, 1967-1968, 1994-1995, 1998-2002, 2006-2007, 2010-2012, 2017-2018 |

(c) Timing: JST tloans/gdp annual log change against BIS Q4 and BIS 4-quarter mean, 1985-2017 (does JST behave like a year-end or a year-average stock?).

| Country | corr Q4 | corr 4q-mean | J(t),Q4(t+1) | J(t),Q4(t-1) | acf1 J | acf1 Q4 | acf1 mean |
|---|---:|---:|---:|---:|---:|---:|---:|
| AUS | +0.46 | +0.49 | +0.28 | +0.39 | +0.32 | +0.61 | +0.68 |
| CAN | +0.78 | +0.70 | +0.14 | +0.29 | +0.40 | +0.13 | +0.34 |
| CHE | +0.33 | -0.04 | -0.01 | -0.02 | -0.10 | -0.06 | -0.02 |
| DEU | +0.45 | +0.46 | +0.37 | +0.20 | +0.10 | +0.15 | +0.38 |
| DNK | +0.76 | +0.79 | +0.55 | +0.54 | +0.67 | +0.28 | +0.63 |
| FIN | +0.46 | +0.48 | +0.69 | +0.30 | +0.60 | +0.25 | +0.52 |
| GBR | +0.81 | +0.79 | +0.61 | +0.63 | +0.69 | +0.52 | +0.75 |
| ITA | +0.68 | +0.57 | +0.41 | +0.30 | +0.38 | +0.39 | +0.69 |
| JPN | +0.62 | +0.52 | +0.44 | +0.22 | +0.30 | +0.50 | +0.64 |
| NOR | +0.71 | +0.64 | +0.33 | +0.23 | +0.22 | +0.23 | +0.43 |
| SWE | +0.76 | +0.69 | +0.56 | +0.40 | +0.58 | +0.46 | +0.53 |
| USA | +0.70 | +0.65 | +0.71 | +0.52 | +0.75 | +0.76 | +0.82 |
