# bsv-bar-1: do the published global factor premia (1800-2016) clear the bar against trend? (card)

Lane `bsv-bar-1`, written 2026-12-08 about 01:10 UTC **before any return statistic of any BSV
series was computed** (no mean, SD, Sharpe, correlation or drawdown). Branch `bsv-bar-1` from
`origin/main` (8c30be30). Research only: files already in the data cache, read-only; no network.

What was seen before this card: `register/BAR.md` (rows through 2026-12-08 00:30),
`protocol.md`, `data-value-1.md` (#402), data-wide-3's record and loader (#401, open), the
`xs-century-1` card (template for the statistic and costs), survey-4's notes on the paper (R5:
definitions, the replication / new-sample split, and BSV's published new-sample Sharpe ratios for
equity and bond premia, quoted below), survey-9 row 6. Of the workbook itself: the sheet names,
the header labels, and per series the first and last month with a number and the count of
months (table below). No value was printed or read by an agent.

## Data and licence

Baltussen, G., Swinkels, L., and Van Vliet, P. (2021), "Global factor premiums", Journal of
Financial Economics 142(3), 1128-1154, doi 10.1016/j.jfineco.2021.06.030. Data: "Global Factor
Premiums_dataset with raw data series", Erasmus University Rotterdam, doi
10.25397/eur.14237024.v1, CC BY 4.0; the authors ask for explicit consent for commercial use.
This use is non-commercial research. Code reads the file through data-wide-3's pin
(`data-wide-3/bsv/2026-12-08`, sheet `Data BSV_JFE`); records show statistics only; raw rows
are never printed, logged or committed.

The sheet: 30 monthly long-short premium series, six factors (Trend, Momentum, Value, Carry,
Seasonal, Betting-Against-Beta) x five blocks (EQ equity indices, FI 10-year government bonds,
COM commodities, FX currencies, MA BSV's multi-asset composite). Spans (count of months with a
number): EQ, FI, FX and MA from 1800 (FI value 1872, FX value 1871, FX BAB 1801), COM from
1878-1879; all end 2016-12. Gross of costs (survey-4, R5).

## Question

On 1800-2016, does any BSV premium, or a combination of them fixed now, beat **trend on the
same instruments** by enough to clear the project's bar for a new pick, net of realistic costs?

## The comparator (fixed now)

BSV's own **Trend** series of the same block (EQ, FI, COM, FX, MA): a time-series momentum
book on the same instruments (12-1 month excess return, long when positive, short when
negative; survey-4). It is the closest `tsmom12` there is on these instruments. Differences
from the repo's `tsmom12` (long or cash, 12 months including the last, six ETFs): long-short,
skips the last month, monthly. The repo's own `tsmom12` cannot be rebuilt here: BSV publish the
premia, not the asset returns (Limits). Trend series are comparators (kind `baseline`), never
candidates.

## Candidates (all, by a rule fixed now: every non-trend series in the file)

1. **20 class premia**: Momentum, Value, Carry, Seasonal, BAB x EQ, FI, COM, FX, each against
   the Trend series of its own class.
2. **5 multi-asset composites** (BSV's MA column of Momentum, Value, Carry, Seasonal, BAB), each
   against BSV's MA Trend.
3. **3 combinations**, built here from the 20 class premia (BSV's MA columns are not used in
   them); a series enters a combination in month t once it has 24 months of returns before t;
   a combination exists in a month with at least 4 entered series. Weights, no optimisation:
   - `combo-ew`: equal weight of the entered class premia, as published (no rescaling),
     against `trend-ew` (equal weight of the entered class Trend series).
   - `combo-iv`: weights proportional to 1 / SD of each entered series' last 36 monthly returns
     ending t-1 (at least 24), summing to 1, against `trend-iv` (the same rule on the class
     Trend series).
   - `trend-plus-styles-ew`: equal weight of all 24 entered class series (20 premia and the 4
     Trend series) against `trend-ew`: does adding the styles to trend beat trend alone?

28 candidates, each a `variant` row: all count toward N. Comparators: 5 Trend series plus
`trend-ew` and `trend-iv` (7 `baseline` rows).

## Costs (fixed now; premia are gross)

BSV publish no turnover, so costs are a constant Sharpe drag per series, from three stated
priors: one-way cost c per unit of notional traded (asset class, era), one-way turnover T a year
per unit of gross notional (factor), and the annual volatility s of a gross-1 book (asset
class). Drag (annual Sharpe units) = T x c / s, subtracted from the month's return as
drag x SD(series) / sqrt(12), with SD the series' full-sample monthly SD (a scale only; the
Sharpe drag is the same at any scale).

| Asset class | c, 1981-2016 | c, 1800-1980 (x4) | s |
|---|---:|---:|---:|
| EQ | 5 bps | 20 bps | 10% |
| FI | 3 bps | 12 bps | 4% |
| COM | 10 bps | 40 bps | 12% |
| FX | 3 bps | 12 bps | 6% |

| Factor | Trend | Momentum | Value | Carry | Seasonal | BAB |
|---|---:|---:|---:|---:|---:|---:|
| T (one-way, per year) | 3 | 4 | 1 | 2 | 10 | 2 |

Sources and status: modern futures / forward costs of 2-3 bps one-way for bonds and FX
(pooled-2, as used by `xs-century-1`, which charged 5 bps on a 1950s-start panel); equity-index
and commodity futures somewhat dearer (stated). The x4 before 1981 is this card's assumption, in
the spirit of Hurst, Ooi and Pedersen (2017, "A century of evidence on trend-following
investing"), who charge higher costs before the futures era; their exact multipliers were not
checked offline. Turnover priors: trend and momentum signals change slowly (12-month windows),
value slowest, seasonality's same-calendar-month signal changes almost completely every month
(about full turnover monthly; 10 a year stated). These are priors, not measurements, and the
drag is the same function for candidate and comparator. Examples of the drag, 1800-1980: EQ
momentum 0.08, FI seasonal 0.30, COM trend 0.10; 1981-2016 a quarter of that.

- **MA composites**: return drag = mean of the available class components' return drags x
  (SD of the MA series / SD of the equal-weight mean of those components), so a diversified
  composite carries its components' costs at its own scale.
- **Combinations**: return drag = the same weights applied to the components' return drags.
- **Primary: 1x** the table. Robustness: gross (0x) and 2x.

## Statistic and bar (the bar's difference form, `register/BAR.md`)

Monthly returns; annual Sharpe = mean / SD x sqrt(12) (premia are self-financing, so excess
returns). On the months both series have a return:

- **d = SR(candidate, net) - SR(comparator, net)**.
- **SE(d)**: the larger of (i) a paired stationary bootstrap (Politis-Romano, mean block 12
  months, 2,000 draws, seed 20261208) and (ii) the Jobson-Korkie / Memmel formula for two
  correlated Sharpe ratios under iid normality. **z = d / SE.**
- **Pick bar: z >= 4.72** (BAR.md: N 1,189, N_eff 539 at measured rho 0.55, DSR 0.95), not
  lowered for the different data or comparator. The ONC end (z 3.27) is shown beside it.
- **Mechanism (family) bar: z >= 3.18** (one-sided p < 0.10 / 137, main's 137 mechanisms,
  `gate-null.md`), reported, informational.
- Reported, not deciding: the alpha form (OLS candidate on comparator, IR = a / SD(e) x
  sqrt(12), Newey-West t, lag floor(4 (n/100)^(2/9))); the correlation; each side's Sharpe;
  gross and 2x numbers; d in the two sub-samples below.

### Out-of-sample split (BSV's own, survey-4, R5)

- **Replication sample 1981-01..2011-12**: the period the original single-asset-class studies
  covered, as BSV define it.
- **New sample 1800-01..1980-12 plus 2012-01..2016-12**: before the original literature's
  samples and after them. This is new for the original papers, **not for BSV**: they published
  this whole sample (so planning uses 0.5 x published, below).

## Verdict rules (fixed now)

- **Pass** (a variant): z >= 4.72 at 1x costs on the full common sample **and** d > 0 in the
  new sample **and** d > 0 in the replication sample. Even then it is not a pick: BSV premia are
  long-short paper portfolios (owner decision B7: no shorts in the paper book), data end 2016;
  it would be a case for the lead and a candidate for a test on tradable series.
- **Near**: 3.18 <= z < 4.72 at 1x (clears the mechanism bar, not the pick bar).
- **Fail**: z < 3.18.
- **Cleaner negative** (per variant, on fail): the one-sided 95% upper bound of d (d + 1.645 SE)
  is below +0.31, the bar's close-rule edge over `tsmom12` (BAR.md): the data rule out an edge
  of the size a pick needs. **Strong cleaner negative**: that bound is below 0 (the data rule out
  any edge over trend on these instruments).
- Gross, 2x and sub-sample numbers describe; they never turn a fail into a pass or back, except
  the two sub-sample conditions of a pass.

## Power (planning only; 0.5 x published, data-value-1's lead call: this is not a new era for BSV)

SE of a Sharpe difference over Y years is about sqrt(2 (1 - rho) / Y): over 217 years 0.096 at
rho 0, 0.080 at rho 0.3 (equity and bond premia), larger on the 138 commodity years (0.12). The
d needed for 50% power: 4.72 x SE = 0.38-0.45 at the pick bar, 0.25-0.31 at the mechanism bar.
BSV's published new-sample Sharpe ratios (survey-4) put most premia **below** their class trend
(equities: trend 0.75 against carry 0.68, seasonality 0.60, BAB 0.34, momentum 0.37, value
0.27; bonds: trend 0.49 against seasonality 0.73, carry 0.44, momentum 0.31, value 0.28, BAB
-0.02), gross. The one published gap in a candidate's favour is bond seasonality, +0.24 gross;
at 0.5 x published (0.37 against 0.49) it turns negative, and seasonality has the largest
cost drag and loses its premium under BSV's one-month signal lag. **Expected chance of any pass
at the pick bar: under 1%; at the mechanism bar a few percent at most.** The combinations add
width (data-value-1's D2: N_eff about 3.6, plausible-top IR 0.28 in alpha form) but trend is
part of the same diversification, so d is expected near 0. What the test can buy: cleaner
negatives (published, replicated series, no construction choices of ours) over 217 years.

## Tries

28 `variant` rows (1x costs, the full common sample; the Variant cell carries z, the gross and
2x z, and the sub-sample d), 7 `baseline` rows, and `robustness` rows for gross and 2x of the 3
combinations. Every row counts toward N as its kind does.

## Counting proposal (published premia; the lead decides)

Mechanisms per premium family, not per series: trend is `tsmom12` itself (none); momentum and
value are the mechanisms of `xs-century-1`'s style book; carry is `ts-carry`'s; seasonality is
`seasonal-20y`'s; **BAB (low-beta / leverage-constraint premium) has no mechanism in the count
yet**: +1 mechanism (138), tested by a strategy (30), no gate (not a gate test). Bar after: 0.10
/ 138 = 0.00072 (mechanism-bar z 3.19; the record's z lines use 3.18, the card's bar).

## Limits known now

- Survivorship of markets: BSV's 1800-1900 universe is the markets whose data survive (mostly
  the UK, US, France and a few others); markets that failed (for example Russian, Chinese or
  German bonds and stocks in wars and hyperinflations) are absent or truncated.
- Data splicing: early series splice several historical sources (survey-9: paid historical
  databases, Jorda-Schularick-Taylor, publisher A, a terminal vendor); averaged or stale early
  prices raise autocorrelation, which flatters trend and momentum.
- Look-ahead: whether each signal used only information public at the time (for example
  dividend yields and real yields with publication lags) cannot be checked from the premia;
  BSV's own one-month-lag robustness leaves trend and carry but removes seasonality (survey-4).
- Comparator: long-short 12-1 trend, not the repo's long-or-cash `tsmom12`.
- Costs are priors (no turnover published).
- Ends 2016: no overlap with the live record or the held-out year.
