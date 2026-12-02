# commod-flip-1: why does the re-entry phase flip sign on commodities and commodity currencies?

Lane `commod-flip-1` (DEEPER, descriptive; next-steps item 11 (f), from reentry-lean-1 #276 and
reentry-placebo-1 #279), 2026-12-02 (UTC). Branch `commod-flip-1`, PR #297. Research only: fake
money, cached keyless data (#276's files; no download, 0 bytes added to the cache), no change to
the gym, the daily runner, the scoreboard, the workflows, the live strategies or the
`own_vol_70` paper book. Nothing after 2025-10-31 read; the held-out year untouched. Card
(pushed at 22:23 UTC in 2c73b00, before any number): [`cards/commod-flip-1.md`](cards/commod-flip-1.md).
Code: `lib/commodflip1.py` (pushed in 9b70f3a before the run; reuses `reentrylean1`,
`reentrylean1_b` and `results/reentry-placebo-1.json`), post hoc `lib/commodflip1_posthoc.py`
and review checks `lib/commodflip1_review.py`;
tests `tests/test_commodflip1.py`. Tables: [`results/commod-flip-1.md`](results/commod-flip-1.md)
(+ `.json`, carded) and [`results/commod-flip-1-posthoc.md`](results/commod-flip-1-posthoc.md)
(post hoc).

**Descriptive only, seen data.** No gate, no kill rule, no verdict of #276 or #279 changes. All
38 series were used by #276 and #279. Every number below is marked **[carded]** (fixed on the
card) or **[post hoc]**.

## The answer on one screen

**None of the carded mechanisms explains why the phase gap flips. The flip is real within
frequency and it is in the mean return (that it sits in the first half year after a re-entry
is #276's test A restated: T2's first bin is A's phase).
Spike volatility, V-shaped rebounds, jump (supply-shock-like) re-entries and currency carry
are each ruled out or point the other way. On the book side, COM8's loss compared with the
other series comes from the re-entry-specific part, i.e. A's flip showing up in the book. The
extra gain on CCY4 is extra share plus own-vol costing there, not re-entry timing.**

- **The flip is in the mean, not the vol [carded T1].** The vol part of the gap is about zero
  everywhere (a_vol COM8 +0.035, CCY4 +0.003, REST21 +0.042). The mean part carries all of it
  (a_mean COM8 -0.299, CCY4 -0.258 against REST21 +0.343).
- **Trend age [carded T2]: mostly A restated.** The [0, 6) bin is A's phase by construction
  (corr of a with the [0, 6) marker over the 33 series 0.975), so its contrast (COM8 -0.16, CCY4
  -0.20 against REST21 +0.24; t -3.02, -5.31) is not independent evidence. Only [0, 6) against
  12+ is informative. At 12+ months the levels relative to each series' aged invested Sharpe
  are COM8 -0.017, CCY4 +0.112 and REST21 -0.134, i.e. contrasts of +0.12 (t 1.32) and +0.25
  (t 3.94): smaller in size than the [0, 6) contrasts, so the card's label is "re-entries
  weaker" for both. The two bins also mirror each other in part (each is relative to the same
  series average), so this says where the gap sits more than why.
- **Not V-shaped rebounds [carded T3]: the reverse.** Over the 33 series, re-entries after a
  large run-up from the trough earn *more* in the phase than those after a small one (g_hi -
  g_lo +0.377, SE 0.126, t +2.98). COM8 re-entries come after *smaller* run-ups than REST21's
  (0.53 against 0.67 asset sd, t -2.39). COM8 and CCY4 are below REST21 in both halves (COM8 hi
  -0.15 / lo -0.48; CCY4 -0.03 / -0.75; REST21 +0.49 / +0.16). Recovery fractions are alike
  (0.39, 0.45, 0.44).
- **Not jumps or supply shocks [carded T4]: again the reverse.** Re-entries after a 3-month
  run-up of at least 2 sd are no more common in COM8 (0.065 against 0.073) and rarer in CCY4
  (0.015). Where they occur they pay more (jump minus non-jump +1.13, t +3.34, 24 series). The
  gap without them is still negative (COM8 -0.40, CCY4 -0.30). Energy re-entries within 12
  months of a dated oil supply shock: crude 4 of 39 (g -1.11 against +0.02, fits), natgas 4 of
  38 (+0.26 against -0.80, does not), coal 5 of 57 (+4.14 against -0.89, does not). Taken
  together they do not fit, and the counts are tiny.
- **Not carry [carded T5].** CCY4's FX phase gap of -0.263 splits into spot -0.180 and carry
  -0.066. Carry is a little lower in the phase (2.26% a year against 2.89%, consistent with
  rate cuts after a currency fall), but the spot move carries the gap.
- **Roll yield [carded T6]: untested.** The COM8 series are spot PPI indices and spot gold. No
  futures term structure is in the cache.
- **The book on COM8 [carded T7, re-read of #279].** The lean minus the 0.66 twin is -0.075 =
  exposure -0.004 + random-date override -0.048 + re-entry-specific -0.023. By the card's rule
  that "supports own-vol timing" (the override cost is over half of d). But the override costs
  about as much on REST21 (-0.038; COM8 minus REST21 -0.010, t -0.37). What sets COM8 apart is
  the re-entry-specific part (Q_RND -0.023 against +0.050, diff -0.073, t -2.00) and G_RE (diff
  -0.083, t -3.15). So, compared with the other series, the COM8 loss is A's flip appearing in
  the book. Over the 33 series, d66 correlates with a (+0.49) and not with G_RND (+0.01).
  **It leans on PPI-natgas [post hoc, review-requested]** (natgas Q_RND -0.208). Without natgas,
  COM8's Q_RND is +0.003 (diff -0.047 against REST21, t -1.67); the d66 gap of -0.077 then
  splits into about 40% exposure + override (-0.006, -0.025) and 60% re-entry part (-0.047);
  G_RE stays negative (diff -0.072, t -2.66). So the re-entry part is the larger share of the
  COM8 gap but is not separated from zero without natgas.
- **The book on CCY4 [carded T7].** +0.062 = exposure +0.029 + override +0.009 + re-entry
  +0.023. "Less own-vol" is *not supported* by the card's rule (+0.009 is under half of +0.062).
  Compared with REST21, CCY4's extra +0.046 is exposure (+0.025, t +3.18) plus a cheaper override
  (G_RND +0.048, t +2.60), less a smaller re-entry part (-0.027). So the lean gains on CCY4
  *despite* the negative phase gap: own-vol holds those sleeves at a low share (the twin's
  override room at non-phase held resets is 0.59 against 0.42) and overriding it costs less
  there (pooled-2's finding).
- **Vol forecastability [carded T8] and the phase override [carded T9].** Commodity vol is more
  forecastable (Spearman of sigma against the next month's |return|: COM8 0.345, CCY4 0.259,
  REST21 0.150; t +3.15, +2.15). **Label: mixed** (the card's T8 is one joint rule: COM8
  marker above REST21 with t >= 2, CCY4 below REST21, and corr with G_RND over the 33 series
  <= -0.3; on rho: yes / no / no (+0.12); on the tercile gap: no (t 1.22) / yes / yes (-0.34);
  the code's per-group split printed "supports" for COM8 and "mixed" for CCY4, see "Card against
  run"). Both commodity-linked groups have more forecastable vol and opposite B signs, and the
  correlation of rho with G_RND over the 33 series has the wrong sign (+0.12). So it does not
  explain why B splits; only the tercile gap meets the |corr| >= 0.3 condition (-0.34). T9 is
  not supported: the phase override is 0.38 on COM8 against 0.27 (t 1.78), and phase vol is not
  higher (ratio 0.97 against 0.94).

| Card label | COM8 | CCY4 |
|---|---|---|
| T1 spike vol in the phase | not supported | not supported |
| T2 trend age | re-entries weaker | re-entries weaker (whipsaw part: frequency artefact, post hoc) |
| T3 V-shaped re-entries | not supported (reverse) | mixed 1 of 2 (run-up part: frequency, post hoc) |
| T4 jump / supply shock | not supported (reverse) | not supported (reverse) |
| T5 carry | - | not supported |
| T6 roll yield | untested (no data) | - |
| T7 decomposition of B | "own-vol timing" by the rule; vs REST21 the re-entry part | "less own-vol" not supported; vs REST21 exposure + cheaper override |
| T8 vol forecastability | mixed (the card's joint rule; the code's per-group split gave 'supports') | mixed (one joint rule for both groups) |
| T9 override where vol is high | not supported | not supported |

Moving the gap halfway to REST21 (T3, T4): neither low-run-up-only nor non-jump-only does it,
for either group.

### Post hoc: frequency (uncarded; `results/commod-flip-1-posthoc.md`)

CCY4 is all daily (weekly decisions), COM8 all monthly, and REST21 mixes both. That matters for
step-based markers. Within frequency [post hoc]:

| Marker | COM8 vs 14 monthly REST | CCY4 vs daily FX-JPY/GBP/CHF/SEK |
|---|---|---|
| a | -0.264 vs +0.443 (t -3.27) | -0.255 vs +0.220 (t -2.36) |
| first-6-month Sharpe (rel.) | -0.158 vs +0.275 (t -2.93) | -0.200 vs +0.142 (t -2.57) |
| whipsaw rate | 0.52 vs 0.45 (t +1.40) | 0.78 vs 0.75 (t +0.63) |
| run-up u | 0.53 vs 0.61 (t -1.35) | 0.82 vs 0.78 (t +0.74) |
| rho (vol forecast) | 0.345 vs 0.151 (t +3.01) | 0.259 vs 0.129 (t +2.71) |
| exposure part of B | -0.004 vs +0.004 (t -1.38) | +0.029 vs +0.005 (t +3.01) |
| G_RND | -0.048 vs -0.038 (t -0.39) | +0.009 vs -0.022 (t +1.15) |
| Q_RND | -0.023 vs +0.048 (t -1.94) | +0.023 vs +0.038 (t -0.33) |

So the A flip and its first-half-year location hold within frequency. CCY4's "more whipsaws"
(0.78 against 0.55, carded t +3.69), its shorter runs and its larger run-ups were frequency
effects: daily FX whipsaws as often. Within daily series, the cheaper override on CCY4 drops to
t 1.15 against daily FX4 (t 1.99 against the 7 daily REST series, FX4 + US bonds). Its exposure
part stays (t 3.01).

**Clustering [post hoc, review-requested].** Re-entries cluster in time within the commodity
groups: 60% of COM8 and 63% of CCY4 re-entries fall within 45 days of another member's
re-entry, against 31% for random 4-series and 51% for random 8-series groups drawn from REST21
(50 draws each; daily FX4 50%). The CCY4 phase masks correlate 0.14-0.41 pairwise on common
weeks. So the 8 and 4 series are fewer independent episodes than their count, and every t here
(series as units) overstates.

## Reading

- **What is left of the flip.** On these series, the half year after a trend re-entry pays less
  per unit of risk than later invested time on commodity spot and the commodity currencies,
  and more on bonds and other currencies. It is a mean effect, present whatever the size of the
  rebound, with or without jumps, and in the spot part of FX. The asset itself also earns less
  in those windows (#276's bh gap: gold -0.90, natgas -0.42, NZD -0.31, NOK -0.41, CAD -0.21;
  but AUD +0.07).
  So this is about how the asset's price behaves after its 12-month return turns positive, not
  about the sleeve or the sizing.
- **Candidate not on the card (post hoc idea, untested).** Mean reversion in commodity prices
  at 1-2 year horizons: a rise that turns a falling 12-month return positive is more often
  partly given back on supply-driven assets than on rate-driven ones. That would also cover the
  commodity currencies, which move with export prices. It needs its own card on other data
  (e.g. the AQR long-run commodity series, or futures excess returns, where roll yield can be
  split off).
- **B against A.** The lean book follows A where own-vol's effect is the same as elsewhere
  (COM8: the override costs what it costs on REST21, and the re-entry part is negative, as A).
  It parts from A where own-vol behaves differently (CCY4: own-vol keeps the share low, so the
  lean adds more share, and the override is cheaper). This refines #276's "part of B is less
  own-vol": on CCY4 about half of B is extra share and the re-entry part is no larger than
  elsewhere.
- **Gold** has the largest A flip (-1.07) and almost no B loss (-0.001), because own-vol already
  holds gold near full share (phase override 0.17), so the lean changes little there.
- **Nothing here argues for a rule** or for changing `own_vol_70`. The re-entry lean is dead
  (#279); this lane only describes why its sign differed by asset class.

## Card against run (deviations and disclosures)

- **T8's label (review).** The card's T8 is one joint rule for both groups ((a) COM8 marker above
  REST21 with t >= 2, (b) CCY4 below REST21, (c) corr over the 33 series with G_RND <= -0.3).
  The code (`labels()` in `lib/commodflip1.py`, pushed in 9b70f3a before the run, so not
  result-driven) split it by group, let (a) and (c) use different markers (rho for (a), the
  tercile gap for (c)) and added a t <= -2 threshold for CCY4. Read literally, the rule gives
  "mixed" (rho: yes / no / no; tercile gap: no / yes / yes). The record and a correction row in
  `tries.md` (the 22:27 row stands) use "mixed"; `results/commod-flip-1.md` keeps the code's
  labels.
- Otherwise none in data, groups or statistics. Details the card left open: T2's whipsaw is
  measured from the first held step of the re-entry week to the end of the Monday-anchored
  phase; a run still open at a segment's end is cut there (censored). T3/T4 levels are each
  step's starting level within its segment. T4's daily 91-day point is the first step on or
  after re-entry - 91 days.
- Reproduction (not on the card, added as a guard): the code rebuilds #276's phase masks and
  re-entry counts on all 38 series and reproduces #276's a and g_raw to 1e-9; the run stops
  otherwise. It passed.
- The card did not anticipate that frequency confounds the CCY4 (all daily) and COM8 (all
  monthly) contrasts with REST21. The within-frequency table is post hoc. It withdraws the
  carded "false re-entries more common" for CCY4 and CCY4's run-up contrast.
- T7's labels follow the card's absolute rules. The comparison with REST21 that changes the
  reading of COM8 is a post hoc reading of carded cells: the G_RND and Q_RND contrasts are
  carded markers, but the card did not say how to use them.
- One run (22:27 UTC, code 9b70f3a, about 5 s); output in e41103d. A dry run before it loaded
  the data and checked the windows; it printed no statistic.
- Clock: the post hoc `tries.md` row carries 22:31, typed by hand; the scratch computation ran
  at about 22:29 and the row was committed at 22:29 (e4218e8), so the stamp is two minutes late.
  The review checks (natgas, clustering, T8 relabel) ran after the review, at about 22:40 UTC (`lib/commodflip1_review.py`; the FX4 50% came from the scratch run before it).

## Counts

9 `note` rows in `tries.md`: 7 carded (T1, T2, T3, T4, T5 + T6, T7, T8 + T9), 1 post hoc
(within-frequency) and 1 review correction (T8 label, no-natgas COM8, clustering). No strategy, no try that counts toward the bar; `register/BAR.md` not
edited.

## Caveats

- Cross-series Welch SEs treat series as independent. They share calendars (the 1970s-80s, 2008,
  the dollar cycle) and COM8 members share the PPI construction. With 8 and 4 series, t >= 2 is
  a low bar.
- PPI commodity series are partly smoothed or stale (smooth-screen-1). Gold, which is not
  smoothed, has the largest flip, so smoothing does not drive it, but it can blur the
  episode-level splits.
- Marks such as run-up and jump use the asset's full-sample sd (descriptive, not tradable).
- T8's rho mixes sigma forms (36-month monthly sigma against 52-week sigma on daily series) and
  return lengths. Within-frequency contrasts (post hoc) keep the sign.

## Do not redo

Why #276's re-entry phase gap flips on COM8 and CCY4, on #276's 38 series with its phases: spike
vol (a_vol about 0), trend age (the first 6 months are weak), V-shaped rebounds and jump or
supply-shock re-entries (both reversed: big run-ups and jumps pay more), FX carry (spot carries
the gap), #279's B decomposition by group, vol forecastability and the phase override, with a
post hoc within-frequency check. Roll yield was not tested (no futures data).

## Follow-ups (not run)

- DEEPER: mean reversion after a trend turn in commodities, carded on data not used here: on
  commodity futures excess returns (or the AQR long-run commodity series), split the phase gap
  into spot and roll yield, and test whether the asset's return over the 6-18 months after its
  12-month return turns positive is lower for supply-driven assets than for bonds.
- WIDER: does the phase gap's sign by asset class carry over to equity sectors? The energy
  portfolio against the other nine in the Ken French 10-industry daily file (in the cache), as
  a carded check of "commodity-linked re-entries are weaker" (one commodity-linked series only,
  so a weak test; more sectors would need a download).
