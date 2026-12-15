# Card cabinet-uk-long-1: UK share excess return over the six months after a change of Prime Minister outside a general election, 1721-1920 and 1960-1975 (re-test of `cabinet-collapse`, W41; step 1)

Lane `cabinet-uk-long-1` (DEEPER, lead 4), 2026-12-15 (UTC). Branch `cabinet-uk-long-1` from
`main` ae08b6db, PR #607. **Written and pushed before any number of this test is computed and
before the event list is fetched.** Step 1 only: this card, the event dates (dose only) and
dose-only power by simulation (`research/lib/powercalib1.design_power` through
`research/lib/shortrateuklong1.guard_power`), synthetic outcomes only. **No share return, no short
rate and no statistic involving the outcome is read or computed at step 1; the Bank of England
workbook is not opened** (not even its share or rate columns; the outcome's calendar coverage is
taken from earlier records, below). Step 2 runs only after the lead's go.

Known before the card: `longdata-hunt-1` (#596, rank 2: analytic power 0.89 / 0.84 at pooled IR
0.30 on 216 years, z / c 3.40; 0.48 / 0.41 from 1826; the lead's W41n ruling); W41's card and
record (`cards/wide-25.md`, `wide-25.md`: b > 0 predicted, t -1.74, rank 41 of 41, dead); W41n's
(`cards/w41-neg-1.md`, `w41-neg-1.md`: b < 0 predicted, t -1.27, dead); `power-floor-1`'s R1 lower
readings at pooled IR 0.30 (W41 10.5%, W41n 2.7%); the step-1 records of `short-rate-uk-long-1`
(#586) and `drought-uk-long-1` (#604, open); `insure-1709-1`'s autocorrelation table for the share
index; the robots files of en.wikipedia.org and foundation.wikimedia.org and the Wikimedia Terms of
Use (read 2026-12-15, quoted below). No list of ministries or elections has been fetched or
tabulated by this lane; the historical cases named below are from memory, as illustrations of the
rule, not a list.

## Counting

A **re-test of `cabinet-collapse`** (W41's mechanism; W41n is counted under it) under the re-test
rule (DECISIONS 2026-12-09, as amended by R1): +1 gate in N whatever it finds if step 2 runs, no
new mechanism; a pass is only a kill-only pass and needs its own replication on untouched data
(the lead names it). No gate id is reserved; step 2 needs one from the lead. Counts on `main` at
the branch point (ae08b6db, `ledgerconsistency1.py`): **150 mechanisms, 30 tested, 132 gates, ten
kill-only passes; bar p < 0.10 / 150 = 0.000667, one-sided z 3.209.** Step 2 uses the bar on
`main` on the day it runs.

## Claim and sign (W41's)

A change of government between general elections raises uncertainty about policy and about the
new ministry's life; Pastor and Veronesi (JF 2012; JFE 2013 `[memory]`) price political
uncertainty, so prices fall as it rises and holders earn a premium afterwards. **Predicted: UK
share excess returns over the short rate are HIGHER over the six months after such a change, b >
0, one-sided** (W41's sign; W41n's opposite sign was tested and died, and is not this card's).
Prior that a real effect of pooled IR 0.30 exists here: low (under 10%); W41 failed with the wrong
sign on 18 markets 1976-2022.

## The event rule (fixed here; not tuned)

**Unit.** A change of **Prime Minister** (the head of the ministry: the First Lord of the Treasury
before the office had its modern name), dated by the new head's appointment (kissing hands) as
the source gives it. Changes of party composition under the same head (e.g. a coalition formed
under a sitting Prime Minister) are not events: before about 1830 party composition is not
defined consistently, and the head is the one unit the sources date the same way over 1718-1975.
Two changes in one month give one event month (W41's binary monthly dose). A head who leaves and
returns within one month with no other head appointed (no entry in the list) is no change.

**Outside a general election.** W41's rule (ParlGov, after Woldendorp, Keman and Budge, *Party
Government in 48 Democracies*, 2000 `[memory]`) counts a new cabinet that starts in the same
parliament as its predecessor (no election in between). Its UK analogue would count almost every
change of Prime Minister, because the outgoing head is always in office up to the change; it does
not separate a ministry turned out by the voters from one that fell between elections. The
political-history rule used instead is the constitutional practice for a ministry beaten at the
polls (Jennings, *Cabinet Government*, 3rd ed. 1959, chapter on the resignation of governments;
Anson, *The Law and Custom of the Constitution*, vol. II `[memory]`): before 1868 such a ministry
met the new parliament and resigned on defeat at its opening (on the Address or a first confidence
division; the textbook cases are 1835, 1841 and 1859 `[memory]`); from Disraeli in 1868 it resigned
before the new parliament met `[memory]`. Before 1832 ministries were made and unmade by the Crown
and Parliament between elections, and elections usually followed a change rather than caused it
(Namier 1929; O'Gorman, *Voters, Patrons, and Parties*, 1989; Cox, *The Efficient Secret*, 1987
`[memory]`): the same rule then marks almost every change as outside an election, which is the
point the brief raised, settled by the era's own practice rather than by a separate pre-1832 rule.

Operational form, one rule for every year:

1. A change of Prime Minister is **at a general election (not an event)** if the new head's
   appointment date lies **on or after the first polling day of a general election and no later
   than 90 days after the parliament it elected first met** (90 days: the opening votes of a
   first session; fixed here, never varied), **unless the outgoing head died in office** (a
   death is a non-electoral termination in the cabinet-termination literature: Damgaard, in
   Strom, Muller and Bergman, *Cabinets and Coalition Bargaining*, 2008 `[memory]`).
2. **Every other change of Prime Minister is an event** (outside a general election), whether
   or not the new ministry then called an election (as in 1784 or 1807 `[memory]`).
3. A general election = a general election to the House of Commons of England (to 1707), Great
   Britain (1707-1800) or the United Kingdom (from 1801), with its first polling day and the date
   the new parliament first met as the source gives them. The first Parliament of the United
   Kingdom (1801) was not elected and opens no window.

**Event month m** = the calendar month of the appointment. D(m) = 1 if m holds at least one event,
else 0. The appointment was public on the day.

## Event list source (robots and terms read before any fetch)

- English Wikipedia article pages (text under **CC BY-SA 4.0**; cited by title and revision id in
  the record; only dates, which are historical facts, are used; no table is republished beyond the
  event dates the record needs): "List of prime ministers of the United Kingdom" (heads and
  appointment dates from 1721); "First Lord of the Treasury" (heads before 1721, for the
  earlier-dose placebo calendars and the first rows); "List of parliaments of Great Britain" and
  "List of parliaments of the United Kingdom" (general elections and the date each parliament
  first met); "List of United Kingdom general elections" if a polling date is missing there. At
  most five article pages, one request each, at least five seconds apart, a plain research
  User-Agent naming the project's public repository; saved with sha256 under
  `<cache_root>/cabinet-uk-long-1/wikipedia/<date>/` (never committed).
- `en.wikipedia.org/robots.txt` (read 2026-12-15, a real robots file, 28,275 bytes, sha256
  `48b98d80...cbd678f`): no AI or Claude agent is named; `User-agent: *` disallows `/w/`, `/api/`,
  `/trap/` and `/wiki/Special:` pages, and says "Friendly, low-speed bots are welcome viewing
  article pages, but not dynamically-generated pages please." Article pages (`/wiki/<Title>`) are
  allowed. `foundation.wikimedia.org/robots.txt` (sha256 `81ee0e10...2757a4`): the same
  `User-agent: *` block; the Terms page is an article page.
- Wikimedia Foundation Terms of Use (`foundation.wikimedia.org/wiki/Policy:Terms_of_Use`, read
  2026-12-15, sha256 `1b4b2344...d8902`): text is licensed "under: Creative Commons
  Attribution-ShareAlike 4.0 International License ("CC BY-SA 4.0")"; forbidden: "Engaging in
  automated uses of the Project Websites that are abusive or disruptive of the services, violate
  acceptable usage policies where available, or have not been approved by the Wikimedia
  community" and "placing an undue burden on an API, Project Website or the networks or servers".
  Five article-page requests at a low rate, which robots welcomes, are neither. Open in our sense.
- If a page cannot be fetched, or a date needed by the rule is missing or ambiguous on it, the
  record says so and states how it was resolved before any power number; no other host is used
  without reading its robots and terms first.

## Horizon, outcome, position (step 2's statistic; fixed now)

- **Horizon: six months, skipping the month after the event**: the position is held in months
  m+2 .. m+7 (W41 held m+1 .. m+6; the skip is the staleness adjustment, below).
- **Outcome (step 2 only):** y(t) = the Bank of England millennium workbook's monthly spliced
  share price index's simple return of month t (price only) minus R(t-1)/12, in % a month, with
  R the as-known prime short-term paper rate built exactly as `cards/short-rate-uk-long-1.md`
  rules 1-3 build it (end-quarter and April-only observations carried; no usury drop, since the
  rate enters only as the bill return subtracted).
- **Position (the tradable portfolio R1's IR is about, non-overlapping monthly form):** P(t) =
  the number of event months among t-7 .. t-2 (0 to 6), demeaned over the rows (the intercept).
- **Statistic:** OLS y(t) = a + b P(t) + c1 + c12 + e, with c1 = the share log return of month
  t-1 and c12 = the share log return over t-12 .. t-1 (governments fall after bad markets: F2
  passes only with controls, as on W41's card); **Newey-West t, Bartlett, 12 lags** (overlapping
  six-month positions and a stale index). Predicted **b > 0**, one-sided.
- **Rows (untouched leg): outcome months 1721-01 .. 1920-12 and 1960-01 .. 1975-12** (the lead's
  ruling: W41 used 1976-2022, W41n 1921-1959). 2,592 months if the dose is defined for all of
  them (dose months back to 1720-06 come from the First Lord list). Disclosure: W41's controls
  reached back to 1975-02 and W41n's to 1918 (own past returns); those years stay in the leg as
  ruled; a shown cell drops them (outcome months to 1917-12 and 1960-01 .. 1975-01).
- **Coverage (from records, not the file):** the share index is monthly from 1709-04 (Neal's three
  shares to 1811-02, Gayer-Rostow-Schwartz 63 companies 1811-03 .. 1825-03, Acheson et al. 681
  companies from 1825-04, spliced indices later; `insure-1709-1`), the short rate from 1718
  (`short-rate-uk-long-1`), both past 1975. Step 1 assumes every outcome month 1721-1975 is
  present; months the step-2 build finds missing (for instance in the 1914 exchange closure)
  leave the gate and are counted.

## The stale three-share index, 1721-1825 (decision before simulation): INCLUDED, adjusted

The share index is stale-suspect in all three source periods (lag-1 autocorrelation of monthly
log returns: Neal +0.25, Gayer-Rostow-Schwartz +0.50 with lag-2 +0.26, Acheson et al. +0.23;
`insure-1709-1`). Dropping 1721-1825 leaves 111 years (analytic 0.48 / 0.41): almost surely a stop.
The card **includes** it, with these adjustments fixed now:

1. **Skip month:** the position starts two months after the event month (m+2), so a reaction
   that a stale index shows a month late stays out of the holding window (applied to every era,
   since every era is stale-suspect; a late reaction would bias against b > 0 in any case).
2. **Inference:** Newey-West with 12 lags (the autocorrelation of a stale index is in lags 1-2).
3. **Power:** a fourth noise cell, **stale**, in which the outcome noise of rows before 1825-04 is
   a unit-variance AR(1) with monthly coefficient 0.50 (lag-1 0.50, lag-2 0.25: the worst
   measured period, Gayer-Rostow-Schwartz; Neal's +0.25 is milder) and the noise of later rows is
   independent Gaussian. The guard counts this cell.
4. **Shown at step 2 (never deciding):** outcome months from 1825-04 (Acheson on, 111 years);
   Neal's years alone (to 1811-02); no skip (W41's m+1 .. m+6).

## Placebos and nulls (step 2; fixed now)

- **Earlier-dose calendars:** D(m - k), k = 25, 27, ..., 103 (40, W41's), same rows, controls at
  t; rows where the shifted dose is undefined (before the First Lord list's first date used) drop
  from that calendar only. Rank of the true t, most positive = 1.
- **Random-month surrogates (shown):** 40 calendars with the event months moved to months drawn
  uniformly without replacement from the dose months, seed 2721; rank of the true t.
- **Real null at the bar:** 100,000 stationary block-bootstrap resamples (mean block 12 months)
  of the rows' (y, c1, c12) jointly, the position fixed; c_real = the (1 - 0.10 / N) quantile of
  the resampled t (N on `main` at step 2).
- R1 (b): **c* = max(c_real, c_synth)**, c_synth = this card's step-1 simulated null critical
  value of the Gaussian cell (never below z).

### Step-2 decision rule

- **Kill-only pass (all):** b > 0; t >= 2; rank <= 2 of 41 among the earlier-dose calendars.
- **Bar reading beside the verdict:** t >= c*.
- **Fail (any kill-only condition missed): dead**; no re-run on another window, horizon, skip,
  event rule, control set or index.

## Power (step 1; dose only)

- R1: pooled per-year IR of the implied position (one series), **two readings** simulated with
  `shortrateuklong1.guard_power` (ppy 12, Newey-West 12 lags, constant only; c1 and c12 involve the
  outcome and are not modelled): (i) mean t shift / sqrt(years); (ii) the direct annualised
  Sharpe of the implied position. Plant scaled so each reading equals 0.15 / 0.30 / 0.50.
- **Noise cells:** Gaussian; Student-t(4); slow20 (a fifth of the variance in a slow AR(1) with
  annual autocorrelation 0.5, as #586 and #604); stale (above). 2,000 planted draws per IR;
  **100,000 null draws per guard cell** for the design's own critical value at 0.10 / 150 (never
  below z). At most 3 processes. Seeds fixed in code.
- **Guard figure = the LOWEST power at pooled IR 0.30 over the four cells and both readings, on
  the untouched leg, against each cell's own simulated null critical value.** (R1's c is the
  larger of the real null and the synthetic one; the real null needs the outcome, so step 1 uses
  the synthetic one; a wider real null at step 2 can only lower power.)
- **Shown beside it (never deciding; 20,000 null draws, Gaussian cell):** outcome months from
  1825-04 (stale years dropped); the strict leg (above); the analytic Phi(0.30 sqrt(years) - c);
  the dose's counts (events, event months, rows with P > 0) by era.
- **Earlier best** on the same yardstick: `power-floor-1`'s R1 lower readings at pooled IR 0.30,
  W41 10.5% and W41n 2.7%; twice the best is 21.0%.

## Step-1 stop rule

**STOP at step 1 if the guard figure (simulated lower reading at pooled IR 0.30) is below 0.70**,
or below twice the earlier best (21.0%). No outcome is read either way at step 1. If the guard
figure is at least 0.70, the record says GO and the lane stops there: the lead decides whether
step 2 runs and reserves the gate id.

## Risks and limits (fixed before numbers)

- **Few events** (roughly 40-50 in the leg by the lead's estimate): the null t of a sparse
  binary position may have fatter tails than the Gaussian; the own critical value per cell
  measures that.
- The rule's 90-day window and the death exception are judgment calls fixed here; a change that
  lies near the window's edge is listed in the record with its dates, and nothing is re-classified
  after the power is seen.
- The early index is three stocks (two of them trading companies with government ties); its
  noise and the era's war finance may swamp a political premium; the stale cell models only the
  autocorrelation, not era-specific volatility (synthetic outcomes are unit-scale).
- The short rate before 1825 is East India bond yields (quarter-end), not bills.
- Pre-1832 "ministries" were looser than modern cabinets; a change of head is the closest
  consistent unit.
- Literature marked `[memory]` was not re-read in full text for this card.
- My guess before any number: an event position is less persistent than #586's or #604's doses,
  so the direct-Sharpe reading should stay near the mean-t one in the slow cell; the Gaussian
  figure near the analytic 0.80-0.85; the stale cell a few points lower; the sparse dose may
  widen the null. GO and STOP both plausible; STOP a little likelier.

## Amendment A (2026-12-15, after the five list pages were fetched; before any dose statistic or power number)

The five pages were fetched once each (robots and terms as above; revision ids and sha256 in the
record). Read for this amendment: the Prime Minister list's appointment dates, the First Lord
list before 1721, the parliament lists' election years, and the general-election list's UK
polling dates from 1802. **They do not give the date each parliament first met, nor polling days
before 1802**, which rule 1 needs. Fixed now, before any count or power figure:

1. **Which changes need the dates.** A change can lie in a rule-1 window only if its appointment
   falls in the calendar year of a general election's first polling day or the year after (every
   parliament in the span first met within months of its election). For those changes rule 1 is
   decided as follows, in this order: (a) an appointment before the first polling day is an event
   (no window yet); (b) an appointment no later than 90 days after the first polling day is inside
   the window whatever the meeting date (a parliament cannot meet before its election starts);
   (c) otherwise the date the parliament first met is read from that parliament's own article on
   English Wikipedia ("<n>th Parliament of Great Britain" / "of the United Kingdom", same robots
   and terms, one request each, at least five seconds apart, saved with sha256); if that article
   gives no such date, the year's general-election article is read instead (one page). A death in
   office (rule 1's exception) is decided from the Prime Minister and First Lord lists (left office
   on the date of death, as the list's notes or the outgoing head's lifespan show).
2. **Dose span.** The main rows (outcome months from 1721-01) need dose months from 1720-06; the
   First Lord list gives Sunderland in office 1718-03-21 .. 1721-04-03, so those months carry no
   event. For the earlier-dose placebo calendars, D is defined from **1716-01** (the First Lord
   list; no general election between 1716 and 1721, so no date is needed); calendar rows whose
   shifted dose falls before 1716-01 drop from that calendar only. Dose months 1951-1959 (for the
   1960-1975 rows' calendars) use the Prime Minister list and the general-election list's polling
   dates.
3. **Unit check.** The First Lord list has two short interruptions that the Prime Minister list
   does not (1746: two days; 1757: four days). By the card's unit (the Prime Minister list from
   1721) neither is a change.

## Outcome of step 1 (2026-12-15; no outcome read)

Guard figure **46.8%** (slow20 cell, direct-Sharpe reading; untouched leg, own critical value from
100,000 null draws): below 0.70, so by the stop rule **the lane stops at step 1**. No gate ran,
no gate id was used, counts unchanged. Record: `research/cabinet-uk-long-1.md`. One note on
amendment A's fallback: the 19th Parliament's article redirected to the 1865 election article,
which has no meeting date; the "List of MPs elected in the 1865 United Kingdom general election"
page (that parliament's own infobox) gave it (1 February 1866). It decides one change (1866-06-28,
an event either way unless the parliament had first met after 1866-03-30).
