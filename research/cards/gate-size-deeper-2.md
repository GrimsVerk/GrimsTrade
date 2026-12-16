# Card: gate-size-deeper-2 (W121 and W126, the two rows #628 did not run)

Methods lane `gate-size-deeper-2`, 2026-12-16 (UTC), lead 4 (DEEPER follow-up of #628
`gate-size-deeper-1`). Branch from `main` 1c358fd6. Simulation only, on the gates' own captured
designs; synthetic outcome noise; **no outcome series read, no new gate, no verdict, nothing
re-scored, no count change, no SUMMARY figure changed**, no download. This card is committed and
pushed **before any number of this lane is computed**. Under the CoS ruling of 2026-12-15 a size
check flags only.

## Rows

W121 and W126, the two-way #284 panels that #628 ran for about 34 minutes each without finishing
and recorded as "not run (time)". Designs load only as #628 loads them
(`gatesizepersist1.setup`), under `research/lib/p8audit.py` with `GRIMSTRADE_P8_REPRODUCE`
unset. If a design needs P8- or P0-origin raw files (a refusal), the row is recorded as "not run,
reason" and nothing is worked around. Never P2.

## Method (exactly #628's)

Same code path, `research/lib/gatesizedeeper1.full_row`, same four cells (Gaussian, t(4), slow20
stress, stale), same conditions (t <= -2 at k = 0, calendar rank where >= 20 recovered shifts,
40 dose surrogates where the gate had them, the #284 joint null at 200 surrogates and rank <= 10
of 201, one-sided as #628), same seeds [4242, 3, D, M, cell], same batches of 200. The only
change: **fewer draws per cell**, because of a 35-minute lane limit. The draw count is fixed
from a timing probe of ONE 200-draw batch (time only, its counts discarded and not read):
the largest of 4,000, 3,000 or 2,000 draws per cell that fits about 20 minutes of wall time on
3 workers (rows and cells run as separate jobs). Since the seeds are per cell, each cell's draws
are the first draws of #628's 10,000-draw stream for that row and cell. MC SE stated per figure
(about 0.24-0.33 points at 2.3%).

## Flag rule (#628's, unchanged)

Nominal 2.275%. **Flagged**: the full rule's size above 2 x nominal (4.55%) in a non-stress cell
(Gaussian, t(4), stale), point estimate, MC SE shown. **Stress note**: slow20 above 2 x nominal
or above 2 x the row's own Gaussian size, non-stress cells under 2 x nominal. #284 rows are
upper bounds in #628's net sense (one-sided #284 condition, 200 surrogates). A flag changes no
verdict.

## Compute and custody

At most 3 worker processes, one BLAS thread each, no GPU; per-row-and-cell outputs under
`<cache>/gate-size-deeper-2/` (not committed). Record `research/gate-size-deeper-2.md`.
