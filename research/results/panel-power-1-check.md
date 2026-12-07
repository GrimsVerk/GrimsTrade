# panel-power-1: code check (before any draw), 2026-12-07 09:55 UTC

| Gate | real t (vectorised) | linear t at beta 0 = dk_t, k 0 and 40 shifts (max abs diff) | planted t = dk_t on explicit y' (max abs diff) | first 1,000 S t = stored | first 500 SI t = stored | passes |
|---|---:|---:|---:|---:|---:|---|
| W39 | +0.1734 | 0.0e+00 | 4.3e-13 | 3.3e-14 | - | **yes** |
| W55 | -1.3673 | 0.0e+00 | 1.1e-13 | 0.0e+00 | 3.3e-16 | **yes** |
| W56 | -2.2378 | 0.0e+00 | 5.0e-14 | 0.0e+00 | 6.7e-16 | **yes** |
| W53 | -2.7122 | 0.0e+00 | 3.6e-14 | 0.0e+00 | 6.7e-16 | **yes** |

All pass: **yes**.
