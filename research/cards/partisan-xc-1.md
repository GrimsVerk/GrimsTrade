# Card partisan-xc-1: is a country's stock market higher-returning while the left governs? 18 developed markets, 1976-2022

Lane `partisan-xc-1`, 2026-12-08 UTC, branch `partisan-xc-1` (from `main` 3f94d4dd). Written and
pushed **before any statistic of this test was computed or read**: no return, no dose-outcome
number, no control value. What was read before this card: the ParlGov cabinet table's field
names and country codes, and the dose-only counts in the table below (cabinets, dose changes,
switches; computed by `research/lib/partisanxc1.py dose`, which reads no return). The French
files' block headers were read (structure only; wide-25 had read their first and last months).
Gate label **PX1** (gate id: "W-new (lead assigns)"). Source: `research/ideas-triage-2.md`
(branch `ideas-triage-2`), rank 1, `partisan-xc`.

## The claim and its sign

- **Claim:** while a larger share of a country's cabinet seats belongs to left parties, that
  country's stock market earns higher dollar returns over the next 12 months than the other 17
  markets in the same months (month fixed effects) and than its own average (country fixed
  effects).
- **Predicted sign: b > 0.** Sources: Pastor and Veronesi (2020, *JPE* 128(11), "Political
  cycles and stock returns"): voters elect the left when risk aversion is high, so expected
  returns are high under the left; Santa-Clara and Valkanov (2003, *JF* 58(5)): US excess returns
  about 9 points a year higher under Democratic presidents, 1927-1998 `[memory]`.
- **Prior: low.** Outside the US the published evidence is mostly null (Bohl and Gottschalk 2006,
  *Int. Rev. Econ. Fin.*; Bialkowski, Gottschalk and Wisniewski 2007, on two dozen countries
  `[memory]`: no reliable left-right return gap). An IR near 0.1 is more plausible than 0.3.
  Guess before any number: P(kill-only pass) about 10%.

## Data (no new fetch was possible; cached files only)

- **ParlGov** (Döring and Manow; development version 4 Nov 2023, `view_cabinet.csv`, cached by
  wide-25 on 2026-11-25, sha256 bd39f733..., 1,783,351 bytes). Terms: the project's 2024
  Dataverse release is **CC0 1.0** (the CoS browser agent's copy of the Dataverse Terms tab,
  `manual-2026-12-08/parlgov/dataverse-terms.txt`); the CoS ruled ParlGov open (CC0). Only our
  statistics are committed; no ParlGov-derived list or file.
- **Fetch tonight: none.** robots.txt was requested once per host (generic UA, no contact):
  `www.parlgov.org` and `parlgov.org` closed the TLS handshake (no file; wide-25 saw a 404 in
  November); `dataverse.harvard.edu` answered HTTP 202 with an empty body and
  `x-amzn-waf-action: challenge`, a bot check, so it is **Tier 2: no lane access**. No real robots
  file exists to save; the attempt log is in the cache (`partisan-xc-1/2026-12-08/robots/`,
  sha256 manifest). **Browser item for the CoS:** the 2024 release's `view_cabinet` and
  `view_party` tables from the Dataverse dataset doi 10.7910/DVN/2VZ5ZC (two files). They are
  not needed for this card: the cached development version covers 1976-2022 fully.
- **Returns:** Ken French's international country files (`data-long-4/french/2026-11-24/`),
  value-weighted `Mkt`, monthly block 0 (US dollars, with dividends) and the without-dividend
  file's block 0 (for the dividend yield); block 1 (local currency) for a shown cell.
- No Yahoo, no P0-P19 file, no FRED-origin file.

## PX1 design

- **Countries (rule fixed before any return):** every country of French's international file
  that ParlGov covers: AUS AUT BEL CAN CHE DEU DNK ESP FIN FRA GBR IRL ITA JPN NLD NOR NZL SWE
  (18; Hong Kong, Singapore and Malaysia are not in ParlGov; the US is in neither file).
- **Party side:** a cabinet party is "left" if its ParlGov `left_right` (0 left .. 10 right) is
  **below 5**. These positions are ParlGov's fixed, time-invariant scores (means of expert
  surveys, the first from 1983), so they are coded later than the early cabinets: a small
  look-ahead, named here and tested in shown cell 9. No party family or later recoding is used.
- **Dose L(i, m):** the left share of the cabinet in office at the end of month m: seats of its
  left parties over seats of its parties with a position (seats = the party's seats in
  parliament, ParlGov `seats`). The cabinet in office is the one with the latest ParlGov start
  date in or before month m. **No look-ahead in time:** the start date and the party list are
  public on the start day; a cabinet whose positioned parties hold under half its seats, or
  with no seats (non-partisan caretakers), has no dose (its months drop; 8 such cabinets started
  in 1976-2022). Caretaker cabinets with parties keep their parties' share.
- **Outcome** y(i, m) = (1/12) x sum of French dollar `Mkt` (%) over m+1 .. m+12, in % a month.
- **Controls (own country, known at the end of m):** past 12-month dollar return (sum m-11..m),
  past 1-month return (m), trailing 12-month dividend yield (sum over m-11..m of with-dividend
  minus without-dividend return). F2: incumbents lose after crashes, so a left share that
  follows bad markets would predict rebounds; these controls take that out.
- **Fixed effects:** country and month (two-way, by alternating projections, FWL). Month
  effects absorb the US T-bill, the dollar and the world market; b is identified only from
  within-country changes of the left share relative to the other markets in the same months.
- **Gate rows:** dose months **1976-01 .. 2022-12** (ParlGov's development version may be
  incomplete after 2022; wide-25's cut), every variable present; Spain from its first ParlGov
  cabinet, 1977-07. About 10,000 country-months, 564 months.
- **Fit:** pooled OLS, Driscoll-Kraay t by month, **12 lags**. b in % a month per unit of L
  (an all-right to an all-left cabinet); x 12 printed in % a year.
- **Joint cross-country null (#284, shared phases):** 1,000 surrogates of L from
  `paneldksize1.shared_phase` (one random phase per frequency common to all 18 countries, rank-
  remapped to each country's own values, `demeaned=False`; the month effects remove period
  means anyway), on the grid of gate months x countries masked to the primary rows, seed
  **2612**; each draw refitted exactly like the true dose.
- **Earlier-dose calendars:** L(i, m - s), s = 25, 27, ..., 103 (40), controls at m, on the
  primary rows (the shifted dose comes from ParlGov's full history back to each country's first
  cabinet, so it exists on nearly every row; rows where it does not, Spain's first years, drop
  from that calendar only, counts printed). Backward shifts are not used (fed-text-1's lesson).
- **Rule (b): out of scope.** It is defined for single-series gates, and its helper says a panel
  gate must not call it; here the month effects remove any common 2009 step of dose or outcome
  by construction, which is what rule (b) guards against. Printed: nothing; stated here.

## Pass (all; kill-only)

1. b > 0;
2. DK t >= 2;
3. rank of t <= 2 of 41 among the earlier-dose calendars (most positive = 1);
4. #284: t above the shared-phase null's 95% quantile and |t| above its 95% |t| quantile.

**PX1 pass:** "kill-only pass: markets earned more while the left held more cabinet seats, 18
markets 1976-2023, net of month and country effects and past returns"; no pick (the smallest
attainable calendar p, 1/41, and the smallest joint-null p, 1/1,001, are both far above the bar
0.10 / 141 = 0.00071). A pass gets a replication card (another era, e.g. ParlGov cabinets
1919-1975 against an annual long-run panel) before anything else. **PX1 fail (any condition
missed):** dead; no re-run on another horizon, threshold, weighting, country set or controls.

## Shown cells (fixed here; never gating)

1. No controls (both fixed effects kept).
2. Local-currency returns (block 1), same design.
3. Continuous dose: seat-weighted mean of (10 - left_right) / 10 (Pastor-Veronesi's "left"
   as a position, not a side).
4. Prime minister's party left (1/0) as the dose (the closest analogue of the US president's
   party).
5. k = 1 (DK 1 lag), 6 (6), 24 (24).
6. Halves: dose months 1976-1999 and 2000-2022.
7. Each country alone (NW t, 12 lags, constant, no controls), the count with b > 0; Canada has
   no variation (no left party in cabinet in 1976-2022) and is reported as such.
8. Month effects only (no country effects): permanent cross-country differences enter.
9. Dose months from 1983-01 only (the years after the first expert survey behind the positions).
10. Without 2008-01 .. 2009-12.

## Effective N (counted on the dose before any return)

Regimes are long. In 1976-2022 the 18 countries started 422 cabinets, but the left share
changed only **192 times**, and the side holding most cabinet seats switched only **83 times**
(the prime minister's side 82 times). Per country (majority-side switches): AUS 5, AUT 3, BEL 5,
CAN 0, CHE 3, DEU 4, DNK 6, ESP 5, FIN 8, FRA 8, GBR 3, IRL 0, ITA 6, JPN 0, NLD 5, NOR 10, NZL 5,
SWE 7. Canada never changes (its governing parties all score 5 or more), Ireland and Japan never
reach a left majority (their dose moves only with junior partners). So the honest effective N is
**about 80-100 regime changes, not 120** (triage's assumption); the 10,000 country-months
overstate it a hundredfold. Month effects remove the common market, so the remaining outcome
noise is close to independent across countries (participation ratio printed in the dry run).
At IR 0.3 per regime-change unit this is below the triage's 44% power; at the plausible IR 0.1
the gate has little chance of a pass even if the effect is real. A fail mostly says "no large
partisan premium outside the US", which is already the literature's reading.

## Limits named in advance

- Positions are time-invariant and partly later-coded (above); the 0-10 threshold at 5 puts a
  few centrist parties (e.g. Canada's governing parties) on the right; shown cell 3 avoids the
  threshold.
- Development version, not the 2024 release (the release is a Tier-2 browser item).
- France's semi-presidential system: the cabinet, not the president, is the unit (cohabitation
  years count by the cabinet).
- The US, where the published effect lives, is not in the panel (no ParlGov coverage).
- 12-month overlapping outcomes: the DK t is likely oversized; the joint-null percentile is the
  evidence.

## Counting

**Proposed: new mechanism (partisan risk-aversion premium: the party in power as a marker of
the market's risk aversion and so of expected returns).** Reason: no earlier gate tested the
party in power. The nearest gates test a different channel: W27 (and W75, W111 under it) a
policy-uncertainty premium from legislative or regulatory activity or uncertainty news; W41 and
W41n a political-uncertainty premium after mid-term cabinet changes (events, not the side in
power). By the lead's counting rule (same channel "party in power -> risk premium" counts under
the earlier gate) none qualifies, so PX1 is new. If the lead reads Pastor-Veronesi's political
models as one family, W27's mechanism is the alternative. One `note` row in `research/tries.md`
for the gate run. Counts as briefed: 141 mechanisms, bar 0.10 / 141 = 0.00071 (ideas-triage-2:
144 and 0.000694 after W115-W116). No count section is added; one gate row "W-new (lead
assigns)".
