# gate-size-deeper-2 (methods; no count change): W121 and W126, the two rows #628 did not run, are not flagged; W121 gets a slow20 stress note (4.80%, SE 0.48, upper bound); both are failed gates

**Card rule (from `research/cards/gate-size-deeper-2.md`, pushed e3f86cee before any number).**
#628's rule unchanged: size of the FULL kill-only rule (t >= 2 on the predicted side AND the
calendar rank AND the #284 joint null) under #618's four noise cells on the gates' own captured
designs. Nominal 2.275%. **Flagged**: above 2 x nominal (4.55%) in a non-stress cell (Gaussian,
t(4), stale). **Stress note** (not a flag): slow20 above 2 x nominal or above 2 x the row's own
Gaussian size. Methods only (CoS ruling 2026-12-15): a flag changes no verdict.

Methods lane `gate-size-deeper-2`, 2026-12-16 (UTC), lead 4 (DEEPER follow-up of #628), PR #640.
Simulation only; outcome and controls replaced by zeros before any use; no outcome read, no
gate, no verdict, nothing re-scored, **no count change, no SUMMARY figure changed**, no download.
Code: `research/lib/gatesizedeeper1.full_row` (#628's code path; this lane only added optional
draws / cell / output-file arguments, defaults unchanged) driven by
`research/lib/gatesizedeeper2.py`; figures in `research/results/gate-size-deeper-2.json`.

## Result

**2,000 null draws per row and cell** (card: one 200-draw timing probe, 49-55 s per batch with
setup, so 2,000 was the largest of 2,000 / 3,000 / 4,000 that fitted about 20 minutes on 3
workers). Same seeds as #628, so each cell's draws are the first 2,000 of #628's 10,000-draw
stream. MC SE of the full-rule figure in brackets (binomial, 2,000 draws).

Full rule, %, Gaussian / t(4) / slow20 / stale:

| row | Gaussian | t(4) | slow20 | stale | flag |
|---|---|---|---|---|---|
| W121 | 3.00 (0.38) | 2.80 (0.37) | **4.80** (0.48) | 2.40 (0.34) | stress note (slow20 over 4.55%) |
| W126 | 2.50 (0.35) | 2.05 (0.32) | 3.35 (0.40) | 2.15 (0.32) | none |

- **Flags: none.** No non-stress cell is above 4.55% in either row; the highest is W121
  Gaussian 3.00%.
- **Stress note: W121** (slow20 4.80%, 0.5 SE over the 4.55% line, so not distinguishable from
  it at this draw count; 1.6 x its own Gaussian size). W126: no note (slow20 3.35%).
- Both are **failed gates** (W121 `partisan-xc`, W126 `policy-rate-xc`): an oversized test that
  failed changes nothing.
- **Same draws, t alone / rule (b)** (t plus calendar rank), %: W121 Gaussian 3.45 / 3.20, t(4)
  3.15 / 2.85, slow20 9.80 / 7.25, stale 2.90 / 2.50; W126 Gaussian 3.15 / 2.50, t(4) 2.95 /
  2.15, slow20 4.60 / 3.40, stale 3.40 / 2.20. **Check against #618** (t alone, 100,000 draws):
  W121 2.84 / 2.73 / 9.20 / 3.36, W126 3.18 / 3.19 / 4.02 / 3.58; every cell within 1.6 SE of
  this lane's figure (largest gap W121 Gaussian, +0.6 points at SE 0.4).
- As in #628's #284 rows, the #284 condition carries most of W121's slow20 excess (t alone 9.8%,
  with the calendar 7.25%, full 4.8%); W126's design is barely persistent under slow20 to begin
  with (t alone 4.6%).

## What was and wasn't modelled

- **Modelled**: t <= -2 at k = 0 (DK t, the gates' DK lags and two-way effects); the calendar
  rank among the recovered shifts (W121 40, W126 36; >= 20, so modelled, rank <= need of 1 + K);
  the #284 shared-phase joint null (`demeaned` False in both designs, as #628) at **200
  surrogates, rank <= 10 of 201, one-sided**; surrogate sets drawn afresh per 200-draw batch.
  Neither gate had a 40-surrogate dose condition.
- **Not modelled**: the #284 condition's second part (|t| above the S null's 95% |t| quantile)
  and its 1,000 surrogates. So both rows are **upper bounds in #628's net sense** (the omitted
  |t| part reads high; the 200 cut can read slightly low in slow20, review-628 on W117), not
  bounds by construction. W126's real gate failed on exactly that |t| part (t -2.07 against the
  #284 95% |t| of 2.14). The gates' placebo cells in `gate-null.md` say "rule (b) out of scope
  (panel ...)" for the gates' own procedure; the calendar rank here is #628's modelled
  condition, as in #628's other panel rows.
- Designs loaded under the P8 open-audit hook, `GRIMSTRADE_P8_REPRODUCE` unset, **no refusal**;
  no P8 / P0 raw file needed, no P2 row read.

## Housekeeping

- Runs: `gatesizedeeper2.py probe`, `run 2000`, `report 2000`, under `research/lib/p8audit.py`,
  3 worker processes (one (row, cell) per job), one BLAS thread each, no GPU. W121 about 240 s
  per cell, W126 about 300 s; 17 minutes wall. Outputs in `<cache>/gate-size-deeper-2/d2000/`
  (not committed); the probe's counts in `<cache>/gate-size-deeper-2/probe/` were not read.
- Departure from #628: 2,000 draws instead of 10,000 (card). With #628's 46 rows this completes
  48 of its 50; W64 / R64 stay not modelled.
- tries.md: one methods-note row (precedent #628). No INDEX row (summary lanes add them).

## Follow-ups

- DEEPER (unchanged from #628): the #284 rows (now ten with W121, W126) under the gates'
  two-part condition with 1,000 surrogates; W64 / R64.
