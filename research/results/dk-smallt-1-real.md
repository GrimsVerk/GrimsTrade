# dk-smallt-1: reproduction and critical values (before any cell), 2026-12-03 03:15 UTC

| Design | record t / rows | gate's own fit t | rebuilt t (gatenull5.dk_t) | rows | reproduces | first 1,000 S t = stored (max abs diff) | T | G (grid) | L | b | t2 | FB | FBs | T1 | Tk |
|---|---|---:|---:|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| W38 | -1.8753 / 355 | -1.875289 | -1.875289 | 355 | **yes** | **yes** (3.0e-14) | 30 | 44 | 2 | 0.100 | 2.000 | 2.243 | 2.230 | 2.045 | 2.060 |
| W39 | +0.1734 / 1,285 | +0.173413 | +0.173413 | 1,285 | **yes** | **yes** (3.3e-14) | 88 | 96 | 2 | 0.034 | 2.000 | 2.050 | 2.043 | 1.988 | 1.989 |
| W53 | -2.7122 / 3,114 | -2.712229 | -2.712229 | 3,114 | **yes** | **yes** (0.0e+00) | 187 | 187 | 6 | 0.037 | 2.000 | 2.059 | 2.050 | 1.973 | 1.973 |

Reproduces: rebuilt t = the gate's own fit within 1e-06, = the 4-decimal record within 5e-05, rows exact. T: periods with rows (used for b and the degrees of freedom); G: the calendar grid the DK lags run on (empty periods are zero scores). FB: `forward._ref` fixed-b (Student-t approximation); FBs: fixed-b asymptotic by simulation (100,000 paths of 1,000). T1: t_{T-1}; Tk: t_{T-k}, k = non-dummy columns + 1.
