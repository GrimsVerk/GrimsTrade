# tp-country-1: post hoc output

Lane tp-country-1, card `research/cards/tp-country-1.md`; produced by `research/lib/tpcountry1.py` (POSTHOC=1). Statistics only.

Post hoc, after the card's run (not carded, not part of the reading rule).

| Country | W78 cell | + own term spread (10y - 3m, m+1) | term spread as the dose | rows < 2008 | rows >= 2008 | no controls | full-span TP10 dose | corr(RT TP, spread) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| CA | +0.60 | -2.59 | +5.45 | +0.05 | +3.24 | +0.29 | +5.35 (403) | +0.51 |
| CH | +4.13 | +1.25 | +4.78 | +4.74 | +2.96 | +3.67 | +6.23 (402) | +0.45 |
| GB | +1.25 | -1.24 | +2.42 | -0.29 | +2.06 | +1.28 | +3.20 (403) | +0.80 |
| US | +3.40 | +0.94 | +3.38 | +2.62 | +3.10 | +2.27 | +4.40 (403) | +0.79 |

Own IAAFT null of the cell with the term spread as control (1000 draws, same seeds):

- CA: t -2.59, P(t >= it) 97.4%, 95% t +2.35
- CH: t +1.25, P(t >= it) 17.6%, 95% t +2.15
- GB: t -1.24, P(t >= it) 84.0%, 95% t +2.10
- US: t +0.94, P(t >= it) 25.9%, 95% t +2.47
