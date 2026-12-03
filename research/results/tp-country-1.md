# tp-country-1: run output

Lane tp-country-1, card `research/cards/tp-country-1.md`; produced by `research/lib/tpcountry1.py` (the one run). Statistics only.

## (e) Design check: the seen cells

- CA: t +0.60 (W78 printed +0.60), 344 rows
- CH: t +4.13 (W78 printed +4.13), 319 rows
- GB: t +1.25 (W78 printed +1.25), 356 rows
- US: t +3.40 (W78 printed +3.40), 356 rows
All four equal W78's printed t: ok.

## (a) Own IAAFT (1000 surrogates per country, seed 8181 + index)

| Country | t obs | P(t >= t obs) | percentile | null median | 95% t | 95% abs t |
|---|---:|---:|---:|---:|---:|---:|
| CA | +0.60 | 35.2% | 64.8 | -0.05 | +2.87 | 3.25 |
| CH | +4.13 | 0.8% | 99.2 | +0.01 | +2.39 | 2.93 |
| GB | +1.25 | 17.7% | 82.3 | -0.16 | +2.17 | 2.59 |
| US | +3.40 | 1.8% | 98.2 | +0.02 | +2.45 | 3.28 |

## (b) Shifted calendars (clean: abs rho_k <= 0.2; family needs >= 10 clean offsets)

| Country | family | offsets tried | clean | rho_k range (all tried) | share clean t >= t obs | clean 95% t | clean median t |
|---|---|---:|---:|---|---:|---:|---:|
| CA | linear k 25..199 | 85 | 59 | -0.64 .. +0.25 | 10.2% | +0.74 | -0.87 |
| CA | circular k 24..334 | 156 | 119 | -0.39 .. +0.30 | 36.1% | +2.60 | -0.29 |
| CH | linear k 25..199 | 73 | 41 | -0.45 .. +0.38 | 0.0% | +1.70 | +0.06 |
| CH | circular k 24..308 | 143 | 111 | -0.39 .. +0.28 | 0.0% | +2.27 | +0.20 |
| GB | linear k 25..199 | 88 | 34 | -0.65 .. +0.46 | 0.0% | +1.11 | -0.62 |
| GB | circular k 24..346 | 162 | 79 | -0.56 .. +0.47 | 27.8% | +2.19 | +0.31 |
| US | linear k 25..199 | 88 | 65 | -0.44 .. +0.20 | 0.0% | +1.72 | -0.20 |
| US | circular k 24..346 | 162 | 128 | -0.35 .. +0.25 | 0.0% | +2.30 | -0.28 |

## (c) Max over four countries (joint shared-phase null, 2000 draws, seed 8190)

- **Joint: P(max_i t_i >= 4.13) 1.9%**; with second >= 3.4: 0.2%.
- Joint null's max_i t_i: median +0.96, 95% +3.49.
- Joint null per country: P(t >= t obs) CA 34.2%, CH 0.7%, GB 18.2%, US 1.1%; 95% t CA +2.60, CH +2.34, GB +2.31, US +2.44.
- Independent (draw j of (a) per country, 1000 draws): P(max >= 4.13) 2.5%; with second >= 3.4: 0.0%.
- Correlation of the four null t across joint draws (CA, CH, GB, US): CA-CH +0.37, CA-GB +0.59, CA-US +0.56, CH-GB +0.54, CH-US +0.49, GB-US +0.55.

## (d) Shown: + linear time trend (per decade) as a control

| Country | t (W78 cell) | t with trend | b with trend | rows |
|---|---:|---:|---:|---:|
| CA | +0.60 | +1.70 | +0.933 | 344 |
| CH | +4.13 | +4.16 | +2.420 | 319 |
| GB | +1.25 | +2.70 | +1.570 | 356 |
| US | +3.40 | +3.13 | +3.037 | 356 |

## Labels (card's reading rule)

- CA: (a) P 35.2%; shifted families available 2, t obs >= their 95% t: False: **ordinary**.
- CH: (a) P 0.8%; shifted families available 2, t obs >= their 95% t: True: **unusual**.
- GB: (a) P 17.7%; shifted families available 2, t obs >= their 95% t: False: **ordinary**.
- US: (a) P 1.8%; shifted families available 2, t obs >= their 95% t: True: **unusual**.
- Panel: joint P(max_i t_i >= 4.13) 1.9%: **unusual**.
