# tally-8: four catch-up fails (R106, R111, R117, W121) enter the equity family, R114 is dropped at the check; every equity headline moves by more than 10%: equity IR (the like-for-like headline) 0.256 -> 0.223, with additions 0.220 -> 0.193; common r without W41 (post hoc) 0.61% -> 0.35%, J3 0.79% -> 0.51%; bond unchanged

**Readings provisional: rests on null draws built from a source copy now held for reproduction only; a re-tally without those gates is pending; direction of the correction: looser (conservative).** (p8-slip-2; see the note at the end.)

**Verdict: the equity "ruled out" lines tighten a lot. Four panel fails landed since tally-5
enter the equity family (R106, R111, R117, W121); R114 was dropped by the card's rank-side rule;
none of W99-W111 is a panel gate. Every equity headline moves by more than 10%. The
headline is the equity IR, which puts every horizon on one yearly scale: 0.256 -> 0.223
(eleven), 0.220 -> 0.193 (with tally-5's additions), -12% to -13%. The common r without W41
(a post hoc reading: tally-3's carded reading includes W41) goes 0.61% -> 0.35% (-43%), and
tally-2's eight with the one-year gates (J3) 0.79% -> 0.51%. Almost all of the move comes from
two well-powered gates, W121 (18 countries, 47 years) and R111 (19 countries, monthly). The
common-r drop leans on R111, whose outcome is one month: without R111 (also post hoc) it is
0.43%.
Bond takes no new gate and does not move (1.73%, IR 0.401 / 0.380).**

WIDER / meta lane `tally-8`, 2026-12-09 (UTC; descriptive, **post hoc by construction**;
desktop cache). Branch `tally-8` (from `main` 5ccd26e7), PR #505. Research only: no strategy, no
new gate, **nothing re-scored, no verdict or count change, no mechanism resurrected, nothing
adopted**. No download (0 bytes, no network); new per-draw summaries 3.6 MB in the local cache
(`tally-8/`).

- Card [`cards/tally-8.md`](cards/tally-8.md), pushed before any number (eb7b4594).
- Code: `research/lib/tally8.py` (family table, adapters, checks, check E, draws),
  `research/lib/tally8_report.py` (readings); offline tests `tests/test_tally8.py` (7).
- Checks: [`results/tally-8-check.md`](results/tally-8-check.md) (before any rate). Tables:
  [`results/tally-8.md`](results/tally-8.md), every number in `results/tally-8.json`.
- Compute: at most 4 processes x 1 BLAS thread (day mode). 1,000 PS draws per gate: R106 2 min,
  R117 6 min, R111 8 min, W121 about 15 min (split over 3 processes after the others finished;
  each batch has its own seeds, so the split changes nothing). Report 1.5 min.
- Merge state: W123 (#495) and R123 (#504, kills W123) merged during the lane; both are US-only
  daily gates, outside the families by the card's rules, and W123 stays out of any pass
  reading (no kill-only pass is alive). W119 still pending.

## In plain words

The tally asks: if every failed gate in a family had the same true effect, how big could that
effect be before so many fails in a row become unlikely? Since tally-5, five more country-panel
gates have failed that fit the equity family. Four pass the checks and enter. Two of them have a
lot of power: W121 (cabinet left share, 18 countries over 47 years) and R111 (news-based policy
uncertainty in 19 countries, monthly). With them in, the effect that the run of fails still
allows is about 40% smaller in r terms and about 12% smaller in information-ratio terms.

## Which gate enters (tally-7's rules, unchanged; card table)

| Gate | Design | Result | Family / state |
|---|---|---|---|
| **R106** (#411) | JST 15 countries, one-year excess return | FAIL | equity, **enters**; joins J3 |
| **R111** (#428) | 19 countries, next-month excess return | FAIL | equity, **enters**; not J3 |
| R114 (#480) | 16 EC countries, 12-month return | FAIL | equity by the rules, **dropped at the check** (below) |
| **R117** (#491) | R114's design, industry dose | FAIL | equity, **enters**; joins J3 |
| **W121** (#493) | 18 countries, 12-month USD return, country and month effects | FAIL | equity, **enters**; joins J3 |
| W99-W104, W106-W108, W111; W105, W109, W110; R99 | US only (Canada for R99) | fails and two killed kill-only passes | none (single market) |
| W114, W117 | 11-country panels | kill-only passes, both killed | dropped from the pass sensitivity |
| W112, W113, W116, W118, W119 (pending), W120, W122, W123, R123, W124 | single market (US daily for W123 / R123; R123 kills W123) or variance outcome | | none |

With W114 and W117 dropped, **no pass is left in the equity family**, so tally-7's passes
sensitivity has nothing to count and was not re-computed.

## Checks (before any rate)

- **R106, R111, R117, W121 reproduce** the gate's own fit (gap at most 2e-14, rows equal the
  record), every shifted calendar to 7e-15, and the side check (independent of the flip code).
- **W121's month effects:** the adapter swaps the subset's QR basis for an exact two-way
  projector (month effects by their counts, country effects by a reduced Schur complement,
  controls by Frisch-Waugh). The first version used a pseudo-inverse of the singular Schur
  matrix and missed the gate's t by 2.4e-4; a dense dummy regression showed that the gate's own
  demeaning was right. Fixed (one country effect pinned at 0) before any rate; it now matches
  to 1e-16. An offline test checks the projector against dense dummies.
- **Found at the check (not foreseen on the card):** R111's, R114's and R117's own calendars use
  rows the k = 0 fit lacks (dose gaps: R111's imputed months, R114's Romanian stop), and R114 /
  R117 also re-scale their controls within country on each calendar's rows, not only the dose.
  So check 3 compares the adapter with the gate's own design at the k = 0 scale (dose and
  controls) on the k = 0 rows. The gap to the gates' own calendars is printed, and the card's
  rank-side rule is applied to all three: R111 rank 4 (own) / 4 (adapter), R117 15 / 16, both on
  the same side; **R114 rank 1 (own) / 4 (adapter): different side, so R114 is dropped** (card).
  Dropping R114 can only loosen the readings (see Reading 4): its countries overlap only R111 /
  R117 among the gates checked, already one minimum, and any further factor or minimum can only
  lower the curve.
- **Check E** (|rho| >= 0.20 on at least 30 cells binds): R106 is bound with W39 (+0.31), W64
  (-0.28) and R106b (+0.38) and enters as min(product of those present, q_R106); in J3, where W39
  sits inside the joint JST cluster and cannot be separated, R106 is bounded against the whole
  reading. R111 is bound with R117 (-0.44, 272 Greek months) and they enter by their minimum. W121
  is independent of everything checked (R111 -0.03, W41 -0.02). R106-R64, R117-W121 and R117-W41
  share no market.

## Result 1: the new gates (rule (d) power, %, 1,000 PS draws, SEED 3628)

| Gate | rows | r 0 | r 0.5% | **r 1%** | r 2% | r 4% | r50 | IR at r 1% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| R106 | 1,095 | 2.4 | 25.1 | **45.0** | 76.0 | 95.5 | 1.14% | 0.244 |
| R111 | 5,791 | 2.9 | 59.1 | **84.6** | 98.5 | 100.0 | 0.40% | 0.755 |
| R117 | 2,873 | 2.9 | 11.6 | **18.1** | 29.7 | 49.5 | > 4% | 0.400 |
| W121 | 9,225 | 2.0 | 57.3 | **85.7** | 98.8 | 100.0 | 0.42% | 0.555 |

All keep their size (2.0-2.9% at r 0). Check A0 (per-draw V reproduces the cached t) gap 0 for all
four. In the readings R106 adds almost nothing: it is bound with W39 / W64 / R106b, and their
product is already below its fail curve. R117 adds nothing beside R111: R111's fail curve is
the lower one.

## Result 2: every reading, tally-7 against new

Baseline: this lane's code without the new gates reproduces every tally-7 value (largest gap 0;
IR curves identical to tally-7's code).

| Reading (95%; 90% in brackets) | tally-7 | **tally-8** | change |
|---|---:|---:|---:|
| equity common r, **without W41** (post hoc; SUMMARY's working figure) | 0.61% (0.45%) | **0.35%** (0.26%) | **-43%** |
| same, new gates without R111 (post hoc) | 0.61% | 0.43% | -30% |
| without W41, calibrated | 0.64% | 0.36% | -44% |
| as carded (with W41) | 0.18% | 0.14% | -22% |
| without W41, E-S2 bounds | 1.10% | 0.64% | -42% |
| **J3 main** (tally-2's eight x R106b x the one-year new gates) | 0.79% (0.60%) | **0.51%** (0.38%) | **-35%** |
| J3 S1 (W57 bounded with the five) | 0.93% | 0.57% | -39% |
| tally-2's calibrated eight x the same | 0.82% | 0.52% | -37% |
| **equity IR, eleven** + tally-7's two + new | 0.256 (0.215) | **0.223** (0.182) | **-13%** |
| **equity IR, with additions** + two + new | 0.220 (0.181) | **0.193** (0.155) | **-12%** |
| IR without W41 (ten) | 0.281 | 0.246 | -12% |
| IR with additions, without W41 | 0.241 | 0.211 | -12% |
| IR with additions, E-S2 | 0.351 | 0.320 | -9% |
| bond J2 r95 / r90 | 1.73% / 1.37% | 1.73% / 1.37% | 0 |
| bond IR95 J2 six / with W74 | 0.401 / 0.380 | 0.401 / 0.380 | 0 |

**Monte Carlo error** (2,000 resamples of the new gates' draws, the rest fixed; 5% / median /
95%): common r without W41 0.34 / 0.35 / 0.35%; J3 0.50 / 0.51 / 0.53%; IR with additions
0.192 / 0.193 / 0.195; IR eleven 0.221 / 0.223 / 0.225. **Leave one out** (25% line, both IR
readings): no single gate carries either one. The largest rises when one gate is left out are
W41 +10% / +9%, W121 +9% / +8%, W39 +6% / +9%, R53 +9%, R111 +4%; R106, R117 and W115 0%.

**Headline moves** (card: more than 10%, or a change in the quoted rounding): **all equity
headlines move by more than 10%** (common r -43%, J3 -35%, IR -13% / -12%). The E-S2 IR reading
(-9%) is the only equity reading that moves less. Bond: nothing moves.

## Reading (post hoc throughout)

1. **The equity lines tighten by much more than in tally-7.** That lane's gates were weak (15-21%
   power at r 1%). Here W121 and R111 each have about 85% power at r 1%, so a common effect of 1%
   would very likely have shown in at least one of them.
2. **Horizon caveat for the r readings.** R111's outcome is one month. Its r is a partial R^2 of
   a monthly return, which means a far larger yearly effect (its IR at r 1% is 0.76, against
   0.24 for R106's one-year outcome). tally-1 kept day and week panels out for this reason;
   monthly panels have been in tally-3's common r since W41. Without R111 the common-r headline
   is 0.43%, not 0.35%. The IR readings put every horizon on one yearly scale, so they are the
   like-for-like ones: -12% to -13%.
3. **Proposed for SUMMARY (the lead decides):** headline, the like-for-like yardstick: equity
   IR **about 0.22 (0.223)**, with tally-5's additions **0.19 (0.193)** (were 0.26 / 0.22);
   bond unchanged (about 1.7%, IR 0.38 with W74 / 0.40 without). Beside it, for comparison:
   equity common r without W41 (post hoc) **about 0.35%** (0.43% also without R111's one-month
   outcome, post hoc too), down from 0.61%; tally-2's eight with the one-year panel fails (J3)
   **about 0.51-0.57%** (was 0.79-0.93%). No kill-only pass remains in the equity family (W114
   and W117 were both killed by R114 / R117; SUMMARY's nine kill-only passes are all killed, and
   W123, merged since, is killed by R123), so tally-7's proposed "counted as passes" sentence is dropped.
4. **What it does not say:** nothing about any one mechanism; no verdict, count or rule change.
   R114 is out only because of the adapter's fixed scaling (card rule). Entering it could only
   lower the curves: each added factor is at most 1 and a minimum over more curves is no higher.
   The one way an added gate could raise a curve is by binding two separate factors into one
   Frechet minimum; R114 has R117's 16 countries, which share no market with W121 or W41, so
   its only possible partners within check E are R111 and R117, already one minimum.

## Guess against result

All five adapters reproduce (**wrong**: four do; R114's rank side differs, dropped).
R114 / R117 re-scale gaps under 0.1 (**wrong**: largest 0.62 / 0.55, median 0.14 / 0.12). Check E:
R114-R117 bound (not computed: R114 dropped). R106-R106b bound (**right**, +0.38). Every other pair
independent (**wrong**: R106-W39 +0.31, R106-W64 -0.28, R111-R117 -0.44 bound). Power at r 1%:
R106 25-40% (**wrong**, 45.0%); R111 60-90% (**right**, 84.6%); R117 20-40% (**wrong**, 18.1%);
W121 40-60% (**wrong**, 85.7%). Sizes at most 5% (**right**). Common r without W41 0.40-0.50%
(**wrong**: 0.35%); J3 0.55-0.70% (**wrong**: 0.51%); IR with additions 0.17-0.20 (**right**,
0.193); at least one move above 10% (**right**). R111 carries the IR readings in leave-one-out
(**wrong**: +4%; no gate carries them). Bond unchanged (**right**).

## Limits

- Post hoc in every sense (known results, a set defined after them).
- Check E only on the same calendar: the monthly new gates against the quarterly five or the
  annual gates are not checked. Where an unseen dependence exists, the independent product
  makes the readings too tight.
- R111's, R114's and R117's own calendars differ from the adapter's (rows and scaling). The
  power of R111 and R117 is measured under the adapter's calendars, whose real-t rank matches
  theirs (4 / 4, 15 / 16).
- W121's dose is a step function (it changes only when a cabinet changes). Its shared-phase
  surrogates are rank-remapped and are smoother than the real dose, which may flatter its
  power. This is the same uniform yardstick as the other gates.
- R111 and W121 dominate. Leaving one out moves the IR readings by under 10%, but the common-r
  readings rest on the two together.
- Inherits the earlier tallies' limits (rule (d) as a uniform yardstick, PS error model, lag-0
  linear plant, grid top 4%).

## Do not redo

The 1,000 PS draws of R106, R111, R117, W121 (SEED 3628, gate index 22 / 23 / 25 / 26) and their
per-draw V; the family assignment of the gates landed up to W124; R114's drop at the check.

## Follow-ups (not run)

- **DEEPER (tally methods):** a horizon-matched common r (r per year rather than per period),
  so that one-month gates such as R111 and W41 enter on the same footing as the one-year ones.
  Until then cite the IR readings, or the common r with and without R111.
- **WIDER:** a cross-calendar check E (monthly against quarterly / annual doses, aggregated) for
  W121 / R111 against the quarterly five and the JST gates.
- **R114:** an adapter that re-scales per calendar (the gate's own design inside the PS draws)
  would let R114 enter; it can only tighten the readings.

## Rows in `tries.md`

One `note` row (family assignment, the four gates' draws, the re-read readings), not counted as
a try of a strategy or gate. No gate row.

## Note 2026-12-09 (p8-slip-2): P8-origin inputs read after p8-exit-1

This lane read no P8-origin file: its readings use cached null draws that include W50 and W53-W55's (tally-2's joint draws, tally-3 / tally-6's W50 own runs, tally-5's A-files), built from P8-origin designs before the rule. Under the CoS ruling of 2026-12-09 13:27 UTC its cells stay as recorded; the headline readings, computed before 08:55 UTC that day, are marked provisional: nothing new may build on them and no decision may cite them; a re-tally without those gates is pending. The bond readings are provisional too (W63, re-sourcing pending).
