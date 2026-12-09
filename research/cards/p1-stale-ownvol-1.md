# Card p1-stale-ownvol-1: a stale-price check of the P1 equity index, then `own_vol_70` on it

Lane `p1-stale-ownvol-1`, written 2026-12-09 about 19:35-19:50 UTC, **after a counts-only data
step and before any return of this lane was computed** (no index level, return, autocorrelation,
fall count, rule position or own-vol number on any filtered index; the data step reported counts
and shares only, `research/results/p1-stale-ownvol-1-data.md`). Branch `p1-stale-ownvol-1`, PR
#571. Research only: fake money, data already in the local cache, no download, no change to the
gym, the daily runner, the scoreboard, the workflows or the live strategies. Everything is before
1927 (train data). The lead's queued order after #415: (1) the stale-price check, (2) own-vol on
the pool, part 2 only if part 1's index meets the smoothness line below.

**Data and its terms.** Private dataset P1, plain-words label "London equities 1869-1926 (private
dataset P1)" (owner rule of 2026-12-08: not named, cited or linked here; file paths from the
private registry through `private_dir`). Non-commercial research use; raw files never committed
or redistributed; the files are streamed, compact derived copies live in the cache only; agents
see statistics only (LICENSED DATA RULE).

## What had been seen when this was written

- p1-stocks-1 (#415): its card, code, record and results, and the lead's review (A4 note). Its
  published statistics on the unfiltered index: segment lag-1 acf median +0.23 (30 of 39 above
  the noise line), pooled index Sharpe 1.49 (holding), the verdict "Holds only as lower
  exposure" (G_cl +0.224, p_null_cl 0.093 / 0.108).
- ownvol-indep-1 (#231): card, code, record (P4 D -0.007, SE 0.021; GB d +0.048 on a London
  index 1867-1914 / 1919-1924).
- This lane's data step (counts only): the month's high and low are printed for 79-89% of priced
  equity rows before 1890 and for 94-100% from the 1890s; before 1890 they are never equal (a
  non-traded security has them blank), from the 1890s 12-29% of rows print them equal. The
  source's last-business column holds a **price, not a date** (a number in 94-97% of rows before
  1890, 64-71% in the 1890s, 0% after 1900), so the brief's "last-trade date in the month" does
  not exist in P1; that alternative is dropped. Pairs kept with both ends traded: 0.77-0.82 of
  pairs to the 1880s, 0.60-0.68 after; group-months counted (5+ securities) almost unchanged:
  39 segments in 19 groups and 9,093 scored group-months (0.96 of the unfiltered 9,514; one
  group, colonial railways, loses its segment). End-only: 39 / 19 / 9,184 (0.97).

## Part 1: the stale-price-robust index

**Trade evidence (fixed from the counts above).** A security-month is *traded* when the month's
high and low are both printed and the high is above the low. Before 1890 a missing high/low and
from the 1890s an equal high and low both mean "no evidence of more than one price in the month".

**Filter (fixed now): both ends traded.** A pair (month t-1 to t) enters the robust index only if
both months are traded (a stale start price carries old moves into r_t as much as a stale end
price does). Rule used to choose, from counts only: both ends if it keeps at least 0.80 of the
unfiltered scored group-months and at least 15 groups with a segment, else end-only. Both ends
keeps 0.96 and 19 groups: both ends it is. End-only is a shown check.

**Everything else is p1-stocks-1's**, unchanged: equity class, groups, pair rules (A1-A3), income,
equal weights, 5 securities a month, segments (12 warm-up + at least 60 scored months,
1869-01..1926-12), the ladder threshold rule, scores, tests, controls, the AR1 / BB worlds and the
cluster-level test, with one change for both indices:

- **A4 fill without the next month's price (the lead's review note).** In a two-month fill the
  first month gets 0 and the second the whole two-month return (`p1stocks1.index_levels`,
  `first_zero=True`). The unfiltered index is rebuilt the same way ("base-A4z") so the two
  differ only by the filter.

**Statistics.**

1. Smoothness (description and the part-2 line): each segment's lag-1 acf of monthly log total
   returns (`p1bonds1.seg_stat`, p1-stocks-1's statistic): median, range, count above the noise
   line 1.645/sqrt(n-2). Per group, the acf on the group's scored months (all its segments;
   `insure1709.acf` handles gaps), and **Delta = median over groups present in both of (acf
   robust - acf base-A4z)** with a sign test over those groups. Also shown: the pooled index's
   lag-1 acf and annual volatility (robust and base-A4z), and the share of group months whose
   return is 0 exactly.
2. Crash insurance and timing on the robust index: p1-stocks-1's primary exactly (threshold d
   by the ladder rule on the robust index's own counts, insurance tests, G and G_cl against 1,000
   AR1 and 1,000 BB worlds, seeds 0 and 1, iid reference), and the same on base-A4z (1,000
   worlds, the control). Check: end-only filter (200 worlds). Pooled robust index as a single
   series (p1-stocks-1's check 9 rule), description.

**What "moves" means (fixed now).**

- *The autocorrelation moves down* if Delta <= -0.05 **and** the sign test over groups has
  p < 0.05 (more groups lose acf than gain it). Otherwise "does not move" (stale late prices are
  not what makes the pool smooth, or the filter does not catch them).
- *The timing gap moves* if the robust primary's verdict differs from base-A4z's verdict (the
  verdict table of p1-stocks-1's card). G_cl and p_null_cl are reported for both regardless.
  A move toward "timing" on the robust index would undercut the reading that stale prices only
  inflate the AR-preserving gap; a move away would say part of the gap came from stale prices.

**Smoothness line for part 2 (fixed now).** Part 2 runs only if the robust index's **median
segment lag-1 acf is at most +0.15**. Reason: monthly sector indices of liquid modern markets
show lag-1 autocorrelations around +0.05 to +0.15 (an assumption from the literature on industry
momentum, not measured here); above +0.15 the index is still smoother than a traded sector index
and own-vol's 36-month sigma would be sized on smoothed risk. If the line fails: **stop**, write
the record with part 1, no own-vol number is computed.

## Part 2 (only if the line is met): `own_vol_70` against `tsmom12`, #231's design

**Question.** On the robust P1 group indices, is own-vol's Sharpe higher than `tsmom12`'s? One
pre-specified hypothesis, one direction. Kill-only: a pass is not a pick.

**Units.** The robust (both-ends) group indices, one unit per group (a London sector, not a
country: stated, the 41's +0.022 is per market). Per group: its maximal runs of counted months in
1869-01..1926-12 are segments; a segment counts with at least 48 scored months
(`e4indep1.MIN_SCORED`, scored = returns - 12 - g); segments run separately and are concatenated
(`ownvolindep1.build`'s logic). Monthly simple total returns (price plus printed yield / 12, as
the index). **g = 0** (the late price is a point price near the month end).

**Rules (frozen code, unchanged).** `pooled2_core.run_monthly`: `tsmom12` (2 bps a side) and
`vt-own-70-x` (the `tsmom12` sleeve x min(1, k / sigma), sigma from the last 36 monthly sleeve
returns, k by rule X `solve_k` for a mean share of 0.70, 24 sigmas at the target before sizing,
5 bps on the traded notional at a reset). Same deviation from the live rule as #231 (monthly, not
52-week daily, sigma), stated, not tested.

**Statistic.** d = Sharpe(own-vol) - Sharpe(`tsmom12`) per group on its scored months (monthly,
sqrt 12, cash 0); **D = equal-weight mean of d over the groups**; SE by the joint circular block
bootstrap of calendar months (12-month blocks, 2,000 draws, seed 0), `pooled2_core.cells` /
`bootstrap` / `pooled`, as #231.

**Pre-registered rule (one-sided, as #231).** Confirmed: z >= 1.645. Contradicted: D + 1.645 SE <
+0.022 (the 41's size, #142). Otherwise not confirmed, not contradicted. Shown: whether the upper
bound is below +0.06 (#110).

**Shown cells (not deciding).** Per group d, Sharpe, max drawdown, volatility and mean share;
d > 0 count; without each section (Railways, Banks, Misc); sized months only (each segment's
first 60 + g scored months dropped); g = 1; cost 50 bps a side (sleeve); blocks 6 and 24;
1869-1897 vs 1898-1926; the end-only index; the unfiltered base-A4z index (the smooth one, to show
what staleness does to d); the pooled robust index as one series (d, own bootstrap SE); an
inverse-variance combination with the 41 (+0.022, SE 0.016; independent in time). Not combined
with #231's P4: its GB index is the same market and years.

**Power (computed after part 1 and before any own-vol return, from part 1's index returns
only).** Expected SE = 0.042 x sqrt(42.75 / Ybar) x sqrt((1 + (M - 1) c) / M): 0.042 = #231's
SE 0.021 x sqrt(4) as one market's SE at its mean 42.75 scored years (assumes P4's markets nearly
independent); Ybar = the groups' mean scored years, M = groups, c = the mean pairwise correlation
of the robust groups' monthly returns on common months (return correlation used for the
correlation of d: cautious). Power = Phi(D / SE - 1.645) at D +0.022 and +0.06; reported in the
record before the own-vol numbers, never changed after.

## Bar, rows and counts

No W gate, no new mechanism: own-vol and `tsmom12` are counted; this is an insurance check and a
replication on unspent data. `tries.md` (idea `p1-stale-ownvol-1`): part 1 a before-scoring
`note` row (robust index counts and acf, before any rule position), `insure-check` rows for the
robust primary, base-A4z, the end-only check and the pooled robust index; part 2 (if run) one
`variant` row for the deciding pool, `robustness` rows per group and rule and per check, as #231.
The project bar (`research/register/BAR.md`) is not approached by a one-sided 1.645 test;
BAR.md is not edited.
