# lomo-null-1, run 2026-12-02 22:50 UTC (POST HOC window x1.10, not the card's x1.25)

Card: `research/cards/lomo-null-1.md`. Null pool: the gate's own earlier-dose shifts (k > 0 only) and IAAFT / shared-phase surrogate doses; no real-aligned fit. Halving against each fit's own t (s x t_drop <= |t| / 2). h1/h2/h3: share of single / pair / triple drops that halve. Percentile: share of matched null fits strictly below the true value, ties half.

## W38 (14 markets)

Reproduction (record t -1.88, rows 355): **yes** (t -1.88, rows 355).

Pool: 20 shifts (k 4..23), 40 own surrogates (seed 381), 360 extra (seed 7171). Window 1.70 <= |t| <= 2.06: matched 26 (2 shifts, 24 surrogates); used 26.
Triples: fixed-seed sample of 300 (true fit's exact share in panel-tdrop-1: 12.1%).
Post hoc (window x1.10, not the card's): true h2 8.8%; null fits below 20, tied 1, above 5 of 26; null |t| median 1.88.

| | |t| | single halves | rests on <= 2 | h1 | h2 | h3 | largest FWL share |
|---|---:|---:|---:|---:|---:|---:|---:|
| True fit | 1.88 | no | yes | 0.0% | 8.8% | 12.0% | SWE +51% |
| Matched null (26; 10/50/90%) | 1.79 / 1.88 / 2.01 | 15% | 50% | 0 / 0 / 7% | 0 / 1 / 11% | 0 / 4 / 18% | 23 / 33 / 53% |
| True fit's percentile | | | | | 79 | 77 | 88 |

Rests on <= 2 markets among matched null fits: shifts 1 of 2, surrogates 12 of 24.

Summary (card's rule on h2): **ordinary for its null**.

Run time 4 s.

## W56 (18 markets)

Reproduction (record t -2.24, rows 2,615): **yes** (t -2.24, rows 2,615).

Pool: 40 shifts (k 13..52), 40 own surrogates (seed 5656), 360 extra (seed 7171). Window 2.03 <= |t| <= 2.46: matched 37 (4 shifts, 33 surrogates); used 37.
Triples: fixed-seed sample of 300 (true fit's exact share in panel-tdrop-1: 3.1%).
Post hoc (window x1.10, not the card's): true h2 0.0%; null fits below 0, tied 8, above 29 of 37; null |t| median 2.17.

| | |t| | single halves | rests on <= 2 | h1 | h2 | h3 | largest FWL share |
|---|---:|---:|---:|---:|---:|---:|---:|
| True fit | 2.24 | no | no | 0.0% | 0.0% | 2.3% | FI +28% |
| Matched null (37; 10/50/90%) | 2.08 / 2.17 / 2.39 | 8% | 78% | 0 / 0 / 0% | 0 / 1 / 6% | 1 / 5 / 12% | 31 / 37 / 49% |
| True fit's percentile | | | | | 11 | 27 | 5 |

Rests on <= 2 markets among matched null fits: shifts 2 of 4, surrogates 27 of 33.

Summary (card's rule on h2): **ordinary for its null**.

Run time 27 s.

## W57 (21 markets)

Reproduction (record t +1.91, rows 710): **yes** (t +1.91, rows 710).

Pool: 20 shifts (k 2..21), 40 own surrogates (seed 5757), 360 extra (seed 7171). Window 1.74 <= |t| <= 2.10: matched 28 (2 shifts, 26 surrogates); used 28.
Triples: fixed-seed sample of 300 (true fit's exact share in panel-tdrop-1: 0.5%).
Post hoc (window x1.10, not the card's): true h2 0.0%; null fits below 0, tied 6, above 22 of 28; null |t| median 1.87.

| | |t| | single halves | rests on <= 2 | h1 | h2 | h3 | largest FWL share |
|---|---:|---:|---:|---:|---:|---:|---:|
| True fit | 1.91 | no | no | 0.0% | 0.0% | 0.3% | MY +33% |
| Matched null (28; 10/50/90%) | 1.76 / 1.87 / 1.99 | 14% | 79% | 0 / 0 / 5% | 0 / 1 / 8% | 0 / 4 / 13% | 30 / 42 / 56% |
| True fit's percentile | | | | | 11 | 12 | 21 |

Rests on <= 2 markets among matched null fits: shifts 2 of 2, surrogates 20 of 26.

Summary (card's rule on h2): **ordinary for its null**.

Run time 6 s.

## Summary across gates

| Gate | true t | matched (used; shifts) | true rests on <= 2 | null rate rests on <= 2 | true h2 | pct h2 | pct h3 | pct FWL max | line |
|---|---:|---|---|---:|---:|---:|---:|---:|---|
| W38 | -1.88 | 26 (26; 2) | yes | 50% | 8.8% | 79 | 77 | 88 | ordinary for its null |
| W56 | -2.24 | 37 (37; 4) | no | 78% | 0.0% | 11 | 27 | 5 | ordinary for its null |
| W57 | +1.91 | 28 (28; 2) | no | 79% | 0.0% | 11 | 12 | 21 | ordinary for its null |
