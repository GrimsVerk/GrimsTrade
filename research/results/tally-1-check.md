# tally-1: reproduction (before any draw), 2026-12-07 14:36 UTC

| Design | rows | DK lags | real t (vectorised) | shifts (rank need) | first 1,000 S t = stored (max abs diff) | passes |
|---|---:|---:|---:|---|---:|---|
| W38 | 355 | 2 | -1.875289 | 20 (k 4..23; 2 of 21) | 3.0e-14 | **yes** |
| W54 | 3,077 | 6 | -1.200999 | 40 (k 13..52; 2 of 41) | 0.0e+00 | **yes** |
| W57 | 710 | 1 | +1.911069 | 20 (k 2..21; 1 of 21) | 1.8e-15 | **yes** |
| W59 | 3,030 | 6 | -0.229419 | 40 (k 13..52; 2 of 41) | 0.0e+00 | **yes** |

All pass: **yes**.
