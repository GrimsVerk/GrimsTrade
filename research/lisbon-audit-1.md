# lisbon-audit-1: the Lisbon full share list 1900-1973 shows its exits (392 final; three in four of the momentum-relevant ones have a trade or quote in their last 8 weeks) but has too few tradeable lines: a median of 17 a month with a 12-1 signal and a next-month price; PARK for `lisbon-mom-1900`

Lane `lisbon-audit-1`, 2026-12-08 (UTC). Branch `lisbon-audit-1` (from `main` e1ba0e5a).
**Coverage and structure statistics only**: no return, no momentum number, no signal-sorted
statistic, no price row printed or recorded. No card, no gate, no tries row.

Source: CMVM (Comissao do Mercado de Valores Mobiliarios), "Indice da Bolsa de Lisboa desde
1900"; data by Jose Rodrigues da Costa, Maria Eugenia Mata and David Justino (*The Lisbon Stock
Exchange in the Twentieth Century*). Cite as: CMVM, Indice da Bolsa de Lisboa desde 1900 (data by
Costa, Mata and Justino). Free use with the source named, no commercial use (see `x1-fetch-1.md`,
`x1-structure-1.md`). Files hand-downloaded by the CoS browser agent; this lane works on byte
copies in its own scratch `<cache_root>/lisbon-audit-1/` (hashes checked against the manifest),
reads them with `xlrd` (values only, no macros) under `python -I`, and never runs anything from
them. No data file and no line-level derived table is committed.

## Pre-stated rules (written and pushed BEFORE any audit number was computed)

What was known when these were written: the structure counts of `x1-structure-1.md` (weekly
sessions; 41-151 share-line blocks a year; 19.9% of firm-weeks traded, 28.9% bid/ask only,
51.1% neither; 0-36 exits a year; no exit reason or delisting value recorded anywhere; the 1914
and 1974-1977 closures). No exit, stale-price, eligibility or link-check number below existed.

### Definitions

- **Share line**: one block (par, shares, trade, bid, ask, dividend columns) in a year sheet of
  the foundational base (`1900 a 1987.zip`), 1900-1974 sheets only. Name key: NFC-normalised,
  accents stripped, case-folded, non-alphanumerics to single spaces (as `x1structure1.firm_key`).
  Two blocks with the same key in one year sheet are kept apart (suffix by order) and counted.
- **Link (spelling variant)**: a key listed in year y and absent in y+1 is linked to a key absent
  in y and listed in y+1 by greedy one-to-one matching on `difflib` similarity >= 0.85
  (as `x1-structure-1`), with one guard added here: a pair whose par value (`V. Nom`, most common
  positive value in the year) is known on both sides and differs, other than by the 1911
  real-to-escudo factor of 1,000, is not linked. A chain of linked keys is one share line.
- **Firm**: share lines whose keys are equal after removing share-class words (bearer,
  registered, preference, ordinary and similar; the word list is fixed in the code after reading
  the block labels only, and printed in this record).
- **Exit**: a share line (or firm) listed in year y and not listed in y+1 (after links), for
  y = 1900..1972 (leaving the list in 1901..1973). **Final exit**: it never reappears in a later
  sheet to 1974 (same key, or similarity >= 0.85 to a later new key with the par guard). An exit
  that reappears later is a **gap**, counted apart. Lines last listed in 1973 and absent from the
  1974 sheet (four months, titled 109 firms) are **end-1973 leavers**, reported apart and not in
  the threshold denominators. Lines listed in the 1974 sheet end at the 1974 closure, outside the
  window (item 5).
- **Leaving date**: the last session of the line's last listed year (the list is annual; the data
  cannot date an exit more finely). **Usable last price**: a trade, bid or ask in the 8 weeks
  (56 days) up to the leaving date. Reported also: trade only; trade or bid; and the upper bound
  measured from the line's last session with any entry instead of the year end.
- **Month-end price** P(i, m): the traded price (`Cotacao` > 0, numeric) of line i at its last
  session with a trade in calendar month m; undefined if no trade in m. **Carried-forward month**:
  a listed line-month with no trade in m but a trade in an earlier month (its "month-end price" is
  an older trade carried forward). Also reported: the month's last session itself not a trade.
- **Liquidity filter and signal** (pre-stated for item 4): line i has a 12-1 signal at month-end t
  if P(t-12), P(t-1) and P(t) are all defined, it traded in at least 6 of the 13 calendar months
  t-12..t, and it is one linked share line over those months. **Next-month return available**:
  P(t+1) defined. Formation months t = 1901-01..1973-11 (holding months 1901-02..1973-12).
- **1914 closure** (4 Aug to 29 Sep 1914; rows with no price or quote): calendar months 1914-08 and
  1914-09 are removed from the month calendar, so for t = 1914-10 the month t-1 is 1914-07 and a
  13-month window spanning the closure covers 15 calendar months; the holding period from end-July
  to end-October 1914 counts as one step. Counts of affected signals reported.
- **1974 cut-off**: nothing from 1974 enters a signal or return; the last holding month is
  1973-12; the 1974 sheet is used only to tell end-1973 leavers from lines still listed.
- **Momentum-relevant exit**: a final exit whose line (any line of the firm, at firm level) had a
  signal (as above, without the next-month condition) in at least one month t within the 24
  calendar months before its leaving date.

### Thresholds (GO needs all of T1, T2, T4, T5, T6; any fail = PARK, as `german-mom-1871`)

| Rule | Measure | GO needs |
|---|---|---|
| T1 link quality | (a) 40 links drawn with seed 20261208, read by name by this lane: same share line? (b) links with par known on both sides: par equal (or the 1,000 factor) | (a) >= 36 of 40; (b) >= 90% |
| T2 usable last price at exit (the idea row's gate; stands in for german-audit-1 C5) | share of momentum-relevant final exits with a trade or quote in the 8 weeks before the leaving date, at line level and at firm level | >= 50% at both levels |
| T3 sticky trade prices (german-audit-1 E4 analogue) | share of signal line-months where P(t) = P(t-1) exactly | card constraint, not GO/PARK: above 20% the card must use a stricter freshness rule and say so |
| T4 next-month return | share of signal line-months with P(t+1) defined, 1901-02..1973-12 | >= 80% |
| T5 cross-section | lines with a signal and a next-month return, per holding month, 1901-02..1973-12 (1914-08 and 1914-09 removed) | median >= 20 (the low end of x1-structure-1's power assumption) and >= 9 (three per tercile) in >= 90% of months |
| T6 exits present (german-audit-1 B5 analogue; no external benchmark exists here) | final exits / listed line-years, per decade 1900s-1960s | >= 1.5% a year in every decade |

Reported, no threshold: exits by year and decade (line and firm level), all exits and exits of
lines that ever traded under the T2 rule and its variants, the last-trade-to-leaving gap
distribution, gaps (reappearances), end-1973 leavers; carried-forward and not-traded shares by
decade (item 3), also inside the signal set; signals per month by decade; within-year duplicate
keys; par jumps by the 1,000 factor (the 1911 change of unit from real to escudo: a card must
convert prices across it); "terminal dark" signal line-months (a signal at t, then no trade ever
again in the window) as a share of signal line-months.

**Why T2 and not german-audit-1's C5 as written.** C5 asks for a recorded exit outcome (merger
terms, liquidation, bankruptcy). This base records no outcome for any exit (known from
x1-structure-1), so read literally every exit is class 9 (100%, over C5's 50% stop). The idea
row's own pre-card gate (ideas.md, `lisbon-mom-1900`, written by x1-structure-1) replaced it with
the usable-last-price share, because the full list, unlike the German base, shows every listed
line each year, traded or not, so exits are visible. This lane keeps that gate and states the
cost: **even on GO, 100% of exits lack an outcome**, so a card must apply german-lit-1's I2
delisting range (base -30% from the last price, range 0% to -100%) to every final exit and report
the 0% and -100% bounds as co-headlines (C5's over-25% clause).

## In plain words

The question was whether the Lisbon list is clean enough to write a momentum card (buy last
year's winners, sell the losers, 1901-1973). Unlike the German database, it does show the firms
that disappear: 392 share lines leave the list for good, at 1.4-15% of lines a year, and most of
the ones a momentum book could have held were still trading or quoted in their last two months.
But the market is too thin. In a typical month only 17 share lines have a traded price at the
start and end of the 12-month look-back, at the formation date and in the next month; before
1920 it is 7-8, and in almost a fifth of all months fewer than 9 (three per third). A rule
that ranks 17 lines into thirds holds about 6 a side; the planning arithmetic of x1-structure-1
already gave this market only a 1-7% chance at the mechanism bar with 20-50 lines. The
pre-stated rule says PARK. No return or momentum number was computed.

## Verdict: PARK (pre-stated rules; T5 fails clearly, T6 narrowly; lead 2026-12-08: PARK accepted)

**Lead's call 2026-12-08: PARK accepted.** No stand-alone Lisbon card. Lisbon reopens only as one
market inside a pooled multi-era small-market momentum card (see [lit-small-mkts-1.md](lit-small-mkts-1.md)
and the `stockholm-hunt-1` lane), whose own power arithmetic counts these 17 lines a month.

| Rule | Result | Pass? |
|---|---|---|
| T1 link quality | (a) 40 of 40 sampled links read as the same share line (36 clear spelling or wording changes, 4 probable: a share-class or title tag added or dropped, items 5, 7, 9, 40 of the sample); (b) par equal in 111 of 117 similarity links with par on both sides (94.9%; no 1,000-factor pair) | passes |
| T2 usable last price | momentum-relevant final exits with a trade or quote in the last 8 weeks: line level 65 of 87 (74.7%), firm level 34 of 56 (60.7%) | passes |
| T3 sticky prices | P(t) = P(t-1) in 5.6% of signal line-months | under 20%: no card constraint |
| T4 next-month price | 91.2% of 16,682 signal line-months (by decade 87.7-94.5%) | passes |
| T5 cross-section | lines with a signal and a next-month price per holding month (873 months): **median 17**, at least 9 in **81.7%** of months, at least 20 in 37% | **fails** (needs median 20 and 90%) |
| T6 exits present | final exits / listed line-years: 1900s 10.0%, 1910s 14.5%, 1920s 10.1%, 1930s 5.9%, 1940s 2.1%, 1950s 3.7%, **1960s 1.4%** (19 of 1,352) | **fails** narrowly (needs 1.5% in every decade) |

T6's miss is marginal and is not read here as survivor bias (an interpretation, not tested: the
1960s were a growing market with few failures), and exits are visible in every decade (an internal yardstick only; no outside
count of Lisbon delistings was available to this lane). The decisive fail is T5. Post hoc
(after the pre-stated numbers were seen; no verdict change): a holding window 1920-1973 has at
least 9 lines in every month but still a median of 19 (at least 20 in 50% of months); keeping
only the endpoint trades (dropping the 6-of-13 rule) leaves the median at 17. The constraint is
the requirement of a trade at t-12, t-1, t and t+1, which any 12-1 test needs.

## Results by item

### 1. Share lines and links

- Blocks read 1900-1974: 674 distinct name keys; 43 blocks without a name label (1903-1954)
  hold no entry at all and were dropped (a dated method note: not foreseen in the rules). No key
  occurs twice in a year sheet. Five text cells in price columns (counted as missing).
- Year-to-year continuations by the same key: 6,025; similarity links: 144, of which the par
  guard removed 6 (par known and different on both sides), 138 kept. Result: **762 share lines**
  (a key can start a second line after a gap) in **538 firms** (firm key: share-class and tranche
  words removed: `cupao` coupon line, `portador` bearer, `privilegiadas` / `ordinarias`, `t` /
  `peq` title size, `novas` / `emissao` new issue, `c` / `s direito` with or without rights,
  `ant`, plus any token with a digit; trailing connectives dropped).
- T1(b) was measured on the 144 similarity links before the guard (after it, it is 100% by
  construction; dated note). No par jump by the 1,000 factor occurs along any line, so the 1911
  change of unit from real to escudo does not show in the par column; whether prices were
  restated across 1911 was not checked (a card would have to).
- Error modes seen in the sample: share-class tags appearing or vanishing between years
  (`portador`, `t 50`, `s dir`), which the link joins (right when the old label stops; wrong if
  a second class starts in the same year, which the one-to-one greedy match cannot tell apart).
  The par guard is weak for this: par is known on both sides in 117 of 144 links.

### 2. Exits (1901-1973)

| | Line level | Firm level |
|---|---|---|
| Final exits (leaving lists 1901-1973, never back) | 392 | 323 |
| of which momentum-relevant (a signal in the 24 months before leaving) | 87 | 56 |
| relevant: trade or quote in last 8 weeks (T2) | 65 (74.7%) | 34 (60.7%) |
| relevant: trade only / trade or bid | 60 (69.0%) / 65 (74.7%) | 33 (58.9%) / 34 (60.7%) |
| all final exits: trade or quote in last 8 weeks | 166 (42.3%) | 107 (33.1%) |
| exits of lines that ever traded: same | 144 of 270 (53.3%) | 92 of 225 (40.9%) |
| all final exits with any entry in their life (upper bound) | 382 (97.4%) | 315 (97.5%) |
| gaps (left, then a same or similar key returns later) | 223 | 68 |
| end-1973 leavers (absent from the 1974 sheet; not in T2) | 2 | 2 |

- Relevant line exits, days from the last trade to the leaving date: 0-56: 60, 57-182: 14,
  183-365: 12, over a year: 1 (last trade or quote: 66, 12, 9, 0).
- Final line exits by decade of the last listed year (relevant / relevant usable): 1900s 46 (4 /
  3), 1910s 85 (13 / 12), 1920s 113 (21 / 12), 1930s 52 (13 / 10), 1940s 17 (5 / 4), 1950s 37
  (16 / 16), 1960s 19 (7 / 5), 1970-1972 23 (8 / 3). Peaks: 23 lines in 1919, 23 in 1957, 22 in
  1970 (list revisions, not checked further).
- **Gaps are common**: 223 line exits come back later (150 under the exact same key): absent 1
  year 86, 2 years 30, 3 years 24, 4 years 16, 5 years 10, 6 or more 57. A line missing from a
  year's list is therefore not proof of an exit; the long gaps may be a new issuer under an old
  name. Of the 25 momentum-relevant gap exits, 23 had a trade or quote in their last 8 weeks.
- Comparison with german-audit-1: the German base was parked because failures were missing (B5:
  0% of the 1872 cohort ended within five years against a published 50%) and 73% of exits had
  no recorded outcome (C5, stop at 50%). Here exits are present (T6, 2-15% a year before 1960)
  and a usable last price exists for 75% of relevant line exits, but **no exit has a recorded
  outcome** (100% "class 9" read literally). Exits are not the reason for this PARK.

### 3. Stale prices (listed line-months, by decade)

| Decade | Line-months | Traded in the month | Priced lines carried forward (no trade this month) | Traded months whose last session is not a trade | Signal line-months: month-end session not a trade |
|---|---|---|---|---|---|
| 1900s | 5,508 | 31.6% | 53.6% | 48.0% | 43.1% |
| 1910s | 6,936 | 31.9% | 58.5% | 52.6% | 45.8% |
| 1920s | 13,452 | 35.6% | 56.6% | 44.0% | 32.8% |
| 1930s | 10,584 | 33.1% | 61.6% | 50.6% | 38.6% |
| 1940s | 9,588 | 40.5% | 55.7% | 41.1% | 30.9% |
| 1950s | 11,916 | 33.2% | 58.9% | 45.0% | 36.9% |
| 1960s | 16,224 | 28.3% | 61.7% | 43.9% | 36.0% |
| 1970-73 | 7,056 | 45.2% | 44.8% | 32.8% | 26.4% |

Two in three listed line-months have no trade; among lines that have traded before, 45-62% of
month-ends would carry an older trade forward. Even inside the signal set (traded in the month
by construction) the month's last session is not a trade in 26-46% of cases: the month-end
price is up to four weeks old, so a card would also need a rule for the within-month date.

### 4. Signals per month (pre-stated filter)

16,682 signal line-months over 873 holding months (1901-02..1973-12 without 1914-08/09).
Lines with a signal and a next-month price, median per holding month (minimum): 1900s 8 (0),
1910s 7 (2), 1920s 20 (9), 1930s 14 (9), 1940s 21 (9), 1950s 19 (9), 1960s 21 (13),
1970-73 38.5 (29). Median of signals without the next-month condition: 19.
"Terminal dark" signal line-months (no trade ever again after t): 0.48% of signal line-months.

### 5. The 1914 closure and the 1974 cut-off

- 1914: months 1914-08 and 1914-09 removed from the calendar as pre-stated; 58 signal
  line-months have a window spanning the closure; the end-July to end-October 1914 step is one
  holding period.
- 1974: no 1974 data enter any count; 145 share lines are still listed in the 1974 sheet and end
  at the 1974-1977 closure, outside the window; only 2 lines left the list between the 1973 and
  1974 sheets. A card ending 1973-12 would avoid the closure loss (83.89% in the source's first
  version), which a real holder in 1973 could not have avoided: the card would have to say so.

## What would change the verdict

More lines, not cleaner exits: a weekly (not monthly) design or a shorter look-back would raise
the count but is a different test from the idea's 12-1 rule, and a test pooled with other
markets' eras (the idea row's stated value) needs no Lisbon-only card. Re-open only as one
market inside a pooled multi-market momentum card whose own power arithmetic counts these
17 lines a month; not as a stand-alone card.

## Reproduce

- Code `research/lib/lisbonaudit1.py`, tests `tests/test_lisbonaudit1.py` (7 tests, synthetic
  sheets, offline). Run: `uv run python -I research/lib/lisbonaudit1.py audit 40` (the argument
  is the T1(a) count read from `link-sample.txt`; about 4 s, one process).
- Local only (never committed): `<cache_root>/lisbon-audit-1/` with `src/` (byte copy of the
  foundational zip; sha256 b619fa8b... matches the manifest), `unz/` (its 44 xls members),
  `audit.json` (all counts above) and `link-sample.txt` (the 40 name pairs). The originals in
  `manual-2026-12-08/x1/` are untouched. Nothing deleted.

## Follow-ups

- PARK for `lisbon-mom-1900` (lead 2026-12-08). The ideas row is marked accordingly. Reopens only
  inside a pooled multi-era small-market momentum card (lit-small-mkts-1, `stockholm-hunt-1`).
- WIDER (if a pooled multi-era momentum card is ever drafted): Lisbon 1920-1973 adds about 19
  lines a month; its exits need the I2 delisting range on 100% of them, and the 1911 price unit
  and within-month staleness need rules.
- Literature check for published cross-sectional work on these data: not done here; done since in
  [lit-small-mkts-1.md](lit-small-mkts-1.md) (none found before 1988; 1926-1973 the new part).

Counts unchanged: no mechanism, gate or bar change. No try logged.
