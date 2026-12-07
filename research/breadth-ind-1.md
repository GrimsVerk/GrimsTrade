# breadth-ind-1: the breadth switch on a book with no haven (French 10 US industries, 1927-2025)

Research lane breadth-ind-1 (WIDER/DEEPER, combo-3 follow-up 2), 2026-12-07. Branch
`breadth-ind-1` from `main` (71b2d48). Research only: fake money, the French files already in
the data cache (snapshot 2026-11-12, no new request to any host), no change to the gym, the
runner or the live books. Card: [`cards/breadth-ind-1.md`](cards/breadth-ind-1.md), pushed
before any number of the test. Held-out year not touched (French data cut at 2025-10-31).

## Step 1: card

Pushed before any number (see the commit that adds it).
Card [`cards/breadth-ind-1.md`](cards/breadth-ind-1.md) committed and pushed 14:11 UTC (61acb08;
its header says "~14:15", written a few minutes ahead), before any number.

## Step 2: script

`lib/breadthind1.py`, committed and pushed (abf5cde, 14:13 UTC) before its one logged run. The
rule is imported from `combo3` (`bw_ew`, `tsmom`), the loader, bars and bills re-score from
`trend_1926`. Before that commit one plumbing run with `DRY=1` (last 120 days, nothing logged)
checked that it finishes; output to /dev/null, result file deleted unread.

## Step 3: result (one logged run, 2026-12-07 14:13 UTC)

Numbers: [`results/breadth-ind-1.json`](results/breadth-ind-1.json). 3 rows in `tries.md`:
`tsmom12@F25-ind10` and `equal-weight@F25-ind10` (`baseline`), `bw-ew@F25-ind10`
(`robustness`). Decisions 1927-07-02..2025-10-30, French snapshot 2026-11-12. Reproduction
check: `tsmom12` 1927-61 1.073 and equal weight 1962-2001 0.908 here against trend-1926's logged
1.07 and 0.91 (era 2 there was its own run from 1962; here one continuous run).

**Verdict: dead by the card (kill: d < 0 on both readings, and the insurance bar fails in 4 of
5 slow bears). On a book with no haven the breadth switch is behind `tsmom12` by -0.081 Sharpe
(SE 0.031, z -2.61), behind in all five era blocks and in both independent eras. Removing the
havens did not rescue it; it made the loss clearer.**

| 10 industries, 1927-07..2025-10, cash 0 | Sharpe | d vs `tsmom12` (SE) z | above bills: d (SE) z | Worst loss | Worst 12 m | Since 2003 | Growth/yr | Exposure | Turnover/yr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `tsmom12` (twin) | 0.937 | | | 32.4% | -27.2% | 0.75 | 10.1% | 0.73 | 2.7 |
| **`bw-ew`** | 0.856 | -0.081 (0.031) -2.61 | -0.080 (0.030) -2.67 | 42.8% | -39.4% | 0.71 | 10.6% | 0.84 | 1.6 |
| equal weight | 0.702 | | | 81.7% | -66.1% | 0.69 | 10.9% | 1.00 | 0.2 |

Correlation of `bw-ew` with its twin 0.96 (daily). Above bills the Sharpes are 0.721 / 0.641 /
0.514 in the same order.

| Card bar (cash 0 / above bills) | `bw-ew` |
|---|---|
| 1 z >= 4.72 | -2.61 / -2.67: **fail** |
| 2 ahead in >= 4 of 1927-45, 1946-61, 1962-81, 1982-2001, 2002-25 | 0 of 5 (0.76 vs 0.89, 1.40 vs 1.51, 0.75 vs 0.87, 1.041 vs 1.048, 0.66 vs 0.71); bills also 0: **fail** |
| 3 insurance kept | worst loss 42.8 vs 32.4% **fails**; slow bears within 5 points in 1 of 5 (1937-38 only): **fail (kill)** |
| 4 d > 0 in 1927-61 and 1962-2001 | -0.114 and -0.051 (bills -0.114, -0.054): **fail** |
| 5 above equal weight | 0.856 vs 0.702: holds (both readings) |
| 6 since 2003 not behind | 0.71 vs 0.75 (bills 0.60 vs 0.64): **fail** |
| Family bar (p < 0.0091), reported only | p 0.998 |

Slow bears (total return inside the window, %, cash 0) and how the switch sat through them
(Fridays with breadth off / mixed / on; the script's count, beyond the card's list,
descriptive):

| | 1929-32 | 1937-38 | 1973-74 | 2000-02 | 2007-09 |
|---|---:|---:|---:|---:|---:|
| `tsmom12` | -23.5 | -19.4 | -10.2 | -13.3 | -11.0 |
| **`bw-ew`** | **-39.4** | -21.8 | **-17.4** | **-20.1** | **-17.8** |
| equal weight | -81.7 | -47.1 | -46.5 | -32.5 | -52.4 |
| Fridays off / mixed / on | 131 / 10 / 8 | 29 / 2 / 24 | 55 / 29 / 6 | 42 / 56 / 35 | 39 / 24 / 11 |
| 182 days after the trough: `tsmom12` = `bw-ew` | -3.3 | +0.5 | -0.4 | +0.3 | 0.0 |
| 182 days after: equal weight | +62.0 | +39.7 | +35.6 | +11.1 | +54.1 |

The atlas 2b split on the industries (descriptive, listed on the card under "Reported, not
bars"; out-of-trend industries, equal weighted, Friday to Friday, per unit, % a year; above
bills in brackets; share of Fridays per state):

| State (share) | 1927-2025 | 1927-61 | 1962-2001 | 2002-25 |
|---|---:|---:|---:|---:|
| off, <= 3 of 10 in trend (18%) | +3.5 (+0.8) | -9.2 (-9.7) | +14.6 (+8.5) | +11.7 (+10.3) |
| mixed (12%) | +5.2 (+1.4) | +5.9 (+4.6) | +5.0 (-1.8) | +4.6 (+2.7) |
| on, >= 7 of 10 (70%) | +7.7 (+4.4) | +5.4 (+4.1) | +8.6 (+3.3) | +8.4 (+6.3) |
| in-trend industries, on | +13.9 (+10.7) | +18.3 (+17.1) | +13.0 (+7.3) | +9.6 (+7.9) |

### What it says

The verdict (bars and kill) is the card's. The mechanism readings in points 1-3 below are post
hoc: drawn from the descriptive tables above after the result was known, not tested.

1. **The havens were not the whole problem.** On a haven-free stock book the switch still
   gives up the slow-bear insurance (1929-32 -39.4 against -23.5; 2000-02 -20.1 against -13.3;
   2007-09 -17.8 against -11.0), and it is behind in every era block, both readings. The
   mechanism is the one combo-3's diagnosis named as the switch's own failure, a fall in part
   of the book while the rest is still in trend: breadth stays above a third through the front
   of each bear (2000-02: off on only 42 of 133 Fridays, the tech fall while the other
   industries were in trend; 2007-09: 39 of 74), so the switch holds the falling industries
   at full slots exactly where `tsmom12` leaves them one by one.
2. **The rebound gain the switch is built for does not appear on industries.** In the 182
   days after each trough the switch and `tsmom12` return exactly the same: breadth is still
   "off" (the industries' 12-month returns turn together), so the switch is `tsmom12` there.
   By the time 4 of 10 are back in trend, `tsmom12` holds those 4 anyway; the switch adds
   only the 6 laggards. On the six, the rebound gain came from coins and the mixed asset
   classes (combo-3: covid +53.5, coins in 2017-21); a stock-only book has no such laggards
   that recover early.
3. **The state does not separate good and bad out-of-trend weeks on stocks, except before
   1962.** The ordering on the whole span is the atlas's (on +7.7 > mixed +5.2 > off +3.5% a
   year), but "off" is negative only in 1927-61 (-9.2, the 1930s); in 1962-2001 and 2002-25
   the out-of-trend industries earned most in "off" weeks (+14.6, +11.7: the rebounds after
   broad bears, which `tsmom12` and the switch both miss). In "on" weeks the out-of-trend
   industries earn about half what the in-trend ones do (+7.7 against +13.9), with full
   risk: holding them lowers the Sharpe. That is why the switch's higher exposure (0.84
   against 0.73) buys a little growth (10.6 against 10.1% a year) at a lower Sharpe.
4. Prediction check: the card expected a tie (|d| < 0.05) and a bar 3 failure in at least one
   slow bear; the result is worse than a tie (z -2.6; bootstrap draws with d > 0: 0.2%) and bar 3
   fails in four. The predicted rebound gain did not appear at all.

**Status:** `bw-ew` dead on industries as on the six; combo-3's follow-up 1 (a haven-aware
breadth on the six) loses its motivation: its premise was that the switch works where the
breadth count is not polluted by havens, and here, with no havens, it does not. No change to
the live rule or the paper books. Counts: no new mechanism, no gate, no new pick (the switch's
row here is `robustness`; the two `baseline` rows add 2 to the register's selectable count:
N 1,187 to 1,189, N_eff about +0.9 at rho 0.55, z needed 4.7176 to 4.7181, so the bar stays
z >= 4.72 and does not move materially).

### Follow-ups

1. (Close) combo-3 follow-up 1 (haven-aware breadth on the six): recommend dropping it; this
   test removed the havens and the switch lost more, not less. If anyone still wants it, it
   needs a new reason, not this one. Lead's call after review: dropped (next-steps.md,
   combo-3's entry).
2. (DEEPER, descriptive, cheap) The 1962-2025 "off"-week rebound of out-of-trend industries
   (+14.6 / +11.7% a year per unit) is the cost of `tsmom12`'s late buy-back already known
   (SUMMARY: "it buys back late"); a check that it is the same weeks as insure-1's "after the
   low" windows would close it. No new rule should be built on it (every re-entry rule tried
   so far leaked: #94, #96, #103, #178).
3. Do not redo: the breadth switch on another stock panel (30 industries, other countries)
   or at another threshold is the same bet; the 30-industry file shares its stocks with this
   one.
