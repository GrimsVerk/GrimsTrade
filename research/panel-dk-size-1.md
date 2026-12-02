# panel-dk-size-1: the panel gates' DK t is oversized, and under a null resampled from the gate's own dose the full rule passes falsely about 10% of the time for W53 and W56

Lane `panel-dk-size-1` (2026-12-02, UTC; DEEPER methods lane, next-steps 14(g)). Methodology
study: no strategy, no backtest, no new gate, no new verdict, no count change. The lane
proposed changes only; **after review the lead adopted two of them for new panel gates** (see
"Adopted by the lead" below and `docs/DECISIONS.md` 2026-12-02). Card:
[`cards/panel-dk-size-1.md`](cards/panel-dk-size-1.md) (pushed before any number, a1fe313).
Code: `research/lib/paneldksize1.py` (pushed before the first run, 8adcb89), tests
`tests/test_paneldksize1.py` (9, offline; the vectorised statistic equals `hhcredit1.fit` to
1e-8 on a panel with a dose gap, shifts included). Results:
[`results/panel-dk-size-1-real.md`](results/panel-dk-size-1-real.md) (reproduction, dose checks),
[`results/panel-dk-size-1.md`](results/panel-dk-size-1.md) (all null cells, card and post hoc),
[`results/panel-dk-size-1-posthoc.md`](results/panel-dk-size-1-posthoc.md) (post hoc
diagnostics). No download (0 bytes): each gate's cached inputs through the loaders that
reproduced them in panel-cycle-1 (`panelcycle1.load_gates`) and `wide33` / `patentgate1` for
W57, imported, not edited. All six gates reproduce their records (t -2.71, -1.20, -1.37, -2.24,
+1.91, -0.23; shifted medians and rows as recorded). Per-draw arrays (16 MB) stay in the local
cache.

**Question.** panel-cycle-1 (#277) found a DK test on slow past-return blocks rejecting in
27-43% of null draws. Do the panel gates W53-W57 and W59 have an oversized DK t too, does the
gate's rule (t past 2 on the predicted side AND rank <= 2 of 41 among shifted calendars, and in
the gates' "both" rule also rank <= 2 of 41 among per-market IAAFT surrogates; W57 rank 1 of 21
shifted) keep its size, and what is the null's mean b? W62 is left out (one annual world series
with Newey-West errors, not a panel).

## Answer in six lines

1. **The DK t is oversized in five of six gates, badly for three.** Under the main null S
   (shared-phase surrogates of each gate's own dose: same values per market, same autocorrelation
   and cross-market structure, random timing common to all markets; 1,000 draws) the t is past
   |2| in **33.0% (W53), 18.6% (W54), 16.9% (W55), 35.3% (W56), 6.4% (W57) and 22.7% (W59)** of
   draws (card: oversized >= 10%, badly >= 20%). The null's 95th percentile of |t| is 3.47,
   2.87, 2.70, 3.62, 2.16 and 3.08.
2. **The full rule does not keep its size for W53 and W56.** "Both" false passes on the
   predicted side (b < 0): **10.9% (W53), 3.6%, 5.0%, 10.3% (W56), 1.7%, 6.0% (W59, at the
   line)** against the card's 5.9% line (nominal at most 4.9%); the mirror side is the same
   (9.7%, 8.5% for W53, W56). The shifted ranks and the surrogate ranks remove only about half
   of the t's excess, because both families are narrower than the S null (the per-market IAAFT
   family is independent across markets; see 4).
3. **No Stambaugh / feedback bias of note.** The doses barely load on the markets' own returns
   (R^2 gain of four quarterly return lags 0.0000-0.0021). Linking the simulated dose to current
   and past returns as fitted (F) against the same simulation without the link (F0) moves the
   mean t by +0.15, +0.18, -0.01, -0.16, 0.00, +0.01 (card line 0.30). S and Y have mean t within
   +-0.24 (mean b within +-0.14 of the real |b|, except W59 whose real b is near zero). **But** the card's F/F0 start each market at
   its real first two values, and that conditioning alone centres W53's t at -0.82 (F0), W56's at
   -0.29 and W57's at +0.45: the predictable decay from the dose's first values is common to all
   draws and lines up with the outcome. So **the card's bias rule fired by its first clause
   (|mean t| >= 0.30 in F), traced post hoc to the real-start conditioning**, not to feedback.
   With stationary starts (post hoc Fs/F0s) the centres are -0.19 to +0.21.
4. **Why (post hoc).** Two things must meet: slow dose and outcome dependence, and a dose whose
   cross-market timing pattern is kept. Removing slow persistence (Y, calendar years permuted)
   brings the t to 5.0-10.0% and "both" to 1.2-4.4%. Independent phases per market (SI, the
   gates' own surrogate design) give 8.8-14.4% and "both" 1.6-4.4%. With W53's S doses against
   synthetic outcomes, an iid outcome gives 5.0%, independent AR(1) outcomes 19.5-31.0%, and the
   real outcome 36.5% (SI against the real outcome 7.5%): the real relative-return panel's shared
   episodes (several markets at once) line up with a dose whose markets move with their real
   leads and lags. S keeps the real lagged cross-market correlations (corr of the real pairwise
   correlations with S's mean pairwise at lags 0/4/12 quarters +0.93 to +1.00 for W53, W56,
   W59; SI -0.06 to +0.27) and is less slow than the real doses (low-frequency share 0.74
   against 0.85 for W53).
5. **Proposal (card rule 2 fired; not adopted):** judge a panel gate's t against a
   null-calibrated threshold from an S-type null of its own dose (here 2.16-3.62 instead of 2):
   "both" then passes falsely 1.6-2.5% in S (near mechanical: the threshold is the 95% |t|
   quantile of the same draws, so the t condition alone passes about 2.5% per side; not a nested
   calibration). Simpler form for a future gate: replace the
   per-market independent IAAFT family by 40 shared-phase surrogates and require rank <= 2 of 41
   there (its size and power are untested: a follow-up). Proposal 1 also applies: show the true
   t's percentile in an S null beside the DK t (two minutes per gate). **The lead adopted
   proposal 1 and proposal 5's threshold as an extra kill condition for new panel gates**
   (below).
6. **Verdicts do not change.** W53, the only pass (kill-only, killed by R53), sits at the 8.3rd
   percentile of its S null (|t| 2.71 against a 95% critical 3.47): under proposal 5 it would
   have failed its gate, which agrees with its replication. W54-W57 and W59 failed already (W56's
   t -2.24 is at the 15.2nd percentile). This **qualifies gate-null-5** (#259): its 2.9-3.6% for
   "both" holds for synthetic AR(2) doses with an in-phase common factor, not for W53's own dose
   with its real cross-market timing.

## Part 1: the reproduction and the doses (before any null)

| Gate | rows | real t | acf1 / acf 1 y | mean pairwise corr of D | feedback: R^2 gain of the return lags | largest abs gamma t |
|---|---:|---:|---|---:|---:|---:|
| W53 `hh-credit` | 3,114 | -2.71 | 0.98 / 0.86 | -0.04 | 0.0000 | 1.3 |
| W54 `corp-credit` | 3,077 | -1.20 | 0.94 / 0.72 | -0.01 | 0.0004 | 2.6 |
| W55 `house-price` | 2,500 | -1.37 | 0.96 / 0.76 | -0.05 | 0.0001 | 1.4 |
| W56 `house-value` | 2,615 | -2.24 | 0.97 / 0.84 | -0.06 | 0.0001 | 1.7 |
| W57 `deficit-premium` | 710 | +1.91 | 0.54 / 0.16 (2 y) | -0.01 | 0.0021 | 1.4 |
| W59 `income-growth` | 3,030 | -0.23 | 0.72 / 0.04 | -0.05 | 0.0009 | 1.5 |

The vectorised copy reproduces each gate's t to four decimals. Null doses keep acf1 within
0.03-0.07 of the real (S 0.95 / 0.88 / 0.93 / 0.94 / 0.47 / 0.68; Y removes the yearly
persistence by design: acf 1 y about 0).

## Part 2: the card's cells

(a) and (c): P(|t| >= 2), the null's 95% |t| and mean t (Monte Carlo SE 0.05-0.06).

| Gate | S (1,000) | Y (500) | F (500) | F0 (500) | S 95% abs t | mean t S / Y / F / F0 | real t percentile in S |
|---|---:|---:|---:|---:|---:|---|---:|
| W53 | **33.0** | 6.6 | 17.2 | 19.2 | 3.47 | +0.04 / -0.05 / -0.67 / -0.82 | 8.3 |
| W54 | **18.6** | 8.2 | 11.0 | 10.0 | 2.87 | +0.01 / +0.18 / +0.31 / +0.13 | 23.0 |
| W55 | **16.9** | 8.0 | 10.2 | 10.2 | 2.70 | -0.05 / +0.04 / -0.18 / -0.17 | 19.0 |
| W56 | **35.3** | 10.0 | 9.4 | 7.4 | 3.62 | -0.06 / -0.24 / -0.44 / -0.29 | 15.2 |
| W57 | 6.4 | 5.0 | 7.4 | 7.6 | 2.16 | +0.05 / -0.04 / +0.45 / +0.45 | 95.8 |
| W59 | **22.7** | 8.6 | 7.8 | 8.0 | 3.08 | +0.09 / +0.11 / +0.05 / +0.04 | 41.8 |

(b): false passes (%) on the predicted side b < 0: t-only / shifted-only / **both**; then
"both" on the mirror side; then "both" with the S null's own critical t (predicted / mirror).

| Gate | S | S mirror both | S both, own critical t | Y | F | F0 |
|---|---|---:|---|---|---|---|
| W53 | 17.2 / 12.8 / **10.9** | 9.7 | 2.4 / 2.5 | 4.0 / 3.0 / 2.4 | 13.8 / 11.6 / **8.2** | 16.8 / 14.0 / **11.2** |
| W54 | 10.1 / 4.2 / 3.6 | 4.3 | 1.7 / 1.7 | 2.4 / 1.8 / 1.2 | 3.8 / 3.2 / 1.6 | 5.4 / 4.0 / 2.6 |
| W55 | 8.6 / 6.2 / 5.0 | 4.4 | 2.3 / 2.0 | 3.6 / 3.4 / 3.0 | 6.8 / 5.6 / 4.2 | 6.8 / 5.4 / 4.0 |
| W56 | 18.2 / 12.9 / **10.3** | 8.5 | 2.5 / 2.3 | 6.8 / 5.2 / 4.4 | 8.6 / 5.0 / 3.8 | 6.4 / 3.8 / 2.6 |
| W57 | 2.9 / 2.0 / 1.7 | 2.2 | 1.6 / 1.7 | 2.0 / 1.6 / 1.4 | 0.8 / 0.6 / 0.4 | 1.0 / 0.6 / 0.4 |
| W59 | 10.2 / 6.7 / 6.0 | 6.5 | 2.4 / 2.3 | 3.0 / 2.8 / 2.8 | 3.8 / 3.4 / 2.8 | 4.0 / 3.4 / 2.6 |

F and F0 mirror-side "both": W53 2.4 / 1.4, W54 5.2 / 4.4, W57 4.6 / 4.0 (the start effect
pushes the t to one side). Monte Carlo SE of a 5% rate: 0.7 points (S), 1.0 (others); of 10%:
0.9 / 1.3.

**By the card's rules:** t oversized in S for W53-W56 and W59 (badly for W53, W56, W59), at
the line in Y for W56 (10.0%), oversized in F/F0 for W53-W55. The rule **does not keep its
size**: "both" 10.9% (W53) and 10.3% (W56) in S, 8.2 / 11.2% for W53 in F / F0, W59 at the line
(6.0%, within one SE). Bias rule: the first clause (|mean t| >= 0.30 in F) fires for W53, W54,
W56 and W57, the second (F - F0 >= 0.30) nowhere (largest 0.18); F0 has no return link, so what
fires is the real-start conditioning, not a feedback bias (Part 3).

## Part 3: post hoc cells and diagnostics (after the card's run, not carded)

Shown because two readings needed checking: is the S result a property of S's shared phases,
and is F's centre a feedback bias or a start effect?

| Gate | SI: abs t >= 2 / both | Fs: abs t >= 2 / mean t / both | F0s: abs t >= 2 / mean t / both |
|---|---|---|---|
| W53 | 11.4 / 3.4 | 9.8 / +0.13 / 2.4 | 10.0 / -0.03 / 3.0 |
| W54 | 10.4 / 1.6 | 8.6 / +0.21 / 2.0 | 8.2 / +0.04 / 2.2 |
| W55 | 11.2 / 4.4 | 11.4 / -0.15 / 4.2 | 11.6 / -0.14 / 3.8 |
| W56 | 14.4 / 3.8 | 9.4 / -0.19 / 2.8 | 9.0 / -0.03 / 2.6 |
| W57 | 8.8 / 2.8 | 6.2 / -0.01 / 2.0 | 6.4 / -0.01 / 2.2 |
| W59 | 13.0 / 4.2 | 9.4 / -0.12 / 4.0 | 9.6 / -0.13 / 4.0 |

SI: S with independent phases per market (500 draws). Fs / F0s: F / F0 with each market's
first two values drawn from the AR(2)'s stationary law (500 draws; same noise for Fs and F0s).

- **Shared timing is what breaks the rule.** With independent timing (SI) the t is still
  oversized (8.8-14.4%: a slow dose against a slow outcome with 6 DK lags), but "both" holds
  (1.6-4.4%). With the real cross-market timing (S) the t's spread nearly doubles for W53 and
  W56 and the rule's two families do not follow: the shifted calendars move every market by the
  same k (a narrow family; gate-null-5) and the IAAFT family is SI-like.
- **Against synthetic outcomes** (`posthoc`, 200 draws): W53's S doses give P(|t| >= 2) 5.0%
  on iid outcomes, 19.5% on independent AR(1) 0.75, 31.0% on AR(1) 0.95, 24.5% with a common
  factor, and 36.5% on the real outcome; SI 6.5, 15.0, 29.5, 29.5 and **7.5%**. W59: S 5.5,
  11.5, 13.0, 10.0, **19.5%**; SI 4.0, 8.5, 11.5, 13.5, 12.5%. So persistent outcomes alone
  oversize the DK t for any slow dose, and the real relative-return panel adds a large extra for
  doses that keep their real cross-market timing (W53: 36.5% against SI's 7.5%). A reading, not
  tested: the outcome's shared episodes (several markets falling together: Japan and the Nordics
  around 1990, the euro periphery after 2008) give a dose whose markets lead and lag together
  many ways to line up with a whole group at once, and a DK estimator with 6 lags on about 187
  quarters cannot see that slow common score.
- **S keeps the real cross-market timing; independent timing does not** (post-review check,
  the reviewer's design, computed here: 100 draws, seed 21). For each ordered market pair,
  corr(D_a(t), D_b(t - lag)) on the real dose against its mean over the null draws; the
  correlation across pairs of real with null mean, lags 0 / 4 / 12 quarters: **S** W53 +0.97 /
  +0.96 / +0.93, W56 +1.00 / +1.00 / +0.97, W59 +1.00 / +0.99 / +0.97; **SI** W53 +0.18 / +0.13
  / -0.01, W56 -0.06 / -0.06 / -0.02, W59 +0.27 / +0.04 / +0.03 (mean abs real pair
  correlation 0.37, 0.28-0.30, 0.11-0.12). This is the property that separates S from SI.
- **S is less slow than the real doses.** Low-frequency share (periods >= 10 years) real / S
  mean: W53 0.85 / 0.74, W54 0.67 / 0.58, W55 0.66 / 0.58, W56 0.84 / 0.76, W57 0.48 / 0.43,
  W59 0.18 / 0.18; the real value lies above S's 95% for W53 and W56 (and W55 by a hair). A
  first-eigenvalue share of the contemporaneous correlation (real / S: 0.45 / 0.34, 0.30 / 0.27,
  0.29 / 0.32, 0.40 / 0.31, 0.29 / 0.27, 0.16 / 0.16) points the same way but sees lag 0 only.
- **F's centre is a start effect, not feedback.** Started at the real first values, the AR(2)'s
  expected path (a slow decay to zero, the same in every draw) is a fixed regressor; for W53 it
  lines up with the outcome at t about -0.8. With stationary starts the centres fall to
  -0.19..+0.21 and "both" to 2.0-4.2%. The feedback channel (Fs - F0s) is the same as F - F0
  (+0.15, +0.18, -0.01, -0.16, 0.00, +0.01): small.

## Proposals (the lane's; the lead adopted 1 as a kill condition and 3, see "Adopted by the lead")

1. **Card rule 2 (fired): a null-calibrated threshold.** For a new panel gate, draw about 1,000
   shared-phase surrogates of its own dose (`paneldksize1.shared_phase`; two minutes) and use
   their 95% |t| instead of 2 in the t condition. In S it brings "both" to 1.6-2.5%. Power is
   not measured here; at W53's critical 3.47 it is surely lower than the status quo.
2. **Its simpler form (untested): shared-phase surrogates as the gate's surrogate family.** Replace
   the per-market independent IAAFT family by 40 shared-phase surrogates (same values per market,
   timing changed for all markets together) and keep "rank <= 2 of 41". The true t's rank
   against such a family is the percentile column above; for W53 it would be about 4 of 41, a
   fail.
3. **Card rule 1 (descriptive, cheap):** every new panel gate shows the true t's percentile in
   an S null beside its DK t.
4. **Card rule 3 (by the letter):** the bias rule fired only through the real-start conditioning;
   a feedback-bias line is not needed for these doses. Low priority: an F0-type centre (AR(2) of
   the dose from its real first values, no returns) shows whether a dose's early decay lines up
   with the outcome (W53 -0.82).

## Guess against result

The card guessed: S oversized 10-15% for W53-W56 and near nominal for W57/W59 (**partly**: W57
6.4% right; W53-W56 17-35% and W59 22.7% higher), "both" keeps its size everywhere (**wrong**:
W53 10.9%, W56 10.3%), Y near nominal (**mostly right**: 5.0-10.0%), F bias small (**right for
the feedback**, F - F0 <= 0.18; **wrong for F's centre**, a start effect the card did not
foresee).

## Limits

- One outcome path per gate (the real one), as in gate-null-5/6; another country panel could
  have fewer or more shared episodes.
- S is a stationary Gaussian-phase resampling of a dose that may be non-stationary (credit
  ratios trend); each market is read from a common zero-filled grid (late starters' spans are
  windows of a longer surrogate). By the diagnostics S is somewhat less slow and less coherent
  than the real doses; a reading, not a measurement: S's rates may then be low rather than high,
  but a non-stationary truth could differ either way.
- The IAAFT surrogate family per draw is capped at 30 rounds (the gates ran to convergence);
  W59's extra condition (one more year of lag for 8 interpolated markets) is not applied, so
  W59's false-pass rates are upper bounds.
- The F cells' linear feedback uses four quarterly return lags; a slower link (returns several
  years back driving credit-to-GDP) is not modelled. The card describes a two-stage fit (AR(2),
  then its residuals on returns); the code fits AR(2) and return terms jointly (immaterial: the
  return terms add at most 0.0021 to R^2).
- F/F0 also restart each gap segment from real values: W56 and W59 (no dose 2012Q2-2013Q3)
  restart in 2013Q4 from their real values, a second real-start conditioning inside the sample
  (Fs/F0s draw those starts from the stationary law too).
- **Reproduction:** the post hoc commit 7ab004c added a draw (the stationary starts) inside the
  F/F0 dose generator, which moved the random stream of every batch after the first; the four
  cells that had run before it (W53 F, W53 F0, W54 F, W54 F0) were re-run with the final code
  after review, and every number here is from that run (before: W53 "both" 9.0 / 10.6%, W54 F
  mean t +0.34; the mean t of W53 and every F - F0 difference are unchanged to two decimals).
  All cells now reproduce at the branch head.
- Power of the proposals is not measured; proposal 2 is untested.

## Size and data

No download (0 bytes); 16 MB of per-draw arrays in the local cache (`panel-dk-size-1/`).
Runtime about 30 minutes on one core (two processes at most, under 0.4 GB each).

## Adopted by the lead (2026-12-02, after the review of #284; the owner may reverse)

For panel gates whose cards are committed after #284 is merged (`docs/DECISIONS.md` 2026-12-02;
`research/gate-null.md`, last section): (1) the card shows the true t's percentile in a
shared-phase S null of the gate's own dose (`paneldksize1.shared_phase`, 1,000 draws) beside the
DK t, descriptive; (2) **an extra kill condition**: the true |t| must also exceed that null's 95%
|t| quantile, on the predicted side. It can only remove passes, never add one. Proposal 2
(shared-phase surrogates in place of the per-market IAAFT family as a gating family) stays open
and untested. Past gates are not re-scored.

## Rows in `tries.md`

Three `note` rows (the card's cells; the bias cells; the post hoc cells and diagnostics), none
counted as a try of a strategy or a gate.
