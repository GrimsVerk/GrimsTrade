# w63-si-1: post hoc outcome cells, 2026-12-03 08:01 UTC

Post hoc (after the card's run; not carded). Common span of the seven real monthly relative series: months 1989-02 to 2025-09 (440 months; every row's window inside; 1 market-month(s) missing in the span padded with the market's mean, never inside one of its rows' windows). O3c: independent phases per market (O3 on this span). O4: one shared phase per frequency for all seven markets (keeps every real cross-market auto- and cross-covariance; random timing against the dose). Same dose draws as the card's run. 5,000 draws per cell; controls real.

| dose | outcome | P(abs t >= 2) % (MC SE) | P(t <= -2) / P(t >= 2) | SD t | 95% abs t (boot SE) |
|---|---|---|---|---:|---|
| S | O3c | **10.2** (0.43) | 4.9 / 5.3 | 1.23 | 2.39 (0.036) |
| S | O4 | 8.0 (0.38) | 3.8 / 4.2 | 1.14 | 2.25 (0.027) |
| SI | O3c | 9.0 (0.41) | 4.4 / 4.6 | 1.19 | 2.34 (0.028) |
| SI | O4 | 9.1 (0.41) | 4.7 / 4.3 | 1.19 | 2.34 (0.035) |
| iid | O3c | 6.4 (0.35) | 3.5 / 2.9 | 1.08 | 2.12 (0.030) |
| iid | O4 | 6.1 (0.34) | 2.7 / 3.4 | 1.08 | 2.12 (0.034) |

Run time 66 s on one core.
