# lomo-null-1, run 2026-12-02 22:51 UTC (POST HOC window x1.15, not the card's x1.25)

Card: `research/cards/lomo-null-1.md`. Null pool: the gate's own earlier-dose shifts (k > 0 only) and IAAFT / shared-phase surrogate doses; no real-aligned fit. Halving against each fit's own t (s x t_drop <= |t| / 2). h1/h2/h3: share of single / pair / triple drops that halve. Percentile: share of matched null fits strictly below the true value, ties half.

## W38 (14 markets)

Reproduction (record t -1.88, rows 355): **yes** (t -1.88, rows 355).

Pool: 20 shifts (k 4..23), 40 own surrogates (seed 381), 360 extra (seed 7171). Window 1.63 <= |t| <= 2.16: matched 46 (2 shifts, 44 surrogates); used 46.
Triples: fixed-seed sample of 300 (true fit's exact share in panel-tdrop-1: 12.1%).
Post hoc (window x1.15, not the card's): true h2 8.8%; null fits below 39, tied 1, above 6 of 46; null |t| median 1.85.

| | |t| | single halves | rests on <= 2 | h1 | h2 | h3 | largest FWL share |
|---|---:|---:|---:|---:|---:|---:|---:|
| True fit | 1.88 | no | yes | 0.0% | 8.8% | 12.0% | SWE +51% |
| Matched null (46; 10/50/90%) | 1.67 / 1.85 / 2.08 | 11% | 54% | 0 / 0 / 4% | 0 / 1 / 10% | 0 / 5 / 16% | 23 / 35 / 50% |
| True fit's percentile | | | | | 86 | 83 | 91 |

Rests on <= 2 markets among matched null fits: shifts 1 of 2, surrogates 24 of 44.

Summary (card's rule on h2): **ordinary for its null**.

Run time 7 s.

## W56 (18 markets)

Reproduction (record t -2.24, rows 2,615): **yes** (t -2.24, rows 2,615).

Pool: 40 shifts (k 13..52), 40 own surrogates (seed 5656), 360 extra (seed 7171). Window 1.95 <= |t| <= 2.57: matched 53 (10 shifts, 43 surrogates); used 53.
Triples: fixed-seed sample of 300 (true fit's exact share in panel-tdrop-1: 3.1%).
Post hoc (window x1.15, not the card's): true h2 0.0%; null fits below 0, tied 15, above 38 of 53; null |t| median 2.21.

| | |t| | single halves | rests on <= 2 | h1 | h2 | h3 | largest FWL share |
|---|---:|---:|---:|---:|---:|---:|---:|
| True fit | 2.24 | no | no | 0.0% | 0.0% | 2.3% | FI +28% |
| Matched null (53; 10/50/90%) | 2.06 / 2.21 / 2.51 | 6% | 72% | 0 / 0 / 0% | 0 / 1 / 6% | 1 / 4 / 12% | 31 / 37 / 49% |
| True fit's percentile | | | | | 14 | 35 | 6 |

Rests on <= 2 markets among matched null fits: shifts 4 of 10, surrogates 34 of 43.

Summary (card's rule on h2): **ordinary for its null**.

Run time 35 s.

## W57 (21 markets)

Reproduction (record t +1.91, rows 710): **yes** (t +1.91, rows 710).

Pool: 20 shifts (k 2..21), 40 own surrogates (seed 5757), 360 extra (seed 7171). Window 1.66 <= |t| <= 2.20: matched 37 (2 shifts, 35 surrogates); used 37.
Triples: fixed-seed sample of 300 (true fit's exact share in panel-tdrop-1: 0.5%).
Post hoc (window x1.15, not the card's): true h2 0.0%; null fits below 0, tied 10, above 27 of 37; null |t| median 1.89.

| | |t| | single halves | rests on <= 2 | h1 | h2 | h3 | largest FWL share |
|---|---:|---:|---:|---:|---:|---:|---:|
| True fit | 1.91 | no | no | 0.0% | 0.0% | 0.3% | MY +33% |
| Matched null (37; 10/50/90%) | 1.75 / 1.89 / 2.17 | 11% | 73% | 0 / 0 / 2% | 0 / 0 / 6% | 0 / 3 / 11% | 30 / 41 / 56% |
| True fit's percentile | | | | | 14 | 20 | 24 |

Rests on <= 2 markets among matched null fits: shifts 2 of 2, surrogates 25 of 35.

Summary (card's rule on h2): **ordinary for its null**.

Run time 8 s.

## Summary across gates

| Gate | true t | matched (used; shifts) | true rests on <= 2 | null rate rests on <= 2 | true h2 | pct h2 | pct h3 | pct FWL max | line |
|---|---:|---|---|---:|---:|---:|---:|---:|---|
| W38 | -1.88 | 46 (46; 2) | yes | 54% | 8.8% | 86 | 83 | 91 | ordinary for its null |
| W56 | -2.24 | 53 (53; 10) | no | 72% | 0.0% | 14 | 35 | 6 | ordinary for its null |
| W57 | +1.91 | 37 (37; 2) | no | 73% | 0.0% | 14 | 20 | 24 | ordinary for its null |
