# p1-credit-bonds-1: does trend's timing on credit slides hold for private credit?

Lane `p1-credit-bonds-1`, 2026-12-09 (UTC), PR #565. Research only: fake money, data already in
the local cache (no download), no change to the gym, the daily runner or the live strategies.
Card: [`cards/p1-credit-bonds-1.md`](cards/p1-credit-bonds-1.md) (commit 6c5a068b, before any
number; amendment A1 commit 07fffb51, before any rule position). Before-scoring counts on holding
levels only: commit 434a993c. Tables: [`results/p1-credit-bonds-1.md`](results/p1-credit-bonds-1.md).
Code: `lib/p1creditbonds1.py` (reuses `p1bonds1`, `p1jointnull1`, `insure1709`, `insure1` and
`insurebonds1` unchanged), tests `tests/test_p1creditbonds1.py`. Null-world statistics (our own
numbers, not data) cached under the cache root, `p1-credit-bonds-1/worlds.json` (1.0 MB, sha256
in `MANIFEST.sha256` beside it). Every run went through the open-audit hook
(`research/lib/p8audit.py`), 0 refusals.

**Data: private dataset P1** ("London-listed corporate and railway bonds 1869-1929 (P1)"; the
same all-securities file as p1-bonds-1, located through the private registry). Non-commercial
research use; raw rows never printed, committed or redistributed; only statistics leave the
cache. Check 1's short rate: Bank of England, "A millennium of macroeconomic data" v3.1 (not OGL; free to download; the Bank's website terms allow personal or internal non-commercial use; no series republished).

## The answer

**By the card: "Too few falls".** The private-credit pool does not give enough independent falls
to say whether trend's timing on credit slides holds for private credit. The question stays open;
nothing here weakens or strengthens the sovereign finding (#399, #456).

- **The pool.** Sterling corporate bonds quoted per 100 nominal (1,163 of 1,284 securities after
  amendment A1; 93% of the rows are railway bonds), one chained-median index per country of the
  borrower's operations: 40 segments in 23 countries, 7,704 country-months 1870-1926.
- **Why so few falls.** A country index here is the median of many lines (USA 50 securities,
  ARG 77, BRA 59, CAN 120, GBR 498, after A1), so single-company defaults are diluted: at 25% the pool has
  6 falls (2 countries), at 15% (the card's rung, the largest with at least 10 linked clusters)
  19 falls in 11 clusters in 7 countries. **Russia has 11 of the 19 falls and is in 8 of the
  11 clusters (6 Russia-only)**; 9 of its 11 falls are 1918-1925 (its railway bonds after the
  1917-18 repudiation), the other two 1875-77 and 1916-18. The US railroad
  defaults of the 1870s and 1890s and the Baring crisis for Argentina and Brazil do not reach 15%
  in these medians; Uruguay 1890-92 and 1896-97 do.
- **The card's rule.** In 5 of the 11 clusters the rule held through the fall (I = 0: fast falls
  of 1-5 months, four of them Russian 1922-1925), so only 6 clusters have I != 0, under the
  card's 8: "Too few falls". In the 6 it lost less every time (sign p 0.016;
  description).

| Run | d | Falls / clusters | Clusters I > 0 (of all) | Falls I > 0 / ties | S rule / fixed / random | Gap G | p AR1 / BB (worlds) | Card verdict |
|---|---:|---|---|---|---|---:|---|---|
| **Primary** | 15% | 19 / 11 | 6 of 11 | 13 / 5 of 19 | 0.48 / 0.30 / 0.28 | +0.198 | 0.008 / 0.025 (1,000) | **Too few falls** |
| 2: price only | 5% | 100 / 7 | 5 of 7 | 78 / 18 of 100 | 0.54 / 0.48 / 0.47 | +0.065 | 0.000 / 0.000 (200) | Too few falls |
| 3: coupon only with a printed yield | 10% | 35 / 13 | 10 of 13 | 25 / 9 of 35 | 0.45 / 0.37 / 0.35 | +0.094 | 0.035 / 0.070 | In between |
| 4: thin months kept | 20% | 41 / 13 | 8 of 13 | 28 / 10 of 41 | 0.50 / 0.28 / 0.24 | +0.253 | 0.000 / 0.000 | Holds, timing |
| 5: new countries only | 15% | 19 / 11 | 6 of 11 | 13 / 5 of 19 | 0.48 / 0.30 / 0.28 | +0.198 | 0.000 / 0.020 | Too few falls |
| 6: d = 20% | 20% | 11 / 8 | 5 of 8 | 8 / 3 of 11 | 0.57 / 0.32 / 0.30 | +0.263 | 0.020 / 0.020 | Too few falls |
| 6: d = 10% | 10% | 33 / 18 | 9 of 18 | 22 / 9 of 33 | 0.38 / 0.26 / 0.24 | +0.129 | 0.025 / 0.020 | Holds, timing |
| 7: signal one month older | 15% | 19 / 11 | 6 of 11 | 13 / 6 of 19 | 0.43 / 0.30 / 0.28 | +0.146 | 0.035 / 0.060 | Too few falls |
| 8a: 1869-1899 | 15% | 3 / 3 | 3 of 3 | 3 / 0 of 3 | 0.66 / 0.21 / 0.12 | +0.464 | 0.095 / 0.125 | Too few falls |
| 8b: 1899-1926 | 15% | 15 / 7 | 3 of 7 | 10 / 4 of 15 | 0.48 / 0.34 / 0.27 | +0.213 | 0.025 / 0.025 | Too few falls |

Joint nulls (p1-joint-null-1's JAR1 and JBB, 1,000 worlds each; kill-only):

| Run | G | p_J G (JAR1 / JBB) | G_cl | p_J G_cl (JAR1 / JBB) | p_boot_cl |
|---|---:|---|---:|---|---:|
| **Primary** | +0.198 | **0.025** (0.009 / 0.025) | +0.091 | **0.170** (0.170 / 0.144) | 0.246 |
| Check 2: price only (d 5%) | +0.065 | 0.006 (0.000 / 0.006) | -0.066 | 0.616 (0.616 / 0.561) | 0.766 |
| Check 7: signal one month older | +0.146 | 0.060 (0.031 / 0.060) | +0.050 | 0.249 (0.249 / 0.219) | 0.352 |

(Rule: at each month-end hold the country's sterling corporate-bond total-return index next month
if its 12-month log change is above 0, else cash at 0; 2 bps a side. S = share of the fall's log
loss avoided; G = mean per-fall S of the rule minus the mean over 1,000 rotations; G_cl = the same
gap averaged within linked clusters first. Full tables, every fall and the before-scoring table:
`results/p1-credit-bonds-1.md`.)

## Reading (description; the verdict is the card's "Too few falls")

- **Per fall the numbers look like the sovereign pool, per cluster they do not.** The per-fall
  gap G (+0.198) is outside the per-segment worlds (p 0.008 / 0.025) and the joint worlds (p_J
  0.025), and the rule avoided 0.48 of a fall against 0.30 for the same exposure (90% invested).
  But the falls are mostly one country: weighted by cluster the gap is +0.091 (p_J 0.170,
  cluster bootstrap 0.246), and against random dates the rule's S is not exceptional (rotation p
  0.071). By #456's wording rule this is outcome (C). The sovereign pool had G +0.286 and G_cl
  +0.245, both outside every joint world.
- **Checks split.** Thin months kept (check 4, 13 clusters) and d = 10% (18 clusters) read "Holds,
  timing beyond autocorrelation"; the printed-yield flag (check 3) "In between"; price only,
  new countries, the one-month-older signal, d = 20% and both eras "Too few falls". Without
  coupons (check 2) the falls merge into 7 clusters (its rung is 5%: 100 falls), G shrinks to
  +0.065 and the cluster-level gap is negative (-0.066). The largest single gains of the primary
  are Russian falls 1916-1921 (I +31 to +67 log points), on lines that paid nothing after 1918
  but are credited their coupon (the card's stated bias). So what timing shows likely leans on
  those falls; this is a reading of the tables, not a tested claim.
- **Same crises, other paper.** 10 of the 11 corporate clusters overlap a cluster window of the
  sovereign pool (p1-bonds-1, d 20%), and 8 of the 19 corporate falls overlap a sovereign fall
  of the same country. So this is not an independent second calendar: it is mostly the war and
  repudiation years 1916-1925 seen through railway paper.
- **Insurance (description).** The rule lost less in 13 of 19 falls (5 ties; sign p 0.0009,
  bootstrap p 0.000) and in all 6 clusters with I != 0; it handed it back in the rebound (N > 0
  in 4 of 8 clusters, p 0.64); premium 1.46 against 2.96 for holding less. Check 1 (cash at the
  Bank of England discount rate): 13 of 19 falls lost less, mean S 0.56. The equal-slot book
  (check 9) has one fall of 5% (1919-06 to 1920-08), which the rule cut from -9.7 to -3.1 log
  points; book Sharpe 2.83 with the rule against 2.41 holding (cash at 0, coupons credited in
  default: these levels flatter both sides).

## How sure

- **Card before numbers; one amendment before any rule position.** The card (6c5a068b) fixed the
  pool, the stale-price rule, the calendar, the nulls and what each answer means. The first
  before-scoring pass (holding levels only) showed coupon-index means several times their
  price-only means in a few countries: securities with a blank par quoted per bond of a small
  nominal, so c/12 on that price credited several times the coupon. Amendment A1 (07fffb51) keeps
  a security when its coupon over price matches its printed yield (median ratio in [0.5, 1.5];
  0.99-1.00 in every price bin from 40 up), or, without a printed yield, when its median price is
  at least 40: 121 of 1,284 securities dropped (15,927 of 197,581 priced rows). The first pass's
  ladder counts are disclosed in the card (rung 15% then too, 19 falls in 11 clusters). Its note
  row was removed before any commit. One configuration was then run once, with every check, under
  the open-audit hook; no plumbing run with numbers before it.
- **Stale-price rule.** The card's two-month-gap fill (the first month flat, the whole move in the
  second: p1-stocks-1's A4 without its one-month look-ahead) filled 0 runs in this pool: no run of
  exactly two uncounted months between counted months had 3 two-month pairs. It changes nothing
  here.
- **Data.** The file is cut at a spreadsheet row limit, so corporate bonds whose ids come after the
  cut are missing whole (selection by id order, size unknown). No late prices 1908-1914: segments
  end in 1907 and restart in 1915 (scored from 1916-03), so 1914 is not in the sample. A London
  sterling holder's return on foreign companies' paper. Coupons are credited in default (checks 2
  and 3 bound it, and here the bound matters: see the reading).
- **What it is and is not.** The monthly `tsmom12` exit, unchanged; no pick, nothing tuned. It does
  not test the sovereign finding again and does not change it. It says the London corporate-bond
  medians of this file are too broad to give a private-credit calendar of their own.

## SUMMARY wording (for the summary lane)

The bond line may add, after the sovereign clause: "on P1's corporate and railway bonds
(country medians of many lines) too few falls to test private credit (#565)". No other change.

## Rows and counts

`tries.md` (idea `p1-credit-bonds-1`): one before-scoring `note` (threshold counts), 11
`insure-check` rows (the primary `tsmom12m@p1-credit-pool` with check 9's equal-slot book
statistics, checks 2-8 and the cash-at-discount book of check 1), one `note` row for the joint
nulls. Null worlds, rotations and controls are re-scorings: no rows. No new mechanism, no gate;
counts unchanged: 150 mechanisms / 30 tested by a strategy / 132 gates / ten kill-only passes
(`ledgerconsistency1.py` on main 24681687 at branch start), bar 0.10/150 = 0.000667.

## Follow-ups

- DEEPER: an **issuer-level private-credit pool**: P1's railway debentures of the equity-section
  files (1908-1914 prices in their second price column, no row-limit cut), one index per company
  or per company group instead of a country median, with a carded bond classifier. Company-level
  falls are where private-credit slides show; the country median hides them. Card first, calendar
  from that pool's falls, same checks and nulls.
- DEEPER (lower): the same pool with a dated default flag (no coupon credited from the first
  missed payment), since the coupon-in-default bias decides the check-2 split here; it shares the
  dated-default source question of p1-bonds-1's follow-up 3 (p1-default-split-1).
- USD-quoted corporate bonds (85k rows) with a gold-parity conversion before 1914: low priority.

## Tests

`tests/test_p1creditbonds1.py` (7 tests, synthetic data only): the corporate row filter; without
the fill the index equals `p1bonds1.country_levels` for every income mode; the two-month-gap fill
keeps the first month flat and puts the whole two-month move (with two months of coupon) in the
second; longer gaps break the series; the A1 per-100 screen; the sovereign-overlap counts.

## Corrections

- 2026-12-09 23:00 UTC (review of #565): text only, no number of the tables changes. Russia is in
  8 of the 11 clusters (6 Russia-only), not 7; 9 of its 11 falls are 1918-1925 (the other two
  1875-77 and 1916-18); the securities per country in "Why so few falls" are now the post-A1
  counts of the segment table (USA 50, ARG 77, BRA 59, CAN 120, GBR 498; they were the pre-A1
  counts); the cluster sign p is marked as description.
- 2026-12-15 (p1-credit-verdict-fix-1, PR #598): code fix, not a new test. `final_verdict`, the
  qualifier text and the fragility flags compared p1-bonds-1's verdict text with its
  "(not exposure only)" tail against p1-joint-null-1's order, which never matched, so those three
  could not act on a top-rung verdict (same fix as #577's `p1railissuer1.base_verdict`). The
  report step re-run offline under the open-audit hook (cached null worlds, sha256 unchanged, no
  new draws, 0 refusals) rewrites `results/p1-credit-bonds-1.md` byte for byte: the verdict
  ("Too few falls") and every number are unchanged. `tests/test_p1creditbonds1.py` now has 10
  tests (three new, made-up inputs: the weaker-of rule, the qualifier text, the fragility flags).
