# reentry-placebo-1: does the re-entry lean beat the same lean placed at other invested dates?

Lane `reentry-placebo-1` (DEEPER; next-steps item 11 (d1)/(d2), follow-up of reentry-lean-1,
#276), 2026-12-02 (UTC). Branch `reentry-placebo-1`, PR #279. Research only: fake money, cached
keyless data, no download (#276's cached files: e4-indep-1's pre-1927 stocks, pooled-2's
data-long-3 bonds, rates and currencies, datahub gold, the French country files), no change to
the gym, the daily runner, the scoreboard, the workflows, the live strategies or the
`own_vol_70` paper book. Nothing after 2025-10-31 read; the held-out year untouched. Card
(pushed at 18:38 UTC before any number): [`cards/reentry-placebo-1.md`](cards/reentry-placebo-1.md).
Table: [`results/reentry-placebo-1.md`](results/reentry-placebo-1.md) (+ `.json`). Code:
`lib/reentryplacebo1.py` (pushed in 1ee9fb2 before the run); tests
`tests/test_reentryplacebo1.py`.

**The data are not fresh.** J25, COM8 and N5 were all used by #276, and this test was designed
after #276's numbers were known. It is a check on seen data. A pass could only have sent the
lean to new data. A fail is enough to drop it.

## The answer on one screen

**Dead by the card's kill rule.** The re-entry lean's gain over a share-matched twin is no larger
than the same lean's gain at depth-matched invested dates without a re-entry: **Q_DEP = +0.009
Sharpe a series on J25 (SE 0.020, z 0.47, 14 of 25 > 0)**. P4 is +0.000 and B21 +0.011, both
just above zero; the kill comes from the z alone. Against a twin share-matched by design, the
real lean gains **+0.015 (SE 0.0105, z 1.41)**, which repeats #276's post hoc +0.015 (z 1.42).
The depth-matched lean gains +0.005 (z 0.42). The same lean at **random** invested dates
**loses** -0.031 (z -2.73) against its twin, so Q_RND = +0.046 (z 2.43).

So nothing specific to re-entries is shown. What the numbers do show: putting the full slot at
random invested times costs Sharpe against a book of the same mean share. At re-entries and at
depth-matched dates the lean's gain is small and not separated from zero. The placebo leans
add about twice the invested share of the re-entry lean (see "Exposure" below), so only DEP
against RND is a like-for-like comparison of override size.

| Pool | N | Q_DEP = G_RE - G_DEP (SE, z) | > 0 | Q_RND (SE, z) | G_RE (SE, z) | G_DEP (SE, z) | G_RND (SE, z) |
|---|---:|---|---:|---|---|---|---|
| **J25 (deciding)** | 25 | **+0.0094 (0.0201, z +0.47)** | 14/25 | +0.0455 (0.0187, z +2.43) | +0.0148 (0.0105, z +1.41) | +0.0054 (0.0129, z +0.42) | -0.0307 (0.0113, z -2.73) |
| P4 | 4 | +0.0001 (0.0369, z +0.00) | 2/4 | +0.0243 (0.0344, z +0.71) | +0.0108 (0.0217, z +0.50) | +0.0107 (0.0187, z +0.57) | -0.0135 (0.0159, z -0.85) |
| B21 | 21 | +0.0111 (0.0229, z +0.49) | 12/21 | +0.0496 (0.0213, z +2.32) | +0.0156 (0.0117, z +1.33) | +0.0044 (0.0150, z +0.29) | -0.0340 (0.0131, z -2.60) |
| COM8 (shown) | 8 | -0.0303 (0.0393, z -0.77) | 4/8 | -0.0232 (0.0371, z -0.63) | -0.0712 (0.0248, z -2.87) | -0.0409 (0.0228, z -1.79) | -0.0480 (0.0188, z -2.56) |
| N5 (shown) | 5 | +0.0343 (0.0301, z +1.14) | 3/5 | +0.0564 (0.0275, z +2.05) | +0.0135 (0.0200, z +0.68) | -0.0208 (0.0183, z -1.14) | -0.0428 (0.0139, z -3.09) |

G = Sharpe(lean book) - Sharpe(its rule-X twin at the same mean share on invested steps). For
DEP and RND, G is the mean over 100 placebo draws. SE: #276's joint 12-month calendar block
bootstrap (2,000 draws, seed 0), with every book recomputed in each draw.

Kill rule (card): dead unless Q_DEP on J25 has z >= 1.645 and Q_DEP > 0 on P4 and on B21. The z
fails (0.47); the P4 (+0.0001) and B21 (+0.011) conditions pass. (`results/` labels the failed
condition `z_J25`.)

| Match quality (pool means) | RE | DEP | RND |
|---|---|---|---|
| depth at window start (drawdown / invested sd), J25 | -2.15 | -1.60 | -1.23 |
| windows per series, J25 | 28.3 | 28.0 | 27.8 |
| lean resets per series, J25 | 150.4 | 150.1 | 148.6 |
| mean share on invested steps, J25 | 0.703 | 0.785 | 0.788 |

## Checks (card)

- **Reproduction**: RE minus #276's plain twin at 0.66 equals #276's test B d on every series
  to 1e-9 (J25 +0.0233, P4 +0.0109, B21 +0.0257, COM8 -0.0751, N5 +0.0223). The run stops if
  any series misses.
- **Twin matching**: the twin's share equals the book's by construction (a linear mix of the
  two grid books that bracket it), so the zero share gap is not a measured check. What was
  checked: no series was flagged, so every share fell inside the grid's range.
- **Depth match: poor by the card's own test.** On J25 the depth-matched starts are 0.55
  shallower than the re-entries (-1.60 against -2.15), more than the card's 0.25 flag. Re-entries
  come at the deepest points of a drawdown. An invested date that is not a re-entry, that deep,
  and whose half year does not overlap a re-entry phase is rare, so the 10 nearest candidates
  are often shallower. The card says this weakens DEP's reading in that direction. Which way it
  cuts is an inference, not shown. Use only the two placebos, which add the same override:
  G goes from -0.031 (RND, depth -1.23) to +0.005 (DEP, depth -1.60), about +0.036 per 0.37
  of depth. Extrapolated to the re-entries' depth (-2.15), G_DEP would be about +0.058, above
  G_RE's +0.015. If that gradient holds, a closer depth match would shrink Q_DEP further (RE
  is not a point on the gradient: it adds half the override, see "Exposure", and is a different
  population). So the poor match is unlikely to hide a re-entry effect. It does mean this test
  cannot say whether depth explains the whole of G_RE.

## Reading

- **No re-entry effect is shown.** The lean's gain at re-entries (+0.015) is within one SE of
  the gain at shallower non-re-entry drawdowns (+0.005). 14 of 25 series are ahead, P4 is 2 of
  4. With #276 (A's depth bins z 1.44; the share-matched gain z 1.42), this closes the explicit
  re-entry lean on these data.
- **The lean is not free at random dates.** A full slot for about 150 reset months a series,
  placed at random invested times, loses 0.031 Sharpe against a twin of the same mean share
  (z -2.73; N5 -0.043, COM8 -0.048, P4 -0.014). Own-vol's month-to-month share timing is worth
  something on average, and a lean placed anywhere throws it away. At re-entries and at
  depth-matched dates the lean does not lose significantly (G_RE +0.015, G_DEP +0.005); only
  DEP against RND compares overrides of equal size (+0.17 invested share each). That fits own-vol's timing being least useful when the asset
  is already down (its vol is high then, so it cuts the share just before rebounds). This is a
  reading, not a test: the DEP-minus-RND difference (+0.036 point) had no card and no SE was
  computed for it.
- **The card's reading "Q_DEP fails, Q_RND z >= 1.645"** ("timing value is more share when the
  asset is down, not re-entry") applies by its letter. But Q_RND passes because the random lean
  loses, not because the re-entry lean gains: G_RE alone is z 1.41, below 1.645. Stated
  plainly, neither the re-entry lean nor the depth lean beats a share-matched twin, and the
  random lean is worse than both.
- **Exposure (corrected on review).** The placebo leans add about twice the invested share of
  the re-entry lean: over the plain rule-X 0.66 book's mean invested share of 0.614 on J25,
  RE adds +0.089 (0.703), DEP +0.171 (0.785), RND +0.174 (0.788) (P4 plain 0.648, B21 0.608;
  recomputed in this lane, note row 20:09). After a re-entry the sleeve often steps out again
  (whipsaws), so a re-entry window holds more flat steps, where the lean adds nothing; the
  lean resets are matched (150 against 150), the invested override is not. The share-matched
  twins fix each book's share level, not the size of its override. If a bigger override costs
  more against a smooth twin, Q_DEP and Q_RND lean toward the re-entry lean, so the kill
  holds anyway; and part of Q_RND's +0.046 may come from override size, not timing. DEP and
  RND add the same amount, so DEP minus RND is a fair comparison.
- **Commodities** (shown): every lean loses against its twin (RE -0.071, z -2.87; DEP -0.041;
  RND -0.048). This is #276's sign flip, now also against a share-matched twin by design.
- **N5** (shown) is the only pool where Q_DEP's point is sizeable (+0.034, z 1.14, 3 of 5).
  It shares the 41's calendar and is not judged.
- **For own-vol.** Nothing here argues for changing `own_vol_70`. sigma52's flat-week zeros
  still lean into re-entries by accident (ownvol-invested-1). This lane shows that an explicit
  lean on top adds nothing beyond what a lean at other deep drawdowns adds, and neither beats a
  share-matched twin. The project bar (`register/BAR.md`, z >= 4.70) is not approached.

## Card against run (deviations and disclosures)

- **Draw stream.** The card says "R = 100 draws per placebo type per series (numpy
  `default_rng(1)`; DEP and RND drawn independently)". The code uses one `default_rng(1)` stream
  for everything, in series order and, within each series, 100 DEP draws then 100 RND draws. The
  draws are independent; they do not come from two separate generators.
- **Daily-step depth** is read at the first step on or after the window's Monday. Candidate
  Mondays are the invested non-re-entry weeks counted by `rl.daily_window`'s rules (from the
  first whole week). A placebo window must fit wholly inside its segment's scored span. Real
  windows at the end of a span can be cut short; placebo windows cannot.
- A few draws could not place every window: those series' placebos have slightly fewer windows
  (J25 28.0 / 27.8 against 28.3). The largest shortfalls in lean resets are on FX-CHF and FX-CAD
  (DEP and RND) and FX-NOK (RND).
- **Dry run.** A run with 2 placebo draws (`dry`) checked the reproduction and the timing. It
  printed no statistic of this lane. The full run (162 s) ran once, on code 1ee9fb2.
- **Clock.** The `tries.md` rows carry 18:46, the stamp passed to the run at about 18:46 UTC.
  Commit d95dcc3 holds the output.

## Counts

11 rows in `tries.md`: 1 `variant` (`reentry-lean-vs-depth-placebo@J25`), 4 `robustness`
(Q_DEP on P4, B21, COM8, N5), 5 `note` rows (G_RE and Q_RND per pool, descriptive), and 1
post hoc `note` row (20:09, review-requested: the plain book's invested share against the lean
books'; computed with a scratch script that reuses `reentryplacebo1`'s loaders and `book_fast`
with the plain 0.66 book, the numbers above). The 2 x 100
placebo books per series and the twin grid (targets 0.50-0.99) are controls, not strategies,
and have no rows. `register/BAR.md` was not edited.

## Caveats

- Seen data (above). The few independent episodes and the rebuilt series are as in #276's
  caveats.
- The depth match is coarse (the 10 nearest eligible starts). Overlap with real phases and
  between placebo windows is not allowed, which pushes placebo starts shallower than the
  re-entries.
- The phase definition, the lean size (full slot) and its timing (monthly resets) are #276's.
  None was varied.
- Each twin mixes two rule-X books 0.01 apart in target, not a rule-X book solved at the exact
  target. This is tradable and matches the share exactly; the Sharpe difference from an exact
  solve should be tiny, but it was not measured.

## Do not redo

#276's full-slot re-entry lean (own-vol rule X at 0.66 otherwise) on P4 + pooled-2's 21
bonds/FX (COM8, N5 shown), each book against a rule-X twin matched by design to its mean share
on invested steps, against the same lean (same window count and effective lengths) at
depth-matched (10 nearest) or random invested non-re-entry dates, 100 draws each. Results: Q_DEP
J25 +0.009 (z 0.47) **dead**; G_RE +0.015 (z 1.41); G_DEP +0.005; G_RND -0.031 (z -2.73);
COM8 G_RE -0.071.

## Follow-ups (not run)

- DEEPER: where own-vol's share timing pays. The random-date lean costs 0.031 Sharpe against a
  share-matched twin, while at depth-matched dates (same override size) it gains +0.005. A carded split of own-vol's
  timing value by drawdown depth: the share-matched gain of a full-slot override within each
  depth bin, on pooled-2's 29 series plus P4 (new: this lane measured the override only at
  re-entry, depth-matched and random dates). If own-vol's value sits only in shallow
  drawdowns, a depth-gated own-vol is the next candidate; it would need new data, since these
  have been seen twice.
- WIDER (#276's, still open): why the sign flips on commodities (here every lean loses there,
  re-entry the most). A carded split by the size of the fall before the exit, or by the
  asset's skew.
