# drought-uk-short-1 step 1: dose-only R1 power of design B1 (no outcome read)

Bar 0.10 / 150 mechanisms, z 3.209. Code `research/lib/droughtukshort1.py`; engine `shortrateuklong1.guard_power` (unchanged) through `longdatashorthold1`. Synthetic outcomes only. Power in %, at the design's own null critical value (100,000 null draws, 2,000 power draws); reading (i) mean t, (ii) direct annualised Sharpe.

Position P(t) = D1(t-2): rows 2336, 194.7 years; acf1 0.046, acf2 -0.012, acf3 0.009, acf12 -0.014.

Ratio probe: 500 draws (the engine default; this run preceded the merge of r1-persistence-map-1's seed-stable probe).

## Power by seed and cell

| Seed | Cell | Years | Own crit | Ratio t / s | IR 0.15 (i) / (ii) | **IR 0.30 (i)** | **IR 0.30 (ii)** | IR 0.50 (i) / (ii) | analytic 0.30 |
|---:|---|---:|---:|---|---|---:|---:|---|---:|
| 1313 | Gaussian | 194.7 | 3.225 | 1.008 / 0.994 | 13.2 / 14.0 | 83.0 | 84.3 | 100.0 / 100.0 | 83.2 |
| 1313 | t(4) | 194.7 | 3.198 | 1.008 / 0.997 | 15.0 / 15.8 | 84.0 | 85.5 | 100.0 / 100.0 | 83.8 |
| 1313 | slow20 | 194.7 | 3.206 | 0.997 / 1.017 | 12.7 / 12.0 | 82.5 | 80.7 | 100.0 / 100.0 | 83.6 |
| 1313 | stale | 194.7 | 3.262 | 1.001 / 0.986 | 12.8 / 13.7 | 81.6 | 83.0 | 100.0 / 100.0 | 82.2 |
| 9071 | Gaussian | 194.7 | 3.243 | 1.009 / 0.989 | 11.5 / 11.9 | 82.0 | 84.4 | 100.0 / 100.0 | 82.7 |
| 9071 | t(4) | 194.7 | 3.262 | 1.008 / 0.998 | 13.1 / 13.6 | 81.7 | 82.3 | 100.0 / 100.0 | 82.2 |
| 9071 | slow20 | 194.7 | 3.255 | 0.997 / 0.975 | 12.4 / 13.5 | 82.5 | 85.3 | 100.0 / 100.0 | 82.4 |
| 9071 | stale | 194.7 | 3.262 | 0.996 / 0.986 | 11.9 / 12.2 | 82.0 | 83.2 | 100.0 / 100.0 | 82.2 |
| 5557 | Gaussian | 194.7 | 3.259 | 1.006 / 0.979 | 11.8 / 12.7 | 81.3 | 84.4 | 100.0 / 100.0 | 82.3 |
| 5557 | t(4) | 194.7 | 3.311 | 1.007 / 1.002 | 11.8 / 12.2 | 80.3 | 81.0 | 100.0 / 100.0 | 80.9 |
| 5557 | slow20 | 194.7 | 3.268 | 0.996 / 0.980 | 12.0 / 12.9 | 81.4 | 83.5 | 100.0 / 100.0 | 82.0 |
| 5557 | stale | 194.7 | 3.255 | 0.995 / 0.992 | 12.2 / 12.4 | 81.0 | 81.2 | 100.0 / 100.0 | 82.4 |
| 2468 | Gaussian | 194.7 | 3.258 | 1.007 / 0.990 | 12.6 / 13.3 | 80.7 | 82.3 | 100.0 / 100.0 | 82.3 |
| 2468 | t(4) | 194.7 | 3.240 | 1.009 / 1.010 | 13.4 / 13.3 | 83.2 | 83.2 | 100.0 / 100.0 | 82.8 |
| 2468 | slow20 | 194.7 | 3.265 | 0.993 / 0.996 | 11.7 / 11.7 | 81.2 | 81.0 | 100.0 / 100.0 | 82.1 |
| 2468 | stale | 194.7 | 3.228 | 0.996 / 0.993 | 13.5 / 13.7 | 81.3 | 81.7 | 100.0 / 100.0 | 83.1 |

## Lower reading per seed (lowest at pooled IR 0.30 over the four cells and both readings)

| Seed | Lower reading | Cell, reading | At least 0.70 |
|---:|---:|---|---|
| 1313 | 80.7 | slow20, direct-Sharpe | yes |
| 9071 | 81.7 | t(4), mean-t | yes |
| 5557 | 80.3 | t(4), mean-t | yes |
| 2468 | 80.7 | Gaussian, mean-t | yes |

## Step-1 stop rule (card)

- Guard figure (lowest over seeds): **80.3%**; every seed at least 70%: **yes**.
- Twice the earlier best (power-floor-1: W32 0.6%, R32 0.5%): 1.2%. Shown, never deciding: twice #604's step-1 figure = 77.0%.
- Own simulated null critical value for step 2 (largest over cells and seeds): **3.311**.
- **GO: step 2 may run after a fresh review of the card (later lane; gate id from the lead)**. No outcome read.

## Amendment A (c): the same step 1 with the 50,000-draw seed-stable probe (binding)

Bar 0.10 / 150 mechanisms, z 3.209. Code `research/lib/droughtukshort1.py`; engine `shortrateuklong1.guard_power` (unchanged) through `longdatashorthold1`. Synthetic outcomes only. Power in %, at the design's own null critical value (100,000 null draws, 2,000 power draws); reading (i) mean t, (ii) direct annualised Sharpe.

Position P(t) = D1(t-2): rows 2336, 194.7 years; acf1 0.046, acf2 -0.012, acf3 0.009, acf12 -0.014.

Ratio probe: 50,000 draws seeded by the run seed (r1-persistence-map-1's seed-stable probe, amendment A (c)).

## Power by seed and cell

| Seed | Cell | Years | Own crit | Ratio t / s | IR 0.15 (i) / (ii) | **IR 0.30 (i)** | **IR 0.30 (ii)** | IR 0.50 (i) / (ii) | analytic 0.30 |
|---:|---|---:|---:|---|---|---:|---:|---|---:|
| 1313 | Gaussian | 194.7 | 3.225 | 1.009 / 0.995 | 13.2 / 14.0 | 83.0 | 84.3 | 100.0 / 100.0 | 83.2 |
| 1313 | t(4) | 194.7 | 3.198 | 1.013 / 0.997 | 14.7 / 15.8 | 83.2 | 85.5 | 100.0 / 100.0 | 83.8 |
| 1313 | slow20 | 194.7 | 3.206 | 1.001 / 0.991 | 12.4 / 13.2 | 82.2 | 83.2 | 100.0 / 100.0 | 83.6 |
| 1313 | stale | 194.7 | 3.262 | 1.001 / 0.990 | 12.8 / 13.6 | 81.6 | 82.7 | 100.0 / 100.0 | 82.2 |
| 9071 | Gaussian | 194.7 | 3.243 | 1.005 / 0.991 | 11.5 / 11.8 | 82.5 | 84.2 | 100.0 / 100.0 | 82.7 |
| 9071 | t(4) | 194.7 | 3.262 | 1.003 / 0.996 | 13.4 / 13.7 | 82.1 | 82.5 | 100.0 / 100.0 | 82.2 |
| 9071 | slow20 | 194.7 | 3.255 | 0.996 / 0.991 | 12.6 / 12.8 | 82.7 | 83.5 | 100.0 / 100.0 | 82.4 |
| 9071 | stale | 194.7 | 3.262 | 0.999 / 0.992 | 11.9 / 12.0 | 81.7 | 82.5 | 100.0 / 100.0 | 82.2 |
| 5557 | Gaussian | 194.7 | 3.259 | 1.008 / 0.994 | 11.7 / 12.3 | 81.0 | 82.5 | 100.0 / 100.0 | 82.3 |
| 5557 | t(4) | 194.7 | 3.311 | 1.010 / 0.996 | 11.7 / 12.6 | 80.0 | 81.5 | 100.0 / 100.0 | 80.9 |
| 5557 | slow20 | 194.7 | 3.268 | 0.999 / 0.993 | 11.9 / 12.2 | 81.2 | 82.0 | 100.0 / 100.0 | 82.0 |
| 5557 | stale | 194.7 | 3.255 | 0.999 / 0.994 | 11.9 / 12.2 | 80.5 | 81.1 | 100.0 / 100.0 | 82.4 |
| 2468 | Gaussian | 194.7 | 3.258 | 1.006 / 0.997 | 12.7 / 13.1 | 80.8 | 81.7 | 100.0 / 100.0 | 82.3 |
| 2468 | t(4) | 194.7 | 3.240 | 1.006 / 0.996 | 13.5 / 13.9 | 83.4 | 84.5 | 100.0 / 100.0 | 82.8 |
| 2468 | slow20 | 194.7 | 3.265 | 0.996 / 0.991 | 11.7 / 11.7 | 81.0 | 81.5 | 100.0 / 100.0 | 82.1 |
| 2468 | stale | 194.7 | 3.228 | 1.000 / 0.997 | 13.3 / 13.5 | 80.9 | 81.2 | 100.0 / 100.0 | 83.1 |

## Lower reading per seed (lowest at pooled IR 0.30 over the four cells and both readings)

| Seed | Lower reading | Cell, reading | At least 0.70 |
|---:|---:|---|---|
| 1313 | 81.6 | stale, mean-t | yes |
| 9071 | 81.7 | stale, mean-t | yes |
| 5557 | 80.0 | t(4), mean-t | yes |
| 2468 | 80.8 | Gaussian, mean-t | yes |

## Step-1 stop rule (card)

- Guard figure (lowest over seeds): **80.0%**; every seed at least 70%: **yes**.
- Twice the earlier best (power-floor-1: W32 0.6%, R32 0.5%): 1.2%. Shown, never deciding: twice #604's step-1 figure = 77.0%.
- Own simulated null critical value for step 2 (largest over cells and seeds): **3.311**.
- **GO: step 2 may run after a fresh review of the card (later lane; gate id from the lead)**. No outcome read.

## Binding result (amendment A)

- Binding guard figure (50,000-draw probe run, lowest over cells, readings and seeds): **80.0%**; 500-draw run: 80.3%. Shown: the review's own probe figure (seeds 1313 and 5557) 80.0%.
- Own simulated null critical value for step 2: **3.311** (the probe does not move it).
- **GO (both runs pass on every seed): step 2 may run after a fresh review of the card**. No outcome read.
