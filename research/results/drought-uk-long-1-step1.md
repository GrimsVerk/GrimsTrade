# drought-uk-long-1 step 1: rainfall dose properties and dose-only power (no outcome read)

Bar 0.10 / 150 mechanisms, z 3.209. Code `research/lib/droughtuklong1.py`. Synthetic outcomes only; no consol yield or short rate opened. Dose: Met Office HadUKP England and Wales monthly precipitation (Alexander and Jones 2001; www.metoffice.gov.uk/hadobs), 1766-01 .. 2026-11 (3131 months on file). No rainfall value is shown here.

## Dose properties (D: standardised w-month rainfall, wet positive; Dq: mean of D over t-4 .. t-2)

| Window | Dose months | First | Last | SD D | acf1 | acf2 | acf3 | acf6 | acf12 | Rows (Dq) | acf1 Dq | acf3 Dq | acf12 Dq |
|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 6-month | 2338 | 1767-01 | 1961-10 | 0.997 | 0.841 | 0.675 | 0.515 | 0.014 | -0.010 | 2336 | 0.937 | 0.599 | -0.015 |
| 3-month | 2338 | 1767-01 | 1961-10 | 0.997 | 0.683 | 0.347 | 0.036 | -0.001 | 0.000 | 2336 | 0.850 | 0.242 | -0.000 |
| 12-month | 2338 | 1767-01 | 1961-10 | 0.997 | 0.924 | 0.842 | 0.763 | 0.504 | -0.046 | 2336 | 0.972 | 0.818 | -0.013 |

By era (6-month dose; mean and SD against the 1767-1961 climatology):

| Era | Dose months | Mean | SD | acf1 | acf12 |
|---|---:|---:|---:|---:|---:|
| to 1815 | 584 | -0.085 | 1.016 | 0.839 | 0.043 |
| 1816-1846 | 372 | +0.034 | 0.864 | 0.807 | 0.038 |
| 1847-1913 | 804 | -0.034 | 1.004 | 0.853 | -0.033 |
| 1914-end | 574 | +0.114 | 1.039 | 0.842 | -0.069 |

## Power at a pooled (per-year) IR, against each design's own null critical value

Reading (i): mean t / sqrt(years); reading (ii): direct annualised Sharpe of the implied position. Power in %: at z / at the own critical value.

| Design | Cell | Years | Rows | Own crit (null draws) | pooled / per-market (i) | (ii) | IR 0.15 (i) | (ii) | **IR 0.30 (i)** | **(ii)** | IR 0.50 (i) | (ii) | analytic IR 0.30 at crit |
|---|---|---:|---:|---|---:|---:|---|---|---|---|---|---|---:|
| untouched 1767-1961 (guard) | Gaussian | 194.7 | 2336 | 3.318 (100,000) | 1.014 | 1.008 | 14.0 / 11.7 | 14.4 / 11.9 | 82.4 / 80.2 | 83.5 / 80.6 | 100.0 / 100.0 | 100.0 / 100.0 | 80.7 |
| untouched 1767-1961 (guard) | t(4) | 194.7 | 2336 | 3.316 (100,000) | 1.015 | 0.977 | 14.1 / 12.1 | 16.2 / 13.7 | 82.7 / 79.8 | 86.2 / 83.7 | 100.0 / 100.0 | 100.0 / 100.0 | 80.8 |
| untouched 1767-1961 (guard) | slow20 | 194.7 | 2336 | 3.398 (100,000) | 0.745 | 1.008 | 15.0 / 11.5 | 6.0 / 4.0 | 81.5 / 77.2 | 45.5 / 38.5 | 100.0 / 100.0 | 96.5 / 94.2 | 78.5 |
| untouched, 3-month dose (shown) | Gaussian | 194.7 | 2336 | 3.212 (20,000) | 1.014 | 0.993 | 14.0 / 14.0 | 14.8 / 14.8 | 82.9 / 82.7 | 84.7 / 84.6 | 100.0 / 100.0 | 100.0 / 100.0 | 83.5 |
| untouched, 12-month dose (shown) | Gaussian | 194.7 | 2336 | 3.187 (20,000) | 1.015 | 1.015 | 13.9 / 14.1 | 13.8 / 14.1 | 81.8 / 82.4 | 81.8 / 82.3 | 100.0 / 100.0 | 100.0 / 100.0 | 84.1 |
| outcome months to 1846-06 (shown) | Gaussian | 79.2 | 950 | 3.523 (20,000) | 1.030 | 0.985 | 3.3 / 2.1 | 4.0 / 2.2 | 29.1 / 19.5 | 34.1 / 23.1 | 87.3 / 80.8 | 90.5 / 84.5 | 19.7 |
| whole span 1767-2015 (shown; includes W32 / R32 years) | Gaussian | 248.2 | 2978 | 3.222 (20,000) | 1.004 | 0.991 | 20.6 / 20.2 | 21.3 / 20.9 | 93.8 / 93.6 | 94.3 / 94.2 | 100.0 / 100.0 | 100.0 / 100.0 | 93.4 |

## Step-1 stop rule (card)

- Guard figure: lowest power at pooled IR 0.30 over the three cells and both readings, untouched leg, own critical value: **38.5%**.
- Earlier best (power-floor-1, W32 / R32 lower readings): 0.6%; twice: 1.2%.
- Needs >= 70% and >= twice the earlier best: **STOP at step 1**.
