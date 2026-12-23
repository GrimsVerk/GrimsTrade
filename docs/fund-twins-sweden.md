# Cheaper near-copies among Swedish funds

**Result: the method did not pass.** In the sealed year one of two named copies held up. Two pairs
are too few to say more. Only Storebrand Sverige to Nordnet Sverige Index is still named.

General information, never personal advice. The question: which funds registered in Sweden are
near-copies of a cheaper one an ordinary buyer there can really get? US-listed funds do not count.

## Rules fixed before any two funds were compared (2026-12-23)

Seen so far: field names, file counts and the header of one fund. No fee table, no pair, no return.

**Source.** Finansinspektionen (FI), fund holdings per quarter. Terms, page "Öppen data" (last
reviewed 2026-11-16, read 2026-12-23): "FI:s information är fri att användas. Ange källa, FI och
datum. FI:s data är fritt tillgänglig utan avgift och får fritt bearbetas och vidareutnyttjas utan
att något särskilt medgivande eller avtal krävs." In short: free to use and process without
permission or contract; name the source, FI, and the date. The site has no robots.txt (404).

**What the files hold.** Every UCITS fund registered in Sweden, each quarter: holdings with ISIN,
price and value, the management fee of each share class, performance fees, benchmark, fund size,
and the 24-month volatility the fund itself reports. **What they lack:** fund returns, total costs,
and who may buy a class. Foreign funds sold in Sweden and special funds are not in them.

**Cut-off.** 2025-09-30. Pairs use the quarters 2022Q3 to 2025Q3. The four quarters 2025Q4 to
2026Q3 were saved unopened in a sealed folder.

**Fee.** A fund is priced at its dearest class, because whoever may buy the fund may buy that one,
and cheaper classes often carry conditions the files do not show. Only the fixed management fee
counts. A fund with a performance fee in any class cannot be a copy.

**Near-copy.** The US rule (`match.Rule`) unchanged, except: the copy must cost at least 0.10
points less, because the files leave out trading costs, and hold at least 100 million kronor. So:
same benchmark and 80% of holdings shared, or 90% whatever the benchmark; country limits 5 and 2
points; no word that changes a fund on one side only; and 12 quarters of returns that move together
(wobble at most 1.0% a year, 1.5% on one benchmark). Two additions: the volatilities the two funds
report may differ by at most 1.0 point, and names that point to pension plans, insurance or
institutions are not offered as copies.

**Returns are worked out, not reported.** A fund's quarter is what its holdings at the start did,
from the prices in the files, less its fee. Dividends are missing on both sides. A quarter counts
when prices cover 90% of the fund. This is close to a second look at the holdings, so the reported
volatility is the only check here that comes from real fund returns.

**Can an ordinary buyer get it?** Every copy left at the end is looked up by hand before it is
named: a public page must offer the fund to private savers without a high minimum. If none is
found, the pair is dropped.

**Money.** Fee gap times fund size, only for funds whose cheapest class still costs more than the
copy's dearest. The files give no size per class, so this is a lower bound.

**Pass rule for the sealed year.** A pair holds up when, by 2026Q3,
1. the copy's dearest class still costs less than the original's dearest class;
2. they share at least 70% of holdings on one benchmark, 80% otherwise;
3. their reported 24-month volatilities differ by at most 1.0 point;
4. over the four quarters the copy returned at least the original's return minus 0.5 points, and
   the gap wobbled at most 1.5% a year.

A pair that lacks a number for any of these is listed apart and never counted as a pass. The claim
fails when more than one scored pair in ten fails. The rival is scored on the same funds: the
cheapest fund, by the same fee, of the same kind (shares, bonds, mixed) and main country.

**No luck verdict.** Without reported returns, skill or luck cannot be judged for these funds.

## Changes made on practice data, before the sealed year was opened

Four versions of the list were seen: 7, 5, 3 and then 2 originals with a copy.

1. **Shared holdings are needed for bond and mixed funds too.** The US rule lets those pass on one
   benchmark alone. That let in two pairs with 19% and 57% of holdings shared.
2. **"No benchmark" is not a benchmark.** 85 funds report the words "Jämförelseindex saknas" (no
   benchmark). They had counted as following the same one. Codes such as SIXPRX and OMXSBESGGI are
   now spelled out, and Swedish words in names are read as their English ones.
3. **A fund that gives to charity is not a copy of one that does not.** One fund gives 1% a year.
4. **Funds named for institutions or pension plans are not originals either.** The question is
   about ordinary savers.
5. **An ethical screen is read from the holdings.** Words were wrong both ways: some funds screen
   without saying so in name or benchmark. Now a pair fails when one fund lacks a holding that is
   1% or more of the other. This took out two pairs whose copy holds a weapons maker the original
   leaves out, and let in one pair where both funds screen. One of the two that went out had failed
   the practice run below, so this change also made practice look better.

## Result on practice data (30 September 2025)

663 active funds, 435 with three full years of worked-out returns. **Two have a cheaper near-copy:**

| Fund | Fee | Near-copy | Fee | Shared | Wobble | Fund size |
|---|---|---|---|---|---|---|
| Handelsbanken Sverige Index Criteria | 0.65% (0.20% in class A9) | SEB Sverige Indexfond | 0.25% | 99% | 0.28% | 61 bn kr |
| Storebrand Sverige | 0.20% (0.10% in class C) | Nordnet Sverige Index | 0.00% | 97% | 0.31% | 27 bn kr |

**Money.** At least 27 million kronor a year, from Storebrand Sverige alone. At most about 300
million, if every krona sat in the dearest classes. The files do not say how much sits in each.

**Can an ordinary buyer get them?** Looked up by web search on 2026-12-23. Avanza, a broker for
private savers, has a buying page for SEB Sverige Indexfond, class B. Nordnet sells Nordnet Sverige
Index to private savers, with a limit of 100,000 kronor per order and day. No minimum purchase was
found for either; that is not proof there is none. Handelsbanken's 0.65% classes have no minimum,
while its 0.20% classes have one or are kept for certain buyers, so ordinary savers do pay 0.65%.
The search also showed that SEB lowered the fee of its fund again on 2026-03-01, which lies inside
the sealed year. Nothing was changed because of it.

**Practice run of the pass rule**, on the four quarters to 2025Q3. The pairs were chosen on the
same data, so a pass says little. Both pairs held up. The rival, Avanza Zero for both, failed both.

| Pair | Shared | Volatility gap | Wobble | Copy minus original |
|---|---|---|---|---|
| Storebrand Sverige to Nordnet Sverige Index | 98% | 0.13 | 0.42% | +0.26 |
| Handelsbanken Sverige Index Criteria to SEB Sverige Indexfond | 99% | 0.05 | 0.20% | +0.48 |

**What this does not say.**
- Only funds registered in Sweden are covered. Many funds sold there are registered in Luxembourg
  or Ireland. A fund with no copy here may well have one among those.
- "No copy" often means "could not be judged": 228 funds lack three full years of returns.
- Two pairs cannot prove a method. The sealed check tests these two names, not the rule at large.
- Returns are worked out from holdings, not reported by the funds.

## The sealed year, scored once (2026-12-23, October 2025 to September 2026)

Run once by the holder of the sealed folder. Both fingerprints matched (first 16 characters of
SHA-256: pairs 8b4a11e3a99ea42d, rival 5ca9d63d2544b432).

| Pair | Held up | Shared | Volatility gap | Wobble | Copy minus original |
|---|---|---|---|---|---|
| Storebrand Sverige to Nordnet Sverige Index | yes | 97% | 0.02 | 0.18% | +0.90 |
| Handelsbanken Sverige Index Criteria to SEB Sverige Indexfond | **no** | 92% | 0.74 | 0.94% | -1.45 |

**The claim failed: 1 of 2 failed, and at most one in ten may.** The SEB fund returned 1.45 points
less than the original over the year, by the prices of their holdings; the rule allows 0.5. It is no
longer named as a copy, and no other takes its place. The rival, Avanza Zero for both, failed both.

What is left is one pair that held up for one year. Its money is the lower bound above: about 27
million kronor a year, if owners of Storebrand Sverige paid only its cheapest class. No further
search for Swedish pairs is planned.

    python -m fundtwins.sweden score --data DIR --sealed DIR

## Spain, looked at and parked

The Spanish regulator, CNMV, publishes total cost, returns, daily values and holdings for every
Spanish-registered share class (3,119 in June 2025). Its legal notice allows free private use, and
other use when copied faithfully with the source named: "La distribución o reproducción de la
información que se difunde en el sitio Web de la Comisión Nacional del Mercado de Valores debe ser
realizada fielmente, sin manipular ni alterar los contenidos." It allows publishing calculations
and does not mention programs. Foreign funds and buying conditions are missing there too.
