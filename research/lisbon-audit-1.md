# lisbon-audit-1: pre-card coverage audit of the Lisbon full share list 1900-1973 for `lisbon-mom-1900` (verdict pending)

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

## Results

(Pending: computed after this section was pushed.)
