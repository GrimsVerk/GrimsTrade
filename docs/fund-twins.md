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

The sealed year is scored once, by the holder of the sealed folder, with
`python -m fundtwins.sealed --data DIR --sealed DIR`. Its rule is at the top of that file.
