# tp-realtime-1: full-span against real-time ACM term premia, run output

Lane tp-realtime-1, card `research/cards/tp-realtime-1.md`; produced by `research/lib/tprealtime1.py` (dry run). Statistics only (no published ACM values).

## Reproduction and identity checks (card)

| Country | run | FS TP10 mean / SD (pp) | #309 | fixed-basis identity max abs (pp) |
|---|---|---|---|---:|
| CA | 1986-01 .. 2025-09 (477) | +1.69 / 1.28 | +1.69 / 1.28 | 0.0e+00 |
| CH | 1988-01 .. 2025-07 (451) | +1.11 / 1.06 | +1.11 / 1.06 | 0.0e+00 |
| GB | 1985-01 .. 2025-09 (489) | +1.24 / 1.24 | +1.24 / 1.24 | 0.0e+00 |
| US | 1985-01 .. 2025-09 (489) | +2.02 / 1.55 | +2.02 / 1.55 | 0.0e+00 |

US FS vs published ACMTP10: corr 0.972, mean difference +0.72 pp, 489 months (#309: 0.972, +0.72).
**All checks hold: True.**

Real-time months per start n (first month): CA n 60: 418 (1990-12), n 120: 358 (1995-12), n 180: 298 (2000-12); CH n 60: 392 (1992-12), n 120: 332 (1997-12), n 180: 272 (2002-12); GB n 60: 430 (1989-12), n 120: 370 (1994-12), n 180: 310 (1999-12); US n 60: 430 (1989-12), n 120: 370 (1994-12), n 180: 310 (1999-12).
