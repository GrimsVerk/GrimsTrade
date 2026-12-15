# p1-railway-issuer-1: does trend's timing on credit slides show issuer by issuer?

Lane `p1-railway-issuer-1`, 2026-12-09 (UTC), PR #577. Research only: fake money, data already in
the local cache (no download), no change to the gym, the daily runner or the live strategies.
DEEPER follow-up of p1-credit-bonds-1 (#565). Card:
[`cards/p1-railway-issuer-1.md`](cards/p1-railway-issuer-1.md) (commit fde0e11a, before any
price-based number). Before-scoring counts on holding levels only: commit 747ac13e. Scored run:
commit 26b06fa2; one reporting fix after it, 348d3e6b (see "How sure"). Tables:
[`results/p1-railway-issuer-1.md`](results/p1-railway-issuer-1.md). Code:
`lib/p1railissuer1.py` (needs the environment variable GRIMSTRADE_DATA set to the cache root, which
`macro.cache_root` reads, even with a `[cache]` root in the local config; reuses `p1bonds1`, `p1jointnull1`, `p1stocks1`, `insure1709`, `insure1`
and `insurebonds1` unchanged; copies #565's index and worker driver), tests
`tests/test_p1railissuer1.py`. Null-world statistics (our own numbers, not data) cached under the
cache root, `p1-railway-issuer-1/worlds.json` (1.0 MB, sha256 in `MANIFEST.sha256` beside it).
Every run went through the open-audit hook (`research/lib/p8audit.py`), 0 refusals. 3 worker
processes.

**Data: private dataset P1** ("London-listed railway securities 1869-1929, equity-section file
(P1)"; the railway-section file of p1-stocks-1's three equity-section files, located through the private
registry). Non-commercial research use; raw rows, company names and security descriptions never
printed, committed or redistributed; issuers appear only as an opaque number and a region group.
Check 1's short rate: Bank of England, "A millennium of macroeconomic data" v3.1 (not OGL; free
to download; the Bank's website terms allow personal or internal non-commercial use; no series
republished).

## The answer

**By the card: "Holds": trend's timing on credit falls shows issuer by issuer** (final verdict
"Holds, timing beyond autocorrelation", the weaker of the card verdict and the joint verdict;
#456's wording outcome **(B)**: per fall beyond joint worlds, per cluster in between once issuers
are drawn jointly (p_J 0.002 / p_J_cl 0.085); fragility flag: **check 2**, price only).

- **The pool.** 104,556 bond rows by the carded classifier (debenture, mortgage, bond, loan or
  lien in the security description, no preference word, a source coupon in (0, 10]); 692 priced
  securities, 667 after #565's per-100 screen, grouped into 349 issuers (first three significant
  words of the company name). 311 scored segments of 223 issuers, 46,400 issuer-months
  1870-1926, with the 1908-1914 prices of the second price column (13,311 of 91,796 quotes).
  Against P1's cleaned type table, 98.9% of the matched bond rows are typed "Corporate Bond"
  (79,440 of 80,332), 0.8% "Preferred Stock", 0.3% "Common Stock".
- **Enough falls now, but chained.** Issuer indices give many more falls than #565's country
  medians (at 25%: 69 against 6), but single linkage chains them: 9 linked clusters at 25%, 10
  at 20% (the card's rung), 11 at 15%. At 20%: **120 falls in 10 linked clusters**, 66 issuers;
  two clusters carry most falls: 1889-1902 (27 falls, 18 issuers: the Baring years and the 1890s
  defaults) and 1916-1921 (59 falls, 43 issuers; largest share 0.49). By region group: foreign 55,
  American 20, colonial 14, British 12, mixed list 10, Indian 9. No 20% fall in 1908-1914 (the
  1908-1914 prices extend segments to 1914-07; the exchange closed after that).
- **The card's rule.** The rule lost less in 95 of 120 falls (19 ties; sign p 5e-22) and in 9 of
  the 10 clusters (the 10th a tie; sign p 0.002, bootstrap 0.000); it avoided 0.43 of a fall
  against 0.32 for the same exposure (82% invested) and 0.30 on random dates (rotation p 0.032).

| Run | d | Falls / clusters | Clusters I > 0 (of all) | S rule / fixed / random | Gap G | p AR1 / BB (worlds) | Card verdict |
|---|---:|---|---|---|---:|---|---|
| **Primary** | 20% | 120 / 10 | 9 of 10 | 0.43 / 0.32 / 0.29 | +0.127 | 0.000 / 0.000 (1,000) | **Holds, timing** |
| 2: price only | 5% | 1,078 / 5 | 4 of 5 | 0.54 / 0.53 / 0.52 | +0.024 | 0.000 / 0.000 (200) | Too few falls |
| 3: coupon only with a printed yield | 15% | 228 / 10 | 9 of 10 | 0.50 / 0.40 / 0.38 | +0.125 | 0.000 / 0.000 | Holds, timing |
| 4: spike rule off | 25% | 71 / 10 | 6 of 10 | 0.44 / 0.34 / 0.30 | +0.126 | 0.000 / 0.020 | Too few falls |
| 5: without British and Indian issuers | 20% | 99 / 11 | 10 of 11 | 0.43 / 0.32 / 0.30 | +0.131 | 0.000 / 0.000 | Holds, timing |
| 6: d = 25% | 25% | 69 / 9 | 6 of 9 | 0.45 / 0.34 / 0.31 | +0.138 | 0.000 / 0.010 | Too few falls |
| 6: d = 15% | 15% | 217 / 11 | 10 of 11 | 0.38 / 0.32 / 0.29 | +0.085 | 0.000 / 0.000 | Holds, timing |
| 7: signal one month older | 20% | 113 / 10 | 9 of 10 | 0.43 / 0.32 / 0.29 | +0.130 | 0.000 / 0.000 | Holds, timing |
| 8a: 1869-1899 | 20% | 36 / 6 | 5 of 6 | 0.52 / 0.35 / 0.33 | +0.189 | 0.000 / 0.005 | Too few falls |
| 8b: 1899-1926 | 20% | 83 / 5 | 5 of 5 | 0.39 / 0.34 / 0.29 | +0.081 | 0.050 / 0.070 | Too few falls |

Joint nulls (p1-joint-null-1's JAR1 and JBB, 1,000 worlds each; kill-only):

| Run | G | p_J G (JAR1 / JBB) | G_cl | p_J G_cl (JAR1 / JBB) | p_boot_cl |
|---|---:|---|---:|---|---:|
| **Primary** | +0.127 | **0.002** (0.000 / 0.002) | +0.123 | **0.085** (0.085 / 0.083) | 0.022 |
| Check 2: price only (d 5%) | +0.024 | 0.000 (0.000 / 0.000) | -0.056 | 0.224 (0.183 / 0.224) | 0.656 |
| Check 7: signal one month older | +0.130 | 0.001 (0.000 / 0.001) | +0.056 | 0.249 (0.249 / 0.185) | 0.126 |

(Rule: at each month-end hold the issuer's debenture total-return index next month if its
12-month log change is above 0, else cash at 0; 2 bps a side. S = share of the fall's log loss
avoided; G = mean per-fall S of the rule minus the mean over 1,000 rotations; G_cl = the same gap
averaged within linked clusters first. Full tables, every fall and the before-scoring table:
`results/p1-railway-issuer-1.md`.)

## Reading (description; the verdict is the card's)

- **Unlike #565, the cluster-level gap survives.** Per fall the gap (+0.127) is far outside the
  per-segment worlds and the joint worlds (p_J 0.002); weighted by cluster it is about the same
  (+0.123, joint p 0.085, cluster bootstrap 0.022): not one country's falls, as Russia was in
  #565. That is outcome (B), not (A): with only 10 clusters, two of which hold 86 of the 120
  falls, the cluster-level test has little room. The sovereign pool had G +0.286 and G_cl +0.245,
  both outside every joint world (A); the issuer pool's gap is about half that.
- **Kept or handed back.** The rule handed the gain back in the rebound (N > 0 in 2 of 10
  clusters, mean -5.9 log points; per fall 44 of 114), and was cheaper than holding less (premium
  2.42 against 3.12). Calm drag -0.75 log points a year. Cash at the Bank of England discount
  rate (check 1): 97 of 120 falls lost less, mean S 0.51. As one equal-slot book (check 9) the
  pool is too smooth to fall (worst drawdown 7.4% holding, two 5% falls; Sharpe 2.24 with the
  rule, 2.15 holding: cash at 0 and coupons credited in default flatter both).
- **Fragile where #565 was.** Price only (check 2) never reaches 10 linked clusters at any rung:
  at its last rung (5%) 1,078 small falls chain into 5 clusters, the per-fall gap is +0.024 and
  the cluster-level gap negative (-0.056). That is a different, mostly uninformative calendar,
  but it leaves open that the coupon credited in default (the card's stated bias) carries part of
  the gap; the yield-flag bound (check 3) holds. Two further checks lose the verdict through the
  cluster count, not the gap: with the spike rule off (check 4, 24 rows; its own rung is then 25%) or
  at d 25% (check 6), fewer than the card's 8 linked clusters have I != 0 (6 have I > 0), with G +0.126 and +0.138 still outside
  the per-segment worlds. Both eras alone are "Too few falls" (6 and 5 clusters); 1899-1926 alone
  is weaker (G +0.081, p 0.050 / 0.070).
- **Older signal (check 7).** One month older, the card verdict holds and the per-fall gap is
  unchanged (G +0.130, joint p_J 0.001), but the cluster-level gap shrinks to +0.056 (joint p_J_cl
  0.249, cluster bootstrap 0.126): on that reading alone it would be outcome (C), not shown per
  cluster once issuers are drawn jointly. So the cluster-level gap is sensitive to a one-month delay in the signal.
- **Same crises, other paper.** 7 of the 10 clusters overlap a cluster window of the sovereign
  calendar (p1-bonds-1, d 20%): mostly the same crisis years, seen through company debentures.
  So this is a partly independent second pool, not an independent calendar.

## How sure

- **Card before numbers.** The card (fde0e11a) fixed the classifier from field names and counts
  only (no price level, return or index seen), the issuer key, the cleaning (including the
  look-ahead spike rule S1, stated as such), the calendar rule, the nulls and what each answer
  means. The before-scoring step (holding levels only) was then committed and pushed (747ac13e)
  before any rule position; one configuration was run once with every check, under the hook.
  Timing of the null worlds was measured on two worlds without printing any gap.
- **One reporting fix after the run, no number changed.** p1-bonds-1's verdict text carries a
  "(not exposure only)" tail that p1-joint-null-1's ORDER does not, so the copied `final_verdict`
  skipped the weaker-of comparison and the report printed no qualifiers and no fragility flags.
  Fixed by comparing the text without its tail; the report was re-rendered from the cached worlds
  (same numbers; joint verdict also "timing", so the final verdict is unchanged; qualifiers and
  the check-2 flag now shown). The joint `note` row in `tries.md` was written before the fix and
  shows the card's full text as the final verdict (same meaning). #565's code (merged since) has the same
  comparison; its primary was "Too few falls", so its final verdict is unaffected, but its
  fragility-flag and qualifier lines could not fire (for the lead).
- **Data.** No currency field in the equity-section file: dollar bonds quoted per 100 in percent
  of par give a percent return either way, but no exchange move is removed. Issuer keys come from
  a noisy name field: some companies split in two (their falls link into one cluster), a few may
  merge. Coupons credited in default. Reorganisation exchanges end a security's series. London
  closed after 1914-07; segments restart 1916-03.
- **What it is and is not.** The monthly `tsmom12` exit, unchanged; no pick, nothing tuned. It
  does not test the sovereign finding again. It says that on London railway debentures taken
  issuer by issuer the timing on credit falls shows beyond each issuer's autocorrelation and
  beyond joint calendar-month worlds per fall, and at the 10% level per cluster.

## SUMMARY wording (for the summary lane)

The bond line may add, after the sovereign clause: "and issuer by issuer on P1's railway
debentures (120 falls in 10 clusters 1875-1926; per fall beyond joint worlds, per cluster at the
10% level; fragile: price only (coupon credited in default not ruled out) loses it) (#577)". No
other change.

## Rows and counts

`tries.md` (idea `p1-railway-issuer-1`): one before-scoring `note` (threshold counts), 11
`insure-check` rows (the primary `tsmom12m@p1-rail-issuer` with check 9's equal-slot book
statistics, checks 2-8 and the cash-at-discount book of check 1), one `note` row for the joint
nulls. Null worlds, rotations and controls are re-scorings: no rows. No new mechanism, no gate;
counts unchanged: 150 mechanisms / 30 tested by a strategy / 132 gates / ten kill-only passes
(`ledgerconsistency1.py` on this branch after merging main 4e6b277b, and again on 2026-12-15
after merging main 02bdeb98: same counts), bar 0.10/150 = 0.000667.

## Follow-ups

- DEEPER: the same issuer pool with a dated default flag (no coupon credited from the first
  missed payment), since check 2 is the fragility flag here as in #565. Unlike the sovereign
  pool, this one has a route on disk: p1-default-split-1 (#582) found P1's cleaned bond file
  carries no dated default notes, but the railway section file this pool reads has a source-note
  column and the dates of the last four payments (filled on 41% of its rows), which give an
  arrears clock as London read it at the time. A card fixes that flag from field names and counts
  before any return. A price-only run at the primary's rung (20%) would be post hoc here and is
  not run.
- DEEPER (lower): a cluster rule that does not chain (e.g. clusters cut at gaps of calm months
  across issuers), carded before any count, to get past 10 clusters; and the miscellaneous-section file's tramway
  and utility debentures as a second issuer pool.
- WIDER: none.

## Tests

`tests/test_p1railissuer1.py` (6 tests, synthetic data only): the classifier; the issuer key; the
per-100 screen and opaque labels; the spike rule (a one-month spike is removed, a fall that does
not revert is kept); the data-break rule and the two-month-gap fill; the issuer index as the
median over its securities.

## Resumed 2026-12-15 (no number changed)

The lane was cut off on 2026-12-09 after the record. Resumed: merged main (02bdeb98), took the
"OGL v3" label off the Bank of England workbook in this record and the card (CoS ruling, the same
edit #587 made in #565's card), pointed the
dated-default follow-up at the route #582 found, and re-ran the checks. The power-guard ruling
(DECISIONS R1: pooled per-year IR, simulated; a gate on long data meets the guard on the untouched
leg) governs gates and their power guards. This lane has no gate id, no power guard and no pass
that counts (insurance checks with kill-only joint nulls, like #565 and #399), so R1 does not
bind it and nothing was re-run.
