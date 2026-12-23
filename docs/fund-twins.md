# Skill or luck for every fund, and its cheaper near-copy

A separate module (`src/fundtwins/`). It never trades and the daily runner never imports it.
General information for the public, never personal advice.

## Rules fixed before any filing was read (2026-12-22)

**Sources.** Only sources whose terms and robots.txt allow programs, and whose results may be
published. Yahoo is out. Core: the US filings site: "Information
presented on sec.gov is considered public information and may be copied or further distributed by
users of the web site without the SEC's permission" (privacy page, read 2026-12-22; its robots.txt
allows the data folders). One
request at a time, about one a second, a generic client name with no personal detail; a refusal
stops the run and goes to the owner.

**Cut-off.** 2025-06-30. Twins and verdicts use only months, holdings and prospectuses dated up to
then. The next twelve months (2025-07 to 2026-06) are written straight to a sealed folder by the
download script and are scored once by somebody else.

**Near-copy** (`match.Rule`): the copy can be bought by anyone on an exchange, has at least $100
million, costs at least 0.02% a year less, is the same kind of asset, and
- shares: follows the same index and shares 80% of holdings, or shares 90% whatever the index; no
  country's weight may differ by more than 2 points (the Canada rule);
- bonds: follows the same index, or shares 90% of holdings;
- gold, silver, coins: holds the same thing;
- none of the words that change a fund (hedged, ESG, equal weight, growth, value, end date, one
  state, options, leverage and so on) may stand on one side only, unless the index is the same;
- then, only as a check, 36 months of returns: wobble at most 1.0% a year (1.5% for one index),
  moves 0.97 to 1.03 for 1, and at most 0.30% a year of unexplained drift after adding both fees
  back (for one index, or two standard errors if that is larger).
The cheapest passing fund is named.

**Luck test** (`luck.py`): yardstick is a mix of cheap index funds that anyone could have bought,
not a paper index. The edge is after the fund's fees. Verdicts at 5% family-wise error over every
fund tested (Romano-Wolf stepdown, months redrawn together), and the looser 10% false-discovery
list is reported beside it. Everything else is "cannot tell".

**Overpayment**: fee gap times the fund's assets at the cut-off. Filings give assets per fund, not
per share class, so a fund with several classes is counted at its cheapest class: a lower bound.

## Changes after seeing data

Every later change is listed here with its effect.

1. Before any return, holding or fee was looked at (only file headers): the shelf of 49 yardstick
   funds was written down (`site.SHELF`), at most four per fund, chosen on ups and downs only, with
   a penalty for the length of the shelf. Gold, silver and coin trusts report values per quarter,
   so they are confirmed on quarters, at least four of them, instead of 36 months: holding the same
   metal is certain without returns.
2. Before any verdict was computed: funds without five years of monthly filings (they start in
   2019-07) are judged on calendar-year returns from prospectuses (2001 on), against a shelf of 16
   older cheap funds, at most three each, with plain errors and a Student t. The 5% room for one
   false alarm is split: 2.5% for the monthly family, 2.5% (Holm) for the yearly one.
3. Before any pair was formed: reading index names on real prospectuses led to better name rules,
   and words such as hedged, ESG or a fixed end date now rule a copy out even when both funds name
   the same index.
4. After the first run (its verdicts were 6 skill, 247 worse; 240 funds with a copy): only 15 of
   the 49 yardsticks had been used, because funds enter the monthly filings over the first two
   months. The window now starts 2019-09, when all are there. Second run: 5 skill, 249 worse.
5. Reading the second run's most extreme verdicts by hand: some fund houses report every month of
   a class after taking off its whole entry charge (up to 5.75% a month), in about 700 classes, so
   those funds seemed to lose 40 to 65% a year. Classes of one fund own the same portfolio, so a
   class that strays gets the clean class's months less the difference in fee. Every fund's months
   are now also checked against the calendar years in its own prospectus, and set aside when the
   two disagree by more than half a point.
6. All five "skill" verdicts were private credit funds priced by their own managers and cash pools
   that are not sold to the public. Judged now: funds with a public prospectus. Closed-end and
   interval funds are listed, not judged. Money market funds are left out: no skill question.
7. The overpaid total leaves out funds held through insurance contracts, plans or other funds,
   whose owners cannot simply switch; their pairs are shown and scored all the same.

8. The third run (1 skill, 11 worse, 109 funds overpaying $2.0 billion) named no copy for IWM, IWD,
   IWB or SPY to VOO, so the reasons were read pair by pair. Faults found, all repaired:
   - amended filings from after the cut-off hid the holdings of 779 living funds;
   - filers put one company in different countries (run from, or registered in), which set off the
     Canada rule between two funds on the same index: the commonest choice is now used for all;
   - Treasury bills counted as cash, so bill funds seemed empty;
   - "term Treasury" was read as a fixed end date.
9. Of the funds whose months disagreed with their prospectus, about 370 classes list the three
   months of each filing backwards and about 240 write fractions for percents. Both are put right
   where the fund's own yardsticks or calendar years show it. Order does not change an edge.
10. The one "skill" verdict left was a cash pool. Savings-like funds are now found by how they move
    (less than 0.12 points a month around Treasury bills), not only by name, and funds that
    multiply or reverse daily moves are not judged.
11. Added a rival for the sealed check: the cheapest exchange-traded fund of the same group, where
    the group is the one yardstick a fund moves with most. It is scored on the same funds.

12. The fourth run (no skill, 4 worse, 131 funds overpaying $2.2 billion) was read pair by pair.
    IWM and VTWO both follow the Russell 2000 but failed the 2-point country rule: one reported its
    holdings after the yearly June reshuffle, the other before. Two funds on one index may now
    differ by 5 points. Insurance portfolios that filed made-up codes for tickers are now counted
    as captive. Coin trusts get no copy: they value their coins at different hours, some on a
    Sunday, so quarterly values cannot confirm one. One of them also gave 10% of its coins to a new
    trust in 2024. This leaves out funds that very likely do overpay.

13. Checking against the funds' own prospectus pages showed that the filing data rounds fees to
    0.01%. Finer fees were read for every fund in a pair (five differ, one pair falls under the
    smallest gap). Calendar years filed as exactly zero, for years before a fund existed, are now
    skipped.

14. Of 203 randomly drawn funds, one (a target-date fund for 2070) had returns from before its
    start: in filings that cover many funds, a number's own label can name another fund than the
    column beside it. The label is now used; where both could be checked it was right 14,658
    times and the column 656 times.

The sealed year is scored once, by the holder of the sealed folder, with
`python -m fundtwins.sealed --data DIR --sealed DIR`. Its rule is at the top of that file.

## Frozen for the sealed year (2026-12-23)

Practice results, filings up to 2025-06-30. The rules above were changed fourteen times, most of
them after seeing results, so nothing below is a test.

- 14,108 funds rated, 5,209 of them closed: no skill, 4 worse than bad luck explains, 2,054 index
  funds, the rest cannot tell. The looser list (one in ten false) has 44 better and 232 worse.
- 116 funds have a cheaper near-copy: $2.25 billion a year on $2.5 trillion. Ten funds are 72% of it.
- Over the last three years 98 of the 116 copies returned more. 18 did not, despite lower fees.
- The sealed rule, tried on July 2024 to June 2025: our copies pass 115 of 116, the rival (cheapest
  fund of the same group) 67 of 110. Our rule had already used those months, the rival's had not.
- Against the funds' own prospectus pages, 202 funds drawn: 152 documents could be read by program.
  Fees agree for 146 of 150, 1-year and 5-year returns for 126 of 137.

Files the sealed check uses, first 16 characters of SHA-256: pairs `c53c399f7244e91b`, rivals
`6022f8ad1515d462`, funds with months listed backwards `e59bc2dd73c33c7c`.

## The sealed year, scored once (2026-12-23, July 2025 to June 2026)

Run once by the holder of the sealed folder on commit 9e4584c3, with all three fingerprints equal.

| Counted pairs | Our rule | Cheapest of the group |
|---|---|---|
| Scored | 73 of 116 | 84 of 110 |
| Held up | 67 | 46 |
| Failed | 6 (8.2%) | 38 (45%) |
| Verdict, at most 10% may fail | **pass** | fail |

The two columns do not hold the same funds. Over every share class 397 of 419 held up and 167 could
not be scored.

**43 of the 116 pairs are not scored**, QQQ to QQQM among them. For most, June 2026 is not in the
public files yet for one of the two funds. So the pass is not the last word: 6 or more failures
among those 43 would turn it into a fail.

Money: $1.52 billion a year belongs to copies that held up, $0.71 billion still waits, $0.02 billion
belongs to copies that failed.

Failed: DFUS to BBUS (returned 1.44 points less), VOTE to BBUS (0.55 less), SNXFX to BBUS (0.52
less), QQEW to QQQE (wobble 7.8%), VTSIX to SPSM and IGF to GII (fee no longer lower). They are
marked on the page and not replaced.

The rest is scored by `fundtwins.later` when the next file of monthly filings is out. It calls the
same `sealed.py`, untouched, on nothing but the pairs listed as missing. Nothing in the rule, the
pairs or the rivals has changed since. Prospectus fees stay those of the first check.

## Data faults put right after the sealed year was scored (2026-12-23)

Reading the last 78 of 202 randomly drawn funds by hand settled all of them: 56 agree, 17 differ for
a known reason (15 of these are entry charges), 5 were our error. All 50 fees that could be compared
agree. The five errors led to four faults. Each repair was judged by the funds' own yearly figures.

1. **Months written as fractions** (0.13 for 13%). The old repair worked on calendar quarters, on
   one share class at a time and on whole years only. It missed filings that end in, say, April;
   classes whose years appear under a sister class; and 2019, where filings start in July or later.
   Now a fund's filings are read together, across classes (`panel.percent`). 549 funds had such
   months, up to 2025; for 10 funds they were all in 2019. A check it never saw: the rest of 2019
   worked out from year-to-date figures in prospectuses. It was right for all 27 classes it touched,
   18 of them wrong as filed.
2. **Years under the wrong label.** 1,453 filings, many from one ETF house, label yearly returns up
   to several years too early. They are moved when the fund's other filings show the right year.
3. **Filings that disagree about a year.** The reading that fits the fund's own 5-year average wins.
4. **Part years.** The first listed year is dropped when a filing shows the fund opened during it.

**What changed.** About 570 of 14,090 judged funds have other figures. Funds set aside because their
own reports disagree fell from 370 to 228. Of the calendar years 2020 to 2024 that can be checked
against a class's own figure, 286 that were wrong are now right, 575 that could not be used now can
and are right, and 7 that were right are now wrong. 472 still differ by more than half a point, 0.8%
of those checked. Their cause is not known.

| Funds, each counted once | Before | After |
|---|---|---|
| Judged | 14,108 | 14,090 |
| Skill | 0 | 0 |
| Worse than bad luck | 4 | 4 |
| Cannot tell | 12,050 | 12,036 |
| Index funds | 2,054 | 2,050 |
| Looser list, better and worse | 44 and 232 | 42 and 260 |

No fund moved between skill, bad luck and cannot tell. 18 are no longer judged, because fewer than
five whole years are left. Among side classes, which are not counted, 13 moved from cannot tell to
worse than bad luck. Their own figures did not change: the bar depends on the whole list, and the
faulty months had raised it.

**The sealed check is not affected.** Its rule, code and three files are unchanged. All 116 pairs
keep the same copy. For one, WINDX to VTI, three months in 2019 changed. No fund in the pairs or
among the counted rivals still wrote fractions in 2025. Two more copies turned up, WFIOX to SPYM and
SPXE to BBUS. They are marked as found later and not tested, and are in no total.

What is left, and how to do it on a fresh machine: `fund-twins-next.md`.
