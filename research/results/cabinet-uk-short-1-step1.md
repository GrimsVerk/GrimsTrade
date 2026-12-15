# cabinet-uk-short-1 step 1: dose-only R1 power of design A1 (no outcome read)

Bar 0.10 / 150 mechanisms, z 3.209. Code `research/lib/cabinetukshort1.py`; engine `shortrateuklong1.guard_power` (unchanged) through `longdatashorthold1`. Synthetic outcomes only. Power in %, at the design's own null critical value (100,000 null draws, 2,000 power draws); reading (i) mean t, (ii) direct annualised Sharpe. Run (A): the engine's 500-draw ratio probe; run (B): the 50,000-draw seed-stable probe seeded by the run seed (#614). Both bind (card).

Position P(t) = D(t-2) (event month held one month): rows 2592, 216.0 years; non-zero rows 1.62%; acf1 0.008, acf2 -0.016, acf3 -0.016, acf12 0.008. Event months over the whole defined dose span (1716-01 .. 1920-12 and 1950-01 .. 1975-12, `cabinetuklong1.event_months`): 46; of these 42 enter the leg's position (the other four, 1717-04, 1718-03, 1955-04, 1957-01, serve the placebo calendars only).

## Run (A): 500-draw ratio probe

| Seed | Cell | Years | Own crit | Ratio t / s | IR 0.15 (i) / (ii) | **IR 0.30 (i)** | **IR 0.30 (ii)** | IR 0.50 (i) / (ii) | analytic 0.30 |
|---:|---|---:|---:|---|---|---:|---:|---|---:|
| 1313 | Gaussian | 216.0 | 3.456 | 1.039 / 0.844 | 13.2 / 24.9 | 78.7 | 95.2 | 100.0 / 100.0 | 83.0 |
| 1313 | t(4) | 216.0 | 3.378 | 1.065 / 0.833 | 15.4 / 31.8 | 77.4 | 95.0 | 99.2 / 99.9 | 84.9 |
| 1313 | slow20 | 216.0 | 3.504 | 1.042 / 0.827 | 11.9 / 24.6 | 74.2 | 95.2 | 100.0 / 100.0 | 81.7 |
| 1313 | stale | 216.0 | 3.508 | 1.049 / 0.830 | 11.2 / 25.0 | 76.8 | 96.9 | 100.0 / 100.0 | 81.6 |
| 9071 | Gaussian | 216.0 | 3.487 | 1.033 / 0.842 | 12.0 / 22.9 | 78.6 | 95.3 | 100.0 / 100.0 | 82.2 |
| 9071 | t(4) | 216.0 | 3.448 | 1.076 / 0.859 | 13.0 / 27.1 | 76.2 | 93.7 | 99.5 / 99.9 | 83.2 |
| 9071 | slow20 | 216.0 | 3.471 | 1.027 / 0.845 | 12.6 / 22.9 | 78.0 | 95.1 | 100.0 / 100.0 | 82.6 |
| 9071 | stale | 216.0 | 3.497 | 1.050 / 0.835 | 10.4 / 24.4 | 78.0 | 95.7 | 100.0 / 100.0 | 81.9 |
| 5557 | Gaussian | 216.0 | 3.497 | 1.044 / 0.825 | 11.5 / 25.1 | 77.6 | 96.0 | 100.0 / 100.0 | 81.9 |
| 5557 | t(4) | 216.0 | 3.410 | 1.057 / 0.839 | 13.2 / 27.4 | 79.9 | 95.3 | 99.6 / 99.8 | 84.1 |
| 5557 | slow20 | 216.0 | 3.591 | 1.028 / 0.833 | 9.3 / 20.0 | 73.5 | 93.8 | 99.8 / 100.0 | 79.3 |
| 5557 | stale | 216.0 | 3.473 | 1.030 / 0.829 | 12.0 / 23.8 | 80.1 | 96.3 | 100.0 / 100.0 | 82.5 |
| 2468 | Gaussian | 216.0 | 3.555 | 1.029 / 0.828 | 11.4 / 23.0 | 77.9 | 95.5 | 100.0 / 100.0 | 80.4 |
| 2468 | t(4) | 216.0 | 3.430 | 1.052 / 0.830 | 13.9 / 29.5 | 79.1 | 95.1 | 99.5 / 100.0 | 83.6 |
| 2468 | slow20 | 216.0 | 3.608 | 1.036 / 0.839 | 10.4 / 20.6 | 75.3 | 94.0 | 100.0 / 100.0 | 78.8 |
| 2468 | stale | 216.0 | 3.526 | 1.043 / 0.833 | 12.2 / 23.8 | 75.5 | 95.0 | 100.0 / 100.0 | 81.2 |

Lower reading per seed (lowest at pooled IR 0.30 over the four cells and both readings):

| Seed | Lower reading | Cell, reading | At least 0.70 |
|---:|---:|---|---|
| 1313 | 74.2 | slow20, mean-t | yes |
| 9071 | 76.2 | t(4), mean-t | yes |
| 5557 | 73.5 | slow20, mean-t | yes |
| 2468 | 75.3 | slow20, mean-t | yes |

Run guard figure: **73.5%**; every seed at least 70%: **yes**.

## Run (B): 50,000-draw seed-stable probe (binding)

| Seed | Cell | Years | Own crit | Ratio t / s | IR 0.15 (i) / (ii) | **IR 0.30 (i)** | **IR 0.30 (ii)** | IR 0.50 (i) / (ii) | analytic 0.30 |
|---:|---|---:|---:|---|---|---:|---:|---|---:|
| 1313 | Gaussian | 216.0 | 3.456 | 1.038 / 0.835 | 13.2 / 26.2 | 78.8 | 95.7 | 100.0 / 100.0 | 83.0 |
| 1313 | t(4) | 216.0 | 3.378 | 1.066 / 0.846 | 15.4 / 30.6 | 77.3 | 94.3 | 99.2 / 99.9 | 84.9 |
| 1313 | slow20 | 216.0 | 3.504 | 1.033 / 0.834 | 12.2 / 24.2 | 75.5 | 94.8 | 100.0 / 100.0 | 81.7 |
| 1313 | stale | 216.0 | 3.508 | 1.045 / 0.836 | 11.5 / 24.6 | 77.9 | 96.5 | 100.0 / 100.0 | 81.6 |
| 9071 | Gaussian | 216.0 | 3.487 | 1.035 / 0.834 | 12.0 / 23.8 | 78.3 | 95.9 | 100.0 / 100.0 | 82.2 |
| 9071 | t(4) | 216.0 | 3.448 | 1.068 / 0.846 | 13.2 / 28.3 | 76.8 | 94.8 | 99.5 / 99.9 | 83.2 |
| 9071 | slow20 | 216.0 | 3.471 | 1.028 / 0.832 | 12.5 / 24.5 | 77.8 | 96.0 | 100.0 / 100.0 | 82.6 |
| 9071 | stale | 216.0 | 3.497 | 1.042 / 0.834 | 10.9 / 24.4 | 78.8 | 95.7 | 100.0 / 100.0 | 81.9 |
| 5557 | Gaussian | 216.0 | 3.497 | 1.035 / 0.832 | 12.0 / 24.4 | 78.8 | 95.6 | 100.0 / 100.0 | 81.9 |
| 5557 | t(4) | 216.0 | 3.410 | 1.068 / 0.850 | 12.3 / 26.6 | 78.8 | 94.6 | 99.6 / 99.8 | 84.1 |
| 5557 | slow20 | 216.0 | 3.591 | 1.028 / 0.833 | 9.3 / 20.1 | 73.7 | 93.9 | 99.8 / 100.0 | 79.3 |
| 5557 | stale | 216.0 | 3.473 | 1.041 / 0.832 | 11.4 / 23.8 | 79.3 | 96.1 | 100.0 / 100.0 | 82.5 |
| 2468 | Gaussian | 216.0 | 3.555 | 1.039 / 0.834 | 11.0 / 22.2 | 76.8 | 95.3 | 100.0 / 100.0 | 80.4 |
| 2468 | t(4) | 216.0 | 3.430 | 1.065 / 0.843 | 13.2 / 28.1 | 77.8 | 94.7 | 99.5 / 100.0 | 83.6 |
| 2468 | slow20 | 216.0 | 3.608 | 1.029 / 0.832 | 10.7 / 21.3 | 76.2 | 94.7 | 100.0 / 100.0 | 78.8 |
| 2468 | stale | 216.0 | 3.526 | 1.044 / 0.832 | 12.1 / 24.0 | 75.3 | 95.0 | 100.0 / 100.0 | 81.2 |

Lower reading per seed (lowest at pooled IR 0.30 over the four cells and both readings):

| Seed | Lower reading | Cell, reading | At least 0.70 |
|---:|---:|---|---|
| 1313 | 75.5 | slow20, mean-t | yes |
| 9071 | 76.8 | t(4), mean-t | yes |
| 5557 | 73.7 | slow20, mean-t | yes |
| 2468 | 75.3 | stale, mean-t | yes |

Run guard figure: **73.7%**; every seed at least 70%: **yes**.

## Step-1 stop rule (card): the lower reading per seed, both runs

| Seed | Run (A) 500 draws | Run (B) 50,000 draws | Lower | #612 (500 draws; shown) |
|---:|---:|---:|---:|---:|
| 1313 | 74.2 | 75.5 | **74.2** | 74.2 |
| 9071 | 76.2 | 76.8 | **76.2** | 76.2 |
| 5557 | 73.5 | 73.7 | **73.5** | 73.5 |
| 2468 | 75.3 | 75.3 | **75.3** | - |

- Guard figure (lowest over seeds and both runs): **73.5%** (run (A) 73.5%, run (B) 73.7%).
- Twice the earlier best (power-floor-1: W41 10.5%, W41n 2.7%): 21.0%. Shown, never deciding: twice #607's step-1 figure = 93.6%.
- Own simulated null critical value for step 2 (largest over cells, seeds and both runs): **3.608**.
- **GO (every seed at least 0.70 in both runs): step 2 may run after a fresh review of the card**. No outcome read.

## Amendment A: step 1 re-run with the placebo rank modelled (binding)

Pass rule simulated: t >= the own null critical value AND rank <= 2 of 41 among the 40 earlier-dose calendars D(t-2-k), k = 25, 27, ..., 103 (`powercalib1.calendars_bt`, the same noise draw in every calendar; ties and undefined calendars in the true calendar's favour). Same plants, probes, cells, seeds, 2,000 power and 100,000 null draws as step 1, in the same random order: the 'crit only' columns reproduce step 1's figures.

| Seed | Cell | Own crit | Size of the joint rule at IR 0 | Run | IR 0.30 crit only (i) / (ii) | **IR 0.30 with rank (i)** | **IR 0.30 with rank (ii)** | IR 0.15 / 0.50 with rank (i) |
|---:|---|---:|---:|---:|---|---:|---:|---|
| 1313 | Gaussian | 3.456 | 0.100% | 500 | 78.7 / 95.2 | 78.7 | 95.2 | 13.2 / 100.0 |
| 1313 | Gaussian | 3.456 | 0.100% | 50,000 | 78.8 / 95.7 | 78.8 | 95.7 | 13.2 / 100.0 |
| 1313 | t(4) | 3.378 | 0.000% | 500 | 77.4 / 95.0 | 77.4 | 95.0 | 15.4 / 99.2 |
| 1313 | t(4) | 3.378 | 0.000% | 50,000 | 77.3 / 94.3 | 77.3 | 94.3 | 15.4 / 99.2 |
| 1313 | slow20 | 3.504 | 0.200% | 500 | 74.2 / 95.2 | 74.2 | 95.2 | 11.9 / 100.0 |
| 1313 | slow20 | 3.504 | 0.200% | 50,000 | 75.5 / 94.8 | 75.5 | 94.8 | 12.2 / 100.0 |
| 1313 | stale | 3.508 | 0.050% | 500 | 76.8 / 96.9 | 76.8 | 96.9 | 11.2 / 100.0 |
| 1313 | stale | 3.508 | 0.050% | 50,000 | 77.9 / 96.5 | 77.9 | 96.5 | 11.5 / 100.0 |
| 9071 | Gaussian | 3.487 | 0.050% | 500 | 78.6 / 95.3 | 78.6 | 95.3 | 12.0 / 100.0 |
| 9071 | Gaussian | 3.487 | 0.050% | 50,000 | 78.3 / 95.9 | 78.3 | 95.9 | 12.0 / 100.0 |
| 9071 | t(4) | 3.448 | 0.000% | 500 | 76.2 / 93.7 | 76.2 | 93.7 | 13.0 / 99.5 |
| 9071 | t(4) | 3.448 | 0.000% | 50,000 | 76.8 / 94.8 | 76.8 | 94.8 | 13.2 / 99.5 |
| 9071 | slow20 | 3.471 | 0.200% | 500 | 78.0 / 95.1 | 78.0 | 95.1 | 12.6 / 100.0 |
| 9071 | slow20 | 3.471 | 0.200% | 50,000 | 77.8 / 96.0 | 77.8 | 96.0 | 12.5 / 100.0 |
| 9071 | stale | 3.497 | 0.050% | 500 | 78.0 / 95.7 | 78.0 | 95.7 | 10.4 / 100.0 |
| 9071 | stale | 3.497 | 0.050% | 50,000 | 78.8 / 95.7 | 78.8 | 95.7 | 10.9 / 100.0 |
| 5557 | Gaussian | 3.497 | 0.050% | 500 | 77.6 / 96.0 | 77.6 | 96.0 | 11.5 / 100.0 |
| 5557 | Gaussian | 3.497 | 0.050% | 50,000 | 78.8 / 95.6 | 78.8 | 95.6 | 12.0 / 100.0 |
| 5557 | t(4) | 3.410 | 0.150% | 500 | 79.9 / 95.3 | 79.9 | 95.3 | 13.2 / 99.6 |
| 5557 | t(4) | 3.410 | 0.150% | 50,000 | 78.8 / 94.6 | 78.8 | 94.6 | 12.3 / 99.6 |
| 5557 | slow20 | 3.591 | 0.100% | 500 | 73.5 / 93.8 | 73.5 | 93.8 | 9.3 / 99.8 |
| 5557 | slow20 | 3.591 | 0.100% | 50,000 | 73.7 / 93.9 | 73.7 | 93.9 | 9.3 / 99.8 |
| 5557 | stale | 3.473 | 0.200% | 500 | 80.1 / 96.3 | 80.1 | 96.3 | 12.0 / 100.0 |
| 5557 | stale | 3.473 | 0.200% | 50,000 | 79.3 / 96.1 | 79.3 | 96.1 | 11.4 / 100.0 |
| 2468 | Gaussian | 3.555 | 0.200% | 500 | 77.9 / 95.5 | 77.9 | 95.5 | 11.4 / 100.0 |
| 2468 | Gaussian | 3.555 | 0.200% | 50,000 | 76.8 / 95.3 | 76.8 | 95.3 | 11.0 / 100.0 |
| 2468 | t(4) | 3.430 | 0.050% | 500 | 79.1 / 95.1 | 79.1 | 95.1 | 13.9 / 99.5 |
| 2468 | t(4) | 3.430 | 0.050% | 50,000 | 77.8 / 94.7 | 77.8 | 94.7 | 13.2 / 99.5 |
| 2468 | slow20 | 3.608 | 0.050% | 500 | 75.3 / 94.0 | 75.3 | 94.0 | 10.4 / 100.0 |
| 2468 | slow20 | 3.608 | 0.050% | 50,000 | 76.2 / 94.7 | 76.2 | 94.7 | 10.7 / 100.0 |
| 2468 | stale | 3.526 | 0.050% | 500 | 75.5 / 95.0 | 75.5 | 95.0 | 12.2 / 100.0 |
| 2468 | stale | 3.526 | 0.050% | 50,000 | 75.3 / 95.0 | 75.3 | 95.0 | 12.1 / 100.0 |

Lower reading per seed (rank modelled; lowest at pooled IR 0.30 over the four cells and both readings):

| Seed | Run (A) 500 draws | Run (B) 50,000 draws | Lower | Step 1 without the rank (lower; shown) |
|---:|---|---|---:|---:|
| 1313 | 74.2 (slow20, mean-t) | 75.5 (slow20, mean-t) | **74.2** | 74.2 |
| 9071 | 76.2 (t(4), mean-t) | 76.8 (t(4), mean-t) | **76.2** | 76.2 |
| 5557 | 73.5 (slow20, mean-t) | 73.7 (slow20, mean-t) | **73.5** | 73.5 |
| 2468 | 75.3 (slow20, mean-t) | 75.3 (stale, mean-t) | **75.3** | 75.3 |

- Guard figure with the rank (lowest over seeds and both runs): **73.5%**; every seed at least 70% in both runs: **yes**; twice the earlier best 21.0%.
- Own simulated null critical value (unchanged): **3.608**.
- **GO (amendment A): step 2 may run after a fresh review of the card**. No outcome read.
