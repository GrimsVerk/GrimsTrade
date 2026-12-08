# data-value-1: no data class we lack makes a pass at the pick bar likely; at the mechanism bar the best bets are century-long multi-asset monthly data, broad futures with carry, and stock-level fundamentals (20-40% at the plausible top); options and alternative data buy only cleaner negatives, intraday (cost-bound) and crypto order books neither

Methods / meta lane `data-value-1`, 2026-12-07/08 (UTC). Branch `data-value-1` (from `main`
efbb679), PR #402. Owner priority 2026-12-07 (DATA: results stay undecidable for lack of data):
rank what data would help most. Research only: pure arithmetic on literature inputs and the
records' own power numbers, plus one seeded simulation check. **No backtest, no gate, no
download, no price read; nothing re-scored, no verdict or count change, nothing adopted.**
Generic only: data classes, no sources, vendors or prices (a separate lane surveys paid data).

- Card [`cards/data-value-1.md`](cards/data-value-1.md), pushed before any number (f652fdc6).
- Code `research/lib/datavalue1.py`, offline tests `tests/test_datavalue1.py` (10), pushed before
  the run (1921d7c0). One run: `uv run python -I research/lib/datavalue1.py report` (about 2 s).
- Tables: [`results/data-value-1.md`](results/data-value-1.md), every number in
  `results/data-value-1.json`.

## In plain words

More data helps only if it gives more **years** of independent history, or more markets that do
not move together. Most of the data we lack gives neither in the amount needed. Even with the
best class of new data, a real edge of the size the research literature supports, after the
usual shrinkage of published results, would clear our bar for a new pick less than 4% of the
time. Against the easier bar for a mechanism (is there any real effect at all?), three kinds of
data give a fair chance, about 25-40%: about a century of monthly prices for many countries and
asset classes, futures across many markets with their carry, and company-level accounts joined
to stock prices. Minute and tick data, option prices, crypto order books and the newer
"alternative" data sets mostly cannot decide anything for us: their history is short, or the
costs of trading many times a day eat the edge. What they can do is show, more cleanly, that a
published claim is too big. That is useful, but it is not a pass.

## Question and method (the card's, as run)

For each class of data we lack: years Y, instruments N and their correlation rho give an
effective count N_eff = N / (1 + (N - 1) rho) (never above 1 / rho); the rule's annual IR
(tally-4's yardstick) is s sqrt(N_eff) for per-instrument edges s, or the literature's book IR;
t = IR sqrt(Y) / k with k 1.08 (power-map-1). Chance to pass = Phi(t - z*) at the **pick bar**
z 4.72 (`register/BAR.md`) and the **mechanism bar** z 3.178 (one-sided p < 0.10 / 135,
`gate-null.md`). Plausible top = 0.5 x published (McLean and Pontiff 2016; Harvey, Liu and Zhu
2016) minus a cost drag; low = 0.1 x (survey-6: median 8% kept live). Intraday costs: drag =
c b sqrt(252) / sigma_d. Labels: DECIDES (P >= 0.5 and a null would rule out the plausible top),
COULD PASS (0.05-0.5), CLEANER NEGATIVES ONLY (P < 0.05 but a null rules out the published size),
NEITHER.

**Checks.** The width formula reproduces Moskowitz, Ooi and Pedersen's (2012) rough per-market
0.3 / book 1.2 on 58 futures with rho 0.046 (plausible for mixed futures). The simulation
(equicorrelated panel, N 50, rho 0.1, 40 years, 4,000 draws) detects at 0.704 against the
formula's 0.693 (MC SE 0.007).

## The bar depends on years, not on bars or instruments

MDE80 (portfolio annual IR) at the pick / mechanism bar: 8 years 2.12 / 1.53; 12 years
1.73 / 1.25; 30 years 1.10 / 0.79; 40 years 0.95 / 0.69; 62 years 0.76 / 0.55; 99 years
0.60 / 0.44; 125 years 0.54 / 0.39; 159 years 0.48 / 0.34. Width only raises the IR a given
per-instrument edge buys, and it saturates: 4,000 stocks at a residual correlation of 0.02 are
about 49 independent bets; 60 futures at 0.15 about 6; 60 country-asset series at 0.26 about 4;
10 coins at 0.6 under 2.

## What data would let us decide what (ranked by chance to pass the pick bar at the plausible top)

P = chance a true edge at the plausible top clears the
bar. Pick bar z 4.72 / mechanism bar z 3.18.

| Rank | Data class | What it could decide | Y | N_eff | Plausible top IR (published) | MDE80 pick / mech | P pick | P mech | Label pick / mech | What we already have |
|---:|---|---|---:|---:|---|---|---:|---:|---|---|
| 1 | Century-long multi-asset indices, monthly (D2) | whether a cross-asset style book (value, momentum, carry over 5 asset classes, long-short) earns a premium | 125 | 3.6 | 0.28 (0.76) | 0.54 / 0.39 | 0.037 | 0.40 | cleaner negatives / could pass | annual 16-country panel 1870-; monthly US 1926- and 13 markets 1966-; US style portfolios (xs-century-1: IR +0.31, z 2.75) |
| 2 | Broad futures with roll returns, 1985- (C2) | whether cross-asset carry adds to trend | 40 | 1 book | 0.45 (1.00) | 0.95 / 0.69 | 0.019 | 0.29 | cleaner negatives / could pass | bond and currency carry inputs, 11 economies; no commodity roll yields |
| 3 | Fundamentals + prices, US stocks (H2) | whether one pre-specified composite of many characteristics earns a premium over 40 walk-forward years | 40 | 49 | 0.43 (1.35) | 0.95 / 0.69 | 0.013 | 0.25 | cleaner negatives / could pass | sorted portfolios on a few accounting variables |
| 4 | US + international individual stocks (B2) | whether one new stock-level signal works, pooled over US 1926- and ex-US 1990- | 131 eff | 49 | 0.20 (0.50) | 0.53 / 0.38 | 0.010 | 0.21 | cleaner negatives / could pass | sorted portfolios and factors; 41 index-level markets |
| 5 | US individual stocks 1866-2025 (A2) | the same, pooled over a pre-1926 era no published signal was fitted on | 159 | 49 | 0.20 (0.50) | 0.48 / 0.34 | 0.009 | 0.20 | cleaner negatives / could pass | nothing at stock level before 1926 |
| 6 | Century-long multi-asset indices, monthly (D1) | whether a trend variant beats `tsmom12` across about 60 series | 125 | 3.7 | 0.19 (0.38) | 0.54 / 0.39 | 0.003 | 0.12 | cleaner negatives / could pass | as rank 1 |
| 7 | US individual stocks with delistings 1926- (A1) | whether one new stock-level signal works | 99 | 49 | 0.20 (0.50) | 0.60 / 0.44 | 0.002 | 0.09 | cleaner negatives / could pass | as rank 4 |
| 8 | International individual stocks 1990- alone (B1) | the same signal ex-US, 4 regions | 35 | 2.1 | 0.29 (0.73) | 1.02 / 0.73 | <0.001 | 0.06 | cleaner negatives / could pass (barely) | index level only |
| 9 | Fundamentals / estimates, US 1963- (H1) | whether one fundamental signal works | 62 | 49 | 0.20 (0.50) | 0.76 / 0.55 | <0.001 | 0.04 | cleaner negatives | as rank 3 |
| 10 | Broad futures, 60 markets, 1985- (C1) | whether a trend variant beats plain trend across markets | 40 | 6.1 | 0.25 (0.49) | 0.95 / 0.69 | <0.001 | 0.04 | cleaner negatives | monthly indices, bonds, currencies, commodity spot indices |
| 11 | Alternative data, about 2013- (I1) | whether one new data set's book earns a premium | 12 | 1 | 0.40 (1.00) | 1.73 / 1.25 | <0.001 | 0.03 | cleaner negatives | some public text and event indices |
| 12 | Options, single stocks, 1996- (E2) | whether a cross-sectional option book survives spreads | 30 | 1 book | 0.25 (1.00, gross) | 1.10 / 0.79 | <0.001 | 0.03 | cleaner negatives | none |
| 13 | Options / implied vol, index, 1996- (E1) | whether harvesting the index variance premium adds to the stock book | 30 | 1 | 0.20 (0.60) | 1.10 / 0.79 | <0.001 | 0.015 | cleaner negatives | index implied-vol levels, some option series |
| 14 | Intraday bars, broad futures, 1990- (F1) | whether a one-bet-a-day intraday-momentum rule survives costs | 35 | 4.7 | below 0 at 1 bp (2.17 gross) | 1.02 / 0.73 | <0.001 | <0.001 | NEITHER, cost-bound (post hoc, see below) | 1-minute bars for some ETFs, recent years |
| 15 | Intraday bars / ticks, US single stocks (F2) | whether 13 half-hour bets a day survive costs | 30 | 48 | far below 0 (gross 2 bps a bet against 8 bps cost) | 1.10 / 0.79 | <0.001 | <0.001 | NEITHER, cost-bound (post hoc) | none |
| 16 | Crypto ticks / order book, 2018- (G1) | whether an hourly taker rule on 10 coins can work | 8 | 1.6 | unknown | 2.12 / 1.53 | - | - | NEITHER | 1-minute bars 2017- (same years) |

**At the pick bar no class decides, and none could pass**: every class with a published edge is
"cleaner negatives only" (the best, D2, 3.7%). **At the mechanism bar** eight classes "could pass"
(D2 40%, C2 29%, H2 25%, B2 21%, A2 20%, D1 12%, A1 9%, B1 6%) and none decides. At the low end
of the plausible range (survey-6's live retention) every chance is at most 0.3%.

**Sensitivity** (`results/data-value-1.md`). Only the haircut moves the ranking's conclusions: for
a **known effect in a truly new era** (0.74 x published, only McLean and Pontiff's statistical
bias), D2 becomes the one class that **decides** at the mechanism bar (95%) and passes the pick bar
with 54%; H2 89% / 37%, C2 81% / 25%, B2 74% / 18%, A2 71% / 16%. k 1.27 roughly halves the
mechanism-bar chances (D2 25%, C2 17%). rho: D2 50% at 0.05, 20% at 0.3; D1 27% at 0.15, 6% at 0.4.
F1 at 0.5 bp a round trip: 26% at the mechanism bar; at 2 bps nothing.

## What the classes buy, in short

- **Years buy power; width saturates.** The three top classes win because they add decades
  (D: 125 years) or a book of cross-asset bets whose correlation is low (D2, C2). Thousands of
  stocks buy only about 49 independent bets at a residual correlation of 0.02; the US stock
  rows are held up by their 99-159 years, not their width.
- **A new era is the strongest test there is.** A2 (pre-1926 US stocks) and D (monthly
  multi-asset before 1966) are data no published signal was fitted on; there the smaller
  haircut (0.74) is defensible, and that is where the chances jump (A2 71%, D2 95% at the
  mechanism bar). A post hoc reading, not a carded label: the card fixed 0.5 for every class.
- **Intraday: costs grow with the number of bets, power only with its square root.** To clear
  the pick bar over 35 years one index-futures market needs a net 6.4 bps a day whatever the
  number of bets; 13 bets a day at 1 bp a round trip already cost 13 bps a day, and on liquid
  single stocks (8 bps) 104 bps. On major coins as a taker (20 bps, 8 years) the bar asks a net
  56 bps a day; 24 hourly bets cost 480. Many bets per day add power only for a trader whose
  per-bet edge beats the cost, which means market-making or latency, which bar or tick
  backtests cannot simulate credibly.
- **Short histories cannot pass, only refute.** Alternative data (about 12 years) and crypto
  order books (about 8) need a net IR of 1.7-2.1 to pass the pick bar with 80% power; what they
  can do is rule out published claims of IR 0.5-0.6 or more when nothing is there.
- **Options**: the variance premium is real but its size net of option spreads and crash losses
  leaves 1.5-3% at the mechanism bar over 30 years. The class is better used for descriptive
  questions the project already asks (what crash cover costs; #160, #167) than for edge tests.

## New kinds of input (money supply, the yield curve, policy expectations, news)

The owner also wants to widen the kinds of input, not only the amount of price data (sibling
lane `inputs-map-1` maps which input classes are tested). An input class is not a data class in
the sense of this table: a new input read against the **same** prices and years adds a new
**mechanism**, not new observations. Each such test has the power its price history gives (the
rows above: on 30-60 years of US data an MDE80 of IR 0.7-1.1 at the pick bar), and each one adds
a mechanism to the count, so the mechanism bar tightens slowly (0.10 / N) and the register's N
grows. A new input therefore raises the **number** of tests, each about as weak as the last; it
does not raise the power **per** test. It helps when it carries an effect larger than the price
signals tried so far (unknown until tested), or when it comes with its own long history across
many countries (for example policy rates or yield curves for 16 countries back to 1900), in
which case it inherits the power of the century-long rows (D) rather than of the six-asset book.

## Lead's calls (Desktop lead 2026-12-07, after review)

- **Shrinkage is a power-planning input only.** The haircut (0.5, 0.74 or 0.1 x published)
  sizes a card's expected chance and MDE; it never changes a pass line, a bar or a verdict.
- **New era: 0.74 central, 0.5 beside it.** A card that tests a genuinely new era (data before
  the original paper's sample, for example US stocks before 1926 or multi-asset series before
  1966) may plan power at 0.74 x published as its central case, but must show the 0.5 case next
  to it. Post-publication samples stay at 0.5. (Reviewer's note: "new" means new for the signal
  under test; the card's own sources, Baltussen, Swinkels and Van Vliet 2021 and Baltussen,
  Van Vliet and Van Vliet 2023, already used multi-asset data from 1800 and US stocks 1866-1925
  for the classic style premia.)
- **Counts**: main's 137 mechanisms, 29 tested by a strategy, 100 gates, bar 0.10 / 137 =
  0.00073 (below); no chance in this record moves by more than 0.002.
- **Follow-ups queued**: measuring the correlations from the cache instead of the assumed rho
  (DEEPER); the same map in the bar's difference form against `tsmom12` (WIDER).

## Reading for the next lanes (not adopted; the lead decides)

1. If the project acquires one data class for edge tests, the arithmetic favours **long monthly
   multi-asset, multi-country history** (D), then **broad futures with roll returns** (C2), then
   **stock-level prices with fundamentals** (H2 / A2 / B2). None makes a pick-bar pass likely; all
   give a fair mechanism-bar test of the effects with the best live record (style premia).
2. A test on a new era cards its haircut before the run (0.5 vs 0.74 decides between
   "could pass" and "decides" for D2); per the lead's call, 0.74 may be the central case there,
   with 0.5 shown beside it.
3. Intraday, crypto order-book, options and alternative-data lanes: only as cost or descriptive
   studies, or as kill-only refutations of published sizes, labelled so on the card.
4. New input kinds: test them where long multi-country histories exist, and count each as a
   mechanism.

## Post hoc notes and limits

- **Labels of F1 and F2 (post hoc).** The card's rule labels them "cleaner negatives only"
  because UB95 is below the published IR; but the published IR there is gross of costs while the
  test is net, so a net fail would not refute the gross claim. Read them as **NEITHER,
  cost-bound**. The results file keeps the carded label.
- F2's "published book" 15.8 is only the gross IR implied by 2 bps a half-hour bet over 49
  effective stocks, not a figure from the literature; the point is the 9.2 cost drag per stock.
- Every published IR is one rough reference point; rho for single stocks, regions, mixed
  futures and coins are assumptions with stated ranges; one haircut is applied to every class;
  costs are flat (no impact growth with size); latency and fill risk are outside the model.
- The pick bar is a difference over `tsmom12` in its own form; this lane uses the alpha /
  against-zero form (power-map-1's M2, tally-4's yardstick), which is kinder to a book
  uncorrelated with `tsmom12`. In the bar's difference form uncorrelated books need more.
- The table ranks classes; it does not predict any one test, and "what we already have" is the
  records' summary, not an audit of the cache.

Counts unchanged by this lane: main's 137 mechanisms, 29 tested by a strategy, 100 gates,
family bar p < 0.10 / 137 = 0.00073 (z 3.183). The card and run used main's 135 mechanisms (bar
0.00074, z 3.178); no chance in this record moves by more than 0.002 at 137 (D2 0.404 -> 0.402,
C2 0.294 -> 0.292), no label or rank changes. Tries: one `note` row.
