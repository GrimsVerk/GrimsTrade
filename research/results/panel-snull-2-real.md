# panel-snull-2: reproduction (before any null), 2026-12-02 23:41 UTC

Record (t, rows) from `paneltdrop1.load_gate`. Shifted rank: 1 + shifts strictly beyond the true t on the predicted side. Pooled acf1: within-market lag-1 autocorrelation of the dose over all its defined periods, not only the gate rows (so it can differ from a record's acf on gate rows: W63 0.722 here, 0.694 on its rows). Period means: largest abs mean of the dose across markets by period (about 0 = demeaned by period).

| Gate | record t / rows | rebuilt b | rebuilt t | rows | reproduces | shifted rank | gating surrogate rank | markets in dose (rows) | periods | pooled acf1 | max abs period mean | S demeaned |
|---|---|---:|---:|---:|---|---|---|---|---:|---:|---:|---|
| W38 | -1.88 / 355 | -0.0236 | -1.8753 | 355 | **yes** | 3 of 21 | n/a | 17 (14) | 67 | +0.504 | 1.51e+00 | no |
| W39 | +0.17 / 1,285 | +0.0023 | +0.1734 | 1,285 | **yes** | 19 of 41 | n/a | 17 (16) | 140 | +0.879 | 1.96e+00 | no |
| W41 | -1.74 / 9,300 | -1.6627 | -1.7372 | 9,300 | **yes** | 41 of 41 | n/a | 18 (18) | 1472 | +0.008 | 2.86e-01 | no |
| W41n | -1.27 / 305 | -2.8947 | -1.2730 | 305 | **yes** | 5 of 21 | n/a | 15 (13) | 59 | +0.092 | 6.67e-01 | no |
| W50 | +0.39 / 534 | +2.4373 | +0.3923 | 534 | **yes** | 4 of 13 | 12 of 41 | 21 (20) | 28 | -0.123 | 1.11e-17 | yes |
| W63 | -0.70 / 2,461 | -1.9661 | -0.6975 | 2,461 | **yes** | 24 of 41 | n/a | 7 (7) | 1053 | +0.722 | 3.33e-17 | yes |
