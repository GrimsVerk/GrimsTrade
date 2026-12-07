# combo-3: switch between two books by the state that separates their failures

Research lane combo-3 (DEEPER), 2026-12-07. Branch `combo-3` from `main` (4f0cb57). Research
only: fake money, the price cache already on disk (Yahoo-derived bar files copied unchanged from
an older lane worktree, 20 MB, git-ignored; no new request to any host), no change to the gym,
the runner or the live books. Card: [`cards/combo-3.md`](cards/combo-3.md), pushed before any
number of the new test. Held-out year untouched unless the card's train bar passes.

## Step 1: diagnosis from logged results only (written before the card, no new number)

Every figure below is already in a committed record; nothing was run for this section.

### Where each building block fails

| Block | Fails where (cost) | Wins where | Source |
|---|---|---|---|
| `tsmom12` | (a) fast falls of three months or less: sells near the low and buys back higher, net of the rebound -6.6 log points, positive in 12 of 63 (1987, 2020; covid window -22%). (b) Coin tops: 8 of its 10 deepest drawdowns are BTC/ETH (coins 166 points, stocks 55). (c) The rebound: in the 182 days after the seven stress windows it made +0, -1, +29, -0, +0, +5, +1% against equal weight's +15, +23, +47, +29, +7, +61, +26%. (d) Calm drag: exits on dips that never became 25% falls, bought back higher (US stocks since 2002: one- and two-week whipsaws). (e) Per asset the timing is about break-even on stocks and not paid on bonds (TLT -1.48 a year), gold (GLD -2.33) or coins (BTC -3.72, ETH -3.55) | Slow bears on stocks: dot-com bust -28% against equal weight's -69%, 2008 -4% against -20%; slow falls avoided two thirds, positive in 79 of 80 | `insure-1.md`, `deep-1.md` (mode 1, atlas 3a/3b), `calm-drag-1.md`, `asset-ledger-1.md` (#214) |
| Equal weight / `inverse-vol` (always invested) | Long bears on a narrow book: worst drawdown 2000-02 on SPY+QQQ, 57-69% (equal weight 69%, `inverse-vol` 61%); 2022 when bonds fell with stocks (-37% / -27%). Atlas section 2: equal weight -5% a year in the trend "off" state | Every rebound (3b above; `inverse-vol` +14..+21 after five of seven windows); "mixed" +21 and "on" +23% a year against `tsmom12`'s +16 and +22 | `deep-1.md` mode 3, `results/deep-1-atlas.md` sections 2, 3a, 3b; `combo-1.md` map |
| `stop-0.25` (coin stop) | Chop -7, stock-bond+ -7, the turn -21% a year, covid rebound -13 points | Fast falls +54% a year, crypto winters +6..+18 points | `combo-1.md` map, `coin-cap-verdict.md` |
| `where-vol` | Fast joint falls of bonds, gold and coins (-10% a year), 2022 rate shock -13 points, crypto winter 2022 -14 points: the unfiltered coin slot carried 89% of the book's risk going into 2022 | Chop +2, turns after 2022 +21 points | `combo-1.md` map, `rp-1.md` |
| Own-vol (`own_vol_70`) | Rebounds and calm markets (it holds less there); commodity currencies; lead over `tsmom12` +0.03..+0.10, about one SE | Falls `tsmom12` is still in (risk removal: same return in volatile spells at twice the variance) | `ownvol-anatomy-1.md` (#172), `risk-menu.md` (#110) |
| Fast cap / re-share (10-day risk) | Gives the crash saving back in the 91 days after the trough; calm-day drag 2-3 points a year | Cuts the loss inside fast crashes by about a third | `fastcap-1.md`, `reshare-1.md`, `fastcap-stocks-1.md`, `fastcap-nonstock-1.md` |
| `e4` (1/3/6/12-month ensemble) | Per fall its faster legs leak like the re-entry rules; partial exits cost in calm markets | The year after a market's low (buys back earlier) | `e4-anatomy-1.md`, SUMMARY (#168, #178, #198) |
| 60/40 | Trend on -12, chop -20, the turn -32% a year, 2008 -26 points | `tsmom12`'s losing weeks (+50% a year), lowest loss-week correlation (0.44) | `combo-1.md` map |
| DBC in co-falls, merger arb, perpetual carry | DBC arrives late (the stock trend turns last; -4.0 points in 2022-23); merger arb is holding 1/7 less; carry is out of the gym | - | `combo-2.md`, `diversifier-1.md`, `combo-1.md` |

### Which failures are complementary, and which of those pairs were already combined

1. **`tsmom12` against an always-invested book, separated by breadth.** The atlas (section
   2b, `results/deep-1-atlas.md`) splits the gap between equal weight and `tsmom12` by
   `tsmom12`'s own breadth (share of eligible assets in trend). When a third or less of the book
   is in trend ("off", 13% of days, 68% of them in 2000-09 and 24% in 2022-25) the slots
   `tsmom12` keeps empty lost 4% a year per unit (stocks -5, coins -34; bonds and gold +31):
   stepping out was right, and this is exactly where the always-invested books have their
   one failure (2000-02, 2008, 2022). When more of the book is in trend ("mixed" 14%, "on"
   73%) the empty slots earned +16 and +23% a year per unit (coins +81 and +113, stocks in "on"
   +36): this is `tsmom12`'s rebound and whipsaw cost (failures c and d). **The two books fail in
   different, observable states.** A static blend averages both failures: combo-1's `blend-iv`
   (half `tsmom12`, half `inverse-vol`) kept the 2000-02 loss (worst 44.4%) and only half the
   rebound (1.07 against 1.05, p 0.39). deep-1's `switch` learned a state-to-model map from past
   data and picked macro gates. wide-19's `cred-xs` became a book switch on the *average* drift
   (all in, else all cash; +0.047, z 0.95): in a broad bear it holds nothing, not the assets
   still in trend (TLT and GLD in 2002 and 2008), and its trigger is not breadth. The plain
   rule "keep an out-of-trend asset unless the book is broadly out of trend" is
   `ideas.md`'s `breadth-gate`, status "new": never tested.
2. **That switch against own-vol.** The breadth switch's predicted failure is a crash in one
   asset while the rest of the book is still in trend: it then holds the falling asset at a
   full slot. On the six that is a coin leg with stocks fine (crypto winter 2014; 2018 before
   stocks turned; deep-1 mode 1), where the book's own volatility jumps (`own_vol_70`'s monthly
   sigma rose from 0.06-0.11 to 0.26-0.42 in 2013-14 and 2017-18: `src/grimstrade/strategies/own_vol.py`,
   `PRIOR`). Own-vol cuts exactly there (risk removal in falls the trend book is still in), and
   its own failure (holding less in rebounds and calm) is where the switch holds more. Own-vol
   was combined only with `tsmom12` (`hedge-books-1`'s `hedge-pair`: the equal split) and
   with fast forecasts (the fastcap line); never with a book that holds more in rebounds.
3. **`where-vol` + `stop-0.25`** (fast coin falls against chop and turns): combo-1's
   `blend-ws`, done (1.13 against 1.05, p 0.059; behind in 2022-25). Not repeated.
4. **The coin stop against anything that re-enters earlier** (`e4`, the breadth switch):
   the stop's band, not the partner, decides when a coin comes back, so the pair fights over
   the same weeks; coin-cap's `stop-reentry` tried the re-entry fix and re-entered later. Not
   a combination with separable failures.
5. **Fast cap + re-share:** reshare-1, done. **Always-invested + trend-gated DBC in co-falls:**
   combo-2, done. **Online weights over 16 books:** hedge-books-1, done.

The hard fact from combo-1 stands: nothing on the map wins both the fast fall and the turn.
Pairs 1 and 2 do not try to; they try to hand each state to the book that does not fail in it.

**What the diagnosis predicts, written before any number:** on the six, the breadth switch
gains in "mixed"/"on" weeks, above all coins coming back from winters while stocks are fine
(2015-16, 2019, 2023), and in stock whipsaws; it loses in coin crash legs while the rest of the
book is in trend (2014, early 2018). Since 1994-99 has one eligible asset, the switch equals
`tsmom12` there. The threshold (a third) was read off the full-train atlas, so the six-asset
result is partly circular; the out-of-universe sets are the honest part.

## Step 2: card

[`cards/combo-3.md`](cards/combo-3.md), pushed (0e542ca) before any number; script
`lib/combo3.py` committed (ab71daa) before its one logged run. Before that commit one plumbing
run with `DRY=1` (last 120 days, nothing logged) checked that the script finishes; its output
went to `/dev/null` and its result file was deleted unread. The card's header time "~11:05 UTC"
is a typo: 0e542ca was committed 10:32:34 UTC and pushed 10:32:36 UTC, before the run.

## Step 3: result (one logged run, 2026-12-07 10:34-10:35 UTC)

Numbers: [`results/combo-3.json`](results/combo-3.json). 15 rows in `tries.md`: 2 `variant`
(`bw-ew`, `bw-ov`), 4 `baseline` (`ov-tsmom12` on each set), 9 `robustness` (both books on the
three out-of-universe sets, three books with T-bill cash). `tsmom12`, equal weight and `tsmom12`
with bills are re-scores of logged rows (`log=False`); the first two reproduce their logged
Sharpe (1.05, 0.88); `tsmom12` with bills was not checked against combo-2's logged 1.08. The
bills runs reuse the own-vol shares solved from the cash-0 base runs (the same for B and its
twin). The code applies the bills reading only to bar 1 and the kill rule, while the card asks
for both readings on every bar; nothing passes, so this has no effect.
wide-19's `cred-xs` re-scored with `log=False` reproduces 1.09.

**Verdict: both combinations fail the card and are killed by its insurance rule. The breadth
switch adds +0.01 Sharpe to `tsmom12` (z 0.19) and gives up the 2008 insurance (-21.2% in the
crisis window against -3.6%); under own-vol it adds +0.03 to the same own-vol rule on
`tsmom12` (z 0.29). Held-out year unspent.**

| Six assets, 1994-02..2025-11 | Sharpe | d vs twin (SE) z | above bills: d (SE) z | Worst loss | Worst 12 m | Since 2003 | Growth/yr | Exposure | Turnover/yr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `tsmom12` (A's twin) | 1.045 | | | 37.4% | -30.4% | 1.19 | 17.8% | 0.76 | 2.8 |
| **A `bw-ew`** | 1.057 | +0.012 (0.062) 0.19 | +0.015 (0.062) 0.24 | 35.3% | -35.1% | 1.21 | 19.4% | 0.87 | 1.8 |
| `ov-tsmom12` (B's twin; mean share 0.66) | 1.192 | | | 15.1% | -9.6% | 1.32 | 10.7% | 0.49 | 1.5 |
| **B `bw-ov`** (mean share 0.63) | 1.217 | +0.025 (0.086) 0.29 | +0.024 (0.084) 0.29 | 21.0% | -20.2% | 1.38 | 11.5% | 0.54 | 0.9 |
| equal weight | 0.877 | | | 68.8% | -53.6% | 1.18 | 18.2% | 1.00 | 1.5 |

Correlation with the twin 0.94 (A), 0.92 (B). B against plain `tsmom12`: +0.17 (SE 0.11, z
1.54): that is own-vol's own risk dial (its twin is +0.15 by itself), not the combination.

| Card bar | A `bw-ew` | B `bw-ov` |
|---|---|---|
| 1 z >= 4.72, cash 0 / above bills | 0.19 / 0.24: **fail** | 0.29 / 0.29: **fail** |
| 2 ahead in >= 3 of 2000-09, 2010-16, 2017-21, 2022-25 | 2 (0.11 vs 0.19, 1.64 vs 1.54, 1.63 vs 1.49, 0.80 vs 0.89): **fail** | 2 (0.30 vs 0.46, 1.94 vs 1.70, 1.86 vs 1.51, 1.06 vs 1.27): **fail** |
| 3 insurance kept (worst loss <= twin + 5; dot-com and 2008 within 5 points) | worst loss holds (35.3 vs 37.4%); dot-com -31.8 vs -27.7 holds; **2008 -21.2 vs -3.6: fail (kill)** | worst loss 21.0 vs 15.1 **fails**; **2008 -17.2 vs -3.0 fails (kill)**; dot-com -16.9 vs -11.9 holds |
| 4 out of universe, d > 0 in >= 2 of 3 | ETFs +0.007, coins +0.043, indexes -0.036: holds | ETFs -0.055, coins +0.035, indexes -0.058: **fail** |
| 5 above equal weight | holds | holds |
| 6 since 2003 not behind the twin | holds (1.21 vs 1.19) | holds (1.38 vs 1.32) |
| Family bar (p < 0.0091), reported only | p 0.42 | p 0.38 |

Stress windows and the 182 days after them (total return, %):

| | dot-com | 2008 | covid | 2022 | winter 2014 | winter 2018 | winter 2022 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `tsmom12` in / after | -27.7 / +0.0 | -3.6 / -1.0 | -21.5 / +30.8 | -13.5 / -0.0 | -6.1 / +0.1 | -22.8 / +4.9 | -19.6 / +0.6 |
| A `bw-ew` in / after | -31.8 / +0.0 | **-21.2** / +4.3 | -22.3 / **+53.5** | -16.6 / -0.0 | -17.4 / +11.1 | -28.0 / **+39.4** | -23.1 / -3.1 |
| `ov-tsmom12` in / after | -11.9 / +0.0 | -3.0 / -1.0 | -10.3 / +9.3 | -3.6 / -0.2 | -1.0 / -0.1 | -3.0 / +2.7 | -5.4 / +0.4 |
| B `bw-ov` in / after | -16.9 / +0.0 | -17.2 / +2.1 | -7.7 / +13.4 | -4.8 / -0.1 | -7.5 / +6.6 | -5.7 / +14.4 | -7.1 / -3.2 |
| equal weight in / after | -68.8 / +19.7 | -20.5 / +25.2 | -22.3 / +54.0 | -37.2 / +29.6 | -17.3 / +11.1 | -42.7 / +60.4 | -42.8 / +28.5 |

Out of universe (Sharpe): ETFs from 2001 `tsmom12` 0.60, A 0.60, own-vol twin 0.48, B 0.43;
coins from 2017 0.52, 0.56, 0.57, 0.60 (worst losses 81-96% throughout); indexes from 1962 0.72,
0.68, 0.72, 0.66.

Descriptive (not bars): breadth states on the six's Fridays: off 13%, mixed 14%, on 73% (the
atlas's split, reproduced). A minus `tsmom12` by asset class (target weights x next-day
returns, before costs, points a year): coins +1.7 (2010-16), **+8.1 (2017-21)**, +0.4 (2022-25);
stocks -0.9 (2000-09), +1.5, +0.7, +0.5; bonds and gold within +-0.7. A and `cred-xs` correlate
0.97 (daily): the two are nearly the same book.

### What it says

1. **The diagnosis was right about the gain and wrong about the state that guards it.** The
   switch earns what the atlas promised in rebounds (covid +53.5 against +30.8; after the 2018
   coin winter +39.4 against +4.9; coins in 2017-21 +8.1 points a year). But the "off" state
   did not catch 2008. Post hoc (a re-read of the switch's own breadth, no new try): in
   the 2008 crisis window (2007-10-09..2009-03-09) TLT and GLD stayed in trend while SPY and QQQ
   fell, so two of four eligible assets were in trend (breadth 1/2 > 1/3) on 61 of 74 Fridays, and the book held
   equal weight, stocks included, through the crash (-21.2%, equal weight's -20.5%). **The
   havens that rally in a crash count as breadth exactly when it matters.** In the dot-com bust
   the switch was "off" on 96 of 133 Fridays (no haven was eligible until TLT in 2003) and held
   (-31.8 against -27.7). In 2022 it held equal weight until spring (16 of 40 Fridays, coins and
   stocks still in trend), -16.6 against -13.5. (Friday counts inside each protocol window,
   post hoc, from the script's `breadth()`.)
2. **Net, the rebound gain and the crash loss cancel**, the same arithmetic as every earlier
   re-entry rule (insure-1, fast-reentry, `e4`): +0.012 Sharpe with an SE of 0.062, behind in
   2000-09 and 2022-25, ahead in 2010-16 and 2017-21 (the coin years). It is `cred-xs` again
   (correlation 0.97, the same +0.01 to +0.05 tie).
3. **Own-vol does what the diagnosis said it would, and it does not rescue the switch.** B cuts
   the coin-winter losses the switch adds (2018: -5.7 against A's -28.0) and keeps a good part
   of the rebound, but against the same own-vol rule on `tsmom12` it is +0.025 (z 0.29),
   loses 2008 (-17.2 against -3.0) and is behind out of universe on ETFs and indexes. Its
   higher Sharpe against plain `tsmom12` (+0.17) belongs to own-vol, which already trades as
   `own_vol_70`.
4. **The one honest test, out of universe, says no**: A's +0.04 on the coins and +0.01 on the
   ETFs are inside one SE, and on the indexes since 1962 it is behind (-0.04).

**Status:** both dead by the card (bar 3 kill; A also fails bars 1 and 2; B fails 1, 2, 3 and
4). No change to the live rule or the paper books. Counts: two picks added to the combination
family (11, none passes); no new mechanism, no gate.

**Twin note.** The own-vol twin rebuilt here reproduces #110 / risk-menu-3 (above bills 1.05
against `tsmom12`'s 0.93; worst loss about 15%), not hedge-books-1's replay of the live
`own_vol_70` module (`book/own_vol_70`: 1.05 at cash 0, worst loss 27.7%). Not investigated:
it cannot move this verdict, since B and its twin share the rule, but the gap between the
research form and the live module's replay is worth one check (follow-up 3).

### Follow-ups

1. (DEEPER, cheap) A haven-aware breadth: count only risk assets (the protocol's macro
   section: TLT, GLD, IEF, LQD are safe) when deciding "broadly out of trend". Post hoc from
   this run's 2008 failure, so it needs its own card and is judged first out of universe (the
   8 ETFs contain IEF and LQD; the French 10 industries 1927-2001 have no haven and are an
   independent breadth test). Expect a tie at best: the rebound gain and the crash loss
   cancelled here even where the state worked (dot-com).
2. (WIDER) The breadth switch on French 10 US industries 1927-2025 (no haven assets, two
   independent eras): the cleanest test of "an out-of-trend asset is bad news only when most
   of the book is out with it", the atlas's untested reading.
3. (Engineering/check) Why hedge-books-1's replay of the live `own_vol_70` module gives worst
   loss 27.7% and Sharpe 1.05 at cash 0 on 1994-2025 while the research form gives 15.1% and
   1.19: different sigma inputs, the PRIOR, or the replay window.
4. Do not redo: `bw-ew`, `bw-ov` and `cred-xs` are one book family; another threshold or
   another always-invested partner (inverse-vol) is the same bet.
