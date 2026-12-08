# policy-surprise-1: W105 `policy-surprise-drift` (bond drift after FOMC policy surprises)

Card: [`cards/policy-surprise-1.md`](cards/policy-surprise-1.md) (pushed in 3cc61d47 before any
number). Code: `research/lib/polsurp1.py`, tests `tests/test_polsurp1.py`.

## Dry run (printed and pushed before the real run; no b, no t)

`GRIMSTRADE_DATA=<cache> uv run python -I research/lib/polsurp1.py dry`, 2026-12-08:

```
sessions 8219 1993-01-04 .. 2025-11-07
events 253 1994-02-04 .. 2025-09-17
finite dose 253, finite outcome 253
dose SD 0.068 pp, acf1 across events +0.062
events with abs(dose) >= 0.25: 2
outcome SD 3.25 %
family S events per calendar: min 131 max 253
family R events per draw: min 253 max 253; shortfall 0
W105 regime check: dose post-2008 shift -0.12 SD, outcome -0.06 SD, r_break +0.002; favours b > 0, predicted b < 0: no flag.
```

- 253 events as carded. Dose acf1 +0.06 (below 0.8): no surrogate family, the end gap is not
  used (card). Family R needed no borrowing from other years.
- Family S keeps 131-253 events per calendar: shifts near the meeting spacing (about 30-40
  sessions) land within 2 sessions of the next or previous meeting for many events, which the
  card's rule drops. Noted, not changed.
- Outcome check (outcome only, no dose): the 20-year par bond's daily excess return correlates
  0.95 with TLT's daily return (5,814 shared sessions 2002-2025), SD ratio 0.87.
