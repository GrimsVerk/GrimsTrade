# Card panel-snull-2: the shared-phase (S) null of panel-dk-size-1 on the older panel gates W38, W39, W41, W41n, W50 and W63

Lane `panel-snull-2` (2026-12-02, UTC; DEEPER methods lane, **descriptive only**; next-steps
14(g2)). No strategy, no backtest, no new gate, no verdict change, no count change, no adoption
decision. **Card written and pushed before any number of this lane is computed.**

## Not re-scored (said first)

`docs/DECISIONS.md` (2026-12-02, after #284) adopted the S-null percentile (descriptive) and the
S-null 95% |t| kill condition **only for panel gates whose cards are committed after #284 is
merged**. Every gate here was carded before that: **none is re-scored**. Their verdicts stand
as written (W38, W39, W41, W41n, W50 and W63 all failed or died; none passed, so a kill-only
condition could not have changed any of them anyway). This lane only measures, for the record,
how the older gates' DK t and dose-side rule behave under the S null.

## Question

panel-dk-size-1 (#284) found that under shared-phase surrogates of each gate's own dose the DK t
of W53-W57 and W59 is past |2| in 6-35% of draws and the full rule passes falsely about 10% of
the time for W53 and W56. Does the same hold for the other past panel gates, whose designs
differ (annual JST panels with 2 DK lags, a binary monthly event dose, a binary annual event
dose, 28 annual cross-sections, a 7-country monthly bond panel with 18 DK lags)? Per gate:

- (a) the share of S draws with DK t past |2| (and past 2 on each side);
- (b) the S null's 95th percentile of |t|;
- (c) the true t's percentile in its S null (share of S draws with t below the true t, as #284);
- (d) the false-pass rate of the gate's dose-side rule on the predicted side (below).

## In scope and out

In scope (six gates): **W38** `consumption-cycle`, **W39** `bank-capital-premium`, **W41**
`cabinet-collapse`, **W41n** `cabinet-drift` (counted under W41's mechanism), **W50**
`patent-surge`, **W63** `inflation-memory` across countries. Out: W53-W57 and W59 (done in
#284), W66 (carded after #284, S null already shown in its record), W64 (calendar-year
permutation gate, not asked here), R53 and other replications, single-series gates (W62 etc.).

## Data and statistic

No download. Each gate's cached inputs through its own loader and fit (imported, not edited):
W38 through `lomonull1.load_gate` (rows, dose, fit with the dose and shift as arguments); W39,
W41, W41n, W50 and W63 through small loaders in this lane's script that call the gates' own
modules (`jstgates1`, `wide25`, `w41neg1`, `patentgate1`, `inflmemxc1`) exactly as
`paneltdrop1.load_gate` does, but keep the dose as an argument of the fit. The statistic for
every draw is the gate's own fit function (`jstgates1.stat`, `wide25.fit`, `w41neg1.fit`,
`patentgate1.fit`, `inflmemxc1.fit`) called with the null dose: rows, outcome, controls,
dummies, DK lags all the gate's own. A shift k reads the null dose at period - k and drops rows
where it is undefined, as each fit does; S doses live on the real dose's defined periods, so
every shift keeps the real gate's rows.

**Stop rule (per gate):** before any null draw, the rebuild must reproduce the gate's recorded t
(within 0.006) and rows (exactly), the records as `paneltdrop1.load_gate` holds them (W38 -1.88 /
355, W39 +0.17 / 1,285, W41 -1.74 / 9,300, W41n -1.27 / 305, W50 +0.39 / 534, W63 -0.70 / 2,461).
A gate that does not reproduce gets no null cells and is reported as such. The recorded shifted
rank (and W50's surrogate rank) is shown beside it as a check.

## The null S (main and only cell)

`paneldksize1.shared_phase` (imported), 1,000 draws per gate, in batches of 25: each market's
dose minus its mean on one period grid (first to last defined period of any market in the dose
the fit sees; undefined periods 0), one random Fourier phase per frequency **common to all
markets** added to each market's phases, back-transform, read each market at its own defined
periods, rank-remap to its own real values. Then:

- **Demeaned by period** only where the gate's dose is demeaned across markets by period (W50,
  W63: `patentgate1.demean`, `inflmemxc1.demean`); **not** for W38 and W39 (each country's own
  z-score, no cross-country demeaning) or W41 and W41n (binary event doses, 0/1, not demeaned):
  the S draw keeps the dose as the gate defined it. Binary doses stay binary under the
  rank-remap (each market keeps its number of event periods; the shared phases move the events
  of all markets together).
- Markets: every market in the dose dict the fit sees (including markets with no rows, which
  only matter through W50's / W63's demeaning, as in the gate).
- **No real alignment re-created.** S is not a rotation or permutation of the real series: the
  real dose-outcome alignment is destroyed by random phases, and the only offsets used are the
  gates' own shifts k > 0 of each null draw. Check (shown, before reading the rates): per draw,
  the pooled within-market correlation of the S dose with the real dose over all defined
  periods; a leak would show as a mass near +1. If any draw has correlation >= 0.95, the rates
  are also shown without those draws.
- Seeds: lane seed 1442; dose stream `[1442, gate index, 1]`, surrogate stream `[1442, gate
  index, 1, 99]` (gate index in the order W38, W39, W41, W41n, W50, W63).

## The gate's dose-side rule (fixed per gate from its record and code)

Per draw: b and t at k = 0, the t's of the gate's own shifts, and (W50 only) the t's of 40
surrogates of that null dose from the gate's own gating generator. Ranks count placebos strictly
beyond the t on the predicted side (as the gates did).

| Gate | predicted side | shifts k | shifted rank needed | gating surrogate family | conditions left out (rate is an upper bound) |
|---|---|---|---|---|---|
| W38 | b < 0, t <= -2 | 4..23 years (20) | <= 2 of 21 | none (its shared-phase family was shown only) | both halves b < 0, no-suspect-years b < 0, returns-side bootstrap p <= 0.05 |
| W39 | b < 0, t <= -2 | 5..44 years (40) | <= 2 of 41 | none (phase family shown only) | same three as W38 |
| W41 | b > 0, t >= 2 | 25..103 months, odd (40) | <= 2 of 41 | none (random-month family shown only) | none |
| W41n | b < 0, t <= -2 | 2..21 years (20) | <= 2 of 21 | none | returns-side bootstrap p <= 0.05, both halves b < 0 |
| W50 | b > 0, t >= 2 | 2..13 years (12) | 1 of 13 | 40 IAAFT per country, `patentgate1.surrogates` (to convergence, as the gate), rank <= 2 of 41 | none |
| W63 | b > 0, t >= 2 | 25..103 months, odd (40) | <= 2 of 41 | none (IAAFT shown only: pooled acf1 0.69 < 0.8) | none |

Reported per gate on the predicted side: t-only (t past 2 and b on the side), t + shifted rank,
and **"rule"** (t + shifted rank + the gating surrogate rank where there is one; for the five
gates without a gating family "rule" = t + shifted). The mirror side's "rule" is shown too.
The left-out conditions are returns-side or sub-sample conditions that a full re-run would need;
leaving them out can only raise the rate, so W38, W39 and W41n's "rule" rates are upper bounds.

## Reading rules (fixed now; #284's lines, for comparability)

- **t oversized** in a gate if P(|t| >= 2) >= 10% under S (about twice nominal); **badly** if
  >= 20%; below 10% "near nominal".
- **The rule keeps its size** if the predicted-side "rule" rate is <= 5.9% (#284's and
  gate-null-5's line). A gate over or under a line by less than one Monte Carlo SE (0.7 points
  at 5%, 0.9 points at 10%, 1.3 points at 20%, for 1,000 draws) is reported "at the line".
- The true t's S percentile and the counterfactual "true |t| above the S null's 95% |t|?" are
  shown for the record only: **no verdict, count or record changes** (not re-scored, see top).
- Cross-check (not a rule): W63's S percentile 28.1 and P(|t| >= 2) 10.2% from chf-drop-1
  (another seed, 1,000 draws) should be matched within Monte Carlo error.

## Guesses (before any number)

- W39 (slow trailing-deviation leverage dose, 140 years) and W63 (monthly, 18 lags, 7 markets):
  oversized (10-20%); W38, W41, W41n, W50: near nominal (< 10%), the binary event doses W41 and
  W41n lowest. 50%.
- The "rule" keeps its size (<= 5.9%) in all six gates. 70%.
- W63's numbers agree with chf-drop-1's (pct 28 +- 3, P 10 +- 2%). 85%.

## Records

`research/panel-snull-2.md`, results in `research/results/panel-snull-2-real.md` (reproduction,
before any null) and `research/results/panel-snull-2.md` (the S cells), a short section in
`research/gate-null.md`, `note` rows in `research/tries.md` (append only; not tries of a
strategy or gate), next-steps 14(g2) updated. Code `research/lib/panelsnull2.py` (imports
`paneldksize1.shared_phase` and `rule_rates`, `lomonull1.load_gate` for W38, records from
`paneltdrop1.load_gate`), offline tests `tests/test_panelsnull2.py`. Per-draw arrays in the local
cache (`panel-snull-2/`), not in git.
