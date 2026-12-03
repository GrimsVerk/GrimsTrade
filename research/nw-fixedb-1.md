# nw-fixedb-1: on the single-series annual NW gate designs fixed-b takes about 1 point off the one-year designs' small-T floor (W65 sized, W62 0.05 over the line: W62 8.5% -> 7.35%, W65 8.2% -> 7.0%) but not W71's 3-year overlap (10.9% -> 9.3%) nor the slow bond-minus-bill outcome (W69 50% -> 47%); a block wild bootstrap sizes W71 but costs heavy power; nothing sizes W69; in the gates' full rules the fixed-b cut changes almost nothing because the placebo ranks bind; no proposal

Lane `nw-fixedb-1` (2026-12-03, UTC; WIDER methods lane, **descriptive only**; the summary-18
follow-up "WIDER (dk-smallt-1): fixed-b / wild bootstrap on the single-series annual NW gates
(W62, W68-W71); check annual-size-1 first"). No strategy, no backtest, no gate, no re-scoring,
**no verdict change, no count change, nothing adopted** (open decision 8 stays open). Card
[`cards/nw-fixedb-1.md`](cards/nw-fixedb-1.md) pushed before any number (82e3bad); code
`research/lib/nwfixedb1.py` and five offline tests `tests/test_nwfixedb1.py` (the bootstrap t
equals a direct `gatenull4.nw_t_cols` fit on the null-imposed outcome to 1e-9; the critical
values equal dk-smallt-1's). Numbers: [`results/nw-fixedb-1.md`](results/nw-fixedb-1.md) and
`.json` (one run, 2026-12-03 07:58 UTC, 90 s on 2 workers). No download: cached JST R6 only.

**Run note.** A first run at 07:56 UTC, with the code committed in 2e7d4b8 except the result
collector (and not yet pushed), crashed at cell 32 of 60 (31 null-cell console lines printed, identical in the re-run) and
before writing any file (cell R's NaN phi broke `list.index`). The collector was fixed, committed and pushed (2e7d4b8), and the run
repeated with the same seeds; it is the only run whose numbers are used. Row in `tries.md`.
After review a guard (`& np.isfinite(t0)`) was added to the bootstrap rejection and the run
repeated (08:08 UTC): both results files came out byte-identical (no true t was NaN).

**Scope check first (card).** annual-size-1 (#302) and size-post1950-1 (#312) measured only the
cut 2 (abs t >= 2, the one-sided T, and the placebo rules), no other critical value and no
bootstrap. This lane regenerated their no-step null and power draws **exactly** (every stored
rule rate reproduced, maximum difference 0) and added new tests on the same true t's. **W70 is
out of scope**: it is a Driscoll-Kraay panel gate (zero curves, #303), dk-smallt-1's kind of t.
W65 was added (single-series NW, built by #312 at no cost).

## Design (from the card)

Designs O62 (W62), O65 (W65), O71 (W71), auxiliary X71bb (W71's shape, bonds minus bills), O68
(W68), O69 (W69): the gates' real outcomes, controls and rows. Null doses: AR(1) phi 0.30-0.95
(post-1950) and 0.70-0.95 (pre-1939), no step, 2,000 draws per cell; cell R (IAAFT copies of the
real W68 / W69 dose; O69 partly aligned, see annual-size-1). Power: 1,000 planted draws per cell
at 1x / 2x of the earlier lanes' benchmark slopes. Tests, two-sided 5% on the same NW t:

| Test | what | O62 | O65 | O71 / X71bb | O68 | O69 |
|---|---|---:|---:|---:|---:|---:|
| t2 | abs t >= 2 | 2 | 2 | 2 | 2 | 2 |
| FB | fixed-b, `forward._ref` (b = (L + 1) / T) | 2.076 | 2.082 | 2.125 | 2.268 | 2.203 |
| KV | Kiefer-Vogelsang Bartlett cubic | 2.090 | 2.096 | 2.141 | 2.285 | 2.221 |
| WB | wild bootstrap, Rademacher per row, null imposed, 199 per draw | | | | | |
| BWB | block wild bootstrap, blocks of 2(L + 1) rows | 6 | 6 | 8 | 8 | 8 |

## Result (rates in %; MC SE 0.5 at 5%, 1.1 at 40%)

**Size, AR null cells (range over phi; card label in the last columns):**

| Design | t2 | FB | KV | WB | BWB | FB | WB | BWB |
|---|---:|---:|---:|---:|---:|---|---|---|
| O62 (W62) | 6.3-**8.5** | 5.5-**7.35** (7.3 at one decimal) | 5.3-7.3 | 3.4-4.9 | 4.1-5.8 | does not fix (by 0.05) | fixes | fixes |
| O65 (W65) | 5.2-**8.2** | 4.3-7.0 | 4.3-6.8 | 2.5-5.6 | 2.3-5.7 | fixes | fixes | fixes |
| O71 (W71) | 6.6-**10.9** | 5.4-**9.3** | 5.1-**9.2** | 3.8-**7.7** | 1.7-5.4 | does not fix | does not fix | fixes |
| X71bb (aux) | **10.0-43.3** | **8.1-39.9** | **7.8-39.5** | 6.4-**36.4** | 5.5-**30.3** | does not fix | does not fix | does not fix |
| O68 (W68) | 2.0-6.0 | 0.7-2.9 | 0.7-2.8 | 0.8-3.7 | 0.9-2.5 | not needed | not needed | not needed |
| O69 (W69) | **27.8-50.4** | **24.9-46.8** | **24.6-46.5** | **18.9-37.1** | **9.2-19.4** | does not fix | does not fix | does not fix |

Cell R: O68 t2 3.8 / FB 1.1 / WB 1.4 / BWB 1.1; O69 63.3 / 60.3 / 53.2 / 38.0 (on the draws with
abs(r0) <= 0.5: 63.2 / 60.7 / 52.0 / 40.2, so the partial alignment is not what makes the bare t
oversized there).

**Gate translation (one-sided, as the gates):** the full rules with the t condition at cv FB
instead of 2 (B_FB, SQ_FB) are at most 0.6 points (B; 0.45 on the AR cells of the gate designs)
and 0.75 points (SQ) below the gates' own rules in size, and at most 1.6 (B) and 1.9 (SQ) points
below in power, in every cell. The placebo ranks, not the cut, decide.

**Power cost** (26 cells; reject with t on the gate's side). Against the size-adjusted test SA
(cut at the same design and phi's null 95% abs t): FB material (> 5 points) in 2 of 26 cells
(O68 phi 0.90: 14.4 / 6.9, where t2 is already conservative, null 95% abs t 1.84); KV 2; WB 7
(O62 phi 0.90 2x 8.0; O65 phi 0.90 1x / 2x 5.4 / 8.2; all four O68 cells, 10-25); BWB 20 of 26 (O71 5.3-18.5,
O68 46-68). Against t2: FB 0.9-2.6 (O62), 1.8-3.5 (O65), 0.1-6.1 (O71), 3.1-10.6 (O68), 0-1.9
(O69). Where t2 and FB are oversized (O71, O69) the "cost" against SA is negative: their extra
power is their extra size.

## Reading

1. **Same split as dk-smallt-1, in milder form.** The one-year post-war designs (W62, W65) have
   a small-T floor of about 2-3 points over nominal (t2 up to 8.5%); fixed-b takes off about 1
   point (W65 sized, W62 at 7.35%, 0.05 over the line, KV 7.30 just under), the wild bootstrap
   all of it (<= 5.6%). b is small here (0.04-0.05), so fixed-b moves the cut only to 2.08.
2. **The 3-year overlapping outcome (W71) is a dependence problem fixed-b barely touches**
   (10.9 -> 9.3%); only the block wild bootstrap, which keeps 8-row blocks of the outcome
   together, sizes it (<= 5.4%), at a material power cost in 6 of 6 O71 cells (5.3-18.5 points
   against SA).
3. **Slow outcome against a persistent dose (W69, X71bb): nothing sizes the bare t.** The best,
   BWB, still rejects 9-19% (O69) and up to 30% (X71bb). This is annual-size-1's spurious-
   regression design; no small-T correction for a fixed bandwidth sees dependence that long.
   The gates' placebo rules already handle it ("both" <= 4.9% on O69, #302).
4. **On short pre-war samples the block bootstrap is useless**: O68's 37 rows give 5 blocks of
   8 (32 sign patterns, 16 distinct abs t*, since a global flip leaves abs t unchanged), and its power collapses (14% vs SA 60% at 1x). WB also loses 10-25
   points there. On O68 the bare NW t is already conservative (null 95% abs t 1.70-2.07), so any
   stricter cut only costs power.
5. **For the gates as run, the cut does not matter.** Replacing 2 by the fixed-b value in "both"
   or the acf rule moves size by <= 0.75 and power by <= 1.9 points: wherever the t is
   oversized, the placebo ranks are what keep size. No past verdict could change: W62 (t -0.21),
   W65 (+1.13), W68 (-1.16), W71 (+1.58) are below 2 already; W69 (+5.87) failed its IAAFT rank.
6. **Proposal condition (card): not met.** No test keeps size in every AR cell of the five gate
   designs (O69 rules all out; FB also misses O62 by 0.05 and O71; WB misses O71; BWB keeps four
   of five but costs material power in 20 of 26 cells). Nothing is proposed.

**Bearing on open decision 8 (fixed-b for panels; not decided here).** The single-series result
agrees with dk-smallt-1: fixed-b partly corrects the ordinary small-T floor (about 1 of 2-3 points) of a Bartlett HAC t and
nothing else; it does not touch overlap-driven or slow-outcome oversizing, which the placebo
families (and the S kill for panels) handle. In single-series gates with placebo ranks the
fixed-b cut is close to cosmetic (<= 0.75 points of size). So this lane adds no reason to adopt
it as a gate change; it supports at most what dk-smallt-1 suggested, a more honest displayed
"t past the line", where b is large (short samples) and the cut moves by more than 0.1.

## Guess against result (card)

- FB brings the one-year designs to 4-6% and O71 to 5-8% (70%): **no** (one-year 4.3-7.35%, O71
  5.4-9.3%).
- FB and KV move X71bb and O69 by a few points only, still far over (90%): **yes** (3-4 points).
- WB more oversized than FB on O71, X71bb, O69 (65%): **no**, WB is lower than FB in every
  cell of those three (O71 7.7 vs 9.3 at most, O69 37.1 vs 46.8); only on the conservative O68
  is WB a little above FB (3.7 vs 2.9 at phi 0.70).
- BWB between FB and t2 on the slow designs, still over the line on O69 and X71bb at phi >= 0.9
  (75%): **no** on the first part (BWB is the lowest of all), **yes** on the second.
- No correction meets the proposal condition (90%): **yes**.
- FB's power cost against t2 2-5 points, against SA under 2 (65%): **partly** (against t2
  0-6 points on the post-war and W69 designs, 3-11 on W68; against SA negative except W68).

## Limits

- One real outcome path per design (the gates' own); MC SE covers the dose draws only.
- Gaussian AR(1) doses without a step; era steps (era-fix-1, era-break-1) are not covered, and
  no bandwidth correction can see an aligned step.
- The bootstraps resample null-imposed outcome residuals with the dose fixed; WB keeps no
  outcome dependence, BWB only within 6- or 8-row blocks (with 5-6 blocks on the pre-war
  designs, its distribution is coarse). Blocks are by row and run across the war gaps of O68 /
  O69 (rows on both sides of a gap can share a multiplier). Other bootstraps (moving blocks, dependent wild with a
  smooth kernel, a sieve AR bootstrap of the outcome) were not tried.
- Block length 2(L + 1) was fixed on the card, not tuned; a shorter block would trade some of
  O71's size for power, untested.
- Two-sided tests; the gates' one-sided t condition is shown only in the gate translation.
- SA is infeasible (it uses the null cell's own quantile) and serves only as the power yardstick.

## Rows in `tries.md`

Three rows: one `note` for the crashed first run, one `note` for the size cells, one `control`
for the power cells; none counted as a try of a strategy or gate.

## Follow-ups (not run)

- DEEPER: a sieve or AR-residual bootstrap of the outcome (fit an AR(p) to the null residuals,
  resample its innovations) on O69 and X71bb, to see whether any outcome-model bootstrap sizes
  the slow bond-minus-bill t, and at what power cost against the placebo rules (low prior: the
  placebo families already size these designs).
- WIDER: the same four tests on the panel gates' *world-mean* variants (common-dose-size-1's
  equal-weight world NW design), where the NW t is single-series but the dose is a breadth
  share.
- Do not redo: t2 / FB / KV / WB / BWB size and power on W62, W65, W68, W69, W71's designs and
  X71bb with AR(1) and cell R doses (this lane).
