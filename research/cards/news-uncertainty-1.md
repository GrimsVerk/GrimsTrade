# news-uncertainty-1 card: does news-based economic policy uncertainty (Baker-Bloom-Davis newspaper counts), against its own past five years, forecast the US market's next-month excess return? Gate W111 `news-uncertainty`, fixed here

Lane `news-uncertainty-1` (WIDER, desktop lead 2026-12-08; a new input class "news counts", the
owner's theme; inputs-map-1's `news-uncertainty-count`, PR #408). Written 2026-12-08 (UTC, from
about 05:25), **before any dose value was printed and before any dose-outcome number was
computed**. Gate id **W111** (given by the lead, 05:30 UTC). No replication leg is carded here
(no non-US news count is cached; see Follow-ups).

## What was read before this card (coverage only; no values)

- **Baker, Bloom and Davis, Economic Policy Uncertainty** (`snaps.DW3_EPU_PIN`, cached by
  data-wide-3, PR #401; CC BY 4.0 on the data pages; the sheet's own note: "These data can be
  used freely with attribution to the authors, the paper, and the website"; cite Baker, Bloom and
  Davis 2016 and www.PolicyUncertainty.com). Coverage printed (labels, first and last month,
  counts; no value): `US_Policy_Uncertainty_Data.xlsx` sheet `Main News Index` (`Year, Month,
  News_Based_Policy_Uncert_Index`), 1,523 monthly rows 1900-01 .. 2026-11, one series; sheet
  `Legacy Three Component EPU` 503 rows 1985-01 .. 2026-11 (three-component index, its own copy
  of the news-based index, and the forecaster-disagreement and tax-expiration parts);
  `EMV_Data.xlsx` 45 Equity Market Volatility trackers, 1985-01 .. 2026-11;
  `Categorical_EPU_Data.xlsx` 12 category indices 1985-01 .. 2026-11.
- **SF Fed Daily News Sentiment Index** (`snaps.DW3_SFFED_PIN`, `news_sentiment_data.xlsx`):
  17,123 daily rows 1980-01-01 .. 2026-12-06, one series. Its `Methodology` sheet (read in
  full): "the day fixed effects from the following regression, indexed by article" of each
  article's positivity score on a sample-day effect and a newspaper-by-type effect; details in
  Shapiro, Sudhof and Wilson, "Measuring News Sentiment", FRBSF WP 2017-01 (2020 version); "As
  of April 2021, the series was updated to use underlying data from Factiva" (24 newspapers
  listed).
- **French factors** monthly and daily (`snaps.FRENCH_PIN`), as W106. No Yahoo file and no
  request to any Yahoo host. No P8 file. No network: cached files only. No module
  from p8-exit-1's section 5 list is run or imported (the gate machinery is rebuilt from the
  pure helpers of `wide27`, `wide28`, `gatenull2`, `gatenull6`, `smoothscreen1`; `wide55` is not
  imported because it imports `macro` and `wide53` at the top).
- Records read: `money-growth-1.md` and its card (the design copied here), `data-wide-3.md`
  (data cards: EPU and EMV "revised over time: no vintages"; SF Fed sentiment "revised as the
  model is re-estimated: no vintages"), `inputs-map-1.md` (class 7, sketch 5), `gate-null.md`
  rows of W25 and W34, `wide-11.md` (F1, F2), DECISIONS 2026-12-08 (F1 waiver) and 2026-12-07
  (pre-window line).

**Seen before (the honest list).** W34 `panic-words` (share of articles with "panic", American
Stories 1927-1963): t +1.19 against its predicted b < 0, i.e. fear words in the news were
followed by *higher* returns; that leans toward b > 0 here on the overlapping years. W25
`act-haven` (GPR acts, a newspaper count; wrong sign, on havens). Brogaard and Detzel (MS 2015)
report that EPU forecasts higher US market excess returns over 1985-2012 `[memory]`; Pastor and
Veronesi (JFE 2013) give the theory of a policy-uncertainty premium `[memory]`. EPU's big
episodes I know from memory: the 1930s, wars, 9/11, the 2008-09 crisis, the 2011 debt ceiling,
2016-2019 elections and trade policy, the 2020 pandemic spike (the market rallied from April
2020) `[memory]`. The 2020 and 2008-09 episodes are shown with and without; the 1929-1932 fall is
shown without.

## Look-ahead in the text measures (the owner's rule for text inputs)

Only dictionary/count measures fixed by their authors, no language model:

- **EPU (news-based) is a count.** An article counts if it has a term from each of three sets:
  E {economic, economy}, P {congress, deficit, Federal Reserve, legislation, regulation, White
  House, and variants}, U {uncertain, uncertainty}; the monthly count in each newspaper is scaled
  by its total articles, standardised per paper and averaged `[memory: BBD 2016]`. No model is
  fitted. The **term sets were chosen by the authors with a human audit of articles over the
  sample** (working paper 2012-2013, QJE 2016) `[memory]`: the words were fixed after most of the
  sample, chosen to match human readings of uncertainty, not returns. That is a mild look-ahead
  in the dictionary's choice; rows from 2013 on are after the dictionary was fixed (a shown
  cell).
- **The 1900-1984 part** of `Main News Index` is the historical index (fewer newspapers, built
  from archives around 2014-2016) spliced to the modern index `[memory; the splice method is not
  in the file]`. It is a retroactive count of text that was public at the time.
- **Revisions.** EPU is re-normalised (and its newspaper set has changed); there are no vintages.
  A common multiplicative re-scaling cancels exactly in the dose below (a log minus its own
  trailing mean); a change of newspaper mix does not. Stated as a Limit, not fixable here.
- **SF Fed sentiment is model-based in the lexicon sense:** each article's positivity comes from
  a sentiment lexicon the authors built for news (combining existing lists such as
  Loughran-McDonald 2011, itself built on 1994-2008 filings, with their own news lexicon,
  evaluated against human ratings) `[memory: Shapiro, Sudhof and Wilson 2017/2020]`, then a
  fixed-effects regression re-estimated on the whole sample at each update (no vintages; the
  April 2021 switch to Factiva recomputed the history). **The lexicon was fixed after 1980-2016,
  so it is look-ahead for those years; it is shown only**, on all rows and on rows 2017-01 ..
  2025-08 (after the 2017 working paper), never gating.
- **EMV fails F2** (the story is that it follows the market: articles on stock-market
  volatility, scaled to the US equity implied-volatility index (P10 a) `[memory: Baker, Bloom, Davis and Kost 2019]`): shown only.

## Lead's waiver and the economic channel (F1 waived; F2 kept)

wide-11's F1 is waived by the lead for this information-class lane; the placebo gate and the
family bar stay, and the test counts toward N. Channels by which a public monthly count could
still predict next month's excess return:

1. **Risk premium (primary, the predicted sign).** Policy uncertainty is a priced state:
   investors demand a higher premium when the government's next move is uncertain, because
   policy news is a non-diversifiable risk (Pastor and Veronesi 2012, 2013 `[memory]`). High
   uncertainty, then a lower price now and a higher expected return. The market's own path
   (c12, c1) and realised volatility (rv) are controlled, so the dose counts only as the part of
   news uncertainty the market's own history does not show.
2. **Slow diffusion.** A monthly index computed from many papers summarises dispersed text that
   no single reader sees whole (Hong and Stein 1999 `[memory]`).
3. **Limits to arbitrage.** Timing the whole market on a noisy monthly signal is one
   undiversifiable bet (Shleifer and Vishny 1997 `[memory]`).

**F2 (not waived): passes with controls.** Newspapers write more about uncertainty after the
market falls, so the dose reacts to price; the controls c12, c1 and rv (the market's own 12-month
and 1-month return and realised volatility, fixed here) take that part out. EMV fails F2 and is
shown only.

**The other hypothesis (shown, not gating):** news sentiment predicts returns (behavioural).
High sentiment, then overpricing and lower later returns (b < 0); the premium reading also gives
b < 0 (good news = low risk). Shown as SF Fed cells, with the look-ahead flag above.

## Predicted sign (memory-based priors, marked)

- For b > 0: Pastor and Veronesi (2012, 2013); Brogaard and Detzel (MS 2015, EPU 1985-2012,
  in sample); Manela and Moreira (JFE 2017, NVIX 1890-2009, a fitted text model, mostly through
  war and government terms) `[memory]`; W34's seen wrong-sign t (+1.19, the premium side).
- Against: EPU is heavily studied (data-wide-1 scored it 3, "heavily studied, fails unseen");
  the post-2012 record is short and, as far as I know, not established `[memory]`; Bekaert,
  Hoerova and Lo Duca-style decompositions put most of uncertainty's return link in the
  volatility the controls already hold `[memory]`.
- **Predicted sign fixed: b > 0** (higher news-based policy uncertainty than its own past five
  years, higher US excess return in the month after it is known).
- Prior after the haircut: weak (inputs-map-1: P 2, O 1, rank 5 of 5).

## W111 `news-uncertainty` (frozen)

- **Source.** `US_Policy_Uncertainty_Data.xlsx`, sheet `Main News Index`, column
  `News_Based_Policy_Uncert_Index` (E(j), month j), 1900-01 .. 2025-08 (no dose month after
  2025-08; train only).
- **Dose.** **D(m) = ln E(m) minus the mean of ln E over m-60 .. m-1** (the five years before;
  all 60 months needed). Defined from 1905-01. Why demeaned: the index splices a historical and a
  modern newspaper set and its coverage norms drift over 125 years; a log minus its trailing mean
  removes any common re-scaling and slow coverage drift, and keeps the spikes the channel is
  about. Five years: EPU spikes last months, and 60 months is about one business cycle. ln level
  is a shown cell.
- **Release.** BBD publish month m early in month m+1 `[memory]`; wide-28's timing has row m
  enter at the end of m+1, so the dose is known about a month before entry.
- **Outcome and controls** (wide-28's monthly design, as W96-W106): y(m) = French Mkt-RF (%) of
  month m+2 (h = 1). Controls c12 = sum of Mkt-RF over m-10 .. m+1; c1 = Mkt-RF of m+1; rv = ln
  of summed squared daily Mkt-RF over m-1 .. m+1; constant. NW t, 2 lags.
- **Rows.** m from **1927-05** (the first month with c12 from French data; D(m - 103) is defined
  from 1913-08) to **2025-08** (French data read to 2025-10). Seed **6111**. Regime lines
  (`gatenull6.regime_flag`, descriptive): mid-sample cut **1976-07-01**; the #272 cut 2009-01-01
  and the splice 1985-01-01 shown. Pre-window line (DECISIONS 2026-12-07) in the dry run.
- **Placebos.** (1) Earlier-dose calendars D(m - k), **k = 25, 27, ..., 103 months (40, odd)**,
  controls at m. (2) 40 surrogates (`gatenull2.surrogate_doses`) of D on its full monthly series
  (1905-01 .. 2025-08), IAAFT if |end - start| / SD > 1, else phase (the end-gap rule); gating if
  the dry run's lag-1 acf of D >= 0.8; the other family shown.
- **Pass (all).** b > 0; NW t >= +2; rank of t <= 2 of 41 earlier-dose calendars (most positive =
  1); rank <= 2 of 41 surrogates when gating. Kill-only against the family bar (smallest rank p
  1/41 is far above 0.10 / N). Single-series gate: #284's S-null kill does not apply.
- **Dry run** (printed and pushed before the real run): rows, D's coverage, SD, acf1, end gap,
  family, rho_k for every k, corr(D, c12), corr(D, rv), the regime lines, the pre-window line,
  the smoothing screen, and a source check: on 1985-01 .. 2025-08, the correlation and the mean
  log ratio of `Main News Index` against the legacy sheet's `News_Based_Policy_Uncert_Index`
  (statistics only, no rows).
- **Shown cells (not gating; fixed here).**
  1. Horizon 12 months (Mkt-RF of m+2 .. m+13), NW 12.
  2. No controls.
  3. Rows 1927-05 .. 1984-12 (historical index; outside Brogaard-Detzel); 1985-01 .. 2012-12
     (Brogaard-Detzel's years); 2013-01 .. 2025-08 (after the dictionary was fixed).
  4. ln E(m), not demeaned, as the dose.
  5. Without rows 2020-03 .. 2021-12; without 2008-09 .. 2009-06; without 1929-10 .. 1932-12.
  6. Source check: the legacy sheet's news-based index, same transform, on rows 1990-01 ..
     2025-08, beside the main source on the same rows.
  7. EMV: `Overall EMV Tracker`, same transform (ln minus trailing 60-month mean), rows 1990-01
     .. 2025-08 (fails F2: shown only; b > 0 would be the volatility-premium reading).
  8. SF Fed news sentiment: S(m) = mean of the daily index over month m; dose S(m) minus the mean
     of S over m-60 .. m-1 (no log: the index takes both signs); rows 1985-01 .. 2025-08 and
     2017-01 .. 2025-08; predicted b < 0 for this cell; lexicon look-ahead before 2017.
- Machinery: `wide28.build` / `fit` (NW through `gatepower.dk_fit`), `gatenull2.surrogate_doses`,
  `gatenull6.regime_flag` / `dry_run_line` / `pre_window_check`, `smoothscreen1.screen`; the gate,
  rank and report code of `wide55` (`Gate`, `run_gate`, `cell`, `result_block`) copied into
  `research/lib/newsunc1.py` unchanged in logic, without its P8-reading imports.

## Tries

W111 is one row in `research/tries.md` (kind `note`, as W96-W106). The dry run is not a try.
Shown cells are reported in the gate row and the results file.

## Guesses (before any number)

- acf1 of D about 0.75-0.85 (monthly news counts minus a slow mean), end gap below 1, so phase
  surrogates; gating if acf1 >= 0.8.
- t between -1 and +2; P(pass) 4%.

## Counting (proposal; the lead decides)

- **W111 proposed new**: policy uncertainty as a priced state (Pastor-Veronesi), read from
  newspaper counts. Reviewer options: W34's mechanism (fear words in the news; the same input
  class, a different word set and a predicted sign of the opposite side), or the uncertainty
  premium of W24 / W66 / W103 (forecaster or inflation uncertainty, on bonds).
- No replication leg here. Count carried in (`gate-null.md` on `main` 8ef8580, recounted at
  launch): **138 mechanisms, 29 tested by a strategy, none passed; 105 gates, six kill-only
  passes (W32, W36, W45, W53, W73, W99), all six killed by their replications; bar 0.10 / 138 =
  0.00072.** Pending elsewhere (not in this count): W105, W107-W109. As proposed here, on top of
  main: +1 gate, +1 mechanism.
- Do not redo after the fact: no other windows, horizons, transforms, categories, newspaper
  sets or dictionaries once a gate number is seen; shown cells are shown, not gates.

## Follow-ups (not part of this test)

- inputs-map-1's original sketch (the BBD core terms counted on American Stories 1925-1963 with
  panic-words-1's pipeline) is a different corpus for the same question; it overlaps W111's
  1927-1963 rows and would not be independent of them.
- A non-US replication would need the BBD country indices (not cached).
