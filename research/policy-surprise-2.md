# policy-surprise-2: W109 `policy-surprise-drift-hf` (W105 re-tested on a 30-minute FOMC surprise)

Card: [`cards/policy-surprise-2.md`](cards/policy-surprise-2.md) (pushed in 37a73b48 at 01:08 UTC
before any number). Code: `research/lib/polsurp2.py` (reuses `research/lib/polsurp1.py`
unchanged), tests `tests/test_polsurp2.py`. Results file (written by the real run):
[`results/policy-surprise-2.md`](results/policy-surprise-2.md). Lane `policy-surprise-2`, desktop
lead 2026-12-08: the one carded DEEPER re-test of W105 (`policy-surprise-1`, PR #410).

(Result sections are added after the real run.)

## Dry run (printed and pushed before the real run; no b, no t of any outcome)

`GRIMSTRADE_DATA=<cache> uv run python -I research/lib/polsurp2.py dry`, 2026-12-08 01:2x UTC:

```
W105 events 253; matched 253 1994-02-04 .. 2025-09-17
unmatched W105 dates: none
PCA rows (statements <= 2025-11-09, all of MP1, MP2, ED2, ED3, ED4 finite) 272; PC1 share of variance 0.79; scale regression rows 270; scale sign -
dose SD 0.0296 pp, acf1 across events -0.085
events with abs(dose) >= 0.10 pp: 3
corr(rebuilt, published mps.csv STMT) +1.000 over 253 events
corr(rebuilt, W105 day-0 2-year change) +0.561 over 253 events
corr(rebuilt, Bauer-Swanson MPS) +0.976 over 239 events
finite outcome 253; outcome SD 3.25 %
family S events per calendar: min 131 max 252
family R events per draw: min 253 max 253; shortfall 0
W109 regime check: dose post-2008 shift +0.14 SD, outcome -0.06 SD, r_break -0.002; favours b < 0, predicted b < 0: no flag.
```

- All 253 W105 events have a scheduled USMPD statement surprise: the gate sample is W105's.
- The train-only rebuild is the published series up to scale (correlation +1.000 to three
  decimals over the events): the post-cut rows in SF Fed's own estimate change nothing that
  matters. "Scale sign -" is the sign of the scale coefficient on SVD's arbitrary PC1 sign; the
  resulting surprise rises with the one-year yield (positive = hawkish), as carded.
- Correlation with W105's daily 2-year change +0.56 (guess 0.4-0.6): the daily change is about
  two-thirds noise relative to the 30-minute surprise (r^2 0.31).
- Bauer-Swanson MPS: 239 of the events (to 2023-12-13), correlation +0.98 with the primary.
- Dose acf1 -0.09 (below 0.8): no surrogate family, no end gap (card).
- Family S keeps 131-252 events per calendar (W105's "within 2 sessions of a true FOMC day0"
  rule drops shifts landing next to later meetings); family R needed no borrowing.
