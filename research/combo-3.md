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
