# top-share-xc-2: the top 1% income share does not come before lower equity returns on the country-years the 2017 paper did not use (TS1 fails: b > 0, DK t +0.19, calendar rank 24 of 41)

**Verdict: FAIL. Dead, no re-run.** On 801 untouched country-years the slope has the wrong sign
(b +0.0012 per percentage point, DK t +0.19), ranks 24th of 41 among earlier-dose calendars, and
sits at the 55th percentile of the #284 shared-phase null. Only the small pre-1970 JST part leans
the paper's way (t -1.21); the modern JKP part does not (t +0.77). The gate had power 0.83 at
IR 0.30, so a paper-size effect on these rows is unlikely; at a realistic IR 0.15 (power 0.13) it
says little.

Lane `top-share-xc-2`, 2026-12-09 UTC, branch `top-share-xc-2` from `main` eb20e07c. PR #535.
Card `research/cards/top-share-xc-2.md` (pushed 4748b011, 08:20:53 UTC, before any outcome
number). Step A (dose only): `research/lib/topsharexc2_stepa.py`, output
`research/results/top-share-xc-2-stepa.md`. Run (once, 08:23 UTC; code 3e81ec7f committed
before it): `research/lib/topsharexc2.py`, output `research/results/top-share-xc-2.md`.

## In plain words

- **Question.** Toda, Walsh and Van Nieuwerburgh (RFS 2020) find that when the US top 1% income
  share rises, the next year's excess market return is lower, and their 2017 working paper finds
  the same in a 29-country panel, 1969-2013 (all countries -1.99; with excess returns -1.49, not
  significant). This lane asked whether the relation holds on country-years **that panel did not
  use**: the JST countries before the paper's span (1882-1972), JKP markets outside the 29, and
  the 29 after (or, outside JST, before) their span (1989-2025).
- **Step A (no return read).** The untouched set after the lead's look-ahead filter (fiscal
  series, or pre-tax years with WID quality >= 4, and only real data points, not held or
  interpolated years) has 801 rows, N_eff 223 measured on the dose alone, analytic power
  0.128 / 0.826 / 1.000 at IR 0.15 / 0.30 / 0.50. The lead's rule (>= 0.60 at IR 0.30) was met,
  so the card ran, with the whole untouched set as the gate and no separate replication leg
  (the JST part alone had 0.11, the JKP part alone 0.67).
- **Result.** Wrong sign. Nothing in the shown cells rescues it: the paper's own specification
  (country effects and a linear trend, no year effects) gives t +0.90; the paper's t+1 timing
  -0.46; the real local-currency outcome +0.12; T = t+2 +1.60.
- **Reading.** The published international result does not carry over to the years and markets
  it did not see, at the size the paper reports. The JST part's lean (t -1.21 on 243 rows, power
  0.11) is not evidence either way.

## Step A: untouched sample and power (dose only)

From `results/top-share-xc-2-stepa.md` (z 3.207 = one-sided z of 0.10 / 149):

| Leg | Rows | N_eff | Power IR 0.15 / 0.30 / 0.50 |
|---|---:|---:|---|
| **Gate: whole untouched set** | 801 | **223** | **0.128 / 0.826 / 1.000** |
| JST part (before each span, fiscal share) | 243 | 51 | 0.013 / 0.110 / 0.538 |
| JST part, strict T <= 1969 | 230 | 48 | 0.012 / 0.101 / 0.503 |
| JKP part | 558 | 173 | 0.084 / 0.671 / 0.998 |
| JKP, outside the 29 | 295 | 76 | 0.023 / 0.217 / 0.798 |
| JKP, the 29 outside their span | 263 | 132 | 0.054 / 0.495 / 0.983 |
| Gate with the span end + 3 years | 731 | 194 | 0.101 / 0.746 / 0.999 |

- Assumed N_eff 223 = the smaller of the parts' sum (51 + 173) and the union formula (cap 223 at
  pooled acf 0.56). Range 194-267; power at IR 0.30 0.75-0.91.
- Filters: 87 held or interpolated candidate JKP dose years dropped; the series per market
  (pre-tax with quality >= 4 for 36 markets, fiscal for 15) was chosen on presence only.
- Compared with step 1 (#532), where the JST fiscal leg alone had 0.47: the gain comes from the
  JKP markets whose doses pass the filters, mostly European and some emerging markets, as the
  lead's note on #532 suggested (fiscal series of markets outside JST).

## Results (one run)

| | b (per pp) | DK t | Rows | Years |
|---|---:|---:|---:|---:|
| **TS1 gate** | **+0.00119** | **+0.19** | 801 | 109 |
| JST part | -0.01385 | -1.21 | 243 | 72 |
| JKP part | +0.00539 | +0.77 | 558 | 37 |
| Without the JST suspect periods | +0.00128 | +0.19 | 771 | 102 |

- b per pooled dose SD (1.92 pp): +0.0023 log return a year.
- Earlier-dose calendars k = 5..44: rank **24 of 41** (most negative = 1); calendar t 5% / median
  / 95%: -1.47 / -0.23 / +1.92 (extremes -1.66 / +2.11); rows per calendar 192-682. Two late
  calendars (k 41, k 44) returned no t (NaN from the DK fit, not investigated); they count as not
  below the true t, so the rank is among 39 finite values (24th either way: it cannot reach 2).
- #284 shared-phase null (1,000 draws, seed 9121): median +0.02, SD 1.54, 5% quantile -2.43, 95%
  |t| 2.88; true t at the 54.8th percentile.
- Conditions missed: sign, t, calendar rank, #284, both parts, suspect periods (all six).

### Shown cells (never gating)

| Cell | b | DK t | Rows |
|---|---:|---:|---:|
| 1. paper's spec: country effects + linear trend | +0.00696 | +0.90 | 801 |
| 2. country effects only | +0.00660 | +0.83 | 801 |
| 3. real local-currency outcome (JST part CPI-deflated) | +0.00078 | +0.12 | 801 |
| 4. T = t + 1 (paper's timing) | -0.00245 | -0.46 | 798 |
| 5. JST part alone | -0.01385 | -1.21 | 243 |
| 6. JKP part alone | +0.00539 | +0.77 | 558 |
| 7a. JKP outside the 29 | +0.00349 | +0.47 | 295 |
| 7b. JKP, the 29 outside their span | +0.00606 | +0.39 | 263 |
| 8. span end + 3 years | +0.00028 | +0.05 | 731 |
| 9. JST part strict T <= 1969 | -0.01312 | -1.09 | 230 |
| 10. no controls | +0.00115 | +0.18 | 801 |
| 11. without the data-point filter | +0.00131 | +0.21 | 827 |
| 12. T = t + 2 | +0.00902 | +1.60 | 801 |

## Caveats

- The JKP part is in USD (JKP holds no local-currency return, and no local CPI is held for those
  markets); the paper used real local-currency returns. With year effects, USD and local returns
  differ by each currency's move against the year's cross-market mean.
- The RFS 2020 version's panel was not read; it may run past 2013. Cell 8 (span end + 3 years)
  gives t +0.05, so the verdict does not depend on it.
- The dose sources differ by part (JST: fiscal; JKP: pre-tax or fiscal per market), each a
  deviation from its own trailing mean, with country effects.
- WID's long fiscal series and the modern pre-tax series are later reconstructions (step 1's
  as-known caveat 1).

## Tests

- `tests/test_no_downloaded_data.py`, `tests/test_tries_rows.py`, `tests/test_gatenull6.py`:
  pass.
- `tests/test_ledgerconsistency1.py`: three tests fail **as expected** until the reviewer gives
  the gate its id (the gate row and the try row say "W-new (lead assigns)"):
  `test_every_parsed_id_is_a_gate_and_every_gate_has_a_row`,
  `test_real_rows_that_look_like_gate_rows_without_an_id`,
  `test_new_gate_rows_carry_their_gate_id`.
- The step-A and run scripts read the cache only (`pragma: no cover`); no unit test was added
  (statistics scripts, as `topsharexc1_step1.py`).

## Tries and counting

Two rows in `tries.md`: a pick note (card before any number) and the TS1 try. Gate row in
`gate-null.md` as "W-new (lead assigns)"; no count section (left to the reviewer or summary
lane). Counts after it: **149 mechanisms** (+1, "wealth-share heterogeneity premium"), 30 tested
by a strategy, **131 gates**, ten kill-only passes; bar 0.10 / 149 = 0.000671.

## Follow-ups

- None for this mechanism on these data (dead, no re-run). The owner hand item from #532 (the RFS
  2020 Internet Appendix) is no longer needed for a gate; drop it unless a later lane wants the
  published panel for another reason.
