# p1-joint-null-1: do the P1 crash-insurance timing verdicts survive a null that draws all countries jointly?

Lane `p1-joint-null-1`, 2026-12-08 (UTC), PR #456. Research only: fake money, data already in
the local cache (no download), no change to the gym, the daily runner or the live strategies.
Card: [`cards/p1-joint-null-1.md`](cards/p1-joint-null-1.md) (commit 0c5a04e4, pushed before
any joint-null world was drawn). Tables: [`results/p1-joint-null-1.md`](results/p1-joint-null-1.md).
Code: `lib/p1jointnull1.py` (reuses `p1bonds1`, `p1stocks1`, `insure1709`, `insure1`,
`insurebonds1` unchanged), tests `tests/test_p1jointnull1.py`. World statistics (our own numbers,
not data) cached under the cache root, `p1-joint-null-1/worlds.json` (2.1 MB, sha256 in
`MANIFEST.sha256` beside it).

**Data: private dataset P1** (never named in this public repo; locations from the private
registry), the sovereign bond pool of p1-bonds-1 (#399) and the equity pool of p1-stocks-1
(#415), rebuilt by their own code. Non-commercial research use; raw files never committed; only
statistics leave the cache.

## The answer

**Verdict: both records stand unchanged. Drawing all countries (or sector groups) jointly does
not weaken either timing reading.** Bonds: "Holds, timing beyond autocorrelation", now also
against the joint nulls (G p_J 0.000, G_cl p_J 0.000; wording outcome (A)). Stocks: "Holds only
as lower exposure", with the per-fall clause kept (G p_J 0.028 < 0.05) and the cluster p quoted
as before (joint 0.092, not above the record's 0.108). **Caveat that limits the check:** the
joint nulls reproduce only part of the real clustering of falls (bonds: 2.1 falls a cluster in
the joint block-bootstrap worlds against 3.15 observed), so this is a weaker test of the
co-movement problem than hoped (below).

| Run | Falls / clusters | G | p_J G (JAR1 / JBB) | G_cl | p_J G_cl (JAR1 / JBB) | Record's nulls p G ; p G_cl (AR1 / BB) |
|---|---|---:|---|---:|---|---|
| **Bonds primary (d 20%)** | 41 / 13 | +0.286 | **0.000** (0.000 / 0.000) | +0.245 | **0.000** (0.000 / 0.000) | 0.000 / 0.000 ; 0.002 / 0.009 |
| Bonds check 2, price only (d 15%) | 79 / 10 | +0.227 | 0.000 (0.000 / 0.000) | +0.056 | 0.130 (0.042 / 0.130) | 0.000 / 0.000 ; not run |
| Bonds check 7, signal one month older | 41 / 13 | +0.297 | 0.000 (0.000 / 0.000) | +0.282 | 0.000 (0.000 / 0.000) | 0.000 / 0.000 ; not run |
| **Stocks primary (d 25%)** | 27 / 10 | +0.280 | **0.028** (0.016 / 0.028) | +0.224 | **0.092** (0.081 / 0.092) | 0.010 / 0.018 ; 0.093 / 0.108 |
| Stocks check 6a (d 20%) | 34 / 9 | +0.278 | 0.002 (0.001 / 0.002) | +0.225 | 0.013 (0.008 / 0.013) | record: 0.000 / 0.000 ; 0.010 / 0.035 |
| Stocks check 7, signal one month older | 27 / 10 | +0.235 | 0.036 (0.009 / 0.036) | +0.174 | 0.119 (0.068 / 0.119) | record: 0.005 / 0.000 ; 0.075 / 0.075 |

(1,000 worlds per null per run. G = fall-weighted timing gap, G_cl = mean over linked clusters;
p_J = the larger of JAR1 and JBB. JBB = one shared stationary block-bootstrap path of calendar
months per era, mean block 3 months, every segment taking its own return at the shared month,
wrapped into its own span where it has none (79% of segment-months drawn jointly in bonds, 81%
in stocks). JAR1 = each segment's AR(1) with innovations correlated across segments in the same
month. Record's p for the two primaries recomputed here with the records' seeds: they reproduce
the records exactly (bonds G 0.000 / 0.000; stocks G 0.010 / 0.018, G_cl 0.093 / 0.108).)

## Reading

- **Bonds.** The card rule (G only) gives "Holds, timing" against the joint nulls, and the
  cluster-level G_cl, the statistic the review found thin (p 0.01-0.05 with the cluster
  bootstrap), is outside all 1,000 joint worlds of each kind. p_boot_cl 0.004. Wording outcome
  (A): the bond line stands, with "(also with countries drawn jointly, p_J 0.000 / 0.000)".
  Check 7 is as strong. Check 2 (price only) passes on G but not on G_cl (p_J 0.130; JAR1
  alone 0.042): the same weakness the review found with its own nulls (price-only clusters at
  equal weights not significant). Description, no verdict change.
- **Stocks.** The joint p are close to the record's (G 0.028 against 0.018; G_cl 0.092 against
  0.108). Under the card's rule they would read "In between", stronger than the record, so the
  kill-only rule keeps "Holds only as lower exposure". The per-fall clause stays; the cluster p
  quoted stays 0.11. Check 6a (d 20%, the rung that read "timing") survives the joint draws
  (0.002 / 0.013), so the record's "fragile both ways" sentence gets no addition.
- **Why the joint nulls do not widen the null.** The worry was that a null without co-movement
  is too narrow. In the joint worlds the null medians and spreads of G and G_cl are about the
  same as in the per-segment worlds (bonds G 5-95%: AR1 -0.021 to +0.124, JAR1 -0.031 to
  +0.125; BB -0.024 to +0.157, JBB -0.031 to +0.164), and G_cl's medians are a little lower.
  A likely reason (not tested): without real timing, a fall's gap is close to its mechanical value whichever other countries
  fall with it, so pooling correlated falls moves the mean little.

## How sure: what this check cannot see

- **The joint worlds cluster only a little more than the per-segment worlds.** Median falls a
  linked cluster: bonds 3.15 observed, BB 1.95, JBB 2.12, AR1 2.79, JAR1 2.71; stocks 2.70
  observed, BB 1.83, JBB 2.00, AR1 2.18, JAR1 2.20. Largest cluster's share of the falls:
  bonds 0.34 observed, 0.23-0.28 in every null. The card's validity check (JBB above BB) passes,
  but narrowly. JAR1 clusters no more than AR1 (2.71 against 2.79). Real crises are long joint
  slides, and 3-month joint blocks or month-by-month correlation keep the co-movement of single
  months, not that of multi-month slides. A null with long joint blocks would keep the slides,
  but then it keeps 12-month trends too and absorbs the timing it is meant to test. So this
  check answers "does same-month co-movement explain the timing?" (no), not "does the crisis
  calendar itself explain it?".
- **Wrapped months.** About a fifth of segment-months are not drawn jointly (short segments
  outside their span), mainly the short pre-1908 bond segments and sector groups that start
  late. Their co-movement is lost in the null.
- **JAR1 is Gaussian.** It keeps linear correlation in the same month, not joint tails. JBB
  keeps the real joint months (tails included) where the spans allow.
- **One configuration, no tuning.** The card fixed nulls, seeds (20, 21), block length (the
  records' 3 months), eras (from the data's gaps) and rules before the run. The run was done
  once; no smoke run with numbers before it. Kill-only: the stocks pass under the card rule is
  not used to strengthen anything.

## SUMMARY wording (for the summary lane)

No change, except the bond line may add "(also with countries drawn jointly, #456)": "on
1870-1926 sovereign credit slides (private dataset P1, 13 clusters) trend shows timing beyond
autocorrelation, also with countries drawn jointly, handed back in the rebound (#399, #456)".
Stock line unchanged.

**Lead's call after review (applied by the summary lane; replaces the proposal above):** the
SUMMARY bond line may add "also with countries drawn jointly (#456), which rules out same-month
co-movement but not the crisis calendar itself" after "trend shows timing beyond
autocorrelation". The stock line stays as it is: a kill-only check cannot strengthen it.

## Rows and counts

`tries.md`: two `note` rows (idea `p1-joint-null-1`), one per pool, re-scorings with a different
null (no backtest, not a try). No new mechanism, no gate; counts unchanged (141 mechanisms, bar
0.10 / 141 = 0.00071 on main at branch start).

## Follow-ups

- DEEPER (optional, low): a crisis-calendar null that keeps the timing of the observed clusters
  (falls placed in the real crisis windows, returns drawn inside them), carded with its own
  trend-absorption control. It is the only null that could test "the crisis calendar explains
  the timing"; it is hard to build without absorbing the 12-month trend, so it is not queued.
- The queued P1 follow-ups of #399 and #415 (corporate and railway bonds; default-status split;
  the stale-price check and own-vol on the equity pool) are unaffected and keep their order.

## Tests

`tests/test_p1jointnull1.py` (8 tests, synthetic data only): eras split at gaps; the shared path
is a circular block bootstrap of mean block about 3; full-span segments take the same calendar
month; a short segment is joint inside its span and wrapped outside; two eras are drawn apart;
the joint AR(1) keeps cross-correlation and marginal sd, and segments without overlap get 0; the
positive semi-definite fix; the kill-only verdict and wording rules.
