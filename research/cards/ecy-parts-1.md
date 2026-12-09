# Card ecy-parts-1: which input carries `ecy-trend`'s train edge?

Lane `ecy-parts-1` (DEEPER), written 2026-12-02 ~13:20 UTC, **before any number of this lane was
computed**. Seen so far: invest-1's record and tables (`research/invest-1.md`), invest-rescore-1's
record (PR #250, branch `invest-rescore-1`, not merged at writing) and a lead note from the review
of #250 (below). Research only: fake money, cached keyless data (no fetch), no change to the gym,
the runner or the live strategies. The protocol's held-out year (2025-11..2026-11) is not loaded
(invest-1's loader stops at 2025-10).

## Why

`ecy-trend` (invest-1) is parked: it beat the trend rule `tsmom12-m` in train 1927-1989 by
+0.09 excess Sharpe (p 0.002) but not out of sample 1990-2025 (+0.04, p 0.13). invest-rescore-1
showed the train edge survives without Shiller's interpolated pre-1953 10-year yield: January points (b)
+0.11 (p 0.001); post-1953 only (a) +0.06 (p 0.099). The rule mixes four inputs:

    ecy = ey - (y - infl10)            ey = 1/CAPE (P / CPI(t-2) over 10-year mean real E to t-6)
                                       y = 10-year yield at t, infl10 = 10-year CPI inflation to t-2
    stocks = 0.6 + 0.6 (p(ecy) - 0.5), bonds = 1 - stocks      (p = expanding percentile)
    each sleeve in cash while its own 12-month total return is <= 0     (the trend overlay)

Question: which of these carries the train edge over `tsmom12-m`? If the bond yield adds
nothing, a simpler rule without it is what should stay parked.

**Lead note (review of #250, received before this card was written, so it is part of the card,
not an amendment):** most of the rise from invest-1's +0.09 to (b)'s +0.11 comes from setting
bond returns to T-bills before 1953, not from de-interpolating the yields (lead's control:
interpolated yields + bonds as bills before 1953 gives +0.108, p 0.001; January points +0.110;
original +0.088). So the bond sleeve before 1953 is itself an ablation axis here.

## Data and code

Everything runs through `research/lib/invest1.py` unchanged (`load`, `signals`, `pctile`,
`_on`, `simulate`, `sharpe_m`, `max_dd`, and `pval`: paired stationary block bootstrap of the
excess-Sharpe difference, mean block 24 months, 2,000 draws, seed 0, one-sided). New code:
`research/lib/ecyparts1.py`. invest-rescore-1's two data schemes are re-implemented there to the
same definition (PR #250 is not on `main` yet) and must reproduce its two `ecy-trend` rows
(+0.11 p 0.001 for (b); +0.06 p 0.099 for (a)) before any ablation is read; if they do not, stop
and report.

- **(b) `jan-points`** (the clean way): before 1953-04 the yield is the January point of the
  year, from that January's decision on; bond returns earn the T-bill rate for return months
  through 1953-04; train window 1927-01..1989-12.
- **(a) `post53`**: no yield before 1953-04, bond returns from 1953-05; train window
  1953-05..1989-12.

Cache: invest1's `_latest()` picks the last-sorted folder under `<cache>/yahoo-1d`, which is now
a folder without `^GSPC`. As in invest-rescore-1, the run sets `GRIMSTRADE_DATA` to a view
(symlinks) under the job tmp dir named `ecy-parts-1-cache` holding only `shiller`, `french`,
`<P8>` and `yahoo-1d/2026-11-12`. `invest1.py` is not changed.

## Ablations (each in both ways; comparator `tsmom12-m` on the same data)

"Freeze" = replace the input by a constant. The percentile is rank-based, so a frozen input simply
drops out of the ranking. The availability of the signal (months where `ecy` is NaN, e.g. before
1953-04 in (a), so the tilt stays 60/40 until 120 months of its own history exist) is kept equal
to the full rule's, so an ablation changes only the ranking, not when the tilt switches on.

| Name | Signal ranked | Trend overlay | Measures |
|---|---|---|---|
| `full` | `ey - y + infl10` | on | reference (= `ecy-trend`; reproduction, not logged) |
| `no-cape` | `-y + infl10` | on | CAPE yield frozen |
| `no-infl` | `ey - y` | on | 10-year inflation frozen |
| `no-yield` | `ey + infl10` | on | bond yield frozen |
| `no-trend` | `ey - y + infl10` | off | trend overlay removed (= `ecy-tilt`) |
| `no-value` | none (p = 0.5) | on | all three valuation inputs frozen: 60/40 inside the trend rule |
| `bills-only` | `ey - y + infl10` | on | bond returns = T-bill in the whole window (`ecy-trend` and `tsmom12-m` alike): stocks/cash only |

`no-value` is added because `tsmom12-m` holds 50/50 and `ecy-trend` centres on 60/40: part of the
gain could be the base mix, not the tilt.

**Bond-sleeve axis before 1953** (lead note), whole train 1927-01..1989-12, `ecy-trend` against
`tsmom12-m` on the same data, a 2x2 of yield data x pre-1953 bond returns:

| Cell | Yield signals before 1953-04 | Bond returns through 1953-04 |
|---|---|---|
| `orig` | interpolated (invest-1) | from interpolated yields (invest-1) |
| `orig-bills53` | interpolated | T-bill (lead's control) |
| `jan-bonds53` | January points | from interpolated yields |
| `jan-points` = (b) | January points | T-bill |

Also descriptive (not logged): each 2x2 cell's gain split at 1953-04; Spearman correlation of
`p(ecy)` with the percentile of each ablated signal over the train window; the 2x2 of tilt x trend
(`ecy-tilt` vs `6040`, `ecy-trend` vs `no-value`).

## What "carries the edge" means (fixed now)

For an ablation X in one way, with the full gain g (over `tsmom12-m`) and the ablated gain g_X
and its p_X:

- **X carries the edge** in that way: g_X <= g / 2 **and** p_X > 0.10.
- **X adds nothing** in that way: g_X >= 0.8 g (removing it keeps at least 80% of the gain, or
  raises it).
- Otherwise: **contributes partly**.

Overall per input: "carries" or "adds nothing" only if the same in both (b) and (a); otherwise
"mixed", stated per way. (a) is low-power (the tilt acts ~1963-1989 only): a miss there alone is
weak evidence.

Bond-sleeve axis: the share of the (b)-minus-`orig` change due to the bond sleeve =
(`orig-bills53` - `orig`) / (`jan-points` - `orig`); and if `jan-bonds53` keeps g >= +0.045
(half of invest-1's +0.09) with p < 0.10, the January-point edge does not depend on bonds being
bills before 1953.

## What follows (fixed now)

- **If the bond yield adds nothing** (`no-yield` keeps >= 80% of the gain in both ways): the
  simpler rule `cape-infl-trend` (below) is what stays parked, in place of `ecy-trend`.
- If the yield carries the edge or contributes partly: `ecy-trend` stays parked as it is;
  `cape-infl-trend` is recorded with its numbers and not parked.
- If `no-value` keeps >= 80% of the gain in both ways, the tilt itself adds nothing: the edge is
  the 60/40 base mix inside the trend rule, and `ecy-trend`'s "parked" reason is wrong (it would
  become dead, with `60/40-trend` noted as a base-mix effect, not a signal).
- The trend overlay is expected to "carry" by construction (without it the rule is `ecy-tilt`,
  which invest-1 had below `tsmom12-m` in train); that result alone says the edge is a valuation
  tilt *inside* the trend rule, nothing more.

## The one simplified rule (pre-declared; no selection)

`cape-infl-trend`: stocks = 0.6 + 0.6 (p(`ey + infl10`) - 0.5), bonds = 1 - stocks, each sleeve
in cash while its 12-month total return is <= 0. `ey` and `infl10` exactly as invest-1 (lags 6
and 2 months); no bond yield in the signal (it enters only through the bond return and its
`mom12`). Its percentile uses the signal's own full history (no yield is needed, so no
availability mask). Scored against `tsmom12-m`: train (b), train (a), and **out of sample
1990-01..2025-10 on invest-1's inputs** (yields after 1990 are month-end `H.15 RIFLGFCY10_N.B`; the signal does
not use them). This is the only rule built from this lane, and its OOS number is reported
whatever the ablations say. Bar for "adds to the trend rule" OOS is invest-1's: gain > 0 and
p < 0.10. Caveat fixed now: the OOS window is not virgin for this rule (invest-1's `ecy-trend`
OOS result was seen, and the two signals share `ey` and `infl10`); an OOS pass would make it a
candidate for a later held-out check, not a pass.

## Rows in `tries.md`

Every ablation run is a `robustness` row (idea `ecy-parts-1`), train period, both ways, plus the
two new 2x2 cells (`orig-bills53`, `jan-bonds53`); `tsmom12-m` gets its own row only where its
data are new (`bills-only`). `cape-infl-trend` gets `variant` rows (train (b), train (a), OOS).
`full` and the comparators already logged by invest-1 / invest-rescore-1 are not logged again.

## Kill / pass

This lane cannot pass anything: it explains a train edge. It can (i) replace `ecy-trend` by
`cape-infl-trend` as the parked rule (yield adds nothing), (ii) kill `ecy-trend` (`no-value`
keeps the gain), or (iii) leave the status unchanged with the carrier named.
