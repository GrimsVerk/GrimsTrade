# osap-bar-1: 212 published US stock signals and 114 placebos at the pick bar

Lane `osap-bar-1` (DEEPER/WIDER, desktop lead, run 7-10 Dec 2026), 2026-12-08. Card
`research/cards/osap-bar-1.md`, pushed first (a2894adf, 01:10 UTC by the commit clock); the run
script was pushed at 01:14 UTC and run once at 01:14 UTC. Numbers: `research/results/osap-bar-1.md`
(statistics only), rebuilt by `uv run --with pyarrow --with pandas python -I
research/lib/osapbar1_run.py` (set `GRIMSTRADE_DATA` to the cache root; the script refuses to log a
second time, `OSAP_NOLOG=1` rewrites the result without logging).

**Data.** Open Source Asset Pricing, Chen and Zimmermann (2022), "Open Source Cross-Sectional Asset
Pricing", Critical Finance Review 11(2); release 2026.10 (Hugging Face `OpenSourceAP/CrossSection`,
CC BY 4.0), cached by data-wide-3 (PR #401, merged; `DW3_OSAP_PIN`). Long-short portfolios as in the original papers (`port == LS`), monthly, to 2025-10. Ken French
monthly factors for the yardstick. No data row is printed or committed.

## The answer on one screen

**No published US stock signal clears the pick bar after publication and costs; neither does any
placebo; neither does an equal-weight combination of them all. The difference-form bar has an
empirical false-pass rate of 0 on 227 placebo tests, and lets through no more predictors than
placebos (both 0). Cleaner negative, as the card's power plan expected (power about 0).**

| Question | Result (difference form vs `tsmom12` on the US market above bills; bar z >= 4.72) | Verdict |
|---|---|---|
| 1. Empirical null: placebos | 0 of 113 clear 4.72 or 3.27 post-publication, gross, net or 2x net; full sample 0 of 114 at 4.72 (1 at 3.27, gross only). Placebo z p95 net post-publication -0.56, max +1.99 | the bar is not leaky on published-but-weak signals; its false-pass rate here is 0 |
| 2. Post-publication: predictors | 0 of 208 scored clear 4.72 (or 3.27, or even 1.645) net; gross 5 at 1.645, 0 at 3.27; max net z +0.99 (DivYieldST); median net d -0.69 | **fail**, same count as the placebos (0) |
| 3. Fixed combinations | C1 equal weight of all, post-publication entry, 1994-01..2025-10 (22 to 195 signals): SR 0.47 net against the yardstick's 0.69, d -0.22, z -0.75. C2 category-balanced: SR 0.35, z -1.19. Gross: C1 SR 1.35, z +2.23 | **fail** (both) |

What the costs do: the average post-publication predictor earns 0.31% a month gross and **0.05% net**
(McLean and Pontiff's decay and Chen and Velikov's "a few basis points net", reproduced on this
release); 101 of 208 have a positive net mean. The combination's gross Sharpe of 1.35 becomes 0.47
under the card's haircuts and -0.41 under double haircuts. The verdict turns on costs only between
"fails at z -0.75" and "fails at z +2.23": it is a fail at every cost level.

## Question 1: the empirical null, and what it says about the two lenses

The card's main methods question was how often a placebo clears the repo's bar by chance.

- **Difference form (the bar):** never. 0 of 113 post-publication and 0 of 114 full-sample placebo
  tests clear 4.72, at any cost level. Even at 3.27 (the ONC end) one placebo clears, full sample,
  gross. Predictors look the same post-publication (0 of 208). Full-sample gross predictors do clear
  (4 of 212 at 4.72, 8 at 3.27), but that window contains the papers' own fitting samples; net, 0.
  The reason is the yardstick: `tsmom12` on the US market has an annual Sharpe of 0.57 over
  1927-2025 and 0.69 over the median post-publication window, above the net Sharpe of almost every
  long-short portfolio. In the difference form a signal must beat the trend rule's Sharpe outright,
  and published US stock signals after costs do not.
- **Alpha form (beside it, not deciding):** leaky. Post-publication net, 2 of 208 predictors
  (1.0%) and 1 of 113 placebos (0.9%) reach z 4.72; full sample net, 25 of 212 predictors (11.8%)
  and **5 of 114 placebos (4.4%)**. A test sized for a per-test false-pass rate of about 1e-6
  (z 4.72) passes 1-4% of placebos. Two readings, not separable here: OSAP's placebos are not
  nulls (the top placebos are quarterly versions of value: EPq, alpha z 5.16, and BMq 3.74), and
  the Newey-West alpha z on monthly long-short returns runs high (DivYieldST: net SR 0.86 over 46
  years implies a naive z of about 5.8 if its residual IR is near its SR; NW gives 7.74). Either way: **an alpha-form pass on
  published long-short portfolios is weak evidence unless it also beats the placebos' alpha
  distribution**, and the placebos set that yardstick. Descriptive; no verdict changes.
- Predictors whose post-publication net z exceeds the placebos' 95th percentile (-0.56): 16 of 208
  (10.4 expected if both came from one distribution): a small excess, one-sided 5% each, not
  deflated.

## Question 2: post-publication, net of costs

- 208 of 212 predictors have at least 60 post-publication months (median 226 months); 4 do not.
- 0 clear 4.72, 3.27 or 1.645 net. Best: DivYieldST (published 1979, 550 months, net SR 0.86,
  d +0.24, z +0.99), VolumeTrend (+0.42), XFIN (+0.09), GP (+0.04), EarningsStreak (+0.02); the
  rest below 0.
- Splits (net, all 0 at every threshold): cost class low 92 (median z -1.78), mid 68 (-2.03),
  high 48 (-2.69); published <= 2005 99 (-2.14), later 109 (-1.98); OSAP 1_clear 162 (-2.04),
  2_likely 46 (-2.41). No split changes anything; later-published signals do not look different,
  which is the only check of hindsight in the list this lane could run.
- Mean gross return post-publication 0.314% a month against 0.502% over each predictor's full
  sample (ratio 0.63; the full sample includes the post-publication months, so the in-sample decay
  is larger).

## Question 3: fixed combinations

- C1 starts 1994-01 (the first month with 20 or more post-publication predictors: 22), 195 by
  2025-10, 382 months. Net SR 0.47, yardstick 0.69, d -0.22 (SE 0.29), z -0.75. Halves: d +0.05
  before 2009-12, -0.58 after.
- C2 (equal weight within each data category, then across categories): net SR 0.35, z -1.19.
- Against the six-asset `tsmom12` (1994-03..2025-10, robustness): C1 net d -0.37, z -1.35.
- Gross: C1 SR 1.35, z +2.23; C2 1.30, z +2.11 (below 3.27 even before costs). Double costs: C1
  z -3.76, C2 -4.51.
- Beside it (alpha form, not deciding): C1 net alpha z +3.44, C2 +2.74; best long-only mix gain
  +0.33 and +0.20 Sharpe. C1's alpha z sits between the ONC end (3.27) and the bar (4.72): by the
  card it changes nothing, and question 1 shows the alpha form passes placebos at 1-4%. Recorded as
  the one number a later alpha-form lane might look at, with that caveat.

## Counting (the lead's call)

**Lead's call (Desktop lead 2026-12-07, after review):** counting accepted as proposed: N + 208 (the
one `search` row, stating N = 208) + 2 (the C1 and C2 `variant` rows); the placebos one `control` row,
not counted; the full-sample screen a `screen` row, not a second family; counts of mechanisms and
gates unchanged. The register today counts a `search` row as one try, not its stated N: queued as the
eng lane `eng-register-n` (make the register honour the row's N, then check `BAR.md`'s N and the
bar z). Logged as a `note` row in `research/tries.md`. The proposal as the lane wrote it follows.

Logged in `research/tries.md` (idea `osap-bar-1`, 11 rows):

- `baseline`: the yardstick (`tsmom12` rule on the US market above bills, 1927-07..2025-10, SR 0.57).
- `control`: the placebo calibration, one summary row (113 placebos post-publication; counts).
  Proposal: not counted in N (a calibration, by analogy with "Planted-signal controls").
- `search`: the post-publication test, one summary row, **N = 208** ("counts as 208 tries").
  The register counts any row as one try today; proposal: an eng/register lane makes the register
  honour a `search` row's stated multiplicity (none of the earlier rows uses the kind on `main`).
- `screen`: the full-sample screen (descriptive, in-sample inflated): the same 212 signals; not a
  second family (A.3: the full-sample series contain the post-publication months).
- `variant`: C1-net and C2-net (N + 2). `robustness`: C1/C2 gross and double net, C1 vs six-asset.
- Bar after adding N = 210 at the register's rho 0.55: N_eff 630, **z >= 4.77**; at independence
  N 1,399, z >= 4.99. Nothing lands between 4.72 and 4.77; verdicts unchanged. This lane does not
  edit `BAR.md` or `SUMMARY.md`. Counts of mechanisms and gates: unchanged (no gate; this is a
  pick-bar test, not a timing gate).

## Limits

- **OSAP construction choices.** The original-paper construction is used as published (often
  equal-weighted deciles or quintiles, including small stocks); OSAP's replication can differ from
  the paper (its own quality grades over predictors and placebos: 184 good, 58 fair, the rest distant, lacking data or ungraded). Equal-weighted small-stock portfolios are
  the ones least tradable and most costly.
- **Costs are a fixed haircut by class, not measured.** No stock-level turnover is available
  (the firm-level files need CRSP). The levels follow Novy-Marx and Velikov (2016) and Chen and
  Velikov (2023) as remembered, not re-read; for equal-weighted small-stock portfolios they are if
  anything kind. No netting across signals in C1/C2 (harsh to the combination). The gross numbers
  bound the question: even gross, nothing reaches 3.27.
- **Survivorship and data.** OSAP is built from CRSP/Compustat by its authors (delisting handling
  is theirs, not checked here). Returns are as published in release 2026.10; earlier releases
  differ slightly.
- **Hindsight in the signal list.** The 212 are the signals published, refereed and chosen for
  replication in the 2020s; a 1995 investor could not have known which of the signals then
  published would later be in this list. Post-publication months are out of sample for each paper,
  but the list is not. The placebos share the selection, so the predictor-placebo comparison
  partly differences it out; the publication-year split shows no difference. Not fixed, stated.
  The bias favours the predictors, so it strengthens the negative.
- **Publication date by year.** OSAP gives the year only; the window starts the January after, a
  little later than the journal date (McLean and Pontiff), which drops up to a year per signal.
- **Placebos are not pure nulls.** Their rates are an upper reference for a true null (question 1).
- **Yardstick.** The `tsmom12` rule on the US market (monthly, above bills, no volatility cap) is a
  proxy for the live six-asset book; the six-asset robustness row agrees (C1 z -1.35).
- **B7.** Long-short portfolios cannot be held by the paper broker (no shorts); even a pass would
  not have been a pick.

## Follow-ups (not run)

Lead's calls (Desktop lead 2026-12-07): `eng-register-n` queued (first item below); the alpha-form
calibration against bootstrapped nulls queued as a methods follow-up, required before any alpha-form
pass on published long-short portfolios is believed; the queued lane on private dataset P3
(provisional id, owner data rules 2026-12-08) deprioritised (likely the same verdict), kept in the
queue with the placebo-style calibration note.

- DEEPER (methods, register): let the register count a `search` row as its stated N (this lane
  logged one; proposal above). Small eng lane, card first.
- DEEPER (methods): before any alpha-form pass on published long-short portfolios is believed,
  compare it with the OSAP placebos' alpha distribution (here 4.4% of placebos pass at 4.72 full
  sample) and use the bootstrap SE for every series, not only z >= 3. A short methods lane could
  measure the NW alpha z's size on OSAP placebos with block-bootstrapped nulls.
- WIDER: the queued lane on private dataset P3 (a many-country factor set; provisional id) would
  add little beyond this: the same verdict is expected (costs dominate, yardstick Sharpe above net
  factor Sharpes). If run, reuse `osapbar1.py` and pre-register the placebo-style calibration on
  the set's weakest factors.
- Not to redo: the post-publication count of OSAP 2026.10 predictors at the pick bar (this record).
