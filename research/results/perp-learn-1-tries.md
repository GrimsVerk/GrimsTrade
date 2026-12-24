# perp-learn-1: every try

Same columns as `../tries.md`. The rows belong in that file; it is over the 1 MB limit of the push check, so they wait here
until a lead merges them. Until then the project-wide count does not include them.

| UTC time | Idea | Variant | Kind | Period | From | To | Sharpe | Return | Max DD | Turnover/yr |
|---|---|---|---|---|---|---|---:|---:|---:|---:|
| 2026-12-22 21:00 | perp-learn-1 | three-signal mix rebuilt as the trial built it, 10 bp | baseline | heldout | 2025-01-01 | 2026-11-30 | 1.00 | +8.7%/yr | - | 40 |
| 2026-12-22 21:20 | perp-learn-1 | straight-line policy, yearly return for risk by gradients, 33 inputs, fit 2020-09..2022-12, scored 2023-24 | variant | train | 2023-01-01 | 2024-12-31 | -0.13 | - | - | - |
| 2026-12-22 21:19 | perp-learn-1 | 33 single ranked inputs at two holding times, fit years only, looked at before the card | screen | train | 2020-09-01 | 2024-12-31 | - | - | - | - |
| 2026-12-22 21:25 | perp-learn-1 | mix beta-hedged | robustness | train | 2020-09-01 | 2024-12-31 | 1.40 | +20.8%/yr | 17.3% | 97 |
| 2026-12-22 21:30 | perp-learn-1 | G1 lin l=0.1 k=0, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 1.16 | - | - | 449 |
| 2026-12-22 21:30 | perp-learn-1 | G1 lin l=0.1 k=1, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.63 | - | - | 104 |
| 2026-12-22 21:30 | perp-learn-1 | G1 lin l=0.1 k=5, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.27 | - | - | 67 |
| 2026-12-22 21:30 | perp-learn-1 | G1 lin l=0.3 k=0, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 1.58 | - | - | 379 |
| 2026-12-22 21:31 | perp-learn-1 | G1 lin l=0.3 k=1, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.67 | - | - | 104 |
| 2026-12-22 21:31 | perp-learn-1 | G3 gbdt h=4 eta=1, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | -0.01 | - | - | 749 |
| 2026-12-22 21:31 | perp-learn-1 | G3 gbdt h=4 eta=0.25, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.91 | - | - | 230 |
| 2026-12-22 21:31 | perp-learn-1 | G1 lin l=0.3 k=5, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.38 | - | - | 66 |
| 2026-12-22 21:31 | perp-learn-1 | G3 gbdt h=4 eta=0.1, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.77 | - | - | 119 |
| 2026-12-22 21:31 | perp-learn-1 | G3 gbdt h=4 eta=0.035, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.17 | - | - | 65 |
| 2026-12-22 21:31 | perp-learn-1 | G1 lin l=1 k=0, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 1.95 | - | - | 297 |
| 2026-12-22 21:31 | perp-learn-1 | G1 lin l=1 k=1, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.66 | - | - | 108 |
| 2026-12-22 21:31 | perp-learn-1 | G1 lin l=1 k=5, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.47 | - | - | 68 |
| 2026-12-22 21:31 | perp-learn-1 | G1 lin l=3 k=0, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.10 | - | - | 231 |
| 2026-12-22 21:31 | perp-learn-1 | G1 lin l=3 k=1, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.51 | - | - | 117 |
| 2026-12-22 21:31 | perp-learn-1 | G1 lin l=3 k=5, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.45 | - | - | 73 |
| 2026-12-22 21:31 | perp-learn-1 | G1 lin l=10 k=0, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.00 | - | - | 187 |
| 2026-12-22 21:31 | perp-learn-1 | G1 lin l=10 k=1, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.21 | - | - | 132 |
| 2026-12-22 21:31 | perp-learn-1 | G1 lin l=10 k=5, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.27 | - | - | 88 |
| 2026-12-22 21:31 | perp-learn-1 | G1 lin l=100 k=0, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 1.70 | - | - | 157 |
| 2026-12-22 21:31 | perp-learn-1 | G1 lin l=100 k=1, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 1.73 | - | - | 149 |
| 2026-12-22 21:31 | perp-learn-1 | G1 lin l=100 k=5, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 1.81 | - | - | 128 |
| 2026-12-22 21:35 | perp-learn-1 | G3 gbdt h=12 eta=1, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 0.90 | - | - | 509 |
| 2026-12-22 21:35 | perp-learn-1 | G3 gbdt h=12 eta=0.25, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.59 | - | - | 159 |
| 2026-12-22 21:35 | perp-learn-1 | G3 gbdt h=12 eta=0.1, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.31 | - | - | 89 |
| 2026-12-22 21:35 | perp-learn-1 | G3 gbdt h=12 eta=0.035, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 1.84 | - | - | 55 |
| 2026-12-22 21:39 | perp-learn-1 | G3 gbdt h=28 eta=1, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 0.85 | - | - | 346 |
| 2026-12-22 21:39 | perp-learn-1 | G3 gbdt h=28 eta=0.25, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 1.89 | - | - | 126 |
| 2026-12-22 21:39 | perp-learn-1 | G3 gbdt h=28 eta=0.1, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 1.68 | - | - | 78 |
| 2026-12-22 21:39 | perp-learn-1 | G3 gbdt h=28 eta=0.035, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 1.39 | - | - | 52 |
| 2026-12-22 21:42 | perp-learn-1 | G3 gbdt z4+z12 eta=0.06, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.32 | +30.5%/yr | 11.3% | 75 |
| 2026-12-22 21:42 | perp-learn-1 | G3 gbdt z4+z12 eta=0.1, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.62 | +34.2%/yr | 11.0% | 100 |
| 2026-12-22 21:42 | perp-learn-1 | G3 gbdt z4+z12 eta=0.15, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.80 | +36.4%/yr | 10.1% | 129 |
| 2026-12-22 21:42 | perp-learn-1 | G3 gbdt z4+z12+z28 eta=0.06, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.09 | +27.4%/yr | 10.9% | 68 |
| 2026-12-22 21:42 | perp-learn-1 | G3 gbdt z4+z12+z28 eta=0.1, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.37 | +30.8%/yr | 10.9% | 88 |
| 2026-12-22 21:42 | perp-learn-1 | G3 gbdt z4+z12+z28 eta=0.15, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.57 | +33.1%/yr | 10.3% | 112 |
| 2026-12-22 21:42 | perp-learn-1 | G3 gbdt raw4 eta=0.06, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.49 | +32.8%/yr | 9.6% | 86 |
| 2026-12-22 21:43 | perp-learn-1 | G3 gbdt raw4 eta=0.1, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.77 | +36.6%/yr | 9.2% | 119 |
| 2026-12-22 21:43 | perp-learn-1 | G3 gbdt raw4 eta=0.15, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.92 | +38.6%/yr | 9.4% | 158 |
| 2026-12-22 21:43 | perp-learn-1 | G3 gbdt z4 eta=0.06, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.50 | +32.9%/yr | 9.5% | 86 |
| 2026-12-22 21:43 | perp-learn-1 | G3 gbdt z4 eta=0.1, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.78 | +36.7%/yr | 9.1% | 119 |
| 2026-12-22 21:43 | perp-learn-1 | G3 gbdt z4 eta=0.15, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.92 | +38.6%/yr | 9.4% | 158 |
| 2026-12-22 22:06 | perp-learn-1 | G1 lin l=0.3 k=2, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.58 | - | - | 84 |
| 2026-12-22 22:06 | perp-learn-1 | G1 lin l=0.3 k=5, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.38 | - | - | 66 |
| 2026-12-22 22:06 | perp-learn-1 | G1 lin l=0.3 k=15, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.08 | - | - | 54 |
| 2026-12-22 22:06 | perp-learn-1 | G1 lin l=3 k=2, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.52 | - | - | 95 |
| 2026-12-22 22:06 | perp-learn-1 | G1 lin l=3 k=5, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.45 | - | - | 73 |
| 2026-12-22 22:06 | perp-learn-1 | G1 lin l=3 k=15, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.28 | - | - | 58 |
| 2026-12-22 22:07 | perp-learn-1 | G1 lin 3 speeds l=0.3 k=2, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.63 | - | - | 98 |
| 2026-12-22 22:07 | perp-learn-1 | G1 lin 3 speeds l=0.3 k=5, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.47 | - | - | 75 |
| 2026-12-22 22:07 | perp-learn-1 | G1 lin 3 speeds l=0.3 k=15, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.16 | - | - | 58 |
| 2026-12-22 22:07 | perp-learn-1 | G1 lin 3 speeds l=3 k=2, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.60 | - | - | 108 |
| 2026-12-22 22:07 | perp-learn-1 | G1 lin 3 speeds l=3 k=5, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.55 | - | - | 81 |
| 2026-12-22 22:07 | perp-learn-1 | G1 lin 3 speeds l=3 k=15, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.36 | - | - | 63 |
| 2026-12-22 22:07 | perp-learn-1 | G1 lin hedged l=0.3 k=2, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.93 | - | - | 91 |
| 2026-12-22 22:07 | perp-learn-1 | G1 lin hedged l=0.3 k=5, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.71 | - | - | 72 |
| 2026-12-22 22:07 | perp-learn-1 | G1 lin hedged l=0.3 k=15, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.33 | - | - | 57 |
| 2026-12-22 22:07 | perp-learn-1 | G1 lin hedged l=3 k=2, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.54 | - | - | 98 |
| 2026-12-22 22:07 | perp-learn-1 | G1 lin hedged l=3 k=5, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.51 | - | - | 76 |
| 2026-12-22 22:07 | perp-learn-1 | G1 lin hedged l=3 k=15, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.37 | - | - | 60 |
| 2026-12-22 22:17 | perp-learn-1 | G1 nonlin 200 l=1 k=2, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.39 | - | - | 88 |
| 2026-12-22 22:17 | perp-learn-1 | G1 nonlin 200 l=1 k=5, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.14 | - | - | 69 |
| 2026-12-22 22:18 | perp-learn-1 | G1 nonlin 200 l=1 k=15, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 1.84 | - | - | 55 |
| 2026-12-22 22:18 | perp-learn-1 | G1 nonlin 200 l=10 k=2, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.44 | - | - | 88 |
| 2026-12-22 22:18 | perp-learn-1 | G1 nonlin 200 l=10 k=5, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.31 | - | - | 70 |
| 2026-12-22 22:18 | perp-learn-1 | G1 nonlin 200 l=10 k=15, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.09 | - | - | 56 |
| 2026-12-22 22:18 | perp-learn-1 | G1 nonlin 200 l=100 k=2, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.10 | - | - | 110 |
| 2026-12-22 22:18 | perp-learn-1 | G1 nonlin 200 l=100 k=5, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.11 | - | - | 91 |
| 2026-12-22 22:18 | perp-learn-1 | G1 nonlin 200 l=100 k=15, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.04 | - | - | 72 |
| 2026-12-22 22:21 | perp-learn-1 | G3 gbdt 4 hedged=0 eta=0.06 cap5%, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.45 | +32.0%/yr | 9.6% | 87 |
| 2026-12-22 22:21 | perp-learn-1 | G3 gbdt 4 hedged=0 eta=0.1 cap5%, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.73 | +35.8%/yr | 9.4% | 119 |
| 2026-12-22 22:21 | perp-learn-1 | G3 gbdt 4 hedged=1 eta=0.06 cap5%, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.52 | +28.4%/yr | 11.3% | 89 |
| 2026-12-22 22:21 | perp-learn-1 | G3 gbdt 4 hedged=1 eta=0.1 cap5%, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.80 | +31.8%/yr | 12.7% | 122 |
| 2026-12-22 22:21 | perp-learn-1 | G3 gbdt 4+12 hedged=0 eta=0.06 cap5%, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.29 | +29.9%/yr | 11.3% | 75 |
| 2026-12-22 22:21 | perp-learn-1 | G3 gbdt 4+12 hedged=0 eta=0.1 cap5%, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.58 | +33.6%/yr | 11.2% | 100 |
| 2026-12-22 22:21 | perp-learn-1 | G3 gbdt 4+12 hedged=1 eta=0.06 cap5%, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.30 | +25.8%/yr | 11.2% | 77 |
| 2026-12-22 22:21 | perp-learn-1 | G3 gbdt 4+12 hedged=1 eta=0.1 cap5%, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.59 | +28.9%/yr | 11.4% | 102 |
| 2026-12-22 22:22 | perp-learn-1 | G3 gbdt 4+12+28 hedged=0 eta=0.06 cap5%, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.08 | +27.2%/yr | 10.8% | 68 |
| 2026-12-22 22:22 | perp-learn-1 | G3 gbdt 4+12+28 hedged=0 eta=0.1 cap5%, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.35 | +30.4%/yr | 11.1% | 88 |
| 2026-12-22 22:22 | perp-learn-1 | G3 gbdt 4+12+28 hedged=1 eta=0.06 cap5%, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.11 | +23.4%/yr | 10.8% | 70 |
| 2026-12-22 22:22 | perp-learn-1 | G3 gbdt 4+12+28 hedged=1 eta=0.1 cap5%, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.39 | +26.3%/yr | 11.3% | 91 |
| 2026-12-22 22:32 | perp-learn-1 | G2 rule {'kind': 'lin', 'wd': 1.0, 'eta0': 0.1, 'steps': 500, 'lr': 0.01}, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.56 | - | - | 131 |
| 2026-12-22 22:34 | perp-learn-1 | G2 rule {'kind': 'lin', 'wd': 10.0, 'eta0': 0.1, 'steps': 500, 'lr': 0.01}, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.57 | - | - | 130 |
| 2026-12-22 22:36 | perp-learn-1 | G2 rule {'kind': 'mlp', 'hid': 8, 'wd': 1.0, 'eta0': 0.1, 'steps': 500, 'lr': 0.01}, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.64 | - | - | 131 |
| 2026-12-22 22:49 | perp-learn-1 | G1 lin hedged+met l=0.1 k=2, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.72 | - | - | 94 |
| 2026-12-22 22:49 | perp-learn-1 | G1 lin hedged+met l=0.1 k=5, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.49 | - | - | 74 |
| 2026-12-22 22:49 | perp-learn-1 | G1 lin hedged+met l=0.3 k=2, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.65 | - | - | 95 |
| 2026-12-22 22:49 | perp-learn-1 | G1 lin hedged+met l=0.3 k=5, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.47 | - | - | 74 |
| 2026-12-22 22:49 | perp-learn-1 | G1 lin hedged+met l=1 k=2, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.58 | - | - | 97 |
| 2026-12-22 22:49 | perp-learn-1 | G1 lin hedged+met l=1 k=5, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.46 | - | - | 74 |
| 2026-12-22 22:51 | perp-learn-1 | G1 lin hedged+met l=0.1 k=2, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.72 | - | - | 94 |
| 2026-12-22 22:51 | perp-learn-1 | G1 lin hedged+met l=0.1 k=5, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.49 | - | - | 74 |
| 2026-12-22 22:51 | perp-learn-1 | G1 lin hedged+met l=0.3 k=2, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.65 | - | - | 95 |
| 2026-12-22 22:51 | perp-learn-1 | G1 lin hedged+met l=0.3 k=5, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.47 | - | - | 74 |
| 2026-12-22 22:51 | perp-learn-1 | G1 lin hedged+met l=1 k=2, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.58 | - | - | 97 |
| 2026-12-22 22:51 | perp-learn-1 | G1 lin hedged+met l=1 k=5, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.46 | - | - | 74 |
| 2026-12-22 22:53 | perp-learn-1 | G1 lin hedged+met 3sp l=0.1 k=2, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.79 | - | - | 106 |
| 2026-12-22 22:53 | perp-learn-1 | G1 lin hedged+met 3sp l=0.1 k=5, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.67 | - | - | 81 |
| 2026-12-22 22:53 | perp-learn-1 | G1 lin hedged+met 3sp l=0.3 k=2, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.73 | - | - | 110 |
| 2026-12-22 22:53 | perp-learn-1 | G1 lin hedged+met 3sp l=0.3 k=5, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.63 | - | - | 83 |
| 2026-12-22 22:54 | perp-learn-1 | G1 lin hedged+met 3sp l=1 k=2, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.66 | - | - | 115 |
| 2026-12-22 22:54 | perp-learn-1 | G1 lin hedged+met 3sp l=1 k=5, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.58 | - | - | 86 |
| 2026-12-22 22:55 | perp-learn-1 | goal 1 linear, one look at practice | variant | heldout | 2025-01-01 | 2026-11-30 | 0.71 | +7.6%/yr | 10.9% | 88 |
| 2026-12-22 23:03 | perp-learn-1 | G3 gbdt+met 4 hedged=0 eta=0.06 cap5%, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.56 | +33.6%/yr | 11.2% | 89 |
| 2026-12-22 23:03 | perp-learn-1 | G3 gbdt+met 4 hedged=0 eta=0.1 cap5%, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.83 | +37.1%/yr | 10.8% | 122 |
| 2026-12-22 23:03 | perp-learn-1 | G3 gbdt+met 4 hedged=1 eta=0.06 cap5%, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.60 | +29.8%/yr | 10.9% | 91 |
| 2026-12-22 23:03 | perp-learn-1 | G3 gbdt+met 4 hedged=1 eta=0.1 cap5%, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.89 | +33.3%/yr | 10.6% | 125 |
| 2026-12-22 23:14 | perp-learn-1 | G3 gbdt+met 12 hedged=0 eta=0.06 cap5%, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.10 | +27.5%/yr | 12.2% | 69 |
| 2026-12-22 23:14 | perp-learn-1 | G3 gbdt+met 12 hedged=0 eta=0.1 cap5%, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.33 | +30.1%/yr | 12.3% | 90 |
| 2026-12-22 23:14 | perp-learn-1 | G3 gbdt+met 12 hedged=1 eta=0.06 cap5%, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.14 | +24.1%/yr | 11.7% | 71 |
| 2026-12-22 23:14 | perp-learn-1 | G3 gbdt+met 12 hedged=1 eta=0.1 cap5%, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.38 | +26.3%/yr | 12.0% | 92 |
| 2026-12-22 23:15 | perp-learn-1 | G3 gbdt+met 4+12 hedged=1 eta=0.06 cap5%, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.43 | +27.4%/yr | 11.6% | 78 |
| 2026-12-22 23:15 | perp-learn-1 | G3 gbdt+met 4+12 hedged=1 eta=0.1 cap5%, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.72 | +30.6%/yr | 11.5% | 104 |
| 2026-12-22 23:15 | perp-learn-1 | G3 gbdt+met 4+12 hedged=1 eta=0.15 cap5%, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.91 | +32.7%/yr | 10.9% | 135 |
| 2026-12-22 23:15 | perp-learn-1 | G3 gbdt+met 4 hedged=1 eta=.15 cap5%, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 3.05 | +35.3%/yr | 10.5% | 165 |
| 2026-12-22 23:15 | perp-learn-1 | goal 3 trees, one look at practice | variant | heldout | 2025-01-01 | 2026-11-30 | -0.02 | -0.2%/yr | 20.5% | 150 |
| 2026-12-22 23:15 | perp-learn-1 | mix as built, every 6 h | robustness | heldout | 2025-01-01 | 2026-11-30 | 1.08 | +9.3%/yr | 6.6% | 46 |
| 2026-12-22 23:15 | perp-learn-1 | mix 6 h late | robustness | heldout | 2025-01-01 | 2026-11-30 | 1.10 | +9.4%/yr | 6.6% | 46 |
| 2026-12-22 23:15 | perp-learn-1 | mix 12 h late | robustness | heldout | 2025-01-01 | 2026-11-30 | 1.15 | +9.9%/yr | 6.5% | 46 |
| 2026-12-22 23:15 | perp-learn-1 | mix 24 h late | robustness | heldout | 2025-01-01 | 2026-11-30 | 1.14 | +9.8%/yr | 6.2% | 46 |
| 2026-12-22 23:15 | perp-learn-1 | mix once a day, 12 h late | robustness | heldout | 2025-01-01 | 2026-11-30 | 1.17 | +10.0%/yr | 6.3% | 46 |
| 2026-12-22 23:15 | perp-learn-1 | mix market-hedged | robustness | heldout | 2025-01-01 | 2026-11-30 | 0.72 | +10.2%/yr | 12.3% | 104 |
| 2026-12-22 23:19 | perp-learn-1 | G2 net {'kind': 'mlp', 'hid': 32, 'drop': 0.5, 'steps': 150, 'lr': 0.003, 'wd': 0.01, 'beta0': False}, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 1.62 | - | - | 85 |
| 2026-12-22 23:27 | perp-learn-1 | G2 net {'kind': 'mlp', 'hid': 32, 'drop': 0.5, 'steps': 400, 'lr': 0.003, 'wd': 0.01, 'beta0': False}, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 1.03 | - | - | 94 |
| 2026-12-22 23:31 | perp-learn-1 | G2 net {'kind': 'mlp', 'hid': 32, 'drop': 0.5, 'steps': 150, 'lr': 0.003, 'wd': 0.01, 'beta0': True}, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 1.67 | - | - | 86 |
| 2026-12-22 23:50 | perp-learn-1 | G2 rule2 {'kind': 'lin', 'wd': 1.0, 'eta0': 0.1, 'steps': 400, 'lr': 0.01, 'beta0': True}, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.81 | - | - | 142 |
| 2026-12-22 23:52 | perp-learn-1 | G2 rule2 {'kind': 'mlp', 'hid': 8, 'wd': 1.0, 'eta0': 0.1, 'steps': 400, 'lr': 0.01, 'beta0': True}, leave-part-out | variant | train | 2020-09-01 | 2024-12-31 | 2.74 | - | - | 135 |
| 2026-12-23 01:31 | perp-learn-1 | the mix, once a day 12 h late, funding signal rebuilt as it would be live | check | heldout | 2025-01-01 | 2026-11-30 | 1.11 | +9.0%/yr | 6.8% | 48 |
| 2026-12-22 23:56 | perp-learn-1 | goal 2 trading rule, one look at practice | variant | heldout | 2025-01-01 | 2026-11-30 | 0.45 | +5.0%/yr | 13.0% | 138 |
