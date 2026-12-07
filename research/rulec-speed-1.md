# rulec-speed-1: how much does rule C (in-sample k) flatter a fast own-vol book on short histories? Synthetic series

Lane `rulec-speed-1` (DEEPER, methods; fastcap-twin-1 follow-up), 2026-12-07 (UTC). Branch
`rulec-speed-1`, PR #369. Research only: fake money, synthetic series plus the cached
dividend-adjusted closes of CANE, CORN, CPER and SOYB (copied from #347's git-ignored
`research/data/adj/` in an older lane worktree, 1.3 MB; read as they are, no Yahoo request), CPU
only (4 processes, about 225 MB RSS in all), no change to the gym, the daily runner, the
scoreboard, the workflows, the live strategies or the `own_vol_70` paper book. Nothing after
2025-10-31 read; the held-out year untouched. Card (pushed at 14:55 UTC before any number; clock
line corrected in a second commit at the same time): [`cards/rulec-speed-1.md`](cards/rulec-speed-1.md).
Tables: [`results/rulec-speed-1.md`](results/rulec-speed-1.md) (+ `.json`); post hoc check
[`results/rulec-speed-1-posthoc.md`](results/rulec-speed-1-posthoc.md) (+ `.json`). Code:
`lib/rulecspeed1.py`, `lib/rulecspeed1_posthoc.py` (both import #347's modules `fastcap1`,
`fastcap_stocks1`, `kfair1`, `reshare1`, none edited); tests `tests/test_rulecspeed1.py` (the
lane's C and X books equal `fastcap_nonstock1.run_market`'s to 1e-12).

**Nothing is re-scored.** Every old record's verdict stands as written; part 3 is descriptive.

## The answer on one screen

**Rule C flatters a fast book on short histories, and it does so without any edge.** On
synthetic series with known truth, the constant in-sample k raises the 10-day EWMA book's own
Sharpe over rule X by +0.03 to +0.06 at 10-13 scored years, +0.02 to +0.05 at 16-19, +0.014 to
+0.026 at 30 and +0.009 to +0.017 at 50. The sigma52 book gains about a third of that. So the pair
difference fast minus slow is flattered by **G = +0.012 to +0.042 at 10-19 years (material by
the card, 0.013, in 23 of 24 short cells), +0.007 to +0.020 at 30 and +0.005 to +0.011 at 50**:
"short-history fast bias confirmed" in the deciding DGP (`garch-slow`, planted edge: +0.032,
+0.022, +0.017, +0.014 at 10, 13, 16, 19 years; +0.005 at 50). It falls with forecast speed
(EWMA 21 days about two-thirds of EWMA 10, EWMA 63 about a third) and is about 0 for `rs-42`,
whose rule-C scale is shared with the slow book. The spread is much larger than the bias: one
market's G has SD 0.04-0.12 at 10-19 years.

**It explains only a small part of #347's gap.** Built from these tables (after seeing them, no
SE), #347's 26 markets would carry an expected pooled G of about +0.013 (SD about 0.008 if
markets were independent); #347 saw +0.047. The four commodity ETFs' real G (+0.15 to +0.27) sit
at the 94th-99th percentile of their own random-sign null and the 98th-100th of the planted-edge
runs: "unusual" by the card, even allowing that they were picked as the four largest of 26.

**No verdict in any record could change through this bias.** In every old record that used rule
C on a fast book, either rule C pushed against the record's outcome (kills that rule X could
only deepen) or the condition it helped was not the one that killed the book. One condition
(fastcap-stocks-1's K3 for `fc-ewma10`, margin 0.003) is smaller than the expected bias (+0.007
at 30 years), but that book is dead on K4 anyway.

| `garch-slow`, planted edge (SR 0.3), 200 draws | 10 y | 13 y | 16 y | 19 y | 30 y | 50 y |
|---|---:|---:|---:|---:|---:|---:|
| F `fc-ewma10` (own Sharpe, C minus X) | +0.048 | +0.036 | +0.028 | +0.020 | +0.016 | +0.009 |
| F `ew21` | +0.040 | +0.031 | +0.024 | +0.015 | +0.015 | +0.007 |
| F `ew63` | +0.027 | +0.020 | +0.017 | +0.010 | +0.012 | +0.006 |
| F `slow-d` (sigma52) | +0.017 | +0.014 | +0.011 | +0.006 | +0.009 | +0.003 |
| **G `fc-ewma10` (pair, C minus X)** (SE) | **+0.032** (0.005) | **+0.022** (0.004) | **+0.017** (0.004) | **+0.014** (0.003) | +0.007 (0.002) | +0.005 (0.001) |
| SD of G, one market | 0.066 | 0.060 | 0.050 | 0.041 | 0.026 | 0.020 |
| G `rs-42` | -0.001 | +0.003 | +0.003 | -0.002 | -0.003 | +0.003 |
| Mean daily share under X, fast / slow (C: 0.66) | 0.651 / 0.671 | 0.649 / 0.666 | 0.655 / 0.683 | 0.652 / 0.678 | 0.648 / 0.673 | 0.645 / 0.673 |

G `fc-ewma10` in the other DGPs (mean over draws; SE 0.003-0.011):

| DGP, edge | 10 y | 13 y | 16 y | 19 y | 30 y | 50 y |
|---|---:|---:|---:|---:|---:|---:|
| `iid`, null (100 draws) | +0.024 | +0.042 | +0.036 | +0.019 | +0.020 | +0.011 |
| `iid`, planted | +0.029 | +0.019 | +0.019 | +0.017 | +0.020 | +0.008 |
| `garch`, null | +0.020 | +0.023 | +0.026 | +0.020 | +0.018 | +0.008 |
| `garch`, planted | +0.031 | +0.020 | +0.020 | +0.016 | +0.009 | +0.007 |
| `garch-slow`, null | +0.037 | +0.027 | +0.012 | +0.014 | +0.013 | +0.008 |

## What it shows (descriptive)

- **The prediction on the card was wrong.** It said that under the null the expected flattery
  would be about 0 and that it would scale with the edge. It is not 0 and does not scale: with
  no edge, and even with constant true volatility (`iid`), the fast book gains +0.04 to +0.06 at
  10-16 years under rule C. With the planted edge it is about the same or a little smaller.
- **It is the constant k itself, not the share matching (post hoc).** Rule C matches the book's
  *realised* mean share, which drifts with returns between resets, so its k could carry the
  window's return signs. A planned-share constant k (`fastcap1.solve_k` on the window's own
  forecast sigmas, no return sign) gives the same flattery (`iid` null 10 y: F +0.049 against
  +0.048; `garch-slow` planted 10 y: +0.044 against +0.047; 30 y: +0.019 against +0.020; G within
  0.004 everywhere). Under the null the rule-X fast book's mean Sharpe is below 0 (`iid` 10 y:
  -0.063, rule C -0.015; sigma52 -0.021 against +0.002; SE about 0.03 each, so these levels are
  not established, only the paired difference F is; the review's zero-cost rerun of the same 100
  draws gave X fast -0.051, so costs are about 0.012 of it), so part of the gap may be a handicap
  of the monthly re-solved k on few years, not only a gain of the in-sample one. Why the
  re-solves cost more for the fast forecast is not decomposed here (its sigma distribution is
  wider and more skewed, so a k solved on one to a few years of it moves more).
- **Speed and length.** In all but two cells the order of F is EWMA 10 > EWMA 21 > EWMA 63 >
  sigma52 (the exceptions: `garch-slow` null at 16 y, sigma52 +0.018 above EWMA 63 +0.015;
  `garch` null at 10 y, sigma52 +0.023 above EWMA 63 +0.020), and F falls with length roughly
  like 1 / years. Rule X's fast book holds a little less than the target (0.645-0.677) and less
  than the slow book (0.666-0.709), as on #347's markets
  (0.640 against 0.685).
- **The four ETFs (`real4`).** On each ETF's own absolute returns with random signs, expected G
  is +0.013 to +0.031 (null) and +0.015 to +0.019 (planted), SD 0.05-0.10. The real G (CANE +0.268,
  CORN +0.253, CPER +0.234, SOYB +0.151) lies at the 99th, 98th, 96th and 94th percentile of the
  null and the 100th, 100th, 98th and 98th of the planted runs. So the volatility path alone does
  not produce gaps this large; the real sign pattern (when the gains came relative to the
  volatility) is part of it. Read with selection: these four were named after #347's numbers as
  the largest of 26 gaps.
- **#347's 26 markets, all together (computed from the tables after the run, no SE).** Expected
  G per market about +0.02 for the 12 commodity ETFs and 3 euro bond ETFs (10-19 years) and about
  +0.005 for the 8 currencies and 3 US Treasuries (44-62 years) gives about +0.013 pooled, SD about
  0.008 under independence. The real pooled gap is +0.047, and #347's per-market numbers (already
  published) show it is not confined to short histories: the 8 currencies, all about 50 years,
  have a mean G of +0.040; the 12 commodities +0.073.

## Readings by the card

- **Material bias:** G `fc-ewma10` is material (> 0.013 and > 2 SE) at 10 to 19 years in 23 of
  24 cells (all DGPs and edges; the exception is `garch-slow` null at 16 y, +0.012); at 30 years in 4 of 6 cells (`iid` both, `garch` null, `garch-slow`
  null); at 50 years in none. Own F `fc-ewma10` is material at 10-30 years in every cell.
- **Short-history fast bias: confirmed** (`garch-slow` planted: material at 10-19, +0.005 at 50).
- **Material noise:** SD(G) / sqrt(N) exceeds 0.013 for a pool of 12 markets at 10-13 years
  (0.019, 0.017) and is 0.012 to 0.014 at 16-19 years with 12 markets; for 23-26 markets of 30
  years or more it is 0.005-0.010.
- **`real4`:** all four real gaps are **unusual** (above the 95th percentile of their planted-edge
  runs).

## Part 3: records that used rule C on fast books (descriptive, nothing re-scored)

Found by searching the records and `research/lib` for `build_books`, `reshare1.match`,
`fastcap1.match_k` and "rule C" / "constant in-sample k". Direction: rule C raises the fast
book's d against the slow twin by G (both on C), or lowers the fast book's d by the twin's F
(mixed: only the twin on C). "By bias" uses the nearest `garch-slow` planted cell (the six and
the 23 indices: 30 years; US-A: 50); "within noise" adds 2 SD / sqrt(N).

| Record | Data (scored years, N) | Rule C on | Deciding Sharpe/count condition, margin | Direction of rule C | Could change by bias? | Within noise? | kfair-1 real rule X |
|---|---|---|---|---|---|---|---|
| fastcap-1 (#253) `fc-ewma10`, `fc-range10` | six 28.7 y (one sleeve); US-A 63 y | twin only (fast books X) | K3 kills (six d -0.182, SE 0.073: 0.109 short of -1 SE); K2 crash (not covered) | against the fast book (twin F +0.009 at 30 y) | no (0.009 < 0.109) | no (+0.009 + 2 x 0.022 = 0.053 < 0.109) | d -0.147, still K3 |
| reshare-1 (#256) `rs-42` | six 28.7 y; US-A shown | both | K3 kills (d -0.063, SE 0.054; 0.009 below the line) | G `rs-42` about 0 (-0.003 at 30 y) | no | **yes in principle** (2 x 0.030 = 0.060 > 0.009) | -1.32 SE: deeper, no change |
| fastcap-stocks-1 (#266) `fc-ewma10` | 23 non-US indices, mostly about 30 y | both | K4 kills (8 of 23, 9 needed); K3 holds by 0.003 (D -0.029, SE 0.032) | toward the fast book (G +0.007) | K3 **could flip to a kill** (0.003 < 0.007); K4 kill can only deepen by bias; verdict (dead) unchanged | K4: yes (one market) | 9 of 23 under X (the count went the other way: noise); K3 holds under X (D -0.029, -0.91 SE; C minus X +0.001, SE 0.006) |
| fastcap-stocks-1 `rs-42` | same | both | K1 kills (crash, not covered); K3 holds by 0.005 | about 0 | no | yes (2 x 0.030 / sqrt 23 = 0.013 > 0.005); verdict dead on K1 | K1, K3, K4 under X |
| calm-drag-2 (#269) `gc-ewma10` (fast cap only on weak-trend spikes) | 23 non-US indices | both | G1 kills (D -0.004, needs +0.019: 0.023 short) | toward the gated book (at most G `fc-ewma10`) | no (a kill that X can only deepen) | no | not re-scored |
| conformal-1 `aci-main` (no k) | six, US-A | twin only (weekly sigma52) | K1, K2 kill (breaches, drawdown: not covered); K3 holds (d -0.000) | against ACI (twin F +0.009) | no | no | K3 +0.047 for ACI under X |
| fastcap-nonstock-1 (#347) | 26 markets, 10-62 y | labelled check only (X decides) | rule-C check: `fc-ewma10` passes (D -0.015, SE 0.030) | toward the fast book (expected pooled G about +0.013 of the real +0.047) | the deciding verdict is rule X's; the rule-C pass is about what the generic bias alone would give at the line (margin 0.015) | | (is rule X) |
| vol-reset-1 (#263) | six, US-A, pooled-41 | both, slow books only (sigma52 at three reset frequencies) | P1-P3 fail | no fast forecast; same-speed pairs | out of scope | | all fail under X |

ownvol-invested-1, reentry-lean-1, fastcap-twin-1 and later records use rule X for the deciding
numbers (rule C shown beside); not listed. The verdict of fastcap-twin-1 (#358, in review) does
not rest on rule C; its post hoc reading that the rule-C pass "is mostly the in-sample k on short
commodity histories" is supported in direction (the in-sample k does favour the fast book on
short histories) but not in size: the generic bias is about +0.02 a short market, the four ETFs'
gaps +0.15 to +0.27.

## Card against run (deviations and disclosures)

- None in DGPs, books, draws (200 a cell, `iid` 100; the timing run gave about 26 minutes with 4
  workers, under the card's 60-minute switch), quantities or readings. No series dropped
  (all 7,600 kept).
- Seeds (noted in review): the code seeds each draw with `SeedSequence([20261207, cell, draw])`
  rather than `SeedSequence(20261207).spawn(...)`; equally reproducible and fixed before the run,
  but not the card's wording.
- The first launch failed before any computation (the shell lacked `/usr/bin/time`); relaunched
  unchanged. Run 14:58-15:29 UTC, one run, `--log`.
- **Post hoc, not on the card:** the planted-share check (`lib/rulecspeed1_posthoc.py`, 100 draws
  in 5 cells, the main run's seeds and series; in `iid` null 10 y, where both use the same 100
  draws, its F equals the main run's, +0.048), the pooled expectation for #347's 26 markets, and the per-class real G from #347's JSON.
- **A tries row fixed before commit.** The post hoc script wrote its `note` row with cell keys
  like `iid|null|10`, vertical bars inside a cell; the row was rewritten with `/` in those keys
  seconds later, before it was committed (nothing else changed), and the script now writes `/`.
- The `real4` planted edge uses each ETF's own volatility for mu; CPER's planted F `slow-d` is
  slightly negative (-0.007, SE 0.005).

## Counts

9 `note` rows in `tries.md` (8 carded: `iid`, `garch`, `garch-slow`, `real4` x null, planted; 1
post hoc). No `variant`, no gate, no mechanism; the bar is not approached; `register/BAR.md` not
edited.

## Caveats

- Synthetic GARCH series have no trend switching or crash structure, and the planted edge is
  constant; real markets, where gains and volatility co-move (kfair-1's coin years, #347's
  currencies), gave larger gaps than any DGP here.
- Single synthetic series stand in for the six's multi-asset sleeve; for the six and US-A the
  30- and 50-year cells are a rough guide only (kfair-1's real numbers are beside them).
- "Within noise" assumes independent markets; markets share shocks, so it understates the noise.
- Exposure-sensitive conditions (crash loss, drawdown, breaches) are not covered.

## Do not redo

Rule C (constant in-sample k, realised-share matched) against rule X (expanding monthly k) on
synthetic `iid`, GARCH and GARCH-with-slow-level series, null and SR 0.3 drift, 10-50 scored
years, EWMA 10/21/63 and sigma52 books plus `rs-42`, and on the four short commodity ETFs' own
volatility with random signs: rule C flatters the fast book's own Sharpe by +0.03..+0.06 at
10-13 years and about +0.01 at 50 even with no edge; pair G +0.012..+0.042 at 10-19 years; it is the
constant k, not the share matching; no old verdict can change through it.

## Follow-ups

- DEEPER (methods, low priority): why rule X's monthly re-solved k costs the fast book Sharpe
  under the null (X's fast book is below 0 at 10 years, point estimate, SE about 0.03): a
  rule-X variant with a longer warm-up, a rolling instead of an expanding window, or k re-solved yearly, on the
  same synthetic cells. Would say whether rule X can be made fairer to fast forecasts on short
  histories.
- DEEPER (methods): the real C-X gap is three to four times the synthetic expectation on #347's
  markets, including 50-year currencies (+0.040). A DGP where returns co-move with volatility
  (a time-varying edge, or leverage-effect GARCH) would test whether that co-movement, not
  history length, drives rule C's advantage on real data.
- Convention note for the lead: rule X stays the right headline. For a fast-vs-slow pair on
  fewer than 20 years a rule-C check is expected to favour the fast book by about 0.015-0.03 per
  market, so a rule-C pass within that of the line is no evidence.

## Lead calls (desktop lead, 2026-12-07)

- The post hoc `note` row rewritten (`|` -> `/` in its cell keys) before its first commit is
  acceptable: append-only applies to committed rows, and the rewrite is disclosed above. Git
  history has no version of that row with vertical bars.
- **Convention note adopted as reading guidance** (descriptive, not a rule change; rule X stays
  the headline): for fast-vs-slow pairs on fewer than 20 years, a rule-C check is expected to
  favour the fast book by about 0.015-0.03 per market; a rule-C pass within that distance of the
  line is no evidence.
- Nothing re-scored; counts unchanged by this lane (main after #370: 133 mechanisms, 92 gates,
  bar 0.10 / 133 = 0.00075).
