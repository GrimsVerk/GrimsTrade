# Research summary (2026-11-25/26, night 6; updated 2026-12-16)

Every research record in one plain-language table, by theme: [`INDEX.md`](INDEX.md).

The live rule is `tsmom12`: hold an asset only while its price is above where it was a year ago,
otherwise cash. "Sharpe" below means return per unit of risk (higher is better). Agents now merge
and run this repo and decide everything technical (since 2026-12-07); open pull requests are
listed under "Still open".

## What we know now

- **The rule is crash insurance, not an edge.** It earns about what simply holding the same six
  assets earns (2010-2025: Sharpe 1.11 each, #74, #78). What it adds is smaller losses in long
  bear markets.
- **On stocks the insurance is real, and since 1927 the evidence is timing; on older stock data the timing is not shown.** It avoided
  0.50 of each fall, against 0.27 for the same exposure at random dates (#87). In 21 US market
  falls of 25% or more since 1927 it lost less than holding in 20 (20 of 20 not tied; 1933, held
  throughout, is a tie; 50 episodes when industry-only falls are added, 37 under strict
  grouping). In 13 other developed markets since 1966: 17 of 19 effective falls (17 of 17 not
  tied; 2 ties where the rule held throughout, Hong Kong 1989 and Japan 2024; ties counted as
  ties since #218), not independent of the US falls (#90). It is cheaper than simply holding less
  in direction in every era and market, but statistically shown only for 1927-1961 and the
  developed-market price indices; since 2002 not shown (p 0.19). Out of sample on annual data
  for 1870-1965 it holds in slow falls only (#186); its timing statistic is consistent with the
  early annual data's autocorrelation, so the timing part there is not shown (#192). That
  autocorrelation is not documented averaging, and post hoc about half to two thirds of it is
  common across countries; its origin is open, so before 1966 any pooled timing test needs a
  null that keeps the autocorrelation (#204). Independent monthly UK data for 1709-1866 agree
  on the count (7 of 7), with the same autocorrelation caveat as the annual JST data (#212).
  The annual JST timing rests on last year's return: a year-older signal removes it (S 0.72 ->
  0.37, p 0.73); averaged prices barely move the 12-month timing on US 1885-1925 (#220).
  London equities 1869-1926 (P1): timing beyond autocorrelation on a stale-price-filtered
  index (p_cl 0.001, 13 clusters) and on the unfiltered index one rung lower (p_cl 0.035, 9
  clusters), but not at the unfiltered index's own threshold (p_cl 0.11, #415). The filter
  splits the same fall windows into more, shorter clusters rather than raising the gap in the
  same falls. One data set scored about 16 ways: fragile, threshold- and
  construction-dependent; own-vol not run (index too smooth) (#415, #571). Drawing groups
  jointly (#456's nulls) does not remove the filtered index's timing (p_J 0.001), but the card's
  validity check failed (the joint worlds cluster no more than the per-segment ones), so by its
  own rule the wording stays as it was (#599).
  The raw US railroad share index 1857-1870 (P15 series 1) has one fall, too few to score
  (#407).
  **Bond insurance: exposure only on rate-driven falls (#219, #225); on 1870-1926 sovereign
  credit slides (private dataset P1, 13 clusters) trend shows timing beyond autocorrelation,
  also with countries drawn jointly (#456), which rules out same-month co-movement but not the
  crisis calendar itself; the gain is handed back in the rebound (#399).** That last reading is
  one sample, a sterling holder, 13 clusters, cluster-level p 0.01-0.05. On P1's corporate and
  railway bonds (country medians of many lines) there are too few falls to test private credit
  (#565); issuer by issuer on P1's railway debentures it holds (120 falls in 10 clusters
  1875-1926; per fall beyond joint worlds, per cluster at the 10% level; fragile: price only
  (coupon credited in default not ruled out) loses it) (#577). 7 of those 10 clusters overlap
  the sovereign calendar, so it is not independent of the sovereign reading. All three timing
  readings (#399, #456, #577) carry size flags on synthetic stale-quote noise (#625, #629; upper
  bounds on the synthetic worlds only; whether the real quotes carry such memory was not measured,
  and #629 calls stale quotes of some size plausible for 1870-1926): they stand, but need a
  replication before anyone leans on them (CoS ruling 2026-12-15); the records suggest one with a real-data memory check
  (#625, #629).
  On floating currencies no timing is shown. Norwegian bonds 1823-1984 do not hold (4 of 11 falls of 5%), UK
  consols 1867-1926 are in between (9 of 10; share 0.42 against 0.24 fixed, p_rot 0.069, not
  shown) (#219); JST bonds in 14 countries lost less in 9 of 12 falls of 10%, timing gap below
  the null medians (#225); floating currencies 1791-1970 lost less in 10 of 11 clusters, by
  exposure only (#222). The literature (#216) agrees where it compares with holding (about
  holding's return, smaller worst falls); the century studies score long-short books against
  zero, and Lempérière et al. (2014) is the strongest counter-evidence, with no stale-price
  check. On the S&P 500 since 1986 it was far cheaper
  insurance than buying puts (#160). Scored as a crash warning, the exit has real skill on US
  stocks since 1927 (hit rate 0.49, false-alarm rate 0.21; Peirce score +0.28 against -0.01
  for the same warnings at random dates) and none on gold, bonds or coins (#182).
- **But it has a price.** It buys back late, so the year after the low hands most of the gain
  back, and it trails holding in calm markets too, by about 2 points a year. Since 2002 the fall
  gain and the late buy-back about cancelled, so the calm drag is most of the cost: it left it
  about 1 point of growth a year behind holding on the broad US index (S&P 500 total return 0.7
  with idle cash at bills, 1.0 with cash at 0; the French US market 1.1-1.4) and about 2 on single
  industries (mean of 10: 1.6-2.0; from about 1 ahead to 4 behind by industry) (#162). That calm
  drag is false alarms (partly by construction: calm is defined by hindsight), not a slow buy-back
  after real falls: all of it comes from exits on dips that never became 25% falls, bought back
  higher, where the re-entry costs about twice what the exit saved; trading costs are 0.02-0.05
  points a year (#203, descriptive). On the US market 1927-2001 it is only the premium given up
  while out (8-9% of calm time); on US stocks since 2002 it is mostly one- or two-week whipsaws,
  and bad timing is half to three quarters of it; on bonds and gold it is long time out (TLT 25%,
  GLD 20% of calm time). Per asset, the net of fall gain, buy-back and calm drag (#214,
  descriptive, cash 0): about break-even on the long US stock record (French US market
  1927-2025 -0.10 a year, +0.66 with idle cash at bills), on QQQ positive only because its
  window starts at the 2000 peak (+1.06; since 2002 -1.48); not paid on bonds (TLT -1.48,
  30-year since 1978 -2.12), gold (GLD -2.33) or coins (BTC -3.72, ETH -3.55). The timed
  book's worst drawdown (37.4%, 2018-2020) is a coin drawdown, deeper than the untimed book
  over the same dates (27.1%). As a warning it pays only for someone whose protection costs
  about a tenth to a third of the loss it prevents; on the US market a plain holder sits at the
  top edge of that band, where it is worth about nothing (value +0.06 of a perfect warning; in money -0.01;
  pooled 11 series +0.01 / -0.04; SPY and QQQ +0.17 / +0.20, but -0.05 / +0.05 in money), and the
  largest block of false alarms is the rebound after the low (#182). It fails in fast crashes of
  three months or less (1987, 2020). Faster buy-back rules did not fix this: early rallies look
  just like the bottom (#94, #96, #103; per fall `e4` too, #178). Neither did faster risk
  dials (#251, #253, #256, #266; see the sizing item below).
- **Fast-crash cover can be bought, but it has not paid.** Puts while trend is in cost about 2.9
  points of growth a year against `tsmom12` (#165). US equity implied-volatility index (P10 a) calls are the best cover tested for the
  falls trend misses (21.9 log points avoided per fall, against trend's 6.9), but over 2006-2025
  they were a net cost even with 2020 (Sharpe d -0.09 against `tsmom12`); 2020 is the only fall
  that comes near paying for them, and without it they cost about 4 points of growth a year
  (d -0.31, z -2.32) (#167). Buying them is a bet on the next fast crash from a calm level.
- **`e4` is no longer an open lead: its stock-market lead did not carry to independent data**
  (#198). `e4` (an ensemble of 1/3/6/12-month signals) led `tsmom12` by +0.063 Sharpe a market
  on 41 stock markets (#142; with bonds and currencies pooled +0.045, z 1.43, #159). On four
  stock markets before 1927 (US, Britain, Germany, France; 171 market-years that overlap no
  scored series in time) it trails: -0.065 a market (SE 0.041, z -1.59), one-sided upper bound
  +0.002, ahead in 1 of 4. It leans on Germany (without it +0.001) and the test had little power
  (0.26), so it does not show that `e4` is worse; it shows that an edge as large as the
  41-market one is unlikely there. By its card `e4` is now "no evidence of an edge on stocks in
  general". Five Nordic and Irish markets since 1975 (not deciding; their years overlap the 41)
  give +0.067 (z 1.18): the lead may belong to the post-1975 crash calendar, a reading on 4 and
  5 markets, not a finding. Where the old lead came from stays as described (#168, #178): mostly
  the year after a market's low, where the faster legs buy back earlier; per fall that buy-back
  leaks like the old re-entry rules, and its partial exits pay for the bear-market rallies it
  buys and cost in calm markets.
- **Gaining in a crash needs shorts (bets on falls) across many markets.** That is how real
  trend funds gain in crashes (#83). Added to `tsmom12` without leverage, such a book gained in
  2008, 2020 and 2022, but cut Sharpe from 1.21 to 0.97 (#89). A risk choice, not an edge; the
  paper broker holds no shorts for now (answer B7).
- **Sizing by recent swings is the best-looking risk dial, but not a proven edge.** Re-run with
  no look-ahead, own-vol targeting kept Sharpe 0.97 (24% average share) and 1.04 (66%) against
  `tsmom12`'s 0.94 over 1994-2025. A lead of +0.03 to +0.10 is about one paired standard error
  (about 0.1) or less: noise (#110). Pooled over 41 other stock markets its 70% form leads by
  +0.022 a market, not shown (#142); on bonds and currencies it is -0.010 and killed: "equity-only
  at best" (#159). On independent pre-1927 stocks (US, GB, DE, FR; 171 market-years) it trails
  by 0.007 (SE 0.021, upper bound +0.028): not shown, not contradicted; combined with the 41,
  +0.012 (SE 0.013), not distinguishable from zero. The reading stays "equity-only at best,
  unconfirmed", and those data are now spent for own-vol (#231) (left: P1, which waits on
  the owner, and publisher D railroads before 1871, whose cached file is a smoothed curve: the raw index
  needs a manual download, #242). Where the lead comes from (#172, descriptive): not holding less and not the
  leverage effect, but risk removal. On stocks the sleeve earns about the same in volatile as in
  calm spells at twice the variance, so cutting then removes risk, not return (risk channel
  +0.024 a market); it gains in falls `tsmom12` is still in and pays some back in rebounds and
  calm markets. On the commodity currencies, whose trends pay while volatile, it loses (-0.123 a
  market, through the mean channel). It now trades as a paper book, `own_vol_70` (#135), but
  **that book holds a fixed 70% until its own 52-week sigma exists, about 2027-01** (#357,
  `docs/DECISIONS.md` 2026-11-24): hedge-books-1's replay of the live module (1.05, worst loss
  27.7% on 1994-2025) was that fixed-70% `tsmom12`, not own-vol; with its inputs present the
  live code gives the research form's 1.20 / 15.1% (the module matches the rule). Its forward
  record from 2026-11-25 is a fixed-70% record until then (owner decision below).
  **A faster dial does not fix the fast-crash weakness; three tries are dead, each for its own
  reason** (six assets 1997-2025, each against slow own-vol at the same average share, US
  1930-1993 agreeing). An adaptive-conformal loss cap is calibrated on average but misses 21-38%
  of fast-crash weeks: it learns only from misses, so it cuts after the fall (no fewer cap
  breaches, deeper worst loss; #251). A 10-day risk forecast cuts the loss inside five fast
  crashes by about a third (0.186 against 0.278), but gives it back in the 91 days after the
  low and costs 2.9 points a year in calm markets (Sharpe d -0.18, SE 0.07; #253). A timed
  re-share after that cut keeps the crash saving and puts crash plus rebound ahead of slow
  own-vol (+0.040 against -0.001), but the cut's first weeks in calm-market spikes still cost:
  d -0.063 (SE 0.054), a narrow fail on the Sharpe rule (K3) (#256). On 23 non-US single stock
  markets both are dead too, each narrowly (#266): there the fast cap keeps a net gain through
  the rebound (crash loss 0.72 of slow own-vol's), but the calm-day drag (2.2 points a year)
  still decides: pooled d -0.029 (SE 0.032), ahead in 8 of 23 markets where 9 were needed; the
  re-share is level on Sharpe but cuts only 23% of the crash loss (25% needed). The drag is not
  only coins, but smaller without them (-0.03 a market against -0.13 on the six). On 26 single
  non-stock daily markets (Treasuries, FX, euro bond ETFs, commodities) the fast cap is dead too
  (#347, D -0.062), and at the fast book's own share the cost is real, not "holds less" (#358:
  D -0.057, SE 0.035, against a share-matched twin, pooled; the share gap explains +0.006; by
  class only US Treasuries and bonds together are clearly below zero). Resetting
  own-vol daily or weekly instead of monthly changes nothing (US 1930-1993 +0.005, SE 0.013;
  41 markets -0.003, SE 0.003; #263). Caveat for this whole line: every book in #256, #263 and
  #266, and the slow own-vol twins in #251 and #253 (whose fast and conformal books used an
  expanding k, which favours the twin), size with one k solved over the whole window
  (in-sample: fair between books of the same rule, not tradable); on the six that choice alone is worth +0.035 Sharpe to a slow own-vol
  twin (post hoc, #263), so the old "+0.05 for daily own-vol" side note was not about the
  reset frequency. kfair-1 (#267) measured it: the one-k rule flatters a book's own Sharpe by +0.03 to +0.06 on
  the six, +0.015 pooled and about 0 on the US 1930-1993; it moves a difference by at most
  0.026 when both books use it and by 0.035-0.047 (toward the twin) when only the twin does. No
  Sharpe condition flips; #266's fast cap would have 9 of 23 markets ahead instead of 8
  (description only). On synthetic series with known truth (#369, methods), rule C (the
  constant in-sample k) favours a fast own-vol book over rule X on 10-19-year histories even
  with no edge: the fast-minus-sigma52 difference is flattered by +0.012 to +0.042 (+0.005 to
  +0.011 at 50 years). That explains about +0.013 (post hoc, no SE) of #347's +0.047 rule-C
  minus rule-X gap; no verdict in any record changes. rulec-speed-2 (#382, post hoc, methods)
  split that synthetic gap with an oracle constant k: over the 12 short cells (10-19 years) it
  averages **+0.007 from rule C's in-sample k and +0.021 from rule X's short-history handicap**
  (the monthly expanding k costing the fast book Sharpe); that average split is the robust
  finding (lead's call), while the card's per-cell count (handicap material in 6 of 12 short
  cells, 8 needed; rule C's part in none) reads "mixed", partial support for the handicap,
  and the 6-of-12 count is fragile. A 3-year warm-up, 3 more years of history, a 3-year rolling
  window or a yearly re-solve do not remove the handicap. Volatility-dependent models
  (GJR-GARCH-t, with and without a volatility-tied drift, fitted to #347's 26 markets) do not
  reproduce the real gaps (expected pooled +0.014 / +0.015 against the real +0.048, 99th / 96th
  percentile; currencies +0.004 / +0.011 against +0.041); the record names trend, absent from
  both models, as the remaining candidate. Reading note adopted by the lead (descriptive, not a
  rule; rule X stays the headline), **reworded after #382**: for fast-vs-slow pairs on fewer
  than 20 years, the rule-C vs rule-X gap is expected to favour the fast book by about
  0.015-0.03 per market even without edge, mostly from rule X's short-history handicap and
  partly from rule C's in-sample k; a rule-C pass within that distance of the line is no
  evidence, and a rule-X fail within it is only weak evidence against the fast book. Trend is
  not it either (trend-dgp-1, #386, post hoc, methods): fitted monthly trends on the same GJR
  (an AR(1) or a two-state switching drift) give an expected pooled gap of +0.021 / +0.024, and
  block bootstraps of the real returns +0.022 / +0.016, against the real +0.048; none reaches
  the card's 0.026 line for "a material part beyond history length" (the switching drift's wider
  spread puts the real gap at its 90th percentile, "reproduces" by the card, but its centre
  stays low). History length, volatility dependence, trends and the returns' own
  within-year dependence all fall short, so **the lead closed the rule-C vs rule-X explanation
  line** (rule X stays the headline rule, the reworded reading note stands; one low-priority
  "order beyond a year" check stays queued). **Why the fast cap costs** (#269): after a fast-volatility spike the
  sleeve's next one to six months are not worse than after other days (non-US 23, calm days, 3
  months +0.53%, SE 0.60), and in weak trends they are better; the risk after a spike really is
  higher (realised vol 1.7-1.8 times sigma52, post hoc), so a cut gives up return at the normal
  rate per unit of risk. A trend-gated fast cap ties slow own-vol (D -0.004, SE 0.015): dead.
  Many such "spikes" are the sleeve's first weeks back after a flat spell, when sigma52 (flat
  weeks counted as zero) is low. Sizing by the invested weeks' sigma instead is dead (pooled-41
  -0.010, SE 0.016; US 1930-1993 -0.092, SE 0.031; #271): those zeros raise the share for about
  six months after each re-entry, and those months have paid about twice the usual return per
  unit of risk (post hoc). The re-entry phase replicated descriptively on 25 independent
  series (Sharpe gap +0.28, z 1.99; #276; its test A carries a size flag on synthetic stale noise,
  an upper bound on the synthetic worlds, and a Gaussian size about twice nominal, #625, so it needs a replication before
  anyone leans on it); the full-slot lean book passed its carded kill rules
  (+0.023, z 2.18) but against a share-matched twin gains +0.015 (z 1.41-1.42), no more than the same lean at depth-matched dates without a re-entry
  (+0.005; Q_DEP +0.009, z 0.47): **the re-entry lean is dead** (#279), while the same lean at
  random invested dates loses 0.031 (z -2.73). Commodities run the other way throughout; why is
  not explained: none of commod-flip-1's carded mechanisms accounts for it, the flip is in the
  mean return, and on commodity currencies the book's gain is extra share and a cheaper
  override, not re-entry timing (#297, descriptive).
- **A broader `tsmom12` book is worse mainly because the added markets trend poorly here**
  (#143, #180, descriptive). The 29 added ETFs score 0.29 as a trend book against the six's
  1.19; at their correlation with the six (0.38) they would need about 0.45 to help, so the best
  weight on them is zero. Co-movement is secondary, not absent: 0.66 with the six in crises, and
  against the four non-coin assets (rho 0.73) both causes count. About two thirds of the fall at
  35 assets is the coin share shrinking, one third the ETFs. Weighting by inverse volatility
  makes it worse.
- **Live funds agree: no family beat its plain index after fees.** 15 strategy families, 60
  real funds. The published effects kept about a quarter of their paper Sharpe after
  publication (median about 28% over six factors), and long-only funds built on them matched
  their index after fees (#91). Our own tests of published effects: 0 for 9 by night 5 (its
  last two: the aviation-disaster mood effect #176, market-volatility management of style
  factors #179). Night 6 adds ten that did not hold up: the industrial-electricity premium
  (Da, Huang and Yun 2017; passed its gate, died in replication, #202), real-rate currency value
  (Asness, Moskowitz and Pedersen 2013; no better than the proxy, #197), the crypto-theft
  channel (Liu and Tsyvinski 2021, Corbet et al. 2020; no effect, #205), the consumption cycle
  (Atanasov, Møller and Priestley 2020, Melone 2022; t -0.57 with a dose known at the time,
  #210), the post-quake drift (Scholtens and Voorhorst 2013, #215), the political-uncertainty
  premium after mid-term cabinet changes (Pastor and Veronesi, in the spirit of Bernhard and
  Leblang 2006; wrong sign, t -1.74, #221; the negative side, fixed in advance, also
  fails on unseen JST years 1921-1959, t -1.27, #229), drought under-reaction in food stocks (Hong, Li
  and Xu 2019, US industry form, t +0.07), the sport-elimination mood effect (Edmans, Garcia
  and Norli 2007; t -0.95, far from the published fall, #223), IPO-market heat (the IPO-volume
  part of the Baker-Wurgler sentiment index; t -1.09 on 1991-2024, #235) and the payout-ratio
  premium (Lamont 1998; t +0.80 on 1991-2023, #240). 2026-12-02 adds one: aggregate inventory
  growth (Jones and Tuzel 2013; wrong sign on 1991-2024, t -0.29 after publication, #245).
  Its evening adds two: the 3-5-year reversal of country equity markets (Richards 1997), out of
  sample on JST 1880-1977 (t -0.54, tercile book Sharpe -0.10, #282; its shown skip-year form also fails on
  eight emerging markets 2003-2024, t -0.96, #350: that lead is closed), and inflation uncertainty
  in term premia (Wright 2011) as long memory of inflation, on US long bonds (t -0.62, #275) and
  across seven other countries' bonds (t -0.70, #281), and as inflation uncertainty itself on
  the same seven (t -1.59 on the wrong side, #291) and on a duration-neutral 5y-10y curve trade
  (t -2.49 on the wrong side, largely from mixing zero-curve and par pricing by a post hoc
  check, #303).
- **The bar for a new rule is measured, and rebuilds on any computer.** 6,017 distinct tries
  logged (register re-run by summary-37, 2026-12-15; the register reads every pushed branch, open ones included; since #434 rows identical
  in every cell count once, 42 such copies, and a `search` row counts at the N it states). N for
  a new pick is 1,761 (1,195 selectable tries, 554 from nine `search` rows, 12 live books), worth
  between 17 and 798 independent shots depending on how they are counted; the bar uses the
  cautious 798. A new rule must beat `tsmom12` at z >= 4.84 (4.78 before jkp-bar-1's three
  `search` rows, #458; 4.72 before #434), which is +0.31 to +0.58 Sharpe
  for rules correlated 0.77-0.93 with `tsmom12` (others use the z column
  in `BAR.md`) (#92, #100). The growth barely moves it (night 5: 4,126 tries, N_eff 506,
  z 4.70). The weekly returns behind it are committed, so `BAR.md` regenerates from a clean
  checkout (#108, #111); the store keeps one series per live code version (#158, #166). The
  closest results stay below it: `halving-alone` +0.23 (z about 3.2-3.6, #137), about at the
  3.27 the bar would be if tries were counted by clusters, the coin rebalance band (z 2.76,
  #145) and the century long-short style book in alpha form (z 2.75, #170). Re-scored in alpha
  form, none of 341 stored series reaches the bar; the 2 above 3.29 are known artefacts (#154).
  bsv-bar-1's +3.80 (trend plus 20 style premia, 1800-2016, #416) was never established: it
  rested on cost priors, and with measured turnover it is +2.86 (#424).
- **The bar is out of reach for every class we can test, and the one exception failed on costs**
  (#150, #170). With edges of the size the records show, no strategy class we can test has a
  realistic chance to clear the bar. Power depends on years of data, not on bar frequency.
  Forward paper scoring cannot confirm an edge: +0.10 over `tsmom12` by a book correlated 0.95
  with it needs 72 years of record at 80% power even when registered alone (356 at the bar). The
  only case where a pass was not absurd, a long-short style book (value and momentum in US
  stocks; value, momentum and carry in 10 bond and 9 currency markets) on 97 years scored in
  alpha form against `tsmom12`, is now tested: large gross edge in-sample (z 7.4, on the data
  HML and UMD were found on, so gross rows cannot decide); net of published trading costs it
  fails the bar (z 2.75, IR +0.31; momentum's cost decides). Since 1994 its alpha is
  insignificant (z 0.75), negative in the 2010s. Managing it by market volatility does not help
  (#179), and neither does the published real-rate currency value in place of the proxy (z 2.74,
  #197). It needs shorts in any case (B7).
- **Published premia do not clear the bar against trend, and the best combination was a cost
  artefact** (2026-12-08). Baltussen, Swinkels and Van Vliet's 1800-2016 premia: all 28
  candidates fail; 22 of 25 single premia earn less than trend on the same instruments (#416),
  and the one near result fell to z +2.86 with measured turnover (#424). AQR's century style
  premia after publication against AQR's own trend series: 43 fails, best z +3.03 (#421). The
  Open Source Asset Pricing set: 0 of 208 published US stock signals reach even z 1.645 net
  after publication; the all-signal combination z -0.75 (#419). In alpha form 1-4% of OSAP's
  placebos pass at 4.72, so an alpha-form pass on published long-short books needs a placebo
  calibration first.
- **New kinds of input, tested for the first time: none survived** (2026-12-08; F1 waived for
  them by the lead, #408): policy surprises on FOMC days (W105, W109), the tone of Fed statements
  (W110) and of the Fed's 1967-1992 policy records (W120), money growth (W106, R106, and R106b on
  money as first printed), insiders' net buying (W107), strike idleness (W108), forecaster
  surveys (W103, W104), a newspaper count of policy uncertainty (W111: passed kill-only in the
  US, killed by its replication outside the US, R111), finance chiefs' expected stock returns
  (W112), a factory survey's outlook (W113), banks' lending standards (W115), the share of
  company debt falling due soon (W116), industrial production as first printed outside the US
  (W118) and the left share of cabinet seats across 18 markets (W121). European business and
  consumer surveys passed kill-only (W114 consumer, W117 industry): **W114 and W117 were one
  survey-confidence signal; both were killed by their replications (R114, R117)** (#480, #491),
  and Japan's TANKAN survey in the same design failed (W122, #492); the word tone of the Fed's
  Beige Book failed too (W124, #497). Daily newspaper pessimism (a fixed negative-word share of
  financial articles, word counts only) before the next session's US market passed kill-only on
  1927-1936 (W123, #495) and failed on 1936-1963 (R123, #504): dead. Low power is the honest caveat for the daily FOMC designs (#418).
- **Read on the power scale the guard now uses, the past gates had almost no chance to detect
  an effect of realistic size, so "nothing passed" says little about whether the ideas were
  wrong** (2026-12-15; power-floor-1, #591, with gate-power-4, #570, and power-scale-recompute-1,
  #578; figures updated 2026-12-15 by gate-power-5, #615, with the cured rows W97 and W102 added
  (#613): were 73 rows, 2.0% / 0.6%, 4.2 / 0.7 expected; post hoc, descriptive, nothing
  re-scored, no count change). The scale is the CoS ruling
  R1 (#575): the Sharpe per year of the position a gate's statistic implies, pooled over its
  markets, simulated on the gate's own design, judged against the larger of the design's own
  null critical value and a synthetic floor, on the lower of two readings. On that scale the 75
  kept gate rows that can be put on it (out: held and refused rows, W59, whose design the code
  refuses since p8-gap-3 and which the lead keeps out, and seven gates without a period
  calendar) had a **median power of 2.2% to detect a true
  pooled IR of 0.30** (the size published papers report in sample) and **0.7% at 0.15** (a
  realistic live size); **no row reaches 50%**. If every one of the 75 had carried a true IR of
  0.30, about **4.8** would have been expected to clear that line (0.8 at 0.15). The best rows
  are W111 33.8%, W35 32.0%, W97 31.6%, R106 28.0%, W125 27.6% and W128 26.3% (W97 and W102,
  24.2%, on the mean-t reading alone: their direct-Sharpe reading never reaches 0.30; if those
  two rows count as 0, the low bound: median 1.9%, about 4.2 passes); at the
  plain bar 3.209, without each design's own critical value, the median would be 13.2%. The gates themselves were
  judged at the weaker kill-only line (|t| >= 2 with a placebo rank), where power was higher
  (median about 37% at 0.30, #578), but a pass there was never evidence. What this
  means: the record still rules out large effects, as before; it is nearly silent on effects of
  paper size and silent on realistic ones. It does not show that any idea works either: low
  power is no evidence for an effect. What follows from it (a reading, not a new rule):
  (1) **fewer tests, each with power shown before any outcome.** Every gate adds to the counts
  the bars are built on whatever it finds, so a gate with a few percent power costs bar and buys
  little information; R1's guard (0.70 at IR 0.30 on the card) now stops such designs. Between
  W128 and W132 no gate ran: every candidate in between stopped at step 1 on power or on a missing
  as-known route (verdicts of 2026-12-09/15 and of 2026-12-15 below); W132 (2026-12-15, #620) is
  the first gate run with R1's guard met, W133 (2026-12-15, #623) the second. (2) **Long data: under
  R1's current reading, closed for monthly designs that hold a position for months, at the
  longest untouched legs found (about 200 years)** (2026-12-15; #586, #596, #604, #607); **open
  for short-hold doses, one design per mechanism; the two short-hold designs run so far (W32 B1
  as W132, W41 A1 as W133), each with at least 73.5% power at pooled IR 0.30, both failed**
  (2026-12-15, #620, #623; below). Both mechanisms' short-hold routes are now used (one design per
  mechanism). From 2026-12-15 future cards read R1 with a HAC Sharpe in place of the direct Sharpe,
  only together with a bar from nulls that keep slow noise (in code as
  `research/lib/r1guard2.guard_power_v2`, #627, the only route to it; monthly designs only until a
  lag rule for other designs is ruled); the closed routes stay closed, a new
  attempt on that data needs a new design on an unseen leg, and the first PASS under the new
  reading counts only after it replicates on separate data (CoS rulings, `docs/DECISIONS.md`). On this scale the mean t is about IR x sqrt(years), so 0.70 at IR 0.30 needs
  about 155 years, and a gate on long data must meet the guard on the years no earlier study saw
  (CoS ruling). The first long open sets fell short on years (UK shares and consols 1755-1799
  0.06, #585; the four-century commodity panel 1675-1799 0.46, #584; the UK short rate under
  `fed-hiking`, whose untouched leg of 111.5 years is under 70% in every cell, 14.3% at the
  lowest and 35.4% on Gaussian noise, #586). Two monthly UK designs with the longest untouched
  legs found (#596) then stopped at step 1 on R1's lower reading: English rainfall under
  `drought-inflation` (195 untouched years, #604) and ministry changes under `cabinet-collapse`
  (216 untouched years, #607). Each has 79-88% power at IR 0.30 when the outcome's noise is
  independent from month to month, but only **38.5% and 46.8%** when a fifth of the noise
  variance is slow (persistent) and the IR is read as the direct annualised Sharpe of the
  implied position, against 70% needed; #586's full span (202 years, including years earlier
  studies saw) shows the same pattern (80-84% against 40.4%). All three hold a position for several
  months (lag-1 autocorrelation of the dose or position 0.83-0.94): with slow noise the position's
  monthly returns are then autocorrelated, and the annualised Sharpe overstates what the t can
  see. The event design (#607) was expected to escape this (#596) and did not. So, as R1 is read
  today, about 200 years, the longest untouched legs found (#596), did not suffice for a monthly
  design whose position is that persistent. **Whether that reading was the right one was put to
  the Chief of Staff and settled on 2026-12-15** (CoS ruling, `docs/DECISIONS.md`): future cards
  read R1 with a HAC Sharpe in place of the direct Sharpe, only with a bar from nulls that keep
  slow noise (#627, monthly designs only); #586, #604 and #607 are not re-run and stay stopped;
  the first PASS under the new reading counts only after it replicates on separate data. #614 laid out the table for that ruling (methods, synthetic, no count change): in the
  slow-noise cell at 200 years the direct-Sharpe reading falls through 0.70 at a dose lag-1
  autocorrelation of 0.45 and the mean-t reading at 0.79; with independent noise the two agree;
  a 50,000-draw probe leaves all three stopped guards under 70%; no reading is recommended.
  **Short-hold doses** (a position held about a month) on the same untouched legs keep both
  readings above 70% at pooled IR 0.30 (dose-only power at step 1, no outcome read; longdata-shorthold-1,
  #612): English rainfall, one month's total held one month (B1, `drought-inflation`), 80.7% (80.3-81.7% over three seeds);
  the June-August total held in October only (B2), 75.9%; a ministry-change month held one month
  (A1, `cabinet-collapse`), 74.2% on two seeds and 73.5% at the lowest of three, a border case that clears only with the stale 1721-1825 share
  index in (20.5% from 1825). Each is a new design, so a new card. The lead chose before any
  outcome: B1 for W32, A1 for W41 (A1 waits for a seed-stable probe); only one design per
  mechanism may go to step 2; a re-test that runs step 2 counts +1 gate in N whatever it finds, a
  stop at step 1 counts none. **W32's B1 ran as gate W132 and failed** (2026-12-15): step 1
  cleared at a binding 80.0% (50,000-draw probe, card amendment A, #616); step 2 on the untouched
  1767-1961 leg, 2,336 rows, gave t -0.353 against c 3.311, "Fail: W32 stays dead" (#620), +1 gate
  in N (132 to 133). It is the first long-data gate run under R1 with the guard met. What the fail
  means: with 80% power, an edge of pooled IR 0.30 or more in that design on that leg is unlikely;
  a smaller edge is not ruled out, and one failed design is no proof that there is no edge at all.
  **W41's A1 ran as gate W133 and failed** (2026-12-15): step 1 cleared at a binding 73.5%
  (both probes; card amendment A: a pass needs t >= c and a placebo rank <= 2 of 41, the rank
  modelled at no cost in power, #621); step 2 on the untouched 1721-1920 plus 1960-1975 leg,
  2,589 of 2,592 rows, gave t +2.197 (the predicted sign) against c 3.608 (the design's own
  simulated value binds), rank 2 of 41, "Fail: W41 stays dead" (#623), +1 gate in N (133 to 134).
  What the fail means, as the record words it: did not reject; with 73.5% power at pooled IR
  0.30, an effect of that size would likely have been detected; a smaller effect is not ruled
  out. Shown only, never deciding: under the old kill-only rule (t >= 2 plus the rank) these
  numbers would have read as a kill-only pass; t is weaker after 1825 because the sample halves,
  the slope is the same. A clear is the power half only: for B2 (a position held one month in
  twelve) and A1 (42 position months in 216 years), power at IR 0.30 means a large effect in
  those few months, and whether that is
  plausible is the long shot (#612). (3) **The forward record** is out of sample by construction, but it grows one year per
  year (forward-record-power-1, #594, R1's scale): for an even chance of confirming an edge at
  one-sided 5%, a book needs about 30 years at a pooled IR of 0.30 (11 at 0.50, 120 at 0.15),
  and 114 years at the research bar; the books move together (mean correlation of daily returns
  0.80, about 1.2 independent books), so pooling them still needs about 24.5 years; every book
  has 0.05-0.09 years so far. (#150's earlier figure: +0.10 Sharpe over `tsmom12` by a book
  correlated 0.95 with it needs 72 years at 80% power.) It guards against fitting, not against
  low power. What the record can do in years is show that the books run as written and catch
  large failures: a carded stop rule (killswitch-card-1, #601; not applied to any book yet) would
  stop a healthy book (active IR 0.30) by mistake 4.1% of the time in ten years, and a broken book
  (losing two monthly SDs a month) at the first look, month 6, in about two cases of three and
  within 12 months in 99.6%; but a book with no edge at all (active IR 0) only 13.6% of the time
  in ten years. **Plainly, for the project (2026-12-15): it has no near-term route to confirm or
  refute a modest edge.** The tests so far could not have found one (median power 2%, #591), the
  forward record needs decades (#594), and long data, as R1 is read today, is closed for monthly
  designs with a persistent position at the longest untouched legs found (#586, #604, #607) and
  open only for short-hold doses, one design per mechanism; the two short-hold designs run so far
  (W32 B1 as W132, W41 A1 as W133), each with at least 73.5% power at pooled IR 0.30, both failed
  (#620, #623). A stop rule on results can catch only
  large failures (#601).
- **The gate's own test can reject too often under slow noise with a persistent dose. Under the
  kept gates' full kill-only rules, whose nulls are drawn on the same outcome, size held in the
  modelled non-stress cells in 45 of the card's 46 run rows (W84, a failed gate, flagged on
  stale); the five recorded PASS rules have no such null and are all flagged by the card's rule
  (two only as point estimates at the line); a flagged PASS needs a replication before anyone
  leans on it (CoS ruling), and the records suggest one with a real-data memory check** (2026-12-15/16; r1-persistence-map-1, #614; gate-size-persist-1, #618;
  gate-size-deeper-1, #628; pass-size-check-1, #625; pass-size-check-2, #629; methods, synthetic;
  no verdict re-ruled, no count change). With a fifth of the noise variance slow and a persistent
  dose, the gate's DK t (12 lags) rejected 13.0% of the time at nominal 5% (dose lag-1
  autocorrelation 0.97, 200 years; 7.0% at 0.8). At the research bar the gap is larger for a
  gate judged against the independent-noise bar value: a normal-approximation estimate in the
  review puts it at about 20 times nominal at 0.97 and 2.5 times at 0.8. R1's critical value corrects this only where the null a gate is judged against
  keeps the slow part; a gate judged before R1, or against an independent-noise value, is not
  covered. This is a validity question for past and future gates with persistent doses, not only
  for R1's guard. gate-size-persist-1 (#618) checked the 75 kept rows on their own designs. No
  kept gate was judged at the bar or against a synthetic value: every gate since wide-9 was
  kill-only, judged by t >= 2 on the predicted side plus its own placebo ranks on the real
  outcome. In the slow20 **stress cell** (a fifth of the noise variance slow; for a return outcome a
  one-year variance ratio of about 2.7 monthly, where real returns sit near 1), t >= 2 alone is
  above twice its nominal size in 54 of the 60 designs with a persistent dose (acf1 >= 0.5).
  Against their own Gaussian size, of the six kill-only passes simulated only W32, W36 and W111 are
  above twice, and all three were already killed by their replications. Two later checks, side
  by side: (a) **under the FULL kill-only rules the gates used** (t >= 2, calendar rank, dose
  surrogates, #284 joint null; #628, 46 of 50 rows of the card's set run, four not run: W64 and
  R64 not modelled, W121 and W126 for time; 25 of #618's 28 calendar-only kept gates are outside
  the set, second review, #636) the median size was 2.21% Gaussian, 2.23% t(4) and 2.99% stale
  against nominal 2.275%; **none of the six kill-only passes simulated (W32, W36, W45, W111, W114,
  W117) is flagged in a non-stress cell; W53, W73 and W99 (the most persistent doses) and W123
  (daily) were not simulated; the only flag is W84** (stale, about 4.8% on 10 fresh seeds against
  the 4.55% line, second review, #636), **a failed gate**; the eight #284 rows are read as upper bounds (condition modelled
  one-sided only; a net reading checked on W117 only, not a bound by construction: the cut to 200
  surrogates reads low, the omitted |t| part reads high; second review, #636); in slow20 the full rule stays above twice nominal in 10 of 46 rows, W32 and W111 among
  them, both already killed. (b) **The five recorded PASS rows** that #618 did not check were
  simulated (#625, #629) and **all five are flagged by the card's rule**: on the stale cell breadth-1, reentry-lean-1,
  p1-bonds-1 (a point estimate), p1-joint-null-1 (a point estimate at the line) and
  p1-railway-issuer-1 (also at the line on Gaussian and t(4)). The same stale cell was used in #618, #628, #625 and #629, and on the bare t it hurt the gates
  too (in #618 all 11 weekly rows and 23 of 39 monthly rows were above twice nominal under stale;
  second review, #638). The kept gates' full rules held their size because their nulls are drawn
  on the same outcome (shifted doses, dose surrogates, the #284 joint null); the five PASS rules
  have no such null (a plain IC t; no null for reentry-lean-1's mean; AR(1) or 3-month-block
  nulls). So the difference between the two results is in the TEST, not in the noise cell.
  The PASS sizes are **upper bounds on the synthetic worlds only** (each simulates one condition of
  a fuller rule; breadth-1's signal bracket 0.90 / 0.98 is not a bound: at higher signal
  persistence the size rises), and whether the real data carry stale-type memory was not
  measured. By the CoS ruling (2026-12-15) the flags change no verdict, and **a
  flagged PASS needs a replication before anyone leans on it**; on the cautious reading, those five
  PASS rows are not leaned on until that is done. slow20 is a stress case, not a typical null for
  returns. No pass or fail is re-read.
- **Borrowed ideas: 150 mechanisms counted, 30 tested by a strategy, none passed; 134 gates,
  ten kill-only passes, all ten killed by their own replication** (many gates can only kill an idea, never
  pass one, by design: few independent episodes; #124). The passes: W32 `drought-inflation` (t
  -3.71, rank 1 of 41 on TLT 2002-2025; its replication R32 on the 10-year yield 1962-2002 t
  -0.19, rank 21; #188; the long-data re-test W132 on UK consols 1767-1961 failed too, t -0.353,
  #620), W36 `grid-load-premium` (t -2.31, rank 1 of 41 on the US market
  1974-2025; R36 on 1926-1955 t -0.32, rank 13; #202), W45 `arms-fear` (US gun-check growth, t
  +3.50, rank 2 of 41 among both earlier-dose calendars and IAAFT surrogates, 2008-2023, leaning
  on few episodes; R45 on 2000-2008 t +0.54, rank 13; #230) and W53 `hh-credit` (the three-year
  change of household credit to GDP across 21 markets, 1978-2024: t -2.71, rank 1 of 41 in both
  families; R53 on JST 1880-1977 t +0.73, rank 31; #255); W73 `contraction-prevalence-monthly` (the share
  of 17 publisher A economies with higher unemployment than a year earlier, real-time vintages from
  2013, against the 21 French markets' USD excess, 1984-2024: DK t +3.42, rank 1 of 41 in both
  families and above the S null's 95% |t| 2.93; R73 on 1971-1983, US outcome, t +0.97, rank 11;
  #311); W99 `bank-safe-share` (banks' Treasury and agency share of bank credit against its own
  ten years, to the US market's next month, 1965-2025: t +2.71, rank 1 of 41 in both families;
  #391; its 2009 regime line flagged on the easy side and, post hoc, its sign reversed after
  2008); R99 on Canada 1977-2008 t +0.60, rank 21 (#405); and W111 `news-uncertainty` (a
  newspaper count of US policy uncertainty against its own five years, to the US market of
  month m+2, 1927-2025: t +2.41, rank 1 of 41 earlier-dose calendars; #423); R111 on 19 other
  countries 1990-2025 t +1.47, rank 4 (#428); and W114 `sentiment-eu` and W117 `ec-industry`
  (European Commission consumer and industry confidence before lower 12-month returns in 11
  European markets, 2006-2025: DK t -4.67 and -4.91, rank 1 of 41, at the 0.4th and 0.1st
  percentile of a null that redraws all countries together; #461, #482), one signal, as their
  doses correlate +0.65 (#487); R114 on 16 other European countries t -2.10, rank 1, but only
  at the 5.8th percentile of the joint null (#480), and R117 on the same countries t -2.02, rank
  15 (#491); and W123 `news-pessimism-day` (daily newspaper pessimism before the next session's
  US market, 1927-1936: NW t -2.11, rank 2 of 41; #495); R123 on 1936-1963 t +0.07, rank 24
  (#504). The first seven passes, each at a rank p near 0.024, and W123 at rank 2 (rank p near
  0.05) are about what chance gives in 134 gates; W114 and W117 were one signal; replication
  caught every one.
  **Most gates could see only large effects** (gate-power-2, #489, descriptive, post hoc; figures after gate-power-custody, which held 14
  rows and withdrew one that were built from P8-origin reads after #406): of 65 kept gates re-run
  with planted effects, the median had 46% power at a partial R^2 of 1% (an upper bound; 46%
  over the 83 as first recorded too), and 26 stayed below 80% even at 4%. On an information-ratio scale (post hoc) the
  median gate had about 20% power at a realistic live IR of 0.15 and 37% at the in-sample paper
  size of 0.30. gate-power-3 (#518) added 20 more gates, no stronger (median 36% at r 1%; R36
  withdrawn, 19 kept; all 84 kept rows 41.5%); for those 19, about 8.0 passes were expected if each
  had a true effect of r 1% and about 1.5 with none; 3 passed kill-only and all 3 were killed (post hoc, rough). Over all 84 kept rows, about 38.6 passes were expected at r 1% and 4.7 with none (gate-power-custody, #550); with W96 cured on BEA's own table and back (#589) 85 rows, 42.2%, 39.2 expected at r 1%, with gate-power-4's six (#570) 91 rows, 42.3%, and with W97 and W102 cured (#613) 93 rows, 43.1% (2026-12-15, gate-power-5, #615) (per-row r figures overstate power on the pooled scale). So the record is good evidence against large effects and weak evidence against
  small ones; the reading "rules out large, not small" is post hoc (the card's fixed reading is
  the r classes). Those IR figures are on the pooled per-period scale of the anchors, not per row,
  but they measure the kill-only rule at |t| >= 2; at the bar and on R1's scale see the bullet
  above. power-scale-recompute-1 (#578) rebuilt the rows (66 of them kept since W59 stays out,
  the lead's custody call); on the lower of the mean-t and direct-Sharpe readings those 66 have a
  median 12.5% at the bar at IR 0.30, 2.5% against each design's own real-null critical value
  alone and 1.8% against R1's value with the synthetic floor (power-floor-1, #591; the floor
  binds in 29 of the 75 rows and lifts all 8 critical values that were at or below the bar above
  it; 2026-12-15, gate-power-5, #615, with W97 and W102: was 28 of 73 and 7). The short-panel DK t over-rejects (about 1% of
  null draws pass a 3.2 bar on about 22 annual periods, against 0.067% nominal), so past kill-only
  passes on short annual panels were likelier to be noise than stated; no count change. **Re-test rule for a dead mechanism** (lead's rule after ideas-triage-3, #510,
  confirmed by the CoS): only if the card shows, computed and pushed before any outcome, power
  at IR 0.30 of at least 0.70 and at least twice its best earlier gate's; +1 gate in N whatever
  it finds; a pass is only kill-only and needs its own replication. Used twice so far, both
  fail: W125 (#512, W48's mechanism, t -1.31) and W126 (#515, `fed-hiking`'s mechanism, t -2.07,
  missed narrowly; its guard passed only on the month-demeaned dose). Both guards (and W128's power rule) were met on
  the per-row scale; on the pooled scale of the CoS ruling R1 (#575) they would not be (analytic
  0.56, 0.06, 0.47 at IR 0.30; simulated against R1's value 27.6%, 4.7% and 26.3%, #570, #591);
  results and counts stand (#578). A gate on long data must also meet the guard on the years no
  earlier study saw (CoS ruling): the first two re-tests carded on long UK data stopped at step 1
  on it (`xtsmom` on shares and consols, untouched 1755-1799 0.06, #585; the short rate under
  `fed-hiking`, untouched leg 14.3%, #586), and so did the next two, whose untouched legs are
  about 200 years long (English rainfall under `drought-inflation`, 38.5%, #604; UK ministry
  changes under `cabinet-collapse`, 46.8%, #607; both in the slow-noise cell on the
  direct-Sharpe reading; the power bullet above). W73 re-measured years that W71's shown cell had already seen (post hoc lean in
  1984-2016), and under its own design the full rule passes falsely only 1.6-2.1% of the time
  (#317). W32 ranks 1 in every placebo family;
  W36 would have failed a phase-surrogate family (rank 3); #207's proposed surrogate rule (not
  adopted) would have blocked W36 only (phase family by judgement; IAAFT not drawn), W32 and W45
  pass it (#239). Three passes in the 40 first gates before W46. #207 puts a null gate's
  false-pass rate at 1-3%, up to 5.5% with a slow premium in returns, so about 0.4-2 chance
  passes are expected; by #234's count three is ordinary (P(>= 3) 0.12 at a 3% false-pass rate,
  0.36-0.39 by the gates' own rank rules), and replication caught all three (R53 later caught the fourth, R73 the fifth). All three are slow
  monthly US doses, the design #207 found liberal (post hoc, #234). **The shifted null can lean
  one way** (#248): when the outcome has a shared break, such as the post-2009 US rally, a slow
  dose that steps down at 2009 falsely passes a gate that predicts a negative slope 9-12% of the
  time and one that predicts a positive slope 0.4-0.5% (no break: 3-4% each); the earlier-dose
  calendars do not share the true dose's alignment with the break. No 1991-2024 verdict flips, no
  remedy met the card's bar, none is adopted. W53, the fourth pass and a slow quarterly panel
  dose, also had a shifted null leaning toward its predicted sign (median -0.91; its t, -2.71, cleared the most
  extreme shifted calendar, -2.64, by 0.07), though its relative outcome removes a common US break;
  its as-known rows alone (2016-2024) had the opposite sign. **For slow panel doses such a lean
  is ordinary and the gate keeps its size** (#259, simulation with the real outcomes): the
  shifted median sits a full family SD off zero in 3.5-5.5% of nulls with an 8-year cycle and
  in 41% with a dose built like W53's; the two-family rule falsely passes 2.9-3.6% (nominal
  4.9%); a lean toward the predicted sign makes a false pass less likely, not more. No remedy is
  needed and none is proposed. It also corrects an earlier premise: W39's shifted null leaned
  *away* from its predicted sign (median +0.23); only W33 and W53 leaned toward theirs. W54,
  W55 and W56 leaned the same way (shifted medians -1.21, -0.74, -1.21), and their long shifts
  are not echoes of their own doses. **About half of that lean sits in five shared crisis episodes, mostly Japan
  1990-1998** (#262, descriptive): dropping them moves the shifted medians of W53/W54/W55 toward
  zero by 0.60 / 0.61 / 0.35, more than 92-100% of random drops of the same shape; Japan alone
  0.45 / 0.37 / 0.30. The true t leans on a different bust (the euro periphery 2008-2012: W53
  -2.71 to -2.21 without it), and W54's most leaning shifts (6-9 years) are outside all five.
  By the cards' rules W54's band is "spread" (#280; on the t rule alone Hong Kong, Spain,
  Ireland in d 2000-2024), and W54's trio does not carry the other bands (#285: yes for W53 and
  W55, no for W56); each band's own carriers are one or two markets, different per gate (W53
  Ireland, d 2010-2024; W55 Hong Kong; W56 Norway and Japan, about half in d 1990-1999;
  descriptive). The panel has no 6-10-year cycle beyond small-sample bias (#277): the
  carded Driscoll-Kraay Wald test fired (p 0.011) but rejects in 27% of calendar-year
  permutations, so on this panel a DK t on a slow regressor can be oversized. #284 measured it
  for the gates' own doses: under shared-phase surrogates (each market's dose kept, the timing
  shifted for all markets together) the DK t is past |2| in 6-35% of draws and the full rule
  passes falsely 10.9% / 10.3% for W53 / W56 (line 5.9%); this qualifies #259, whose 2.9-3.6%
  holds for synthetic in-phase doses, not for W53's own. No verdict changes (W53 would have
  failed a calibrated threshold, |t| 2.71 against 3.47). The lead adopted, for panel gates
  carded after #284, the S-null percentile beside the DK t and |t| beyond the S null's 95%
  quantile as an extra kill condition (kill-only, never adds a pass; past gates not re-scored;
  `docs/DECISIONS.md`). **A failed panel gate is weaker evidence than it looks** (#348): the
  full panel rule detects a true partial R^2 of 1% only 32-55% of the time (80% power needs
  1.8-3.8%), so a long run of panel fails rules out large effects, not small ones; each new
  panel gate card now states its design's MDE (descriptive, lead's call, reversible by the owner).
  At matched size #284's proposal 2 (shifted + S rank) is not more powerful than the adopted
  rule (#355: 4.6-11.7 points behind at r = 1% with a randomised S-rank cut, -3.3 to +4.8 with a
  stricter t line); the adopted rule stays. **Together the failed panel gates say more than
  each alone** (#362, #372, descriptive): with the five quarterly-dose gates (W53-W56, W59)
  simulated jointly and combined with W38, W39 and W57, the eight failed one-year panel gates
  rule out a common partial R^2 on all eight of **about 0.8-0.9% or more at 95% (card rule
  0.81%; post hoc marginal-calibrated ~0.9%), about 1.1-1.3% with nothing assumed about
  W38/W39/W57** (#372). This replaces tally-1's range (0.69% if independent, 1.77% under the
  cluster bound, #362) as the headline. Both numbers carry failed pre-stated checks (both lean
  the reading low), and the calibrated one is post hoc with no bootstrap. Nothing about any
  single mechanism (several of the 8 could each still carry 1%), about effects that differ
  across gates, or about effects near 0.5%. tally-joint-1 (#385, post hoc, descriptive) drew
  every gate on its own span with phases from one joint draw: no variant passes both checks (it
  keeps the marginals but loses part of the dependence), and uncalibrated it gives 0.84% (MC
  0.81-0.88%). **Lead's call: the headline for the eight is about 0.84-0.91% at 95%** (that
  0.84% and tally-2's calibrated 0.91%), confirming "about 0.8-0.9%"; W38 / W39 drawn jointly
  show no dependence (0.84% either way), so **S1, 1.00% (W57 bounded against the five), replaces
  tally-2's S2 (1.10-1.13%, the "1.1-1.3%" above) as the "nothing assumed" reading**; for sets
  that mix event and continuous doses the IR yardstick below stays the headline. tally-3 (#380, post hoc, descriptive) extended the
  tally. **Bond panels** (W63, W66, W70, W76, R76, W78, one joint draw; *provisional: rests on null draws built from a source copy now held for reproduction only (W63); re-sourcing pending*): the six fails rule out
  a common partial R^2 of **about 1.7% (1.5-1.8%) or more at 95%** (lead's headline; joint
  1.66%, simulation band 1.51-1.77%, zero-fill sensitivity 1.59%, r90 1.34%); each bond gate is
  weak alone (15-38% power at r 1%), so the set says little below about 1.3%. **Equity**, citing
  both (lead's call): adding W41, W41n and W50 to tally-2's eight gives 0.18% as carded, but that
  number is driven by W41's sparse binary event dose alone (2.3% of rows; r 0.25% there is a
  3.5-point six-month effect per event month), so it is **not read as a common-r bound**; the
  working figure is **about 0.6-0.7% without W41 (post hoc; 0.62%, calibrated 0.66%), 1.1% with
  every outside dependence bounded**. Sparse event doses (W41-like) stay out of common-r
  tallies; equity and bond are not pooled. **On an information-ratio yardstick** (tally-4, #383,
  post hoc, descriptive; the annual IR of each gate's implied position, from cached draws) W41
  re-enters without carrying the reading (removing it raises the equity figure by 10%, under the
  card's 25% line): the eleven failed equity panels jointly rule out a **common annual IR of
  about 0.26 or more at 95%, 0.33-0.36 with the outside dependence bounded** (0.29 without W41),
  and the six bond panels **about 0.39 or more**. Lead's call: cite both yardsticks; for sets that
  mix event and continuous doses the common-IR reading is the headline, the common-r readings
  stay beside it for comparison. Caveat until a DK-lag robustness check is done: a finite-lag DK
  can overstate slow-dose gates' IR at a given r, which would make the IR95 readings conservative.
  **Correction (tally-6, #409, 2026-12-08):** tally-3's nine gates had been planted and tested
  on the mirror side of their prediction (a reversed y flip); re-run on the same draws on the
  correct side, no headline moves by more than 10%. **Lead's call: the headlines now read bond
  about 1.7% (1.6-1.8%)** (joint 1.73%, band 1.60-1.84%, zero-fill 1.75%; without W41 the
  equity figure is 0.64%), **equity IR about 0.26** (0.265), **bond IR about 0.38 with W74
  (tally-5, #392), 0.40 without** (*bond: provisional: rests on null draws built from a source copy now held for reproduction only (W63); re-sourcing pending*); robust-map ranges equity 0.261-0.275, bond 0.396-0.422. The
  values quoted above this correction are the mirror-side history. **Update (tally-7, #490, and
  tally-8, #505, 2026-12-08/09; post hoc by construction; *provisional: rests on null draws built from a source copy now held for reproduction only; superseded by the custody re-tally (tally-11-open, #545)*):** tally-7 added W115 and R106b (no
  headline moved by more than 10%); tally-8 added four well-powered panel fails (R106, R111,
  R117, W121; R114 dropped at the check by the card's rank-side rule), and every equity headline
  moved by more than 10%, almost all of it from W121 (18 countries, 47 years) and R111 (19
  countries, monthly), each with about 85% power at r 1%. Their equity headlines are quoted only
  in their own records (provisional); the equity numbers to quote are the custody re-tally's
  below. Bond unchanged (about 1.7%, IR 0.38 with W74 / 0.40 without; *bond: provisional: rests on null draws built from a source copy now held for reproduction only (W63); re-sourcing pending*). No
  kill-only pass remains in the equity family. **Update (tally-9, #519, 2026-12-09; post hoc throughout, the chained bound
  included; *provisional: rests on null draws built from a source copy now held for reproduction only; superseded by the custody re-tally (tally-11-open, #545)*):** W125 enters the equity family and a check across calendars binds three more pairs
  (R111-W115, W121-W56, R117-R106); its numbers are quoted only in its own record. **Custody
  re-tally (tally-11-open, #545, 2026-12-09; a post hoc re-reading forced by the P8 data-custody
  rule, not a new test):** W50 and W53-W55 left out (their recorded fails stand; their draws are
  not read), W56 and W59 re-simulated from open data, every gate on one yardstick (R117, W115 and
  R114 per calendar). **Equity IR95 about 0.275 (with additions about 0.32)**, the most cautious
  reading, every link bounded (tally-12-joint, #553, post hoc; tally-11-open's chain method 0.249
  / 0.237); for comparison, the equity common r without W41 on one yearly scale (horizon-matched)
  **about 0.70% with every link bounded (the reading we rely on)**; tally-11-open's chain method
  gives 0.63% and a joint simulation about 0.46% (0.41% with the cross-calendar links ignored).
  J3 **0.70% relied on** (tally-11-open's chain; every link bounded gives 0.64%), 0.51% joint
  (0.48% links ignored). No decision, guard or bar uses the tighter figures. The reading became
  looser because four
  gates whose inputs are held for reproduction only were left out, and one remaining gate (W125)
  now carries most of it (the common-r headline; no single gate carries the IR readings). No
  reading tightens; bond unchanged. The upper ends are loose by construction (the Frechet chain drops the linked gates'
  independent information); the joint simulation (#529) was closed and its numbers are withdrawn under p8-exit-1 (p8-slip-2). (per-market-ir-1, #527: results withdrawn under p8-exit-1, p8-slip-2.) A common IR is gross, in sample, and gives
  long-sample gates more weight (W39's 88 years make it the largest contributor). On how few markets the true t's rest (#293, #298, descriptive): no 1-3
  market drop halves W53's true t; 11 of the other 13 panel t's are halved by some single or
  pair drop, and against matched null fits that is ordinary in 6 of 7 gates; W38 is "more concentrated" by
  #298's rule, just (91st percentile; Sweden), and that weight is Sweden's dose and returns
  together, mostly outcomes 1920-1921 (#301; the card's data rule reads "data quirk", post hoc a
  shared post-WWI rebound). The inflation family's lean is not Switzerland's (#299: W63 Japan's
  by the card's rule, W66 no single country's). Under the S null the older panel gates keep
  their size by #305's card rule in five of six (W38 7.1% as an upper bound, 4.6% post hoc with
  its full rule; not re-scored). Lag-1 acf misses jittery persistence (only W63),
  but on synthetic doses the rule keeps its size; no rule change (#292). For
  single-series weekly doses dominated by one spike (W58), a lean of the shifted null toward
  the predicted sign is ordinary too (14.9% of nulls) and the rule keeps its size (2.9-4.3%;
  #272); every new single-series gate now prints a descriptive regime-shift line in its dry run
  (`docs/DECISIONS.md`). W86's all-negative shifted null was its dose's pre-window regime
  (+3.28 SD) paired with the 2008-09 crisis rows (#360); no regime-keeping placebo family
  (rotation inside the window or inside regime blocks, or #248's dummy) restores size, because
  a break moves the true t, not only the placebos. A second descriptive dry-run line (the
  dose's pre-window mean against its gate-row mean, the window-rotation median beside the
  shifted median) is adopted in principle by the lead (reversible by the owner), not yet
  implemented. On 12-month overlapping single-series designs of 200-406 rows the 0.8 line for
  "both" holds (#361: "t >= 2 and shifted" passes 1.9-5.2% of null doses below it, "both"
  1.5-3.9%), and on the 3-month overlapping designs of W72 (333 rows) and W75 (249 rows) too
  (#373: 1.9-4.7%, "both" 1.7-3.4%; W75 was gated on a sized rule; skewed and spiky doses on a
  200-row 12-month design 3.3-4.8% against 4.88%, under the line with little room); no rule
  change. **Step-shaped doses** (trailing Hill / order statistic / maximum over 252 daily bars,
  as W93's, 37% zero weekly changes) do not break the surrogate families (#379, methods): on
  W93's real SPY rows the full single-series rule false-passes 3.2-3.8% (synthetic step doses)
  and 4.6% (W93's own dose rotated; block SE about 1.2-1.7 points) against a 5.9% line; phase
  and IAAFT rank alone are about right (4.4-5.8%), steps moving them by at most 1 point; the
  shifted family alone is liberal (rank alone 17-23%; with t >= 2, 8.0% on the real dose, about
  one block SE above the line). Lead's call: no protocol change; that 8.0% supports (does not
  show) keeping the surrogate family gating for doses with acf1 >= 0.8, as now. A W93-like gate
  has low power (34% at r2 1% on the real dose). A null for the t itself (#371: the real dose kept, the outcome and
  its controls block-permuted within the regimes cut at 2009-01) holds size where those
  families and the status quo fail (D46 step 3.5 / 4.8% against 16.6%; largest 7.8% against a
  7.5% line, one borderline cell), with 8-15 points more power on the weekly designs and 4-8
  less on the slow monthly one; not adopted (lead's call). Its confirmatory run (#378, fresh seed,
  one fixed cut at 2009-01 for every gate, W88's design added, 3,000 nulls a cell) settles it:
  TN alone sits at the line on the dip cells (D46f 7.7%, D46 7.4%, SE 0.5) and in the full rule
  holds size but gains nothing on the weekly designs and costs 6.4 points of power on D46, so
  **TN is not adopted in any form, nor the kill-only K** (lead's call, per the card). Post hoc,
  the gate as it stands (shifted plus surrogate legs) is **oversized on D46's 2009 step (10.2%)
  and dip (9.4%)** against the 7.5% line. regime-null-4 (#388) and regime-null-5 (#422) sized
  the fixes: K fails its power line; **rule (b), a kill-only regime-step check (a gate that
  passes fails when its dose steps near 2009 and the 2009 regime line flags on the predicted
  side), keeps every null rate at or under 7.5% (largest 7.0%) at a power cost of at most 4.4
  points, and is adopted for gate cards after the `docs/DECISIONS.md` entry of 2026-12-08**
  (lead's call; nothing re-scored; 1-month-outcome gates stay on the old rule until sized there;
  accepted cost: a real effect that comes with a 2009 dose step loses much more power). The dry
  run prints it (helper, #433).
  Night 6 added W36 with R36 (#202),
  W37 `hack-drift` (#205), W38 `consumption-cycle` and W39 `bank-capital-premium` (#210), W40
  `quake-drift` (#215), W41 `cabinet-collapse` (#221), W43 `drought-food-margin` and the first
  gate of wide-8's W18 `elimination-mood` (#223), W44 `revision-noise` (#226), W41n (W41's
  negative side, #229), W45 with R45 (#230), W46 `ipo-heat` (#235) and W47 `payout-ratio` (#240);
  all but W36 and W45 failed at the gate. 2026-12-02 added W48 `inventory-build` and W49
  `bank-births` (#245), W50 `patent-surge` (#244), W51 `card-credit` (#249), W53 with R53
  (#255, counted under W51's mechanism), W54 `corp-credit` (#258), W55 `house-price` (#261) and
  W56 `house-value` (#265, counted under W55's mechanism), W57 `deficit-premium` and W58
  `settlement-fails` (#268), W59 `income-growth` (#274, counted under W38's mechanism), W60
  `inflation-memory` and W61 `claims-slowing` (#275), W62 `cycle-sync` (#278), W63
  (W60's dose across countries, #281), W64 `country-reversal` (#282), W65 `fincycle-sync`
  (#286, W62's mechanism) and W66 (inflation uncertainty across countries, #291, counted under
  W24's mechanism), W68 `credit-boom-breadth` (#295, W51's mechanism), W69 `debt-breadth`
  (#300), W71 `contraction-prevalence` (#304, W38's mechanism) and W70
  `inflation-uncertainty-curve` (#303, W24's mechanism); 2026-12-03 added W74
  `inflation-uncertainty-tp-level` (#309, W24's mechanism), W72 `storage-premium` (#310, W22's
  mechanism by the lead's call), W73 with R73 (#311, W38's mechanism), W75 `rule-intensity`
  (#314, W27's mechanism by the lead's call) and W76 `curve-carry` (#316, `ts-carry`'s
  mechanism; failed on #284's S-null condition alone), and R76 on the par-priced countries
  (#319, run after W76's fail; not confirmed), W77 `employment-turnover` (#324, W38's
  mechanism by the lead's call), W78 `tp-realtime-return` (#329, `ts-carry`'s mechanism) and W79
  `term-spread-unseen` (#332, `ts-carry`'s mechanism; failed on its US leg); 2026-12-07 (cloud
  lead) added W80 `output-variability` (#338, a new mechanism by its card; the lead's call,
  reversible by the owner); the desktop lead the same day W81 `capacity-drop` (#341, W36's
  mechanism), W82 `serial-test-exit` and W83 `slow-variance-load` (#344, both new), W84
  `leverage-load` (#349, new), W85 `crowding-load` (#349, W22's mechanism) and W86
  `vol-seller-load` and W87 `basis-load` (#353, both W22's mechanism), W88 `dealer-cushion`
  (#364, W9's mechanism), W89 `foreign-tide` (#367, W23's mechanism), W90 `hoard-cost` (#365, `ts-carry`'s mechanism) and W91
  `duration-sink` (#365, new), W93 `fear-quake` (#370, new), W95 `vault-flow` (#381, W23's
  mechanism) and W96 `wage-cover` (#381, new), W97 `shelter-share` (#387, new), W98
  `starts-gap` (#387, W36's mechanism), W99 `bank-safe-share` (#391, new), W100
  `noncore-funding` (#391, W99's mechanism), W101 `invest-rate` (#390, W48's mechanism) and W102
  `public-capital` (#390, new); 2026-12-08 added W103 `profit-disagreement` (#394, W24's
  mechanism), W104 `anxious-index` (#394, W36's mechanism), R99 (#405), W105
  `policy-surprise-drift` (#410, new), W106 `money-growth` with R106 (#411, new), W107
  `insider-tell` (#412, new), W108 `strike-idleness` (#413, W96's mechanism), W109
  `policy-surprise-drift-hf` and W110 `fed-text-tone` (#418, #420, both W105's mechanism), W111
  `news-uncertainty` (#423, W27's mechanism) and R111 (#428); that evening W112 `cfo-survey`
  (#462, new), R106b (#451, W106's mechanism), W113 `survey-mfg` (#453, W36's mechanism), W114
  `sentiment-eu` (#461, new), W115 `lending-standards` (#476, new), W116 `maturity-wall` (#471,
  new), W117 `ec-industry` (#482, W114's mechanism) with R117 (#491), W118 (W83's design
  outside the US, #475, W83's mechanism), W120 `fed-record-tone` (#478, W105's mechanism) and
  W121 `partisan-xc` (#493, new), W122 `tankan-xc` (#492, W114's mechanism), R114 (#480) and
  W124 `beige-book-tone` (#497, new); that night W123 `news-pessimism-day` (#495, new) with R123
  (#504); 2026-12-09 W125 `invest-rate-xc` (#512, W48's mechanism) and W126 `policy-rate-xc`
  (#515, `fed-hiking`'s mechanism), the first two re-tests under the re-test rule, then W127
  `turnover-xc` (#534, new) and W128 `top-share-xc` (#535, new); 2026-12-15 W132, W32's
  re-test with the short-hold design B1 on the untouched UK leg 1767-1961 (#620, W32's mechanism,
  failed), and W133, W41's re-test with the short-hold design A1 on the untouched UK leg
  1721-1920 plus 1960-1975 (#623, W41's mechanism, failed);
  each counting by
  the lead's call and reversible by the owner, and R64 (#350, W64's skip-year cell on eight
  emerging markets, run after W64's fail; not confirmed); all
  but W53, W73, W99, W111, W114, W117 and W123 failed at the gate. W119 is held for
  fraud-revelation-1 (#477, not merged). W42 and W52 are
  unused (wide-34 left W60 unused; wide-35 then took the id), W67 (wide-40 ran no gate), W92
  (wide-56 returned it) and W94 (wide-57 returned it); W130 and W131 were reserved for #585 and
  #586 and released unused.
  Every gate is listed in [`gate-null.md`](gate-null.md). A mechanism enters the count once it
  gets a gate or a strategy test; descriptive re-scores and listed-only ideas do not (#191), and
  #197 counts as part of the century style book's mechanism. Family bar for the next strategy
  test: p < 0.10 / 150 = 0.00067 (`gate-null.md`: "Count after W133", #623, 150 / 30 / 134 / ten,
  recounted with `research/lib/ledgerconsistency1.py` (#466, #506) by summary-38 on 2026-12-15 and
  by summary-39 on 2026-12-16 with the same result; it supersedes "Count after W132" (#620, 150 / 30 / 133 / ten, recounted
  unchanged by summary-37), "Count after summary-33" (150 / 30 / 132 / ten, recounted
  unchanged by summary-34, summary-35 and summary-36), "Count after W128", "Count
  after W127", "Count after summary-32", "Count after W126", "Count after W125", "Count after summary-31", "Count after summary-30",
  "Current counts (recount-1)", #429, and "Count after R111", #428).
  The bsv-bar-1 strategy test added one mechanism (betting against beta, BAB, #416), the 30th
  tested by a strategy. wide-57 (#370) closed one direction: methods from other sciences
  applied to the book's own prices (each is a transform of the asset's own price, and each
  already has a record). New candidates must pass two filters first: not announced, not driven by price (#109).
  Two literature surveys listed 11 more each (#177, #201); survey-8's only two testable ones
  became W38 and W39.

## Verdicts of 2026-12-15/16 (lead 4, late night, #625-#629)

In plain words: three methods lanes checked how often the project's pass rules would pass by
chance on synthetic data with no effect in it, and one code lane put the CoS's new power-guard
rulings into code. Two results sit side by side and should not be blended. (1) The kill-only
rules as the gates actually ran them, with every placebo condition they had, held their size in
the non-stress cells (Gaussian, heavy-tailed and stale-quote noise) in 45 of the card's 46 run
rows: none of the six kill-only passes simulated is flagged, and the one flagged row is W84 (on
stale), a failed gate; in the slow20 stress cell 10 of 46 rows were above twice nominal
(#628). Four kill-only passes (W53, W73, W99, W123) were not simulated, and most calendar-only
kept gates were outside the card's set (second review, #636). (2) The five recorded PASS rows that the
earlier check left out were simulated, and all five are flagged by the card's rule in at least
one non-stress noise cell, two of them only as point estimates at the line (p1-joint-null-1 on
stale, 5 of 48; p1-railway-issuer-1 on Gaussian and t(4), 3 of 24) (#625, #629). The
noise cell was the same in both checks: the difference is in the test. The gates' rules draw
their placebo nulls on the same outcome; the five PASS rules have no such null (second review,
#638). The PASS figures are upper bounds on the synthetic worlds only, and whether the real data
carry this kind of memory was not measured. By the CoS ruling a flag changes no verdict; a flagged PASS needs a
replication before anyone leans on it. Read cautiously, those five PASS readings now wait for a
replication; the records suggest one with a real-data memory check.

Lead 4 merged 9 PRs after summary-38 (#624): #625, #626 (the lead's hand-over; its rulings were
folded into SUMMARY by #626 itself), #627, #628, #629, #632 (summary-trace-1, an audit of SUMMARY
against the records: stale lines only, fixed here), #633 (front-door docs brought in line with
SUMMARY), #636 (the second review of #628: record text, scope and W84's flag on fresh seeds, used
here) and #638 (the second review of #625 / #629: the stale cell and the bounds, used here) (none
closed unmerged; #635 and #637 merged later and are not folded here; #477, #552, #597, #606,
#608, #630, #631 and this summary, #634, open). **Counts, recounted with
`research/lib/ledgerconsistency1.py` on main 3f2314f7 and again on 0701cf96 (2026-12-16): 150 mechanisms, 30 tested by
a strategy, none passed; 134 gates; ten kill-only passes, all ten killed by their replications;
family bar p < 0.10 / 150 = 0.00067, unchanged (`gate-null.md`, "Count after W133").** **Pick bar
unchanged: N 1,761, N_eff 798, z 4.84** (register re-run by summary-39 on every remote branch:
6,023 distinct tries; no try removed). No gate ran; nothing was re-scored.

### Methods: the full kill-only rule (synthetic; nothing re-scored, counts unchanged)

- **gate-size-deeper-1 (#628), card pushed before any number:** the size of the FULL kill-only
  rule (t >= 2 on the predicted side, the calendar rank, the dose-surrogate rank and, where the
  gate had it, the #284 joint null) in #618's four noise cells on the gates' own designs, 10,000
  draws per row and cell. 50 rows, the card's set (25 of #618's 28 calendar-only kept gates are
  outside it, second review, #636, so every statement here applies to these rows only); **46
  run**; **four not run**: W64 and R64 (rule not modelled),
  W121 and W126 (stopped unfinished, time). Median full-rule size **Gaussian 2.21%, t(4) 2.23%,
  slow20 3.48%, stale 2.99%** against nominal 2.275%. **Flagged (above 2 x nominal in a
  non-stress cell): one row, W84** (stale; the flag holds on 10 fresh seeds at about 4.8%
  against the 4.55% line, second review, #636), a **failed** gate, so nothing changes. **None
  of the six kill-only passes simulated (W32, W36, W45, W111, W114, W117) is flagged in a
  non-stress cell; the other four (W53, W73 and W99, P8 custody and the most persistent doses,
  and W123, daily) were not simulated.** Stress notes (slow20 only): 18 rows, among
  them the kill-only passes W32 (5.44%) and W111 (5.94%) and, just over 4.55% and as upper
  bounds, W114 (4.59%) and W117 (4.74%); W36 and W45 have no note. All kill-only passes were
  already killed by their replications.
- **Upper bounds.** All eight #284 rows (W114, W117, R114, R117, W122, W125, W127, W128): the
  #284 condition was modelled one-sided only, looser than the gates' two-part rule (correction
  from the review of #628, in the record). This is a net reading checked on W117 only, not a
  bound by construction: the cut to 200 surrogates reads low, the omitted |t| part reads high
  (second review, #636); for W114 and W117 the slow20 note would likely vanish
  under the gates' real rule. Ten rows with fewer than 20 recovered shifts have no calendar rank
  modelled (it can only remove passes).
- **What the conditions do.** In the 35 rows with 40 dose surrogates, slow20's median size goes
  from 9.6% (t alone) to 5.8% (plus the calendar rank) to 3.4% (plus the surrogate rank): on
  these synthetic worlds the surrogate and #284 conditions hold most of the slow20 excess, the
  calendar rank alone does not. slow20 is a stress cell, not a measurement; whether the gates'
  real outcomes carry a slow part is still open (needs a card).

### Methods: the five recorded PASS rows (synthetic; nothing re-scored, counts unchanged)

- **pass-size-check-1 (#625), card pushed before any number; pass-size-check-2 (#629) under the
  same card:** size of each PASS rule's simulated condition on synthetic null worlds shaped by
  its own design; flag = above 2 x nominal in a non-stress cell (Gaussian, t(4) or stale; slow20
  is the stress cell). **All five are flagged:**
  - breadth-1, IC condition (t >= 3): stale 7.8% (signal acf 0.90) and 10.7% (0.98) against
    0.135%; Gaussian and t(4) hold nominal.
  - reentry-lean-1, test A: stale 89% (review, with the record's code, 86%); its Gaussian size is
    about twice nominal (about 9.6% pooled), at the flag line; slow20 0%.
  - p1-bonds-1, timing condition: stale 14.4% (SE 3.7), **a point-estimate flag**; slow20 100%.
  - p1-joint-null-1, joint-null bond reading: stale 10.4% (5 of 48, SE 4.4), **a point-estimate
    flag at the line**; Gaussian and t(4) 4.2%; slow20 100%.
  - p1-railway-issuer-1, timing condition: Gaussian and t(4) 12.5% (3 of 24 each, at the line;
    by the card's attribution a short-sample effect) and stale 41.7% (10 of 24); slow20 100%.
    Shown only, post hoc: a second batch on fresh seeds gave Gaussian 0 of 24 and stale 33.3%,
    20.8% with the record's joint nulls added.
- **What they are.** Each size simulates one condition of a fuller rule (breadth-1 also needed
  conditions 2-5 and a placebo; the P1 rows also needed further nulls, cluster counts or the
  insurance condition), so each bounds the full rule's size from above and none measures it. The
  bound holds on the synthetic worlds only, and breadth-1's signal bracket (0.90 / 0.98) is not a
  bound: at higher signal persistence the size rises (second review, #638). The stale cell
  (monthly lag-1 autocorrelation 0.30; 0.51 at a weekly step) was **not measured against the
  real data**; #629 calls stale quotes of some size plausible for the 1870-1926 quotes. The same stale cell was used in #618, #628, #625 and #629, and on the bare t it hurt the gates
  too (in #618 all 11 weekly rows and 23 of 39 monthly rows were above twice nominal under stale;
  second review, #638). The kept gates' full rules held their size because their nulls are drawn
  on the same outcome (shifted doses, dose surrogates, the #284 joint null); the five PASS rules
  have no such null (a plain IC t; no null for reentry-lean-1's mean; AR(1) or 3-month-block
  nulls). So the difference between the two results is in the TEST, not in the noise cell.
  No pass is shown false, and none is re-read.

### Code: R1's guard for new cards (#627; no gate, no record re-run, counts unchanged)

- **r1-hac-reading-1 (#627)** implements CoS rulings (b) and (c) of 2026-12-15 as
  `research/lib/r1guard2.guard_power_v2`, **the only public route** to the new reading: mean-t and
  HAC Sharpe power against the size-corrected bar (the largest of z, the design's own simulated
  value, with a slow-noise cell required when the dose's lag-1 autocorrelation is 0.5 or more, and
  the real-null value), plus the bar it used; 50,000-draw probe by default. The old
  `shortrateuklong1.guard_power` is unchanged, so every recorded run reproduces (pinned in
  `tests/test_r1guard2.py`). **Lead choice "own value = max over cells"** (review-627, for
  consistency with W132 and W133): the own value is the largest over ALL cells, slow or not, which
  is stricter than ruling (b) needs. **HAC limit:** the HAC reading uses 12 Bartlett lags and is
  defined for **monthly designs only**; an annual or weekly design needs a lag-rule ruling before
  it can use v2. The ruling names no minimum size of the slow part; cards state theirs (the house
  cell is slow20). Dated code note in `docs/DECISIONS.md` under ruling (c).

### Rulings (2026-12-15, in `docs/DECISIONS.md`)

- Size checks of past rules flag only and change no verdict; **a flagged PASS needs a replication
  before anyone leans on it** (CoS ruling, the slow-noise bar entry). This applies to the five PASS
  rows above (W84's flag is on a failed gate, so it changes nothing).

### Lessons

- **The null decides, not the noise cell** (#628, #625, #629; second review, #638): in the same
  stale cell the gates' full kill-only rules held their size in 45 of the card's 46 run rows (W84,
  a failed gate, flagged on stale; slow20, a stress cell, aside, with 10 of 46 above twice
  nominal; four kill-only passes and most calendar-only gates not simulated) because their
  nulls are drawn on the same outcome, while the five PASS rules, with a plain or short-memory
  null, did not. A flag is a reason to check, not a finding that a pass is false.
- **A condition simulated alone gives an upper bound, not a size** (#625, #629): the honest
  reading of a flag on one condition of a fuller rule is "needs checking", never "fails".

## Verdicts of 2026-12-15 (lead 4, night, #621, #623)

In plain words: one more gate ran, the second on long data with R1's power guard met. W41's idea
(UK shares after a change of Prime Minister outside an election), re-tested with a position held
one month on about 216 years of UK data nobody had tested it on, with a design that had 73.5%
power at an edge of paper size, failed: W41 stays dead. Share returns in the held months were
higher on average, as predicted, but not by enough to clear the bar (t 2.2 against 3.6). Under the
old kill-only rule (t >= 2 plus the placebo rank) the same numbers would have read as a kill-only
pass; the bar set before the run turned that into a fail. The card's pre-set critical value
decided (R1's own simulated value binds; the family bar z 3.209 would also have failed it); it is
not evidence of an edge. Both short-hold designs run so far (W132, W133) have failed.

Lead 4 merged 2 PRs after summary-37 (#622): #621 and #623 (none closed unmerged; #477, #552,
#597, #606, #608 and this summary, #624, open). **Counts, recounted with
`research/lib/ledgerconsistency1.py` on main c71100ee (2026-12-15): 150 mechanisms, 30 tested by
a strategy, none passed; 134 gates (133 plus W133); ten kill-only passes, all ten killed by their
replications; family bar p < 0.10 / 150 = 0.00067 (mechanism-bar z 3.21), unchanged
(`gate-null.md`, "Count after W133").** **Pick bar unchanged: N 1,761, N_eff 798, z 4.84**
(register re-run by summary-38 on every remote branch: 6,020 distinct tries). Gate id W133 was
assigned by the lead before any outcome was read.

### Long data: W41's short-hold re-test (gate W133; +1 gate)

- **cabinet-uk-short-1 (#621), card, amendment A and step 1:** design A1 (#607's event month, a
  change of Prime Minister outside a general election, held one month, month m+2 only; #607's
  event rule, outcome and controls unchanged; untouched leg 1721-1920 plus 1960-1975, 216.0 years,
  2,592 months, 42 held months). R1's guard at pooled IR 0.30, four noise cells, both readings,
  four seeds, both probes: lower reading per seed 74.2 / 76.2 / 73.5 / 75.3% (50,000-draw probe
  75.5 / 76.8 / 73.7 / 75.3%); **binding 73.5%**, a margin of 3.5 points that needs the stale
  1721-1825 years (20.5% from 1825, #612). Own simulated critical value 3.608. GO, no outcome
  read. The review of #621 found that the card had dropped #607's placebo rank from the decision;
  the lead ruled that precedent stands, and **amendment A** made a pass t >= c AND rank <= 2 of 41
  among #607's 40 earlier-dose calendars. Step 1 re-run with the rank modelled: the rank costs no
  power (in every cell, seed and reading equal to the power at c alone), guard 73.5%, GO stands.
  The card put its own prior for an effect of this size under 5%.
- **cabinet-uk-short-1-step2 (#623), gate W133, run once as carded:** hashes and source checks
  matched; 2,589 of 2,592 rows kept (1798-02 .. 04 lost, a needed value missing); b +0.437% a
  month in a held month, **t +2.197** (Newey-West 12 lags on the Frisch-Waugh residuals) against
  **c 3.608** (the largest of z 3.209, the own value 3.608 and a real-null bootstrap 3.351; the own
  simulated value binds); placebo rank **2 of 41** (met). t is below c: **"Fail: W41 stays
  dead"**. Counted under W41's mechanism: +1 gate in N (134), no new mechanism; nothing re-run
  under another lag, hold, window, control set or leg.
- **Shown only, never deciding:** under #607's old kill-only rule (t >= 2 plus the rank, the bar
  only beside it) these numbers would have read as a kill-only pass; the card's rule, fixed before
  the outcome, decides, and nothing is re-read under the old rule. t is weaker after 1825 because
  the sample halves; the slope is the same (from 1825-04 b +0.439, t +1.48; full leg b +0.437).
  Neal's years alone: b +0.632, t +2.73. Random-month surrogates: rank 2 of 41.
- **What the fail means, in the record's words:** did not reject; with 73.5% power at pooled IR
  0.30, an effect of that size would likely have been detected; a smaller effect is not ruled
  out. With W32's B1 (W132), both mechanisms' short-hold routes are now used, one design per
  mechanism (A2 and A3 are never carded).

### Rulings (2026-12-15, in `docs/DECISIONS.md`)

- A re-test keeps every condition of the original gate, placebo ranks included, and R1's bar adds
  to them (applied in W133 above, card amendment A). W132's fail is unaffected, because an added
  condition can only turn a pass into a fail. Lead ruling, confirmed by the CoS.
- Future cards with a persistent dose (lag-1 autocorrelation 0.5 or more) take the bar as the
  largest of z, the design's own simulated value and a real-null value, from nulls that keep slow
  noise; the 0.5 threshold is fixed and not tuned (CoS ruling). Size checks of past gates flag
  only; they change no verdict, and a flagged PASS needs a replication before anyone leans on it.
- R1's guard keeps the lower of two readings but replaces its direct-Sharpe reading by a HAC Sharpe
  reading, for future cards only and only with the bar above. Because this was decided after three
  designs had stopped under the old reading, the first PASS under the new reading counts only after
  it replicates on separate data. The 0.70 power floor and the IR 0.30 target do not move (CoS
  ruling).

### Lessons

- **A pre-set bar above t >= 2 turned what the old rule would have called a kill-only pass into a
  fail** (#623): W133's t +2.197 with rank 2 of 41 would have read as a kill-only pass under the
  old t >= 2 rule; against the critical value 3.608, fixed before the outcome, it fails. The card's
  pre-set critical value decided (R1's own simulated value binds; the family bar z 3.209 would also
  have failed it). It is not evidence of an edge.

## Verdicts of 2026-12-15 (lead 4, late evening, #616-#618, #620)

In plain words: one gate ran, the first since W128 and the first on long data with R1's power
guard met. W32's rainfall idea, re-tested on about 195 years of UK data nobody had tested it on,
with a design that had an 80% chance of showing an edge of paper size, failed: W32 stays dead. That
argues against an edge of that size in that design; it does not rule out a smaller one. A methods
lane checked whether the gates' own test raised false alarms too often in a deliberately harsh
noise case: it often does there, but no recorded pass is flagged, and of the six kill-only passes
it could simulate, the three most exposed were already dead (the other four were not simulated); five pass rows of other kinds were not checked. Lead 4's
hand-over wrote its rulings into `docs/DECISIONS.md`.

Lead 4 merged 4 PRs after summary-36 (#619): #616, #617, #618 and #620 (none closed unmerged;
#477, #552, #597, #606, #608, #621 and this summary, #622, open). **Counts, recounted with
`research/lib/ledgerconsistency1.py` on main b412ad66 (2026-12-15): 150 mechanisms, 30 tested by
a strategy, none passed; 133 gates (132 plus W132); ten kill-only passes, all ten killed by their
replications; family bar p < 0.10 / 150 = 0.00067 (mechanism-bar z 3.21), unchanged
(`gate-null.md`, "Count after W132").** **Pick bar unchanged: N 1,761, N_eff 798, z 4.84**
(register re-run by summary-37 on every remote branch: 6,017 distinct tries). Gate id W132 was
assigned by the lead before any outcome was read.

### Long data: W32's short-hold re-test (gate W132; +1 gate)

- **drought-uk-short-1 (#616), card and step 1:** design B1 (one month's England and Wales
  rainfall, standardised by calendar month, held one month after a one-month skip, against the
  consol's monthly excess return over bills; untouched leg 1767-1961, 2,336 months). Card
  amendment A closed the step-2 choices after review (outcome closure months kept, the bootstrap
  and its seeds named, the t named, the files pinned, aborts defined). R1's guard at pooled IR
  0.30, four noise cells, both readings, four seeds: **binding lowest 80.0%** on the
  50,000-draw probe (the first, 500-draw run gave 80.3%); own simulated critical value 3.311. GO,
  no outcome read. The card put its own prior for an effect of this size under 10%.
- **drought-uk-short-1-step2 (#620), gate W132, run once as carded:** 2,336 of 2,336 rows kept;
  b -0.0081 per SD of rain (the predicted sign), **t -0.353** (Newey-West 12 lags) against **c
  3.311** (the largest of z 3.209, the own value 3.311 and a real-null block bootstrap 3.211);
  **"Fail: W32 stays dead"**. Shown only, never deciding: to 1846-06 t -0.36, from 1846-07 t
  -0.16, the whole span 1767-2015 t -0.10. Counted under W32's mechanism: +1 gate in N (133),
  no new mechanism; no re-run under another lag, hold, window or leg.
- **What the fail means, plainly:** the design had 80% power at a pooled IR of 0.30, so an edge
  that large in this design on this leg is unlikely; a smaller edge is not ruled out, and one
  design on one leg is no proof that the idea has no edge at all. It is one design per mechanism
  under R1's current reading (DECISIONS 2026-12-15); B2 and B3 stay uncarded. W41's design A1:
  step 1 in progress (cabinet-uk-short-1, #621, open).

### Methods (synthetic; nothing re-scored, counts unchanged)

- **gate-size-persist-1 (#618), the size check asked for in the review of #614:** 75 kept rows
  (power-floor-1's 73 plus W97 and W102), 60 with a persistent dose (acf1 >= 0.5). Every kept
  gate predates R1, so none was judged against a synthetic value, and none at the bar: every gate
  since wide-9 was kill-only, judged by t >= 2 on the predicted side plus its own placebo ranks on
  the real outcome (calendar shifts in 72 of 75 rows). The t condition alone in the slow20 cell
  is above twice its nominal 2.275% in **54 of the 60** persistent designs (10 of the 60 already
  above twice under Gaussian noise; against each row's own Gaussian size, 34 of 60). slow20 is a
  **stress cell** (a fifth of the noise variance in a slow AR(1); for a return outcome a one-year
  variance ratio of about 2.7 monthly and 9 weekly, where real returns sit near 1), not a typical
  null for returns. Of the six kill-only passes simulated, only **W32, W36 and W111** are above
  twice their own Gaussian size, and all three were already killed by their replications (W53,
  W73, W99 and W123 were not simulated). **No recorded PASS row is flagged; five were NOT
  CHECKED** (checked later, #625 / #629: all five flagged) (breadth-1, reentry-lean-1,
  p1-joint-null-1, p1-bonds-1, p1-railway-issuer-1), because
  they rest partly on a plain value or a short-memory null and are not gate designs this lane
  could simulate. No verdict, count or figure changed. Open from it: the gate's full rule under
  slow20 with its surrogate and joint-null conditions (DEEPER; done later for the card's set,
  #628, 46 of 50 rows, only W84 flagged, a failed gate), whether real outcomes carry a slow
  part (needs a card), and whether future synthetic floors add a slow-noise cell (a ruling).

### Rulings recorded (lead 4's hand-over, #617; `docs/DECISIONS.md`, 2026-12-15)

- One design per mechanism may go to step 2, and a re-test that runs step 2 counts +1 gate in N
  whatever it finds; a step-1 stop books no gate (#612, #616; applied in W132 above).
- The CoS's Q3 ruling: under R1's current reading long data is closed for monthly designs that
  hold a position for months; whether that reading is right is open and is decided from #614's
  map on size first, then power; any change of the reading is written down before the next
  long-data test and applies to future tests only (settled later, `docs/DECISIONS.md`
  2026-12-15: HAC Sharpe reading with a slow-noise bar, future cards only).
- The CoS's Q5 ruling: the stop rule reads each book against the yardstick registered when the
  book was opened, also while the book is in cash; a yardstick changed after seeing the record is
  a new book.
- A pre-set bar missed by any margin is missed (W48's rebuild, #589, stays not cured).
- Years our own gates have seen count as seen, whatever sign was tested (#596, #584, #586).

### Lessons

- **Enough power turns a fail into information** (#620): W132 is the first gate whose fail says
  something about an edge of paper size in its design, because it had 80% power at that size on
  R1's pooled scale, shown before the outcome was read; the many earlier fails, at a median of
  about 2% on that scale, said little either way.
- **A harsh noise case shows where a test is fragile, not that past results were wrong** (#618):
  the check found the exposure, flagged no recorded pass, and named the rows it could not
  check.

## Verdicts of 2026-12-15 (lead 4, evening, #611-#615)

In plain words: no gate ran. Long data is not closed for every design: the same untouched UK
legs of about 200 years give a design whose position lasts about a month enough power under the
guard as it is read today, while designs that hold for months stay stopped. The lead chose one
such design for W32 and one for W41 before any outcome; W32's is carded and in review, and none
has been run. A methods lane laid out the table the Chief of Staff asked for on how to read the
guard, and found on the way that the gate's own test rejects too often when part of the noise is
slow and the dose persistent; which past gates that touches is being checked, and nothing has
been re-ruled. Two held BEA rows (W97, W102) were cured from archive files the Chief of Staff
fetched by hand and are back in the power figures, which barely move. 39 of the coverage
table's 91 P8 series now come from open publishers.

Lead 4 merged 5 PRs after summary-35 (#610): #611-#615 (none closed unmerged; #477, #552, #597,
#606, #608, #616, #617, #618 and this summary, #619, open). **Counts, recounted with
`research/lib/ledgerconsistency1.py` on main e72787c2 (2026-12-15): 150 mechanisms, 30 tested by
a strategy, none passed; 132 gates; ten kill-only passes, all ten killed by their replications;
family bar p < 0.10 / 150 = 0.00067 (mechanism-bar z 3.21), unchanged since "Count after
summary-33" (`gate-null.md`).** **Pick bar unchanged: N 1,761, N_eff 798, z 4.84** (register
re-run by summary-36 on every remote branch: 6,014 distinct tries). No gate id was reserved.

### Long data: short-hold doses (step 1 only; no outcome read, counts unchanged)

- **longdata-shorthold-1 (#612), planning on dose-only power:** on the same untouched legs, with
  the same engine and noise cells as #604 and #607, the lowest power at pooled IR 0.30 over four
  cells and both readings is B1 (`drought-inflation`, one month's standardised rainfall held one
  month after a one-month skip, 1767-1961, dose acf1 0.05) **80.7%** (80.3-81.7% over three seeds), B2 (June-August rainfall
  held in October only) **75.9%**, A1 (`cabinet-collapse`, #607's 42 event months held one month,
  216 years) **74.2%** on two seeds and **73.5%** at the lowest of three, but only with the stale 1721-1825 index in (from
  1825, 20.5%); C1 (`enso-commodity`, annual) 88.8-90.0% on a synthetic stand-in dose only (the
  real reconstruction is not on disk). Persistence map on the same legs: acf1 about 0.5 67-75%,
  0.66 71%, 0.83 47% (#607), 0.94 39% (#604). A clear is the power half only; for B2 (one
  position month a year) and A1 (42 position months in 216 years), whether an effect that large
  in so few position months is plausible is the long shot.
- **Lead's decision (2026-12-15, on dose-only power, before any outcome):** W32 gets B1; B2 and B3 (a
  two-month rainfall hold) are not to be carded for W32. W41 gets A1 only, a border case that waits for the seed-stable
  probe before any card. Only one design per mechanism may go to step 2; a re-test that runs step
  2 counts +1 gate in N whatever it finds, a stop at step 1 counts none. W32's B1: card and step 1
  in review (drought-uk-short-1, #616); step 2 not run.

### Methods (synthetic; nothing re-scored, counts unchanged)

- **r1-persistence-map-1 (#614), the table for the CoS's Q3 (how to read R1's pooled IR):** one
  market, monthly, DK t with 12 lags, AR(1) dose, four noise cells, 100 to 400 years. In the
  slow-noise cell at 200 years the direct-Sharpe reading falls through 0.70 at dose acf1 0.451
  (stale cell 0.413), the mean-t reading at 0.794; in the independent-noise cells the two agree
  within 2.5 points at every acf1. Cause: the direct Sharpe's sqrt(12) assumes the implied
  position's monthly returns are serially uncorrelated, which a persistent dose times slow noise
  breaks; the DK t sees it. Each option for the ruling (keep the lower reading, take the mean-t
  alone, or replace the direct Sharpe by an annual-sum or HAC Sharpe) is laid out with its power
  and own size; no reading is recommended. `guard_power` gained a seed-stable probe (defaults
  unchanged): with 50,000 probe draws the stopped guards read #586 41.1-41.5%, #604 40.0-40.2%,
  #607 43.4%, all under 70%. Post hoc, the three stopped doses sit at about acf1 0.75 on the
  AR(1) axis (their persistence fades by lag 12).
- **The gate's own size (review of #614):** under slow noise with a persistent dose the DK t
  rejects 13.0% at nominal 5% (acf1 0.97; 7.0% at 0.8); at the bar about 20 and 2.5 times nominal
  by a normal-approximation estimate. R1 corrects this only where a gate's critical value comes
  from a null that keeps the slow part; no option of the Q3 ruling changes a gate's own size.
  Which kept gates are exposed: gate-size-persist-1 (#618, open). No verdict is re-read here.
- **gate-power-5 (#615):** W97 and W102 on R1's scale (open-copy designs): 31.6% and 24.2% at
  pooled IR 0.30, both on the mean-t reading alone. The R1 column moves from 73 to 75 rows:
  median 2.0% to 2.2% at 0.30 (0.6% to 0.7% at 0.15), expected passes about 4.2 to 4.8; no row at
  50%; with the two rows at 0 (the low bound) 1.9% and about 4.2. The per-row line moves to 93
  rows, 43.1% at r 1%. Already in the power bullet of "What we know now" (updated by #615).

### Data custody and held rows (no verdict changes)

- **held-rows-cure-4 (#613): W97 and W102 cured.** On three BEA release-archive files the CoS
  fetched by hand (to the million), W97 gives the same 944 row months and W102 the same 832, each
  with t equal to the recorded t (gap 0.0) and power rows equal to the recorded ones; #603's
  diagnosis (rounding, and one stale capital stock) holds. `wide59` and `wide61` read the archive
  files for these inputs. gate-power-2's rows 68, 47.55% at r 1%; all kept rows 87, 42.3%.
- **p8-treasury-prefix-2 (#611):** the long-run coverage table takes a fixed list of the P8
  vintage folder's 91 series (no listing) and reads the 39 with an open re-source from their
  publishers; 52 stay on P8 (read only under a reproduction flag), among them publisher A's 33
  monthly rates, whose open route is bond-resource-1's pending hand download. The US ten-year
  rate check stays on P8 (no open copy on disk). smooth-screen-1's three Board daily rows are
  grouped under the Board's name. No recorded verdict or SUMMARY figure changed.

### Lessons

- **For the long-data guard, how long a position is held mattered more than how long the data
  is** (#604, #607, #612): on the same 200 years, a one-month hold clears and a months-long hold
  does not, under today's reading. The clear says nothing about whether the effect is there.
- **A power question can turn up a size question** (#614): checking how the guard reads power
  showed that the gate's own test can over-reject in one noise case; the size check comes first.

## Verdicts of 2026-12-15 (lead 4, afternoon, #538, #592, #594-#596, #598-#605, #607, #609)

In plain words: no gate ran. Two more re-tests on about 200 years of UK data (English rainfall
and bond returns; changes of government and share returns) stopped before any result was read,
on the point #586 showed on its full span: when part of the noise is slow, a design that holds
its position for months has under half the power the guard asks for, and about 200 years, the
longest untouched legs found, did not suffice. Under the power rule as it is read today, that
closes the long-data route for such designs at those lengths; whether that reading is right is an
open question, put to the Chief of Staff (2026-12-15). The forward record was measured for how
long it must run: decades, for an edge of paper size. A stop rule for the live books was carded
(not applied): it would catch a broken book within months but not a book that merely has no edge.
Together with #591 this leaves the project with no near-term route to confirm or refute a modest
edge (the power bullet of "What we know now"). On P1's equity index the timing survives joint
draws, but the card's validity check failed, so the wording stays. The held BEA rows were traced
to rounding (and one stale input); a cure needs figures BEA's open tables do not show. The rest
was custody and naming: a file-by-file origin table for the desktop hourly store, P8's own series
codes out of the current tree, and the last stage of the register's key redaction.

Lead 4 merged 15 PRs after summary-34 (#593): #538, #592, #594-#596, #598-#605, #607 and #609
(none closed unmerged; #597, #606, #608 and this summary, #610, open). **Counts, recounted with
`research/lib/ledgerconsistency1.py` on main 08cc1bda and again on ffd98945 (2026-12-15): 150 mechanisms, 30 tested by
a strategy, none passed; 132 gates; ten kill-only passes, all ten killed by their replications;
family bar p < 0.10 / 150 = 0.00067 (mechanism-bar z 3.21), unchanged since "Count after
summary-33" (`gate-null.md`).** **Pick bar unchanged: N 1,761, N_eff 798, z 4.84** (register
re-run by summary-35 on every remote branch: 6,009 distinct tries). No gate id was reserved.

### Long data under R1 (step 1 only; no outcome read, counts unchanged)

- **longdata-hunt-1 (#596), desk hunt:** as far as the searches reach, open data long enough for
  R1's guard on an untouched leg exists only where the claim is modern and the dose exogenous or
  political; for trend, momentum, carry, value, seasonality and dividend-yield claims the
  published long-history studies have already used the open long spans (it challenges, at search
  level, #584's untouched commodity-trend leg 1675-1799). More markets do not buy years (R1 states
  the guard on the pooled IR, so about 155 years for one market or forty). Ranked by analytic
  power at IR 0.30: `drought-inflation` on English rainfall (195 years, 0.84 / 0.79),
  `cabinet-collapse` on UK ministry changes (216 years, 0.89 / 0.84, but only with the stale
  1721-1825 share index in), `inflation-memory` on UK prices (about 185 years, 0.81 / 0.75, a
  persistent dose). Lead's ruling (review of #596): years our own gates have seen are seen
  whatever sign they tested, so W41n's 1921-1959 is cut from W41's leg. Three browser items for
  the CoS (two hosts refuse scripts, one is Tier 1).
- **drought-uk-long-1 (#604): STOP.** A re-test of `drought-inflation` (W32's channel, lead's
  counting call) on England and Wales monthly rainfall (Met Office HadEWP, Open Government
  Licence; cite Alexander and Jones 2001) and the consol excess return, untouched outcome months
  1767-1961 (194.7 years). The sign is wet, not dry (excess summer rain, not drought, hurt the
  English wheat harvest), fixed on the card. Power at pooled IR 0.30: 80% on independent noise,
  **38.5%** in the slow-noise cell on the direct-Sharpe reading (dose acf1 0.94); guard 70%:
  stop. The outcome workbook was not opened.
- **cabinet-uk-long-1 (#607): STOP.** A re-test of `cabinet-collapse` (W41, b > 0) on UK share
  excess returns over the six months after a change of Prime Minister outside a general election
  (rule from constitutional practice; 42 events from English Wikipedia's list and parliament
  pages, CC BY-SA 4.0, checked by code), untouched 1721-1920 plus 1960-1975 (216 years), the
  stale 1721-1825 index in with its own noise cell. Power at pooled IR 0.30: 78.7-88.3% on
  independent noise, 60.9% in the stale cell, **46.8%** in the slow-noise cell on the
  direct-Sharpe reading (position acf1 0.83); stop. From 1825 alone 28.5% / 44.4% (Gaussian). An
  event dose held six months did not avoid the slow-cell collapse that #596 expected it to avoid.
- **Shared reading (#586, #604, #607):** #604 and #607 fail on the same cell and reading, 38.5%
  and 46.8%, on untouched legs of about 200 years; #586 fails there on its 202-year full span
  (40.4%) and on its 111.5-year untouched leg in every cell (too few unseen years). Whether the
  direct-Sharpe annualisation in a slow-noise cell is the right reading for persistent monthly
  designs is an open question, put to the Chief of Staff (2026-12-15) (#607's DEEPER item for the
  lead's call, shared with #586 and #604); a change would apply to future cards only. `inflation-memory` (#596's rank 3) has a persistent dose too, so the same reading would
  likely stop it (a reading, not a computation).

### The forward record and a stop rule (synthetic; nothing re-scored)

- **forward-record-power-1 (#594):** on R1's scale the years for a 50% chance at one-sided 5% are
  about 11 / 30 / 120 at pooled IR 0.50 / 0.30 / 0.15 (41 / 114 / 458 at the research bar; for 80%
  multiply by about 1.6 to 2.3), the same for every book and against zero or a yardstick. Every
  book has 0.05-0.09 years. The books move together (mean correlation of daily returns 0.80 over
  11 books, about 1.2 independent books; the book all in cash so far left out), so the
  equal-weight pool still needs about 24.5 years at IR 0.30 per book. Read as a test, the record
  cannot confirm or refute an edge of plausible size within the project's horizon; it can show
  that the books run as written, catch disasters and keep an honest out-of-sample trail. The
  correlation is a descriptive statistic of our own published results, about a month of data.
- **killswitch-card-1 (#601), a carded stop rule, not applied to any book:** a covered book
  (the 8 with a yardstick) stops at the first month end k (6 to 120) at which the one-sided
  Newey-West t of its monthly active return is at or below a threshold set so that a book with
  true active IR 0.30 is stopped within ten years at most 5% of the time (T_6 -6.15, T_12 -3.77,
  T_60 -2.21, T_120 -1.83). Operating figures (synthetic, normal noise): false stops at IR 0.30
  4.1% in ten years (3.1-5.1% over four noise cells), 7.5% at IR 0.15, **13.6% at IR 0**, 37.5%
  at IR -0.30; half of books at IR -1.0 stopped by about month 43; a broken book (mean loss 2
  monthly SD a month) stopped at month 6 in 65-76% of cases by noise cell and within 12 months in
  98.7-99.8% (99.6% on normal noise). A stop rule on results can catch only large failures;
  faster catches of a book not running as written belong to the daily reconcile check. Applying
  it is a runner-slot item (confirm crypto_mean_reversion's yardstick first).

### P1 (descriptive; no gate, counts unchanged)

- **p1-joint-null-2 (#599): "Holds, timing beyond autocorrelation" stands, no wording change.**
  On the stale-filtered P1 equity index (44 falls in 13 clusters) #456's joint nulls give p_J
  0.001 per fall and per cluster, but the card's validity check failed (joint worlds cluster no
  more than the per-segment ones: median falls a cluster 3.40 JBB against 3.63 BB, observed
  3.38), so by the card's rule the SUMMARY line stays. No null reproduces the largest cluster's
  share (0.34 against 0.24-0.28).
- **p1-credit-verdict-fix-1 (#598):** #565's verdict code never matched a top-rung verdict text
  (the fix #577 made for its own code); re-run offline from cached worlds,
  `results/p1-credit-bonds-1.md` is byte-identical: "Too few falls" and every number unchanged.

### Data custody and held rows (no verdict changes)

- **bea-histdatacore-1 (#592):** BEA's data is public domain and its terms do not bar scripts,
  but its release archive's pages and files sit under a robots-closed path (a generic Disallow:
  Tier 2); no vintage file was fetched (11 requests). The gates' own vintage is the one
  held-rows-rebuild-3 already ran on, so the archive could cure W97 or W102 only if their P8
  copies were stale, and W48 not at all.
- **held-rows-p8look-1 (#603):** W97's P8 copies are BEA's current vintage at a finer precision
  (to the million; BEA's open table rounds to 0.1 billion): rounding, not stale. W102: rounding on
  investment, plus a government capital stock that is stale in 2021-2024 (it carries W102's
  largest dose gaps). Neither is aggregation or scale. A cure needs BEA figures to the million,
  three archive files behind the robots-closed path (a CoS browser item); whether those files
  carry that precision is not known.
- **intraday-origin-1 (#600):** the audit hook classes the desktop hourly store file by file, by
  its writer (CoS ruling 2026-12-10; `docs/DECISIONS.md` 2026-12-15): coin series and the
  collector's log open, the seeded ETF hours and revisions log P0 (runner kind), every other name
  P2. gate-power-4's held P0 draws (#570), and any lane's `p0-held-<date>/` folder, are P0 that no
  flag opens. The store does not exist yet on disk (desktop timers not installed); the runner is
  untouched.

### Names and records (mechanical; counts unchanged)

- **names-pass-p8codes-1 (#595), names-pass-p8codes-2 (#605):** P8's own series codes are out of
  the current tree: plain-words labels citing the publisher's own code where it has one, keyed
  through the private registry; no number changed (#605's builders re-run byte-identical where a
  re-run is allowed). Seven append-only `tries.md` rows still carry such codes; they wait for the
  CoS's combined documented redaction (a slot of its own).
- **p8-treasury-prefix-1 (#609):** the last P8-prefix reads in the long-run builders: the seven
  daily Treasury yields of the ETF checks are read by their public Board H.15 keys from the open
  H.15 file (cut at the P8 copy's last day; the input series are identical, value for value),
  and smooth-screen-1's daily rows take their kind (yield or price) from a declared table
  instead of a P8 prefix that no longer matched. No committed number changes; counts unchanged.
- **register-redact-3 (#538), a runner change merged at 16:30 UTC on 2026-12-15, after that
  day's finished daily run:** stage 3, the last, of the hash-listed research keys (77 keys, an
  idea-level id), and the one-off clean-up of 141 old `tries.md` rows to their ids (32 keep a
  short public head: gate id, verdict or one of 4 `wide-<n> candidate` notes); N, N_eff and the pick bar unchanged.
- **index-rows-1 (#602):** `INDEX.md` rows for 30 records since summary-33 and the table
  separators repaired (four tables had rendered broken); this summary adds the rest.

### Lessons

- **For #604 and #607, persistence, not length, decided the long-data re-tests.** Both had about
  200 untouched years and failed on the same slow-noise cell; an event dose held for months is as
  persistent as a level dose. (#586's untouched leg failed on length too.) A card on long monthly data should look at its dose's persistence first.
- **A stop rule on results is a tripwire for disasters, not a judge of edges**: over ten years an
  IR of 0.30 and an IR of 0 differ by under one unit of t (#601).
- **A precision gap is not a vintage gap** (W97, W102): finding where a held copy differs comes
  before fetching another vintage.

## Verdicts of 2026-12-09/15 (lead 3, evening, and lead 4, #522, #553, #557-#591)

In plain words: no gate ran. The main result is about the tests already done: put on the scale
the power guard now uses (the CoS ruling R1), the 73 past gates that can be read on it had a
median chance of about 2% to detect an effect of the size published papers report, and under 1%
for a realistic live effect, so the long run of fails says little about whether those ideas were
wrong (the power bullet of "What we know now"). That guard, or a missing as-known route, stopped
every new candidate before any outcome was read: three country panels, a modern currency design and two re-tests on long UK
data. Three long open data sets arrived, but none has enough untouched years to carry a gate of
its own. On private dataset P1's railway debentures, trend's crash-insurance timing shows issuer
by issuer, fragile on one check. One held power row (W96) was cured on its publisher's own table;
three others were not. The audit hook now covers every restricted source, and the runner's log
no longer quotes a source's answer text.

Leads 3 and 4 merged 34 PRs after summary-33 (#563): #522, #553, #557-#562, #565, #566 and
#568-#591 (#567 closed unmerged; #592, #594, #595 and this summary, #593, open). #553, #571, #575 and #578 had already put their own lines into
"What we know now". **Counts, recounted with `research/lib/ledgerconsistency1.py` on main 3cdc0cc5
(2026-12-15): 150 mechanisms, 30 tested by a strategy, none passed; 132 gates; ten kill-only
passes, all ten killed by their replications; family bar p < 0.10 / 150 = 0.00067 (mechanism-bar
z 3.21), unchanged since "Count after summary-33" (`gate-null.md`).** **Pick bar unchanged: N
1,761, N_eff 798, z 4.84** (register re-run by summary-34 on every remote branch: 6,000 distinct
tries). Gate ids W129 (carbon), W130 (`xtsmom` on UK data) and W131 (UK short rate) were reserved
and not used; W119 (`fraud-revelation`, #477) is still open, not counted.

### Power on the guard's scale (post hoc, descriptive; nothing re-scored)

- **power-calib-1 (#575; CoS ruling R1, `docs/DECISIONS.md` 2026-12-09).** On gate-shaped
  synthetic panels the analytic per-market formula the cards quoted is conservative at its own
  IR but on a scale where IR 0.30 is a pooled Sharpe of several units. R1: power guards are
  stated on the pooled per-year IR of the implied portfolio, simulated on the card's own design,
  against the larger of the design's real-null critical value and a synthetic floor; past guards
  get dated re-read notes and keep their results. On that scale the mean t is about IR x
  sqrt(years), so 0.70 at IR 0.30 needs about 155 years.
- **power-scale-recompute-1 (#578).** The gate-power IR columns were already pooled, but at the
  kill-only line; the rows were rebuilt at the bar and against each design's own critical value
  (above the bar in most rows). The lead's note under R1: where the mean-t and direct-Sharpe
  readings differ, the lower counts. Re-read notes: W125 0.56, W126 0.06, W128 0.47 analytic at
  IR 0.30; carbon-xc-1's CX1 does not run (0.088 simulated). Its row figures are quoted for 66
  rows since W59 stays out (lead's call).
- **gate-power-4 (#570).** Six two-way and own-design gates (W121, W125-W128, W115) added; P0
  rows left out by the CoS ruling (a power simulation on held P0 rows would be a new
  computation). On R1's scale at IR 0.30: W125 27.6%, W128 26.3%, W126 26.4% on the coarse grid
  (4.7% on the fine one, #591), W115 3.5%, W121 3.0%, W127 1.4%. On the per-row scale with W96
  back: 91 gates, median 42.3% at r 1% (per-row figures overstate power on the pooled scale).
  W123 / R123 pass rule (d) in 99.6% / 100% of draws at r 1%, an effect far larger than plausible.
- **power-floor-1 (#591): the headline.** R1's synthetic floor (100,000 draws) added for the 66
  rows and W96's open copy, so R1's column covers all 73 kept rows with a calendar: median 2.0%
  at IR 0.30, 0.6% at 0.15, no row at 50%, 4.2 expected passes if every gate carried IR 0.30
  (0.7 at 0.15). The floor binds in 28 rows and lifts all 7 critical values that sat at or below
  the bar above it. A finer effect grid lowers the sparse event rows a lot (W41 38.6% -> 10.5%,
  W40 7.5% -> 1.8%, W18 6.7% -> 1.7%) and W126 (26.4% -> 4.7%). Limits: t only (no rank or
  #284 condition), a lag-0 linear plant, power interpolated in IR; the medians are if anything
  slight upper bounds. (2026-12-15: with W97 and W102 cured, 75 rows, 2.2% / 0.7%, 4.8 expected;
  gate-power-5, #615; see the power bullet of "What we know now".)

### Stopped at step 1 by the power guard or the data (no outcome read, counts unchanged)

- **carbon-xc-1 (#557):** the carbon-transition dose on 37 World Bank archive vintages (88
  markets, 2000-2024) had power 1.00 per row but 0.088 at a pooled IR of 0.30; after R1 the
  lead ruled that CX1 does not run (#578).
- **country-risk-xc-1 (#560):** governance-change dose: no as-known route (the open archive holds
  the estimates only from its 2023-12 vintage), power at most 0.69; stopped.
- **tax-wedge-xc-1 (#562):** corporate tax-rate changes across 90 markets (Tax Foundation data,
  open for non-commercial use): 0.043 / 0.109 at pooled IR 0.15 / 0.30, simulated null critical
  value 4.81; stopped.
- **cycle-fx-modern-1 (#568):** the monthly as-known route for `cycle-fx-xc` has measured N_eff
  42 (16 currencies, 1974-1998), power 0.079 at IR 0.30; stays parked.
- **ideas-hunt-8 (#559), ideas-hunt-9 (#579):** on R1's scale annual designs need about 155 years;
  ideas-hunt-8's four candidates reach 0.03-0.52. Only the Bank of England's millennium workbook
  (UK monthly series from 1709) clears it with margin, which gave the next two lanes.
- **xtsmom-uk-long-1 (#585):** a re-test of `xtsmom` on UK shares and consols 1755-2017: 0.93 at
  pooled IR 0.30 on the full span against the earlier best 0.27, but the untouched leg (1755-1799,
  since a published 1800-2014 sample counts as seen) has 0.06; stopped, W130 released.
- **short-rate-uk-long-1 (#586):** a re-test of `fed-hiking` on the UK short rate: 40.4% on the
  full span in the card's guard cell (slow noise, direct-Sharpe reading), 14.3% on the untouched
  leg; stopped, W131 released.
- **longpanel-data-1 (#573), longpanel-data-2 (#584):** three long open panels (sovereign bonds
  since 1822, a four-century commodity panel, real commodity prices 1850-2025; the CoS ruled all
  three open, cite the authors). None can carry a stand-alone gate under R1: four-century
  commodities 0.94 on all years but 0.46 on the untouched 1675-1799 leg; 1850-2025 commodities
  0.55-0.59; sovereign bonds 0.50 (0.25 outside P1's years), with no prices after 1980. Both
  proposals parked (lead 3); the sovereign panel serves cross-check cells only.
- **p1-default-split-1 (#582):** P1's cleaned bond file has no dated default notes; stopped as
  the brief said (the railway section file has an arrears clock, a route for #577's follow-up).

### Crash insurance on P1 credit (descriptive; no gate, counts unchanged)

- **p1-credit-bonds-1 (#565):** P1's corporate and railway bonds as country medians: "Too few
  falls" (19 falls in 11 clusters, 11 of them Russian (9 in 1918-1925); 6 clusters with a gap
  where 8 were needed). Per fall beyond the joint null, per cluster not.
- **p1-railway-issuer-1 (#577): "Holds, timing beyond autocorrelation", outcome (B).** Issuer
  indices of P1's railway debentures (311 segments of 223 issuers, 1870-1926): 120 falls at 20% in
  10 linked clusters; the rule lost less in 9 of 10 clusters; per-fall gap +0.127 (joint p
  0.002), per cluster +0.123 (joint p 0.085); handed back in the rebound; cheaper than holding
  less. Fragile: price only (coupon credited in default not ruled out) chains into 5 clusters and
  loses it; both eras alone have too few falls; 7 of 10 clusters overlap the sovereign calendar.
- **p1-stale-ownvol-1 (#571):** already in "What we know now" (the P1 equity line).

### Data custody and held rows (no verdict changes)

- **held-rows-rebuild-1, -2 (#561, #576):** W82, W83 and W90 rebuilt as labelled rows on open
  real-time doses, outside every aggregate; W73 / R73 have no open script route, and W51 only a
  chained rebuild from the Board's release archive.
- **bea-fetch-1 (#583):** BEA's interactive tables for the held BEA rows fetched within robots
  and terms (16 table views, current vintage only): they cover W48, W96, W97 and W102 in full,
  but no as-known dose can be built from them.
- **held-rows-rebuild-3 (#589): W96 cured** (same 577 rows, t equal to the last digit, power row
  equal) and back in the aggregates. W97 and W102 do not reproduce (the P8 copies carried other
  numbers than BEA's table). W48 misses the card's 1e-10 bar at rounding level (t gap 1.28e-10)
  and stays not cured: the lead ruled that loosening a bar fixed before the number would be
  post hoc; a change must be made prospectively in DECISIONS.
- **hook-replay-1 (#572), p8-gap-3 (#580):** every script behind a number recorded since
  2026-12-08 22:00 UTC re-run under the audit hook: one unguarded P8 read (h8-cell-1, W100's
  cell), now guarded; a re-run of two cells on P8 classed a minor slip with no new value (CoS).
  W59's cached gate-power draws are refused; W59 stays out of the R1 aggregates (lead's call).
- **restricted-audit-2 (#558):** the open-audit hook now also refuses held P0 copies, runner-
  written P0 copies, P10 (held, frozen, reproduction only) and P2 rows, the private ledger and key
  files, classed by the code that wrote each file; full suite with flags unset: 0 refusals.
- **boe-workbook-sweep-1 (#587):** the millennium workbook is not under the Open Government
  Licence (CoS): free to download, the publisher's website terms allow personal or internal
  non-commercial use, no series republished. The wrong label was taken off 22 places; no number
  changed. Three raw monthly values remain in one append-only tries row and its mirrors, pending
  a CoS ruling.

### Methods (descriptive, post hoc; nothing re-scored)

- **tally-12-joint (#553):** already in "What we know now": SUMMARY relies on the most cautious
  reading (CoS ruling R2): equity common r about 0.70%, IR95 about 0.275 / 0.32; the chain and
  joint figures are named beside it.
- **combine-xc-1 (#566):** the combination of the four failed open country-panel doses (W121,
  W126-W128) is not clearly stronger than the best single one (t +2.23 against +1.75, inside the
  shared-phase null; nothing on the wider frame): "no signal" stays the better reading.

### Runner, records and tools (counts unchanged)

- **log-guard-1 (#522), a runner change merged after a daily run:** the two bill-rate parsers
  quoted an answer's text into the public log; they now describe it instead, and an offline test
  finds no private name or host in any output, public or private mode. The first scheduled run
  with it is the next one after the 2026-12-13 slot (started 2026-12-14 10:05 UTC, passed).
- **ci-speed-3 (#569):** one research-tally reading 10.8 s -> 5.3 s CPU by parsing identical rows
  once; no check weakened.
- **names-ids-5 (#574), review-nits-1 (#581), review-nits-2 (#590):** labels and wording only (a
  10-year yield column label in plain words; the private-name guard now fails, not skips, without
  the registry outside CI; rounding and wording nits of #584-#589); no number changed.
- **handover-lead3 (#588):** lead 3's hand-over in `next-steps.md`.

### Lessons

- **A guard shown on the wrong scale buys nothing.** Guards met per row (W125, W126, W128,
  carbon) give 0.05-0.28 when simulated on the pooled scale; the scale has to be fixed before a
  card, which R1 now does.
- **Low power argues for fewer, better-powered tests, not for looser bars.** The past gates rule
  out large effects only; the useful next tests are the few with long untouched data, and the
  forward record, which is slow.
- **A bar fixed on the card holds at rounding level too** (W48).

## Verdicts of 2026-12-09 (desktop lead, day, #502, #507, #523-#556, #564)

In plain words: two new ideas were tested and died. Markets whose share trading rose above its
own past earned a little less the next year, as the liquidity story predicts, but far too weakly
to pass (W127, 84 markets). A rising share of income going to the top 1% did not come before
lower stock returns on the countries and years the original paper had not used; the sign was even
the other way (W128). Most of the day went to data custody: every figure built after the exit
from private dataset P8 from files of P8 origin was found and withdrawn or held, open copies of
some of the affected inputs were taken from their publishers, and a permanent audit now
stops any test or lane script that opens a P8-origin file without naming a gate it reproduces.
No gate's verdict changed. The equity tally was re-read without the gates whose inputs are held
for reproduction only, and it became looser, not tighter. Three idea hunts produced candidates,
none yet carded. The runner gained its private mode (still off).

The desktop lead merged 30 PRs after summary-32 (#526): #502 (with #467, #483 and #499, which
merged with it), #507, #523-#525, #527, #528, #530-#537, #541-#551, #554-#556 and #564 (#529,
#539 and #540 closed unmerged; #546 is the one-commit copy of #540; #538 is open). **Counts,
recounted with `research/lib/ledgerconsistency1.py` in "Count after summary-33" (`gate-null.md`):
150 mechanisms, 30 tested by a strategy, none passed; 132 gates; ten kill-only passes, all ten
killed by their replications; family bar p < 0.10 / 150 = 0.00067 (mechanism-bar z 3.21).**
W127 and W128 are each a new mechanism (lead's calls). **Pick bar unchanged: N 1,761, N_eff
798, z 4.84** (register re-run by summary-33 on every remote branch: 5,913 distinct tries).
W119 (`fraud-revelation`, #477) is still open, not counted.

### Gates (W127 and W128 fail; two new mechanisms, both dead)

- **turnover-xc-2 (#534; step 1 #523): W127 `turnover-xc` fails.** The market-wide liquidity
  premium (Amihud and Mendelson 1986, Jones 2002; new mechanism by the lead's call, not W9's
  order-imbalance reversal or W114's survey sentiment): the World Bank WDI turnover ratio of
  domestic shares as first published (year-end archive vintages), its log against its own
  trailing five years and net of the same year's cross-market mean, before the next return
  year's JKP USD excess return, 84 markets, 1,170 rows, return years 1999-2022. b -1.72% a year
  per dose SD (predicted sign), DK t -1.40, calendar rank 4 of 21, #284 shared-phase percentile
  19.4: fails every condition. Under-powered at a realistic IR of 0.15 (0.08), as the card said
  before any number (0.66 at IR 0.30). Dead, no re-run.
- **top-share-xc-2 (#535; step 1 #532): W128 `top-share-xc` fails, wrong sign.** The
  wealth-share heterogeneity premium (Toda, Walsh and Van Nieuwerburgh 2020; new mechanism by the
  lead's ruling on #532, not W38's consumption cycle): the WID top 1% income share of year T-3
  against its own trailing ten kept years, on country-years the 2017 working paper's panel did not
  use (JST and JKP parts), before the year-T equity excess return, 801 rows, outcome years
  1882-2025. The card's step A showed power 0.826 at IR 0.30 (assumed N_eff 223) before any
  outcome. b > 0, DK t +0.19, calendar rank 24 of 41, #284 percentile 54.8. The JST part leans
  the paper's way (t -1.21), the JKP part does not (t +0.77). Dead, no re-run.

### Stopped at step 1 or idea hunts (no statistic on any outcome, counts unchanged)

- **turnover-us-long-1 (#524):** no open US turnover ratio before 1975, and power at IR 0.30 is
  0.014 on a level dose (0.43 on a change dose only with a full series that is not open). Stopped.
- **ideas-hunt-5 (#531), bonds, currencies and commodities:** one mechanism new by the lane's
  search, `cycle-fx-xc` (business-cycle currency premium, Colacito, Riddiough and Sarno 2020;
  power 0.44 at IR 0.30 on an assumed N_eff). Lead's ruling: new but PARKED until a design with
  power at least 0.70 at IR 0.30 on a measured N_eff; ranks 3-6 dropped; nothing new with open
  commodity data.
- **ideas-hunt-6 (#536), daily and event doses:** on the annual-IR yardstick a daily dose's
  N_eff counts unit-years, not days, so only a country-dated dose across many markets gets real
  power. `fsr-tone-xc` (financial-stability report tone) counts under W105 by the lead's ruling
  and is parked until a data lane and a power guard; `flu-xc` is parked until the CoS reads the
  surveillance database's terms.
- **ideas-hunt-7 (#556), broad country panels with as-known open doses (candidates only):** rank
  1 `carbon-xc` (carbon-transition premium on World Bank API vintages; assumed N_eff 200, power
  0.11 / 0.76 at IR 0.15 / 0.30; published counter-evidence), rank 2 `country-risk-xc` (the
  re-test guard fails if it counts under W57 or W27), rank 3 `tax-wedge-xc` (0.66, under the
  line). Counting calls are the lead's; step-1 lanes for all three are open PRs (#557, #560,
  #562), not folded here.

### Data custody after the P8 exit (no gate verdict changes)

- **p8-slip-2 (#542; DECISIONS 2026-12-09):** lanes after p8-exit-1 had computed from
  P8-origin files. Withdrawn: per-market-ir-1's results (#527, its record is a stub), check-E
  cells using W50 / W53-W55 (tally-7, tally-9), their rebuilt real t (tally-joint-2) and #529
  (closed). Marked provisional: the tally-7 / -8 / -9 / joint-2 / r114 readings and the bond
  family's draws (W63). W56 was shown clean (Dallas Fed house prices and French data only) and
  restored. Every P8-origin reader and draw loader now calls `snaps.p8_guard`, which refuses
  unless `GRIMSTRADE_P8_REPRODUCE` names the gate being reproduced.
- **p8-slip-3 (#547):** gate-power-2's W50 and W53-W55 power rows withdrawn, W56's kept; the
  bond draws (W63, W66, W70, W74, W76, W78, R76) gated; raw P8 readers limited to the gates they
  serve.
- **gate-power-custody (#549 marks, #550 audit and recompute):** a run-time audit of 32 listed
  power rows found 15 whose capture read a P8-origin copy on the row's own path after #406: 14
  **held** (an open route exists but the copy is not on disk yet) and R36 **withdrawn** (no open
  route); review moved W95, W99, W100 and W101 back to untouched (their P8 open was another
  gate's input). Recomputed on the kept rows: **gate-power-2's 65 rows, median power at r 1%
  46.3%** (46.3% over 83 as recorded); **all 84 kept rows of gate-power-2 and -3, 41.5%**
  (42.2% over 103); **expected passes over the 84 rows 38.6 at r 1%, 4.7 with no effect**
  (descriptive, post hoc, as before). No past use of the re-test guard changes.
- **gate-power-cure-1 (#554): W82 stays held.** The open real-time unemployment vintages are
  quarterly; on them W82 gives t +0.515 on 105 rows against its recorded +0.425 on 176, so it
  is not a cure; aggregates unchanged. `p8_guard` now also refuses gate-power-2's draws and
  designs of every held row and of W58, W91, W95, W98-W101 and W108. No held row is curable from
  files on disk; W82 and W90 stay held (rebuilt rows would be a separate lane, outside the
  aggregates).
- **p8-resource-2 (#541):** BIS household and corporate credit and real house prices now have
  an open copy (BIS bulk files; cite the BIS). All five recorded gate t's reproduce from their
  run inputs (W50 +0.39, W53 -2.71, W54 -1.20, W55 -1.37, W56 -2.24); the as-known gates W53-W55
  cannot be rebuilt from a one-vintage open copy. W50's patent counts and the W53-W55 vintages
  stay quarantined.
- **bond-resource-1 (#544):** the bond family reproduces from the P8 copies (W63, W66, W74,
  W76, W78 exactly); W74 is cured (no P8 input on its t path); W70 and R76 are not re-runnable.
  The loader for publisher A's open copy is ready; the copy itself is a CoS hand download.
- **bis-vintage-1 (#555):** dated snapshots of six BIS bulk files (total credit, property
  prices, long CPI, policy rates, debt service, credit gaps) under the cache root, with a
  sha256 manifest, robots and terms re-read each run, and an as-of reader that raises instead of
  falling back. The first vintage (2026-12-09) is byte-identical to the earlier copies. Next
  snapshot monthly from about 2027-01-12, so future BIS-based gates can be as-known; no desktop
  timer until the owner decides, a lane takes it when a lead runs near the 12th (custody-notes-1,
  #564).
- **custody-notes-1 (#564):** W95's three publisher B files, fetched by script on 2026-12-07
  before the hand-download-only ruling, now have lines in the cache root's sha256 manifest; they
  stay in use, and no fetch function for that host exists in the repo.
- **p8-audit-ci (#551): a permanent audit hook.** `research/lib/p8audit.py` refuses any open or
  listing of a P8-origin path unless `GRIMSTRADE_P8_REPRODUCE` names an allowed gate; every
  pytest session runs under it (CI too), and lane scripts that touch the cache run as
  `uv run python -I research/lib/p8audit.py <script>`. Full suite on the real cache root, flag
  unset: 3,005 passed, 0 P8-origin opens.

### Methods (descriptive, post hoc; nothing re-scored)

- **tally-11-open (#545):** the custody re-tally of the equity family (already quoted in "What
  we know now"; its figures are not repeated here). No reading tightens; bond unchanged.
- **tally-r114 (#528):** a per-calendar adapter reproduces R114 exactly (all 40 calendars to
  2e-15), so R114 enters the equity family; it is weaker than R117 (14.2% power at r 1%) and
  bound to it, so no reading moves.
- **tally-calendar-adapters (#546, the copy of #540):** R117 and W115 on the same adapter both
  reproduce exactly; R117 is weaker on it (15.8% at r 1%, was 18.1%), W115 about the same
  (15.3%). Its family readings were withheld under p8-exit-1.
- **per-market-ir-1 (#527):** results withdrawn under p8-exit-1 (p8-slip-2); a per-market
  reading only on gates not resting on P8-origin files, under a new card.

### Runner, records and tools (counts unchanged)

- **Private mode (#502, with #467, #483 and #499; still OFF):** with the private feed on, the
  public would see for the ETF books only that a decision was fixed each day (a salted sha256
  commitment of the full decision record), nothing about what it was or how it did; the two coin
  books keep their daily labels and monthly whole-percent returns. A leak test fails the build if
  any published cell bounds a P2 return tighter than one percentage point. Whether a public record
  that thin is worth switching on is in the owner's list (next-steps, "Needs the owner's hands",
  item 2). The first scheduled daily run with #502 merged is the 2026-12-09 slot (the 2026-12-08
  slot ran at 06:55 UTC, before the merge, and passed).
- **register-redact-2 (#507):** stage 2 of the hash-listed research keys (63 keys on 65
  register rows); N, N_eff, the pick bar and the Sharpes identical; the register no longer
  refuses any branch. Stage 3 is open (#538).
- **names-ids-4 (#533):** names built from private sources' own series codes renamed to plain
  words in the current tree (129 lines in 40 files down to 10 in 6); no number changed; the
  guard matches substrings.
- **CI (#525, #543, #548):** main's "cancelled" runs were the concurrency group cancelling on
  every push; runs on main now finish and the timeout is 45 minutes (#525). A once-per-state
  memo of the research tally cut the offline suite from 1,078 s to 361 s (#543), and shared
  slow fixtures with a backtest memo cut it from 377 s to 221 s (#548); no check weakened.
- **data-paths-3 (#530), fix-cache-pins (#537):** the last research reader through the harness
  loaders and a stricter guard test; two step-1 scripts now name their snapshot through
  `snaps.py` pins (main was red on `test_cache_picks` until then).

### Lessons

- **Custody is part of the result.** A number computed from a file the project may no longer
  use is withdrawn or held even when it would not change any verdict; the audit hook makes the
  rule mechanical instead of a matter of care.
- **Power shown on the card buys a fair test, not a pass** (W127: 0.66 at IR 0.30, t -1.40;
  W128: 0.83, t +0.19), as with W125 and W126 in the morning.

## Verdicts of 2026-12-09 (desktop lead, early morning, #511-#521)

In plain words: two old ideas were tested again and died. Countries that invest a larger share
of their output than in their own previous decade had slightly lower stock returns the next year
(16 countries, 1880-2020), but far too weakly to pass (W125). Markets did earn a little less in
the month after their central bank had been raising rates (57 markets, 1996-2025), and that one
missed the gate only narrowly (W126). They were the first two tests allowed under the rule for
re-testing a dead idea, and each counts as one more gate. Two other candidates were
stopped before any number because they could not have seen a realistic effect. The family tally
took W125 in and checked how the gates' calendars overlap; the equity effect that the run of
fails still allows stays about 0.22 in information-ratio terms (a post hoc reading). A search for
new ideas found two with real power on long open panels; both are at step 1. The daily runner is
healthy.

The desktop lead merged eleven PRs after summary-31 (#513): #511, #512 and #515-#521 (#514 was
folded by summary-31; its record row is added to the index here). **Counts, recounted with
`research/lib/ledgerconsistency1.py` in "Count after summary-32" (`gate-null.md`): 148
mechanisms, 30 tested by a strategy, none passed; 130 gates; ten kill-only passes, all ten killed
by their replications; family bar p < 0.10 / 148 = 0.00068 (mechanism-bar z 3.20).** W125 is
under W48's mechanism and W126 under `fed-hiking`'s (lead's calls), so the mechanism count and
the bar do not move. **Pick bar
unchanged: N 1,761, N_eff 798, z 4.84** (register re-run by summary-32: 5,876 distinct tries).
W119 (`fraud-revelation`, #477) is still open, not counted.

### Gates (W125 and W126 fail; the first two re-tests of dead mechanisms)

- **invest-rate-xc-1 (#512): W125 `invest-rate-xc` fails; W48's mechanism stays dead.**
  Cochrane's (1991) investment-return link on 16 JST countries, 1,585 country-years, outcome
  years 1880-2020: investment over GDP against its own trailing ten years, before the next full
  year's equity excess return, net of year effects, country effects and past returns. The sign is
  the predicted one (b < 0, in 14 of 16 countries alone and in both halves), but small: DK t
  -1.31, rank 5 of 41 earlier-dose calendars, 17th percentile of the shared-phase null. The card
  showed the re-test rule's power guard before any number (analytic 0.83 at IR 0.30 against W48's
  best earlier gate, 18.8%). +1 gate under W48's mechanism, no new mechanism (lead's call).
- **policy-rate-xc-1 (#515): W126 `policy-rate-xc` fails, narrowly; `fed-hiking`'s mechanism
  stays dead.** BIS policy rates for 57 JKP markets, 1996-2025: a market whose central bank had
  raised its rate by more than 0.25 points over six months earned less the next month (b -0.345%
  a month, DK t -2.07, rank 2 of 41 earlier-dose calendars), but the shared-phase joint null's
  95% abs t is 2.14 (percentile 2.8), so the #284 condition is missed; the paper's own dose (last
  change a cut) gives nothing (t +0.53). +1 gate under `fed-hiking`'s mechanism (a
  strategy-tested mechanism with no earlier W gate), no new mechanism (lead's call). Caveat: the
  power guard passed only on the month-demeaned dose (0.759 at IR 0.30 against 0.162); on the
  raw dose it would have failed (0.24 / 0.53), because rate cycles move together across
  countries, so the test is a country-relative reading.

### Stopped at step 1 (no statistic, no card, no gate)

- **demography-xc-1 (#516):** the middle-aged / young ratio (Favero, Gozluklu and Tamoni 2011)
  would be a new mechanism and the UN population data pass the source and dating tests (CC BY 3.0
  IGO, editions from 1992, revisions small), but the dose is so persistent that a 16-country
  panel has 3-8% power at IR 0.30 (N_eff 17-41, 180 needed); wide-20 had also filtered it on F1,
  and the F1 waiver is not retroactive. For the lead: drop it unless a longer open age panel turns
  up.
- **ideas-hunt-4 (#521), a reading lane: two mechanisms look new and have real power on long open
  panels**, both now at **step 1 (running)**: `top-share-xc`, a rising top 1% income share before
  lower equity premia (Toda and Walsh 2020; about 14 countries from about 1910, power about 0.58
  at IR 0.30; source licence open (WID, CoS 2026-12-09); step 1 since merged as #532, after this
  summary's range: a new mechanism by the lead's ruling, no card until the paper's panel is known), and `turnover-xc`, high
  aggregate turnover before low returns (Jones 2002; World Bank GFDD, CC BY 4.0, about 45 markets
  1988-2021, power about 0.49; published counter-evidence in emerging markets; #523). A weak long
  US turnover series was at step 1 too (#524, merged after this summary's range: stopped, no open
  US turnover ratio before 1975). Counting calls (new mechanism or an old one's) are
  the lead's; about thirty other ideas were rejected with reasons.

### Methods (descriptive, post hoc; nothing re-scored)

- **Custody re-tally (tally-11-open, #545, 2026-12-09): the equity tally's chain reading
  (SUMMARY's headline until tally-12-joint).** A post hoc re-reading forced by the P8 data-custody rule, not a new test: W50 and
  W53-W55 left out (their recorded fails stand), W56 and W59 re-simulated from open data (their t
  reproduce: -2.2378 on 2,615 rows, -0.2294 on 3,030), every draw set traced under an audit hook
  that refuses every P8 path, every gate on one yardstick (R117, W115 and R114 per calendar).
  Its chain method gives equity IR95 0.249 (with additions 0.237) and the equity common r
  without W41 on one yearly scale 0.63% (0.41% with the cross-calendar links ignored), J3 0.70%
  (0.48%). **Relied on since tally-12-joint (below): IR95 about 0.275 (with additions about
  0.32), common r about 0.70%** (every link bounded), J3 0.70% (this chain); a joint simulation
  gives about 0.46% (J3 0.51%). The reading became looser because four gates whose inputs are held for
  reproduction only were left out, and one remaining gate (W125) now carries most of it (the
  common-r headline: +41% without it; no single gate carries the IR readings). No reading
  tightens (E-S2 and the reading with W41 do not move); Monte Carlo error under 0.02 points.
  Bond unchanged (about 1.7%, IR 0.38 / 0.40; *bond: provisional: rests on null draws built from a source copy now held for reproduction only (W63); re-sourcing pending*).
- **Joint re-reading (tally-12-joint, #553, 2026-12-09; post hoc, descriptive): the most
  cautious reading is relied on.** The linked gates' own stored draws were re-paired so that
  their doses keep the real correlations, in place of the chained Frechet bound. The joint reading
  is near independent (common r 0.35%), but re-pairing cannot reach five real links; with those
  bounded, common r without W41 0.45%, J3 0.51%, IR95 0.251 / 0.292. tally-11-open's chain is not
  the most cautious reading of its own links (it multiplies some linked gates as independent
  before taking the minimum): bounding every link gives common r **0.70%**, IR95 **0.275 / 0.321**
  (J3 0.64%, below the chain's 0.70%). Every reading between 0.35% and 0.70% depends on which links
  are bounded, a choice no card fixed. A keying error was found and corrected: W121-W56 is +0.030
  on 2,406 cells, not +0.22 on Japan cells only; the chain with only that corrected gives 0.46%
  (not carded). Relied on (CoS ruling R2): common r about 0.70%, IR95 about 0.275 / 0.32, J3 0.70%
  (chain); the chain (0.63%, 0.249 / 0.237) and the joint simulation (about 0.46%, J3 0.51%) are
  named beside it. No decision, guard or bar uses the tighter figures.
- **tally-9 (#519): W125 joins the equity family; the cross-calendar check loosens the bounds.**
  Post hoc throughout; *provisional: rests on null draws built from a source copy now held for reproduction only; superseded by the custody re-tally (tally-11-open, #545)*; its numbers are quoted only in its own record. W125
  reproduces (gap 4e-14) and has 76.5% power at r 1%; check E across calendars binds three pairs
  tally-8 did not check (R111-W115, W121-W56, R117-R106), and the Frechet chain then discards
  their independent information, so the upper ends are loose by construction. The horizon map
  assumes the PS plant; the common r is a forecasting yardstick and the IR a trading one, so they
  need not agree. The joint simulation in place of the chain (#529) and the per-market IR (#527)
  are withdrawn under p8-exit-1 (p8-slip-2); the R114 adapter (#528) is in (tally-r114).
- **gate-power-3 (#518): the 20 gates gate-power-2 could not re-run are no stronger** (median 36%
  power at r 1%; all 84 rows kept after gate-power-custody 41.5%, first recorded over 103 rows 42%; of the 19 kept (R36 withdrawn, gate-power-custody) 4 realistic, 6 moderate, 9 large only, and two of the four
  realistic ones are daily rows where a small R^2 is a huge effect). Several rule (a) rows are
  oversized (W64 28.7% false passes at r 0), so their power is overstated. **R106**, the gate the
  re-test rule leaned on for trilemma-shock-xc-1, has 51.6% at r 1%, post hoc about 71% at IR 0.30
  (simulated, an upper bound) against the analytic 0.89; either way it is W106's best earlier gate
  and the call stands. If all 19 kept gates had a true effect of r 1%, about 8.0 would have passed
  their own gate; with no effect about 1.5; observed 3 (W114, W117, W123), all killed by their
  replications, nearer no effect (a rough comparison: the gates' own rules are not the simulated
  one). Which power number a guard should cite is open for the lead.

### Runner, records and tools (counts unchanged)

- **runner-health-1 (#520): the daily runner is healthy**: 27 of 27 scheduled runs since
  2026-11-12 succeeded (start delay median 5.2 h, longest 23.2 h); the paper trail's last commits
  pass `check_record`; the record holds a post-run checklist and revert commands for #502. The
  2026-12-08 slot then started 2026-12-09 06:55 UTC and passed.
- **data-paths-2 (#511):** every research lib that read the gitignored `research/data/` now reads
  through the harness loaders (19 libs; outputs byte-identical); the P0 held manifest covers the
  eleven in-place folders (232 files, 146 MB); a guard test freezes the rest. Follow-ups: #530.
- **fix-redact-test-clock (#517):** two runner tests pinned to a fixed commit time (they failed on
  the real clock after 04:00 UTC); test-only.

### Lessons

- **A re-test under the power guard buys a fair test, not a pass** (W125: guard 0.83, t -1.31;
  W126: guard 0.76, t -2.07, missed narrowly).
- **A tally bound that chains linked gates is loose by construction** (tally-9): a joint
  simulation, not a Frechet chain, is the way to tighten it.

## Verdicts of 2026-12-09 (desktop lead, night, #485-#510)

In plain words: one new idea was tested and died. Daily newspaper pessimism (the share of
negative words in financial articles, counted with a fixed published word list, no language
model) came before a lower US market the next session in 1927-1936, just enough for a kill-only
pass (W123), and did nothing in 1936-1963 (R123): dead. Two method lanes changed how the record
reads, not what it says. A per-gate power table found that most gates could see only large
effects, so "nothing passed" is strong evidence against large effects and weak evidence against
small ones. The family tallies took four well-powered failed country panels and tightened: the
equity effect that the run of fails still allows is about 0.22 in information-ratio terms (was
0.26). A rule now says when a dead mechanism may be tested again. For the runner's ETFs no open
daily price source exists.

The desktop lead merged eleven PRs after summary-30 (#494): #485, #489, #495, #501, #504-#506,
#508-#510 and #514; tally-7 (#490), #498 and #500 merged during summary-30's review and are folded here
(guards-2, #496, was folded there). **Counts, recounted with
`research/lib/ledgerconsistency1.py` in "Count after summary-31" (`gate-null.md`): 148
mechanisms, 30 tested by a strategy, none passed; 128 gates; ten kill-only passes, all ten killed
by their replications; family bar p < 0.10 / 148 = 0.00068 (mechanism-bar z 3.20).** W123 and
R123 landed without count sections; summary-31 counts them and appends their verdict-table rows.
**Pick bar unchanged: N 1,761, N_eff 798, z 4.84** (register re-run by summary-31: 5,865
distinct tries). W119 (`fraud-revelation`, #477) is still open, not counted.

### Gates and replications (W123 passed kill-only, then died)

- **news-pessimism-day-1 (#495): W123 `news-pessimism-day` passes kill-only.** Tetlock's (2007)
  daily channel on old newspapers: the share of negative words (a published general-purpose
  dictionary, P20) in keyword-filtered financial articles of the open American Stories corpus,
  against its own previous 250 sessions, before the next session's US market return (Ken French's daily series),
  controlling for the last five returns: b -8.15 bp per SD, NW t -2.11, rank 2 of 41
  earlier-dose calendars, 2,525 sessions 1927-1936 (the card's frozen floor of articles a day
  leaves no later sessions). Fragile from the start: t just past -2, rank exactly 2, one placebo
  stronger (-2.54), the score loads heavily on the last five returns, and there is no reversal
  afterwards. Lead's call: a new mechanism, daily news-tone price pressure (not W34's monthly
  single-word panic share).
- **news-pessimism-rep-1 (#504): R123 kills it.** W123's design frozen on the sessions after its
  last row, 1936-05 to 1963, same counts and word list, only the article floor changed (fixed
  from counts alone): b +0.07 bp per SD, NW t +0.07, rank 24 of 41, 7,238 sessions. W123's own
  span at the new floor gives t -2.38, so the years, not the floor, make the gap. One gate under
  W123's mechanism.

### Methods (descriptive, post hoc; nothing re-scored)

- **gate-power-2 (#489): most gates could see only large effects.** The per-gate power table
  that `research/gate-power.md` had planned, finished for 83 of 116 gate ids (the other 33 use
  their own statistic or could not be rebuilt; each reason listed): planted effects of the
  gate's own dose on its own outcome, 1,000 draws each, the gate's own shifted calendars.
  Figures after gate-power-custody (65 rows kept: W50 and W53-W55 withdrawn by p8-slip-3, 14
  rows held because their runs read P8-origin copies after #406 and await an open copy; first
  recorded over 83 rows in brackets): median power (rule (b), an upper bound on each gate's own
  rule) 46% (46%) at a partial R^2 of 1%, 92% (92%) at 4%; 29 (39) gates "realistic" (at least
  50% at 1%), 26 (33) "large only" (under 80% even at 4%). Read on an information-ratio scale
  (post hoc, not the card's yardstick), the median gate had about 20% power at a realistic live
  IR of 0.15 (only W35 had 50%) and 37% (38%) at the in-sample paper size of 0.30. The tally
  rule (rule (d)) gives a median 29% (32%) at r 1%. Five kill-only passes among the 65 kept
  (seven among the 83) is near what size alone gives (about 3; about 4). Reading (post hoc): the record
  rules out large effects and says little about small ones; about 40% of the gates could not
  even see an effect of in-sample paper size (40% of the 65 kept). Sparse event doses (W40, W41, W18) look powerful
  only because a small R^2 on very many rows is a huge per-event effect.
- **tally-7 (#490) and tally-8 (#505): the family tallies tighten** (*provisional: rests on null draws built from a source copy now held for reproduction only; superseded by the custody re-tally (tally-11-open, #545)*). tally-7 added W115 and
  R106b to the equity family (no headline moved by more than 10%). tally-8 added R106, R111, R117
  and W121 (R114 dropped at the check by the card's rank-side rule; the US-only gates W99-W111,
  W123 and R123 stay out by the rules). Their equity headlines are quoted only in their own
  records; bond unchanged (about 1.7%, IR 0.38 with W74 / 0.40 without; *bond: provisional: rests on null draws built from a source copy now held for reproduction only (W63); re-sourcing pending*). W121 and R111, each with about 85% power at r 1%, make almost all of the move; no
  single gate carries the IR readings. No kill-only pass remains in the equity family.
- **ideas-triage-3 (#510) and the re-test rule.** No ready candidate with a new mechanism was
  found; seven ready ones all fall under dead mechanisms (best: an investment-rate panel and
  trilemma policy shocks on the JST database, about 77% power at IR 0.30). **Re-test rule
  (lead's, confirmed by the CoS): a dead mechanism may be re-tested only if the card shows,
  computed and pushed before any outcome, power at IR 0.30 of at least 0.70 and at least twice
  its best earlier gate's; it adds one gate to N whatever it finds, and a pass is only kill-only
  and needs its own replication** (full wording, incl. every earlier gate at the same IR and
  replication on untouched data: `docs/DECISIONS.md`, 2026-12-09). The first candidate under it, **trilemma-shock-xc-1 (#514),
  stopped at step 1 with no statistic**: the paper's sign puts it under W106's mechanism, and
  W106's own JST replication R106 already had more power (0.89 at IR 0.30 against this test's
  0.80), so "twice the best earlier gate" cannot be met. No card, no gate, counts unchanged.

### Data for the runner (no test, counts unchanged)

- **etf-open-alternatives-1 (#508, copy of #503; #509 fixed its snapshot pins): there is no open
  daily source for the ETF books** (SPY, QQQ and GLD: issuers, exchanges, index providers and
  the gold benchmark are licensed, non-open or refuse agents; TLT alone has an open proxy, the
  Treasury 20-year par yield, and no book holds TLT alone). So private mode with P2 stays the
  route. An optional lagged "open shadow" set of books on open data is sketched, no card and no
  code (`research/open-shadow-sketch.md`); see `research/etf-open-alternatives-1.md`.

### Records, tools and rule changes

- **trail-privacy-1 (#485) and register-redact-1 (#501):** the one sanctioned non-append on
  `paper-trail` (the runner replaces eight personal keys by hash ids once, logged in
  `ledger/corrections.jsonl`), and hash-listed redaction of research keys in the record and the
  register; N, N_eff and the pick bar unchanged (`docs/DECISIONS.md`, 2026-12-08).
- **ledger-consistency-2 (#506):** the recount reads a gate id from a card label's parenthesis
  ("PX1 (W121, ..."), counts "kill-only PASS" table rows, and a test fails on new gate rows
  without an id; the convention is in `research/protocol.md` ("Counting tries").
- **fix-tankan-card-name (#498) and fix-live-universe-p0 (#500):** a P-id in place of a source
  name on the TANKAN card; the live-universe test treats the held P0 copy's error like the other
  local-cache errors.

### Lessons

- **A fail is only as informative as the gate's power.** "No gate passed" reads better as "no
  idea showed a large effect" than as "no idea is real" (gate-power-2; a post hoc reading).
- **Two well-powered gates can move a tally more than ten weak ones** (tally-8: W121 and R111).
- **A borderline daily pass on one decade is a weak lead** (W123: t -2.11, rank 2, one era).

## Verdicts of 2026-12-08 (desktop lead, evening, #450-#497)

In plain words: fourteen new tests of borrowed ideas reached `main`. Twelve failed outright. Two
passed the kill-only gate, both on the European Commission's business and consumer surveys: in
2006-2025, months of high confidence came before lower stock returns over the next year in 11
European markets (W114 consumer confidence, W117 industry confidence). They are one signal, not
two: the two surveys move together. Both replications on 16 other European countries failed,
so both are dead, and Japan's own business survey in the same design failed too. Neither pass
came near the bar. The rest re-checked old results (all stand), found or
described data, and tidied the record: a plain-words guide and an index of every record, a
mechanical recount of the headline counts, and a held copy of the old price bars.

The desktop lead merged 39 PRs after summary-29 (#449): #450-#463, #465, #466, #468-#476,
#478-#482, #484, #486-#488, #491-#493, #496 and #497 (#465 is the one-commit copy of #464, closed
unmerged). **Counts, recounted with `research/lib/ledgerconsistency1.py` (#466)
in "Count after summary-30" (`gate-null.md`): 147 mechanisms, 30 tested by a strategy, none
passed; 126 gates; nine kill-only passes, all nine killed by their replications; family bar p < 0.10 / 147 = 0.00068 (mechanism-bar z 3.20).** The gate PRs
landed without count sections (lead's call at #466); five gates (W112, W114, W117, W121, W122)
had a `tries.md` row but no `gate-null.md` entry, and summary-30 appended them, with a fresh
complete verdict table of all 126 gates (W124, #497, merged during review, has its own entry). **Pick bar: N 1,761, N_eff 798, z 4.84** (jkp-bar-1 moved it
from N 1,448 and z 4.78 by counting its three `search` rows at their stated N; register re-run by
summary-30: 5,853 distinct tries, N unchanged).
W123 pending (#495): news-pessimism-day-1, not merged at this recount, so not counted above.

### Gates and replications (twelve fail; W114 and W117 passed kill-only, then died)

- **cfo-survey-1 (#462): W112 `cfo-survey` fails.** Finance chiefs' expected one-year S&P 500
  return (the CFO Survey, each wave dated by its own release) before the next year's US excess
  return, 2012-2024, after Greenwood and Shleifer's sample: the predicted sign (high expectations,
  lower returns), t -3.21, first of 41 earlier-dose calendars, but only 4th of 41 phase
  surrogates, which gate. On Greenwood and Shleifer's own years t +0.73. The expectations follow
  the market's past year (t +2.77), so the gate controls for past returns (F2 met with
  controls, lead's call). New mechanism: survey return expectations.
- **money-asknown-1 (#451): R106b, a clean kill again.** R106 (money growth across 15 countries)
  re-run on money as first printed in the OECD's Main Economic Indicators (Dallas Fed real-time
  database), outcome years 1967-1999: wrong sign, t -2.68 (the revised series on the same rows
  -3.41). R106 did not depend on revised data. One gate under W106's mechanism.
- **survey-mfg-1 (#453): W113 `survey-mfg` fails.** The Philadelphia Fed factory survey's
  six-months-ahead activity index (never revised) before next month's US excess return: t +0.67,
  the wrong side; ranks 28 and 27 of 41. Under W36's mechanism, with W104; that channel is spent.
- **sentiment-eu-1 (#461): W114 `sentiment-eu` passes kill-only.** Schmeling's (2009) claim on
  the years his sample never saw: in 11 European markets, 2006-2025, high consumer confidence
  came before lower 12-month local returns (b -0.88 % a month per 2 SD against the paper's -0.26;
  DK t -4.67; rank 1 of 41; 0.4th percentile of a null that redraws all countries with shared
  phases). The DK t alone is badly oversized here (|t| >= 2 in 28% of null draws), and the
  effective N is about 27 country-years: p about 0.004, far above the bar. New mechanism:
  consumer sentiment as a contrarian predictor of country returns (not `gap`'s, where low
  sentiment is bearish). sentiment-eu-vintage-1 (#484) re-ran it on the balances as printed in
  each month's press release: unchanged (t -4.72); moot after R114. **sentiment-eu-rep-1 (#480):
  R114 kills it.** W114's design frozen on 16 EC survey countries W114 and the paper never used:
  t -2.10 with the predicted sign and rank 1 of 41 calendars, but at the 5.8th percentile of the
  joint null, which misses the kill condition; W114 is dead.
- **ec-industry-1 (#482): W117 `ec-industry` passes kill-only; ec-industry-rep-1 (#491): R117
  kills it.** The Commission's industry confidence in W114's design: t -4.91, rank 1 of 41, 0.1st
  percentile of the joint null, 11 of 11 countries with the predicted sign; weak or reversed in
  1985-2005. Counted under W114's mechanism (doses correlate +0.65). R117, W117's design frozen on
  16 other European survey countries: t -2.02, rank 15 of 41, 15.9th percentile of the joint null;
  rule (b) would have killed a pass too. W117's own countries through the same code give -4.87, so
  the gap is the countries. R117's main number was seen before its card (from R114's shown cell);
  the card says so, and a known number could only confirm a kill (lead's call).
- **sentiment-joint-null-1 (#487): one signal.** Calibrated nulls for the regression with both
  doses: consumer confidence adds nothing beyond industry (21st percentile); industry beyond
  consumer is borderline (5.1st percentile of the joint null), so not established. **W114 and
  W117 were one survey-confidence signal; both were killed by their replications (R114, R117)**
  (the lead's wording at #487).
- **tankan-xc-1 (#492): W122 `tankan-xc` fails.** W117's design on Japan's TANKAN
  large-manufacturer business-conditions index as first published, 1981-2024: b -0.33 % a month
  per SD with the predicted sign, NW t -1.30, rank 19 of 41, 19th percentile of the phase null.
  Under W114's mechanism; that mechanism has no live gate.
- **beige-book-tone-1 (#497): W124 `beige-book-tone` fails.** A Beige Book whose national
  summary reads stronger than the last one (a fixed word list, no language model) is not
  followed by higher US stock returns over the next four weeks, 1983-2025: t +0.42, rank 13 of
  41 shifted calendars and 28 of 41 random same-weekday days. New mechanism (lead's call): slow
  diffusion of real-activity news.
- **lending-standards-1 (#476): W115 `lending-standards` fails.** Net tightening of bank lending
  standards (the Board's senior loan officer survey, US 1990-2025, and the Bank of Japan's
  survey, 2000-2025, each dated by its release) before the next quarter's excess return: b -1.02
  % per SD, DK t -1.31, calendar rank 2 of 41, joint bootstrap p 0.113. New mechanism: bank credit
  supply.
- **maturity-wall-1 (#471): W116 `maturity-wall` fails, a clean kill.** The short-term share of
  US non-financial company debt (the Board's Z.1, dated by its first release) against its past
  five years, before the next year's excess return: t -0.10, 708 rows 1965-2024, ranks 17 and
  23 of 41; on the 39 archived releases the real-time slope is also below zero, against the
  predicted sign. New
  mechanism: corporate rollover risk.
- **ip-asknown-1 (#475): W118 fails, wrong sign.** W83's slow-variance design outside the US, on
  industrial production as first printed (Dallas Fed real-time OECD database), 17 markets,
  1986-1999: DK t +0.24, ranks 32 and 24 of 41. Under W83's mechanism; no more in this class.
- **policy-calendar-1 (#460) and fed-record-tone-1 (#478): W120 `fed-record-tone` fails.** First
  a release calendar for the FOMC Record of Policy Actions 1967-1992 (269 of 272 Records dated by
  the Board's own printed press release). Then fed-text-1's frozen word list on those Records:
  tone change against the previous Record, 10-year bond excess return over days +2..+20 after
  each release (no open daily 20-year series for 1987-1993), 252 events: t -0.64, ranks 5 and 8 of
  41. Under W105's mechanism, as W110; the class is closed.
- **partisan-xc-1 (#493): W121 `partisan-xc` fails.** The left share of cabinet seats (ParlGov,
  CC0) against 12-month dollar returns in 18 developed markets, 1976-2022, net of each month's
  common move: +0.69 % a year for an all-left against an all-right cabinet, DK t +0.52, rank 14
  of 41; 7 of 17 countries with the predicted sign. New mechanism: a partisan risk-aversion premium
  (not W27's policy uncertainty, not W41's cabinet changes).

### Published premia at the pick bar (fail)

- **jkp-bar-1 (#458): the 153 JKP global factors fail against trend.** After publication and
  net of costs, 0 of 140 factors in the US and 0 of 140 outside it reach z 3.19 (best net z
  +0.72), 0 of 26 themes, and fixed combinations fall below trend; even gross nothing reaches
  3.19. Counting its three `search` rows at their stated N moved the pick bar (N 1,448 -> 1,761,
  z 4.78 -> 4.84); mechanisms and gates unchanged.

### Old results re-checked (nothing moves)

- **p1-joint-null-1 (#456):** the P1 crash-insurance timing verdicts against nulls that draw all
  countries (or sector groups) jointly. Bonds keep "timing beyond autocorrelation" (p 0.000 at
  fall and cluster level); stocks keep "lower exposure only" (per fall p 0.028, per cluster
  0.092). The joint worlds cluster falls less than history does (bonds 2.1 falls a cluster
  against 3.15), so the check rules out same-month co-movement, not the crisis calendar itself.
- **replicate-old-1 (#455):** W27/W28, W38/W39, W45/R45, W47, W89 and W91 re-run offline from
  committed code and the cache: every result file byte-identical.
- **tally-joint-2 (#457) and tally-bond-indep-1 (#469)** (tally-joint-2's J3s8 readings: *provisional: rests on null draws built from a source copy now held for reproduction only; a re-tally without those gates is pending; direction of the correction: looser (conservative)*): independent re-implementations of
  W41n's and W70's tally draws agree with the fixed code exactly (0 of 10,000 booleans differ); no
  headline moves.
- **h8-cell-1 (#454):** W100's shown as-known cells rebuilt from the Board's weekly H.8 archive
  instead of P8: equal values, t +2.02 and +0.65 as published; no W100 number rests on P8 now.

### Data found or described (no test, counts unchanged)

- **lisbon-audit-1 (#450): Lisbon momentum parked.** The full Lisbon share list 1900-1973 has
  too few lines with a usable signal (median 17 a month against the rule's 20). Lisbon reopens
  only as one market in a pooled small-market card. The literature check (#465, copy of #464)
  found no published cross-sectional sort of Lisbon shares before 1988; the Dutch, Swiss and
  French markets 1900-1925 are used up for momentum, size and beta.
- **stockholm-hunt-1 (#472):** no free and open stock-level database for a small market after
  1925 was found; the firm-level sets need an account, are unreleased or have unread terms.
- **tankan-api-1 (#463):** the Bank of Japan statistics API passes the source test; all 372
  TANKAN business-conditions series cached, first releases checked from 2004.
- **yields-hunt-1 (#481):** open daily non-US government yields exist (UK, Japan, Switzerland,
  Canada; Germany by browser only). The month-end bond idea is parked (it fails F1). The
  Norwegian data host forbids agents (tier 1): its five cached files moved to quarantine.
- **browser-list-1 (#459):** one current fetch list for the CoS browser agent, by the robots
  tiers.

### Records, tools and rule changes

- **guide-1 (#452):** `docs/guide-for-a-layman.md`, a plain-words guide for newcomers with a
  glossary. **records-index-1 (#474):** `research/INDEX.md`, one plain-words row per research
  record, linked at the top of this file.
- **ledger-consistency-1 (#466):** the headline counts recount mechanically from `gate-null.md`
  (a tool, not a gate; its test only checks that the recount never falls behind the last stated
  count); verdict words agree across `gate-null.md`, `tries.md` and the records.
- **p0-held-copy-1 (#470):** the old price host's bars held read-only under the cache root with
  a sha256 manifest; the research fetchers refuse that host; W27/W28 re-ran byte-identical from
  the held copy.
- **ideas-triage-1 (#468) and ideas-triage-2 (#488):** every untested idea triaged; the cards
  run tonight (lending standards, maturity wall, R117, partisan government) came from them.
- **fix-cache-picks-1 (#479) and fix-cache-picks-2 (#486):** cache-path pins restored after the
  new gates; re-runs byte-identical.

### Lessons

- **Two surveys from one programme passing together are one result.** W114 and W117 passed on
  the same countries, years and sign with doses correlated +0.65; the joint nulls (#487) and
  the replications, not the count of passes, decide.
- **A panel's DK t can be badly oversized** (#461, #482: |t| >= 2 in 28-37% of joint-null
  draws). The calibrated evidence is the joint-null percentile, not the t.
- **A gate's first release and today's vintage can disagree** (#471): on the archived Z.1 rows
  the same gate moves from t -0.26 (real time) to -2.05 (today's values).
- **Label a gate row with its gate id.** W121's and W122's `tries.md` rows start with the card
  labels PX1 and TK1, so the recount's check for gates without a `gate-null.md` entry did not see
  them (summary-30).

## Verdicts of 2026-12-08 (desktop lead, late afternoon, #425, #436, #441, #443-#448)

In plain words: no new test of an idea was run, so nothing passed or failed for the first time.
One lane re-ran three old gates (W81, W90, W100) on data taken straight from their publishers
instead of the retired data aggregator (P8): all three give the same answer as before (fail).
The rest was data and housekeeping: a survey of long histories of non-price inputs, the Lisbon
stock-exchange files 1900-2013 found, downloaded and described, a guard test that stops
downloaded data from entering the repo, the daily runner's market data moved off GitHub, and
the remaining private source names and series codes replaced by plain-words labels.

The desktop lead merged nine PRs after summary-28 (#440): #425, #436, #441, #443, #444 (the
one-commit copy of #427), #445 (the copy of #442), #446, #447 and #448. #427 and #442 were closed
unmerged and are folded through their copies. **Counts unchanged, checked on main: 141
mechanisms, 30 tested by a strategy, none passed; 112 gates; seven kill-only passes, all killed
by their replications; family bar p < 0.10 / 141 = 0.00071 (mechanism-bar z 3.19).** None of
these PRs added a count section to `gate-null.md`; `tries.md` gained four `note` rows only
(labels-2's naming note and dose-rebuild-1's three re-runs). **Pick bar: N 1,448, N_eff 656,
z 4.78** (register re-run by summary-29: 5,787 distinct tries, N unchanged).

### Gates re-run on publisher data (no verdict changes)

- **dose-rebuild-1 (#448):** the doses of three gates that had used P8 copies, rebuilt from the
  publishers and each gate re-run on its frozen code (re-runs, not new tries). W100
  `noncore-funding`: the Board's H.8 data equal the old copy on all 409 gate months, and the gate
  reproduces digit for digit (t -1.44). W90 `hoard-cost`: inflation as known at the time from the
  Philadelphia Fed real-time CPI files; the dose matches closely (correlation 0.99968, largest
  gap 0.53 points in 1978-06), and the gate barely moves (t -0.58 against -0.61; ranks 6 and 31
  against 6 and 34). W81 `capacity-drop`: its gating dose never came from P8; two shown cells
  rebuilt from the Board's G.17 data, every number equal. **All three still fail.**

### Data found or described (no test, counts unchanged)

- **inputs-wide-1 (#436): non-price inputs with a long real-time history.** Open and cached
  (never committed): the Dallas Fed real-time OECD database (money and industrial production as
  first printed, 1962-1998), the Philadelphia Fed manufacturing survey (1968-, answers not
  revised), the European Commission business and consumer surveys (1985-, 12-17 countries),
  the FOMC Record of Policy Actions 1967-1992 (released 30-90 days after each meeting), and the
  CFO Survey's expected stock returns (2001-); Japan's TANKAN needs the central bank's API.
  Sources that are not free and open appear only as private labels (Z1-Z15). No free record of
  the market's expected policy path before 1988 was found.
- **x1-fetch-1 (#441) and x1-structure-1 (#443): Lisbon stock exchange 1900-2013** (the
  Portuguese securities regulator's files, data by Costa, Mata and Justino; free use with the
  source named, no commercial use). A script could not download them (the links open a web app),
  so the CoS browser agent downloaded them by hand: 8 of the 9 files, the methodology note still
  missing. What they hold: weekly prices, bids, offers, par and shares for every listed share line 1900-1974
  (41-152 a year), then only a 14-65-firm sample to 1987; only 20% of firm-weeks have a trade,
  29% a quote only, 51% neither. A weekly total-return index runs 1900-2014, with the 8-week closure of
  1914 and the 1974-1977 closure bridged by one step. Value: 74 years of one small market, N_eff
  about 10-25 share lines; at best a cleaner negative, at most 0.12% power at the pick bar.
  One sketch (`lisbon-mom-1900`, momentum across firms) waits behind a coverage audit; no card.

### Data and rule changes

- **Guard test against downloaded data (#425, data-audit-1):** an audit of `main`,
  `paper-trail` and the open branches found a few small downloaded files on `main` (5.1 KB) and
  the stored daily bars, dividends and rates on `paper-trail` (about 0.3 MB). The new test
  `tests/test_no_downloaded_data.py` fails on any data-like file outside our own results, any
  file above 1 MB (except the two tries logs) and any CSV with price-bar headers; the eight
  existing small files pass by content hash until synthetic fixtures replace them.
- **Market data off GitHub (#444, the copy of #427, data-exit-2):** once the market-data secrets
  are set, the daily job re-fetches every downloaded row it needs on each run and stores none
  on GitHub (no Actions cache; the downloaded files already on `paper-trail` stay frozen).
  Public state and reports carry no cash, units or equity that would let someone recompute the
  provider's prices; a weekly public summary shows each book in whole points against SPY. The
  full record is rebuilt on the desktop into a private ledger, checked against digests the
  runner publishes, and never committed; agents never read it. The hourly price store moved to
  a desktop job; the GitHub hourly steps are switched off. The no-key daily dry run is
  byte-identical to main. Still to do: install the desktop timers; the owner's two secrets
  ("Needs the owner's hands", item 2) were asked of the owner on 2026-12-08 and are not set yet.
- **Names to plain-words labels (#445, the copy of #442, labels-2):** the current tree names the
  retired aggregator only as P8, and private sources' own series codes and file ids appear as
  plain-words labels with the id (for example "US equity implied-volatility index (P10 a)");
  records renamed `p8-exit-1` and `p8-resource-1`. No number changed in any results file.
- **Smaller fixes:** the hand-read distribution correction now cites its source in plain words
  (#446; already applied, nothing re-run); the manual backfill script no longer lists P10's
  indices, so no run can fetch P10 anew (#447, compliance-1: nothing live reads P10).

### Lessons

- **Re-sourcing a dose is cheap insurance for a verdict** (#448): three gates moved off a retired
  source without a verdict change, and one turned out never to have used it. Check where a
  gating dose came from before assuming a re-run is needed.
- **Old exchange files are often web apps, not files** (#441): a script sees only an empty
  page; plan a browser download, and check the terms first.

## Verdicts of 2026-12-08 (desktop lead, day, #376, #388, #392, #394-#439)

In plain words: the run tested nine new gates and three replications; all failed except W111,
which passed kill-only and was then killed by its replication, as W99 (from the night before)
was. All seven kill-only passes so far have died that way. Three lanes put published long-short
premia (two centuries of them, and 208 US stock signals) against trend at the pick bar: none
clears it, and the one near result was a cost artefact. On old London data trend's crash
insurance shows real timing on sovereign bonds, but not on equities. The rest was housekeeping
on data and rules: the owner's new data rules, one economic-data aggregator retired, private
sources referred to by id, the register counting tries more honestly, and a kill-only regime
check adopted for new gates.

The desktop lead merged 42 PRs after summary-27 (#404): #376 and #392 (merged just before #404
and not in it), #388, and #394-#439 except #400 (folded by summary-27), #404 itself, #398 and
#435 (closed unmerged; they landed as one-commit copies, #430 for #398 and #439 for #435,
because squash merges are disabled here), #425 and #427 (still open) and #436 (merged after
this fold; with #441 for the next summary). **Counts, as
recount-1 (#429) set them and R111 (#428) moved them, checked by summary-28 in `gate-null.md`
on main: 141 mechanisms, 30 tested by a strategy, none passed; 112 gates; seven kill-only passes
(W32, W36, W45, W53, W73, W99, W111), all seven killed by their replications (R32, R36, R45,
R53, R73, R99, R111); family bar p < 0.10 / 141 = 0.00071 (mechanism-bar z 3.19).** From
summary-27's 137 / 29 / 100: +4 mechanisms (W105, W106 and W107 new; BAB new by a strategy
test, which also makes 30 tested by a strategy) and +12 gates (W103-W111, R99, R106, R111).
Where a card proposed something else, the lead's call is used: W103 under W24's mechanism (card:
new), R106 one gate (card: no gate), W111 under W27's mechanism (card: new). W42, W52, W67, W92
and W94 are unused. **Pick bar: N 1,448 (register after #434), N_eff 656, z 4.78.** Records
written while these PRs merged in quick succession quote other counts (138-140 mechanisms,
101-110 gates); recount-1 supersedes them, and they are left as written. Merge leftovers
recount-1 found, known and not edited (append-only files): the three W105 `note` rows of 00:47
appear three times each in `tries.md` (the register now counts exact duplicates once), and
`gate-null.md` holds an empty duplicate "Count after W105" heading above the real one; the
policy-surprise-1 DONE entry also appears three times in `next-steps.md`.

### Gates and replications (all fail; W111 passed kill-only, then died)

- wide-62 (#394): **forecaster surveys as risk-premium states, both fail.** W103
  `profit-disagreement` (the spread of professional forecasts of next-quarter profit growth,
  Philadelphia Fed SPF, 578 rows 1977-2025, to the US market two months on): t -0.13, ranks 33
  and 24 of 41. W104 `anxious-index` (forecasters' probability of a fall in output next
  quarter): t +0.20, ranks 29 and 19. Lead's calls: W103 under W24's mechanism (forecaster
  disagreement), W104 under W36's (the counter-cyclical premium); +2 gates, no mechanism.
  Record `research/wide-62.md`.
- r99-1 (#405): **R99 fails, so W99 `bank-safe-share` is dead.** W99's dose on Canada (Bank of
  Canada: government securities over chartered banks' Canadian-dollar assets), 374 rows
  1977-2008: t +0.60, ranks 21 and 14 of 41. The post-2008 cell (t +2.84, the opposite sign of
  the US's -1.77) decides nothing by the card. +1 gate. Record `research/r99-1.md`.
- policy-surprise-1 (#410): **W105 `policy-surprise-drift` fails**: the long Treasury bond's
  excess return over days +2..+20 after 253 scheduled FOMC days 1994-2025, on the day-0 change
  of the 2-year yield (US Treasury par curve): t +0.00, ranks 24 and 31 of 41. Lead's call: new
  mechanism, "policy-news drift". Record `research/policy-surprise-1.md`.
- policy-surprise-2 (#418): **W109, the one carded re-test of W105 on a 30-minute FOMC surprise
  (SF Fed method rebuilt), fails**: t -0.71, ranks 14 and 12 of 41. Power is low (a drift as
  large as the whole day-0 move would give t about -0.5), so it says the drift cannot be used
  on daily data, not that it is zero. Under W105's mechanism; the class is closed for daily
  outcomes. Record `research/policy-surprise-2.md`.
- fed-text-1 (#420): **W110 `fed-text-tone` fails** (a word-count tone of FOMC statements, word
  list fixed on the card, no language model; 222 events): t -0.01, ranks 37 and 27 of 41. Part
  A built a calendar of 247 statements and 270 minutes dated by their real release (committed
  as dates, URLs and hashes only). Post hoc: backward-shifted windows give t down to -5.1,
  because the tone follows the bond's move in the weeks before the statement. Under W105's
  mechanism; the FOMC-text class is closed. Record `research/fed-text-1.md`.
- money-growth-1 (#411): **W106 `money-growth` fails, and R106 is a clean kill.** US M2 growth
  against its own ten years, as known (Philadelphia Fed real-time vintages), 529 rows
  1981-2025: t +0.08, ranks 10 and 25 of 41. R106, 15 countries' broad money (JST): t -1.09,
  the wrong sign. Lead's calls: W106 new (money growth as a priced liquidity state), R106 one
  gate; the Philadelphia Fed real-time set is an allowed vintage source (its own terms, not
  P8's). Record `research/money-growth-1.md`.
- insider-tell-1 (#412): **W107 `insider-tell` fails**: US insiders' net purchase ratio from SEC
  Form 4 filings (3.79 million filings, bulk files, the contact read only from the private
  folder), 182 rows 2010-2025: t +0.86, ranks 17 and 14 of 41. New mechanism (insiders' private
  information). Record `research/insider-tell-1.md`.
- strike-idleness-1 (#413): **W108 `strike-idleness` fails**: days idle in major US work
  stoppages (BLS) against their own ten years, 421 rows 1990-2025: t +0.02, ranks 18 and 21 of
  41. Under W96's mechanism (labour's claim on output). Record `research/strike-idleness-1.md`.
- news-uncertainty-1 (#423): **W111 `news-uncertainty` passed kill-only** (the Baker-Bloom-Davis
  newspaper count of US policy uncertainty, a dictionary count, against its own five years, to
  the US market of month m+2, 1,180 rows 1927-2025: t +2.41, rank 1 of 41 earlier-dose
  calendars; surrogates not gating at acf1 0.67), its 2009 regime line flagged on the easy
  side. Lead's call: under W27's mechanism (the policy-uncertainty premium; a third dose after
  W27 and W75). Record `research/news-uncertainty-1.md`.
- r111-1 (#428): **R111 fails, so W111 is dead**: the same count for 19 other countries
  (5,791 country-months 1990-2025, JKP market returns): t +1.47, rank 4 of 41; with W111's US
  dose as a control t +0.53. One gate under W27's mechanism. Record `research/r111-1.md`.

### Published premia at the pick bar (all fail)

- bsv-bar-1 (#416): **Baltussen, Swinkels and Van Vliet's global premia 1800-2016 against
  trend on the same instruments: all 28 candidates fail**; 22 of 25 single premia earn less than
  their class trend (20 strong cleaner negatives). Trend plus all 20 style premia was "near" at
  z +3.80 on cost priors. Lead's call: BAB (betting against beta) counts as a new mechanism,
  tested by a strategy. Record `research/bsv-bar-1.md`.
- bsv-turnover-1 (#424): **that +3.80 was never established**: with turnover measured on
  rebuilt books (a year: trend 2.4-2.8, momentum 4.4-5.5, value 2.3-2.4, seasonal 13.7-15.9) it
  is z +2.86, under the mechanism bar (3.19); with book volatility measured too, +0.28. Lead's
  calls: the tradable follow-up is dropped; every future trend-plus-styles test measures
  turnover and book volatility from the start. Robustness rows only. Record
  `research/bsv-turnover-1.md`.
- aqr-century-bar-1 (#421): **AQR's 40 century style series and 3 combinations, scored only on
  the years after each style was published, against AQR's own trend series: 43 fails, none
  near**; best z +3.03 (international stock multi-style, 2015-2025, charged US costs). N +43;
  no new mechanism (defensive counts under BAB). Record `research/aqr-century-bar-1.md`.
- osap-bar-1 (#419): **after publication and costs, 0 of 208 published US stock signals clear
  the pick bar, the 3.27 cluster bar or even z 1.645**; 0 of 113 placebos; the equal-weight
  combination z -0.75 (gross +2.23). The average signal earns 0.31% a month gross, 0.05% net
  after publication. Methods: in the bar's difference form no placebo passes; in alpha form
  1-4% do, so alpha-form passes need a placebo calibration (queued). N +210. Record
  `research/osap-bar-1.md`.

### Crash insurance on old data, and the halving window

- p1-bonds-1 (#399): **on London-quoted sovereign bonds 1870-1926 (private dataset P1; 31
  borrowers, 41 falls of 20% or more in 13 linked clusters) trend lost less in 12 of 13
  clusters (the 13th a tie)**; it avoided 0.56 of each fall against 0.30 for the same exposure,
  with a timing gap far beyond autocorrelated and block-bootstrap worlds, robust to price only,
  a default flag, new countries only and an older signal. At cluster level it holds only
  thinly (p 0.01-0.05). Lead's SUMMARY line, applied above: "Bond insurance: exposure only on
  rate-driven falls (#219, #225); on 1870-1926 sovereign credit slides (private dataset P1, 13
  clusters) trend shows timing beyond autocorrelation, handed back in the rebound (#399)".
  Counts unchanged. Record `research/p1-bonds-1.md`.
- p1-stocks-1 (#415): **on London equities the insurance holds only as lower exposure.** Lead's
  SUMMARY line, applied above: "London equities 1869-1926 (private dataset P1): trend lost less
  in 10/10 clusters; timing beats autocorrelated worlds per fall but not per cluster (p 0.11):
  timing not shown." Fragile both ways (a 20% threshold gives timing, an older signal "in
  between"). Data finding: P1's "stocks" file is the government-stocks section, not equity.
  Record `research/p1-stocks-1.md`.
- rail-2 (#407): **rail-1's carded tests on the raw US railroad share index 1857-1870 (P15
  series 1): too few falls** (one 25% fall, which trend lost less in) and own-vol not confirmed,
  not contradicted. Low value, as expected. Record `research/rail-2.md`.
- halving-score-1 (#397): **the halving rule's one forward window (BTC 2025-10 to 2026-10): not
  contradicted, one episode, kill-only** (+2.9% against `tsmom12`'s -21.4% and holding's
  -23.5%; a four-week earlier exit). It cannot promote `halving` (it failed train); the next
  unseen window, about 2029-10, is a pointer only. Record `research/halving-score-1.md`.

### Methods and meta (descriptive; nothing re-scored)

- regime-null-4 (#388) and regime-null-5 (#422): **rule (b), a kill-only regime-step check, is
  adopted for gate cards after 2026-12-08** (see "Borrowed ideas" above). On the pooled seeds
  its largest null rate is 7.0% and its largest power cost 4.4 points; K fails its power line
  and is not adopted. Helper and dry-run sentence: eng-stepflag-1 (#433). Records
  `research/regime-null-4.md`, `research/regime-null-5.md`, `research/eng-stepflag-1.md`.
- tally-5 (#392) and tally-6 (#409): **the failed-panel tallies hold, after a sign bug was
  fixed.** tally-5: the IR map is robust to the DK lag choice (readings move 1-5%); with R53,
  W64 and R64 added the equity reading is about 0.22 (optimistic), with W74 the bond reading
  about 0.38. On the way it found that tally-3's code planted all nine of its gates on the
  mirror side of their prediction; tally-6 fixed it and re-ran the same draws: no headline
  moves by more than 10% (lead's headlines, in "Borrowed ideas" above: bond partial R^2 about
  1.7%, equity IR about 0.26, bond IR about 0.38 with W74). Records `research/tally-5.md`,
  `research/tally-6.md`.
- inputs-map-1 (#408): **every input class tested so far has failed; four had never been
  tested** (policy surprises, central-bank text, news-based uncertainty, surveys of expected
  returns). Lead's calls: F1 ("not announced") waived for these information classes (the card
  states the economic channel; placebo gate and family bar unchanged; each test counts toward
  N); "text channel dead (W34)" now reads "one weak test". The queue it set ran as W105-W111
  above; the expected-returns survey was dropped (it fails F2). Record
  `research/inputs-map-1.md`.
- data-value-1 (#402): **no missing data class makes a pick-bar pass likely** (best: a century
  of monthly multi-asset style data, 3.7% at a plausible edge); at the mechanism bar eight
  classes could pass, best that same class (40%). Intraday, options and alternative data give
  cleaner negatives at most. Lead's call: a haircut on published effects is a power-planning
  input only (0.74 central for a genuinely new era, 0.5 beside it). Record
  `research/data-value-1.md`.
- data-wide-3 (#401), data-wide-4 (#438), data-hunt-check-1 (#431), german-lit-1 (#432) and
  german-audit-1 (#437): **data hunting.** data-wide-3 cached 514 MB from 14 free sources (the
  BSV, JKP, OSAP and AQR factor sets, FOMC calendars, policy surprises, surveys; raw files
  never committed) and fed the lanes above. data-wide-4: no free and open monthly panel of 20+
  countries from 1900 exists. The German 1870-1914 share database (open, CC BY-SA) was hand
  downloaded and audited before any card: **no-go, the database lacks the failed firms** (0 of
  141 Berlin firms first quoted in 1872 end within five years, against about half in the
  literature; 73% of exits have no recorded outcome); the sketch is parked. One robots.txt
  breach (one page read before its robots file) is reported in `german-lit-1.md`.

### Data and rule changes of the run

- **Owner data rules (2026-12-08):** downloaded data is never deleted (what may no longer be
  used is "kept, not used", set aside, never removed); downloaded data never goes on GitHub in
  any form (commits, caches, artifacts, logs); data that is not fully free and open is named in
  public text only by its private id with a plain-words label, and a source's own series codes
  count as names; agents see statistics of licensed data, never its rows; non-price inputs are
  dated by their real release; text inputs use word counts fixed in advance, not a language
  model that has read the future.
- **Names to ids (#439, the copy of #435):** the current tree refers to private sources by id
  (P1, P2, P7, P9-P11, publishers A-G); paths come from the private registry; history is not
  rewritten. The aggregator retired below (P8) and some series codes are left to a later lane.
- **P8 retired (#406) and re-sourced (#414):** the economic-data aggregator's terms forbid
  caching, so no code fetches from it; its cached files are kept, not used; recorded verdicts
  stand. 67 of its series now come from their public-domain publishers (the Board, BLS, the
  Labor Department, Census, EIA); 51 of 71 cached copies are equal on every date, the rest
  differ only by later revisions or rounding.
- **Register (#434):** a `search` row counts at its stated N and rows identical in every cell
  count once: N 1,236 -> 1,448, pick bar z 4.73 -> 4.78 (lead's call: applied as built). No past
  verdict flips.
- **Rule (b) adopted** (#422, #433; above) and **F1 waived for information classes** (#408).
- **Engineering, live runner:** the P9 price fallback dropped and the bill rate taken from the
  Treasury with the Board's H.15 file as fallback (#395; about 1.3 bp a year more on idle cash);
  the distribution check runs in the daily job as warnings, never a stop, with a reviewed
  correction path for dividends (first row TLT 2026-12-01; #403); `own_vol_70`'s fixed-70%
  stretch is labelled and its record counted from its first active sigma (#396); late daily
  starts keep the record honest (replay: mean 1.6 bp) and merges follow the CoS rule (1)-(4)
  (#417); a dormant private-store data path for the P2 market-data feed, secrets not set
  (#430); a one-off encrypted rescue of the intraday store from the Actions cache (#426); the
  pre-window dry-run line in the gate tooling, descriptive (#376).

### Lessons

- **A kill-only pass is not a finding.** Seven of 112 gates passed at a rank p near 0.024, about
  what chance gives, and seven of seven died in replication. Only a passed replication would
  mean anything.
- **Cost priors can make a near result.** bsv-bar-1's +3.80 vanished with measured turnover and
  volatility: measure both from the start.
- **For a dose fixed at a date, backward shifts are not a null** (#420): text written after a
  market move follows the move.
- **A check that runs through the code it checks cannot catch that code's bug** (#409): tally-3's
  reproduction check multiplied the wrong sign back in.
- **Alpha-form passes on published long-short books need a placebo calibration** (#419).
- **Audit the data before carding** (#415, #437): a file named "stocks" held government bonds,
  and a database without its failed firms cannot test momentum.
- **Many fast merges write conflicting counts** (#429): count on main before quoting, and let one
  recount supersede.

## Verdicts of 2026-12-07/08 (desktop lead, night, #378, #384-#387, #390, #391, #393, #400)

The desktop lead merged nine PRs after summary-26 (#389): three wide lanes with two gates each
(W97, W98, W100, W101, W102 failed; W99 a kill-only pass, unreplicated), three methods or meta lanes (descriptive or confirmatory,
nothing re-scored; one explanation line closed, one proposal not adopted), two engineering
changes and one docs lane (who decides; the owner's data rulings). Counting calls by the lead
(agent calls since the owner's "Who decides" rule; a later PR may revise them): W97 new, W98 under W36's
mechanism, W101 under W48's, W102 new, W99 new, W100 under W99's. **Counts, by counting
`gate-null.md` on main (summary-27): the verdict table has 79 rows (78 gates through W79, plus
R64); the count sections after it add 21 gates (W80-W91, W93, W95-W102); five rows read "pass
(kill-only)" (W32, W36, W45, W53, W73), each killed by its replication, and one gate after the
table passed kill-only (W99, unreplicated). 137 mechanisms (134 after summary-26, plus W97,
W99 and W102), 29 tested by a strategy, none passed; 100 gates, six kill-only passes; bar
0.10 / 137 = 0.00073.** W42, W52, W67, W92 and W94 are unused; W103-W104 (wide-62, #394) are
held by an open PR. Records written before #387, #390 or #391 merged quote 134 / 94 / 0.00075,
135 / 96 or 136 / 98 (left as written; regime-null-3's and tally-joint-1's undated "counts unchanged" lines get a
dated count update by summary-27).

- wide-59 (#387): housing as consumption and as construction; nine candidates screened on data
  and look-ahead before any number, two gated, **both fail.** W97 `shelter-share` (the housing
  share of PCE, Piazzesi, Schneider and Tuzel 2007 composition risk; annual P8, today's
  vintage; US market's excess return, 944 monthly rows 1947-2025, predicted b < 0): **t -1.42
  with the predicted sign, but rank 41 of 41 shifted** (all 40 earlier calendars more negative:
  a slow level whose old values "forecast" better than its current one) and 4 of 41 phase
  (gating); detrended, quarterly and 2002-2025 cells have the other sign. W98 `starts-gap`
  (housing starts as known, Philadelphia Fed RTDSM vintages, against their own ten years; 529
  rows 1981-2025, predicted b < 0): **t -0.17**, ranks 36 of 41 shifted and 15 of 41 IAAFT
  (gating). No replication fixed for either. **Lead's calls: W97 new** (housing-composition
  risk; +1 mechanism, +1 gate), **W98 under W36's mechanism** (the output-gap channel; +1 gate);
  the durables-share follow-up (Yogo 2006) is dropped. Downloads 1.8 MB (P8, Philadelphia
  Fed); no Yahoo request. Record `research/wide-59.md`.
- wide-60 (#391): the banking system's balance sheet as a risk-appetite state; ten candidates
  screened on data and look-ahead before any number, two gated. **W99 `bank-safe-share` passes
  kill-only, unreplicated:** banks' Treasury and agency securities over bank credit (H.8, P8
  today's vintage) against its own ten years, to the US market's next-month excess return, 721
  rows 1965-2025, predicted b > 0: **b +2.31, t +2.71, rank 1 of 41 earlier-dose calendars and
  1 of 41 IAAFT surrogates** (gating); as known (P8 vintages, 2000-2025) +2.87. Against it:
  the 2009 regime line flags the easy side, and post hoc (not carded) the sign reverses after
  2008 (1965-2008 t +2.41, 2009-2025 t -1.77, rank 41 of 41). No replication was fixed on the
  card. **W100 `noncore-funding`** (Hahm, Shin and Shin's noncore liabilities share, 409 rows
  1991-2025, predicted b < 0) **fails**: t -1.44, ranks 16 of 41 shifted and 5 of 41 IAAFT
  (gating). **Lead's calls: W99 new** (intermediary risk appetite read from bank portfolio
  composition; +1 mechanism, +1 gate), **W100 under W99's mechanism** (+1 gate); six kill-only
  passes, W99 pending; **replication R99 queued as a lane, carded before any number** (another
  country's bank government-securities share against that market, pre-2008 rows gating). W99's
  smallest rank p (1/41 = 0.024) is far from the 0.00073 bar: nothing changes in the book.
  Downloads 8.6 MB (P8, its vintage archive); no Yahoo request. Record `research/wide-60.md`.
- wide-61 (#390): the real economy's physical side; nine candidates screened, two gated, **both
  fail.** W101 `invest-rate` (real business fixed investment over real output as known, RTDSM
  quarterly vintages, against its own ten years; Cochrane 1991 q-theory, 616 rows 1974-2025,
  predicted b < 0): **t -0.54**, ranks 31 of 41 shifted and 17 of 41 phase (gating); halves
  +1.88 / -2.84 (post hoc: the sign flips). W102 `public-capital` (government investment over
  the prior year's government stock, P8 revised; Belo and Yu 2013, 832 rows 1956-2025,
  predicted b > 0): **t -0.05**, ranks 4 of 41 shifted (a narrow, all-negative null) and 18 of
  41 IAAFT (gating); 2011-2025 -1.60. No replication fixed. **Lead's calls: W101 under W48's
  mechanism** (q-theory investment; +1 gate), **W102 new** (public capital as a shared input;
  +1 mechanism, +1 gate). W102's dose may be re-sourced from primary BEA tables (P8 exit
  lane); the verdict is not expected to change. No further WIDER follow-up in this pool: the
  physical side is close to spent for single-series US gates. Downloads 0.5 MB. Record
  `research/wide-61.md`.
- regime-null-3 (#378, confirmatory methods): regime-null-2's t-null (TN; the dose fixed, the
  outcome and its controls block-permuted within regimes) under one pre-stated cut list (2009-01
  for every gate), fresh seed 7301, 3,000 nulls a cell, W88's design added and the gate's own
  surrogate legs sized. **Verdict under the card: not proposed.** TN alone sits at the line on
  the dip cells (D46f 7.7%, D46 7.4%, SE 0.5; D86f, regime-null-2's borderline cell, is now
  under it at 7.0 / 7.1%). In the full rule TN-both holds size (at most 4.4%) but gains nothing
  on the weekly designs and loses 6.4 points of power on D46; the kill-only K (status quo plus
  TN) loses 6.9 there. **Lead's calls: TN is not adopted in any form, K is not adopted; the gate
  stays as it is.** Post hoc, and taken seriously: the status-quo full rule (SQ-both) is
  **oversized on D46's 2009 step (10.2%) and dip (9.4%)** against the 7.5% line (D88's step
  7.0%, D86's 6.3%); queued and running as regime-null-4 (#388, open): K and a gating #272
  regime flag for doses with a 2009 step, on the panel DK designs and the real rows of the slow
  monthly gates. No download, no count change. Record `research/regime-null-3.md`.
- trend-dgp-1 (#386, methods, post hoc): on #347's 26 markets, fitted monthly trends on
  rulec-speed-2's GJR (`ar-drift`, AR(1) drift; `ms-drift`, a two-state switching drift;
  half-lives 5-16 months) and stationary block bootstraps of the real returns (mean block 252
  days; Politis-White) give **expected pooled rule-C gaps of +0.021, +0.024, +0.022 and +0.016
  against the real +0.048**; none reaches the card's 0.026 line. Card readings: `ar-drift`
  partly, `ms-drift` reproduces (a wider spread, not a moved centre), both bootstraps do not;
  the trend arms' sleeves earn more than the real one, so the trends are not too weak. UST10,
  UST30, FX-GBP, FX-SEK and CPER are outliers in all six models so far. **Lead's calls: the
  rule-C vs rule-X explanation line closes** (history length, volatility dependence, trends and
  a block bootstrap all fall short); rule X stays the headline rule; the reworded reading note
  stands; no trend-dgp-2, and only a low-priority "order beyond a year" check (halves swapped or
  time-reversed per market) stays queued. Counts unchanged. Record `research/trend-dgp-1.md`.
- tally-joint-1 (#385, meta, post hoc, descriptive): tally-2's follow-ups 1 and 2. Every gate
  drawn as a shared-phase surrogate on its own span, phases re-fitted from one joint union draw
  (J3), for the five quarterly gates and W38 / W39 / W41n. **No variant passes both checks**: J3
  keeps the marginals (W56 / W59 back to their own runs; W53 off by 3.2 SE) but loses part of
  the dependence (W55-W56 +0.31 against +0.67); smoothing the phases keeps the dependence and
  wrecks the marginals. J3, no calibration: **r95 0.84% (MC 0.81-0.88%), r90 0.65%** for
  tally-2's eight; W38 / W39 drawn jointly change nothing (dose correlation -0.000, t +0.05).
  **Lead's calls: the common-r headline for tally-2's eight continuous-dose gates is "about
  0.84-0.91% at 95%"** (J3 uncalibrated 0.84%, tally-2 calibrated 0.91%), confirming "about
  0.8-0.9%"; **S1 (1.00%, W57 bounded against the five) replaces S2 (1.10-1.13%) as the
  "nothing assumed" reading**, W57 being the only independence assumption left; **the IR
  yardstick (tally-4) stays the headline for mixed event / continuous sets.** Follow-ups: a
  surrogate family local in time that keeps dependence and marginals together; a second union
  stream for W53 / W54's 3-SE gap. Counts unchanged. Record `research/tally-joint-1.md`.
- eng-divcheck-3 (#384, engineering, offline; runner untouched): **#377's review items in the
  distribution check.** A new exit 3 "needs a look" (nothing missing, but a ticker that stores
  distributions is not checked, or a month was counted on a row more than one session off the
  learned window), exit codes 0/1/2/3 documented; the window is learned only from fully stored
  months with one distribution, as the narrowest run of sessions holding 4/5 of them; the
  cadence uses one ex-date per paying month; a moved pay date is learned from the month it
  moves, with earlier months checked against their own window (review fix; a 400-record seeded
  fuzz against #377's script: no record #377 flags exits 0). On `paper-trail` (bars to
  2026-12-04): TLT 2026-12 MISSING (exit 1), as before; SPY window 14-15, QQQ 15-16. **Still not
  wired into the runner**; under the owner's rule of 2026-12-07 wiring is the agents' call
  (#400 queues it as a warning plus the TLT 2026-12-01 repair). Known limits before wiring: exit 3
  fires for a young ETF with fewer than 4 stored distributions; about 4% of no-move records print
  a false "pay date moved" summary (harmless to the exit code); "nth weekday" payers (SPY, QQQ)
  may show exit 3 notes from about 2027-28 until they are modelled as offsets from an anchor
  weekday (queued). No try logged.
- owner-list-1 (#400, docs, no code): **the owner-facing lists follow the owner's rulings of
  2026-12-07.** Who decides: the agents decide everything technical, the daily runner included;
  the owner is asked only for what only he can do, in one list, `next-steps.md` "## Needs the
  owner's hands" (one entry: a GitHub admin setting). Every technical item once put to the owner
  is re-labelled "decided by the agents 2026-12-07" where it stands, with the lane doing it:
  P9 out and the bill rate from the Treasury (eng-runner-1, #395), the Yahoo exit design
  (data-exit-1, #398), the P8 exit and the divcheck wiring (queued), `own_vol_70`'s
  fixed-70% stretch labelled (eng-ownvol-1, #396), variance-null-1 (d) not adopted, the counting
  calls stand. This summary's "Open decisions for the owner" is replaced by a pointer (Decisions,
  below). Data rulings (`docs/DECISIONS.md`): P1 data may be used for rule tests as
  non-commercial research (raw files never committed, P1's source cited; P1 lanes queued); hosts
  that require a contact (SEC EDGAR, BLS) get a project address read only from the private
  folder (`insider-tell` and `strike-idleness` unparked); sites that refuse scripts are fetched
  by the CoS browser agent where the terms allow (new "Fetch list for the CoS browser agent",
  8 items). No try logged.
- eng-pins-2 (#393, engineering, offline): **21 more dated cache folders pinned** in
  `research/lib/snaps.py` (the remaining shared folders read at a fixed date, and lane folders
  other lanes read), used by 36 research modules; a pure refactor (all 36 module ASTs equal the
  old ones with the pins inlined; cached-data readers hash the same; no `src/` change, no runner
  path is dated). `tests/test_cache_picks.py` now builds its patterns from every `*_PIN`, so a
  dated literal spelling a pinned source fails outside `snaps.py` and a new pin is checked
  automatically. Follow-ups: writers that still spell their own date, and dates held in a
  variable (invisible to the scan). No try logged.
- `BAR.md` regenerated by this update (register, estimate, register) on main after #391:
  5,656 tries (45 new since summary-26's 5,611, open branches included), N 1,189, N_eff 539,
  z 4.72 (unchanged; rows through 2026-12-08 00:30 UTC).

## Verdicts of 2026-12-07 (desktop lead, evening, #377-#383)

The desktop lead merged six PRs after summary-25 (#375): one wide lane with two gates (W95,
W96, both failed), four methods or meta lanes (descriptive, nothing re-scored; one reading note
reworded) and one engineering fix. Counting calls by the lead, reversible by the owner: W95
under W23's mechanism, W96 new. **Counts, by counting `gate-null.md` on main (summary-26): the
verdict table has 79 rows (78 gates through W79, plus R64); the count sections after it add 15
gates (W80, W81, W82, W83, W84, W85, W86, W87, W88, W89, W90, W91, W93, W95, W96); five rows
read "pass (kill-only)" (W32, W36, W45, W53, W73), each killed by its replication, and no gate
after the table passed. 134 mechanisms (127 after W79, plus W80, W82, W83, W84, W91, W93, W96),
29 tested by a strategy, none passed; 94 gates, five kill-only passes; bar 0.10 / 134 =
0.00075.** W42, W52, W67, W92 and W94 are unused. Records written before #381 merged quote
133 / 92 (left as written; rulec-speed-2's record calls that stale).

- wide-58 (#381): **W95 `vault-flow` and W96 `wage-cover` both fail.** W95: the world official
  sector's gold holdings in ounces (publisher B International Liquidity, 12-month change, three months'
  delay) to gold's next-month return, 608 monthly rows 1975-2025, predicted b > 0: b -0.173,
  **t -1.05 (wrong sign)**, rank 36 of 41 shifted and 29 of 41 phase surrogates (gating); every
  shown cell negative, though the mid-sample regime flag favoured b > 0. W96: wage and salary
  disbursements over PCE, minus its trailing ten-year mean, to the US market's next-month excess
  return, 577 rows 1977-2025, predicted b > 0: **t -0.00**, rank 20 of 41 shifted and 24 of 41
  IAAFT (gating); no shown cell reaches abs t 1.6, the halves have opposite signs. Both doses
  use today's revised vintages (no publisher B vintage history exists; a P8 vintage rerun of W96 is a low
  follow-up); no replication fixed for either. **Lead's calls: W95 under W23's mechanism**
  (official reserve managers' flow pressure on a reserve asset, as W89; +1 gate), **W96 new**
  (labour-share / operating-leverage premium; +1 mechanism, +1 gate). Downloads 5.6 MB (publisher B
  SDMX, keyless; P8); no Yahoo request. Record `research/wide-58.md`.
- step-dose-1 (#379, methods): **step doses do not break the surrogate families.** On W93's
  1,652 real SPY rows (the statistic reproduces W93 exactly), null step doses (Hill of iid t4
  and of GARCH-t daily values, a single order statistic, a trailing maximum) and W93's own dose
  rotated (real steps, random timing): the full single-series rule false-passes 3.2-3.8%
  (synthetic) and 4.6% (rotated; the rotations are correlated, block SE about 1.2-1.7 points,
  post hoc at review) against a 5.9% line: not material, nothing proposed. Phase and IAAFT rank
  alone 4.4-5.8%, steps moving them by at most 1 point against a smooth dose of the same acf.
  The shifted family alone is liberal (rank alone 17-23%; with t >= 2 under the lines on the
  synthetic doses but 8.0% on the rotated real dose, block SE about 1.3-2.2). Power at r2 1%:
  full rule 51% (synthetic), 34% (real dose), so a W93-like fail rules out large effects, not
  1%. **Lead's call: no protocol change**; the 8.0% shifted-only rate on the real step dose
  (about one block SE above the line) supports keeping the surrogate family gating for doses
  with acf1 >= 0.8, as now. Answers wide-57's open question. Record `research/step-dose-1.md`.
- tally-3 (#380, meta, post hoc, descriptive): tally-1 / tally-2 extended to W41, W41n, W50
  (equity) and to the six bond panels W63, W66, W70, W76, R76, W78 as their own set (one joint
  draw); all nine adapters reproduce their gates. **Lead's calls: bond, about 1.7% (1.5-1.8%)**
  ruled out at 95% (joint 1.66%, band 1.51-1.77%, zero-fill 1.59%; r90 1.34%; the joint run of
  six fails is slightly less likely than independence, several gate pairs co-move negatively).
  **Equity cites both: carded 0.18%, driven by W41's sparse event dose alone** (2.3% of rows, no
  persistence; W41 alone gives 0.24%, a 3.5-point six-month effect per event month at r 0.25%),
  **so not read as a common-r bound; working figure about 0.6-0.7% without W41** (post hoc:
  0.62%, calibrated 0.66%), **1.1% with dependence bounded**. Sparse event doses (W41-like) stay
  out of common-r tallies; equity and bond are not pooled. The event-dose yardstick follow-up is
  done (tally-4, #383, below). Nothing about any single mechanism; no verdict or count
  change. Record `research/tally-3.md`.
- rulec-speed-2 (#382, methods, post hoc): **(A)** GJR-GARCH-t with a leverage effect, and the
  same with a drift tied to volatility level and shocks, fitted per market to #347's 26 markets
  and simulated on their own dates, **do not reproduce the real rule-C minus rule-X gaps**
  (expected pooled +0.014 / +0.015 against the real +0.048, 99th / 96th percentile; currencies
  +0.004 / +0.011 against +0.041; 9 of 26 real gaps above their own model 95th percentile; real
  gaps also more dispersed). The record points to trend, absent from both models (a pattern, not
  tested). **(B)** Under the null an oracle constant k splits the 10-19-year pair gap into
  **+0.007 rule C flattery and +0.021 rule X handicap on average**; the card's per-cell reading
  is "mixed" (handicap material in 6 of 12 short cells, 8 needed; rule C's part in none).
  **Lead's calls (2026-12-07)**: the average split is the robust finding, the
  6-of-12 count is fragile, and the card reading is partial support for the handicap; the four
  rule-X variants (3-year warm-up, 3 more years, 3-year rolling, yearly re-solve) change nothing
  material. The rule-C reading note is reworded (descriptive guidance, not a rule): "for
  fast-vs-slow pairs on fewer than 20 years, the rule-C vs rule-X gap is expected to favour the
  fast book by about 0.015-0.03 per market even without edge, mostly from rule X's
  short-history handicap and partly from rule C's in-sample k; a rule-C pass within that
  distance of the line is no evidence, and a rule-X fail within it is only weak evidence against
  the fast book". Rule X stays the headline rule; nothing re-scored. Record
  `research/rulec-speed-2.md`.
- tally-4 (#383, meta, post hoc, descriptive; no re-simulation, cached draws only): **an
  information-ratio yardstick for event and continuous doses.** IR of a gate = its mean planted
  DK t shift over the square root of its distinct years (the implied position's annual gross
  Sharpe). At r 1% W41's IR is 1.40 against 0.26-0.51 for every other gate, which is why it
  carried tally-3's r reading. Check R (the same draws reproduce tally-2's 0.81% and tally-3's
  0.18%, 0.62% and 1.66%) passes. **Equity, eleven gates with W41 in: a common annual IR of
  about 0.26 or more ruled out at 95%** (IR90 0.22; resampling band 0.257-0.266), **0.33-0.36
  with the outside dependence bounded**, 0.29 without W41; leave one out: no gate carries it
  (W39 +20%, W41 +10%, line 25%), so by the card event doses can enter tallies on this
  yardstick. **Bond, six gates: about 0.39 or more** (0.42 if independent). In r units the
  equity 0.26 is a different r per gate (W41 0.04%, about a 1.3-point six-month effect per event
  month; quarterly five and W50 0.27-0.44%; W39 1.0%). **Lead's calls: cite both yardsticks;
  for mixed event / continuous sets the common-IR reading is the headline** (equity about 0.26,
  0.33-0.36 bounded; bond about 0.39), the common-r readings beside it (tally-2's 0.81%;
  tally-3's equity 0.18% as carded, about 0.6-0.7% without W41, 1.1% bounded; bond about 1.7%);
  **caveat until the DK-lag robustness follow-up is done**: a finite-lag DK can overstate
  slow-dose gates' IR at a given r (the record's Limits, sign corrected in review: that would
  make the IR95 readings conservative). Also fixed tally-3's report bug (bond gate list overwritten
  in its JSON; no number changed) and added one post hoc Limits line to `tally-3.md`. No verdict
  or count change. Record `research/tally-4.md`.
- eng-divcheck-2 (#377, engineering, offline): **the distribution check's same-month fix.** A
  month's regular distribution in `scripts/check-distributions.py` must now lie in its calendar
  month and within 7 calendar days of the learned session window, and learning uses each month's
  distribution nearest the median session, so a mid-month extra (TLT's December one) no longer
  hides a missing regular row or widens the window. On `paper-trail` (bars to 2026-12-04)
  unchanged: TLT 2026-12 MISSING (exit 1). **Not wired into the runner: an owner decision**
  (former "Open decisions for the owner" item (e); decided by the agents 2026-12-07, wiring as a
  warning queued: see "Needs the owner's hands" below). Review follow-up before wiring: a ticker that turns
  "not checked" still exits 0 (eng-divcheck-3, #384, open, proposes its own exit code).
- `BAR.md` regenerated by this update (register, estimate, register) on main after #382:
  5,611 tries (23 new since summary-25's 5,588, open branches included), N 1,189, N_eff 539,
  z 4.72 (unchanged; rows through 2026-12-07 20:35 UTC).

## Verdicts of 2026-12-07 (desktop lead, late afternoon, #369-#373)

The desktop lead merged four PRs that summary-24 (#374) did not fold: one gate (W93, failed),
three methods or meta lanes (descriptive, nothing re-scored; one reading note adopted). Counting
call by the lead, reversible by the owner: W93 new. **Counts, by counting `gate-null.md` on main
(summary-25): the verdict table has 79 rows (78 gates through W79, plus R64); the count sections
after it add 13 gates (W80, W81, W82, W83, W84, W85, W86, W87, W88, W89, W90, W91, W93); five
rows read "pass (kill-only)" (W32, W36, W45, W53, W73), each killed by its replication. 133
mechanisms (127 after W79, plus W80, W82, W83, W84, W91, W93), 29 tested by a strategy, none
passed; 92 gates, five kill-only passes; bar 0.10 / 133 = 0.00075.** W42, W52, W67, W92 and W94
are unused. Records written before #370 merged quote older totals and are left as written:
regime-null-2 132 / 90 / 0.00076, tally-2 and wide-56 132 / 91 / 0.00076; the counts above are
main's.

- rulec-speed-1 (#369, methods, synthetic): **rule C (the constant in-sample k) flatters a fast
  own-vol book on short histories, and does so with no edge.** On iid, GARCH and
  GARCH-with-slow-level series (null and SR 0.3 drift, 10-50 scored years, 200 draws a cell) it
  raises the 10-day EWMA book's own Sharpe over rule X by +0.03 to +0.06 at 10-13 years and
  about +0.01 at 50; the fast-minus-sigma52 pair is flattered by G +0.012 to +0.042 at 10-19
  years (material by the card in 23 of 24 short cells), +0.005 to +0.011 at 50. Post hoc: it is
  the constant k, not the share matching. Built from these tables after the run (no SE), #347's
  26 markets would carry an expected pooled G of about +0.013 of the +0.047 seen; the four short
  commodity ETFs' real gaps (+0.15 to +0.27) are unusual by the card (98th-100th percentile of
  their planted-edge runs, 94th-99th of their own random-sign null), and #347's 50-year currencies also show +0.040. **No verdict in any record changes**
  (fastcap-stocks-1's K3 margin, 0.003, is under the expected bias, but that book is dead on
  K4). Caveat from the record: under the null rule X's fast book sits below zero (point
  estimate), so part of the gap may be rule X's monthly re-solved k handicapping the fast book
  rather than rule C flattering it. **Lead's call: the reading note is adopted** (descriptive,
  not a rule change; rule X stays the headline): for fast-vs-slow pairs on fewer than 20 years
  a rule-C check is expected to favour the fast book by about 0.015-0.03 per market; a rule-C
  pass within that distance of the line is no evidence. Record `research/rulec-speed-1.md`.
- wide-57 (#370): **W93 `fear-quake` fails** (the Hill index of the 25 largest of 252 daily US equity implied-volatility index (P10 a)
  rises, seismology's Gutenberg-Richter b-value read as a jump-tail premium, to SPY's next four
  weeks, 1994-2025, predicted b > 0: t +1.21; rank 1 of 41 shifted, whose null leans away,
  median -0.63, and 8 of 41 phase surrogates, gating; IAAFT 12 of 41, shown; halves 1994-2009 +0.33 and 2010-2025
  +0.45, so much of the slope is the level step between them; with ln implied-volatility-of-volatility index (P10 b) as a control +0.56).
  Counted as a new mechanism (lead's call; the reviewer's option was W11's). W94 not used. The
  brief's other directions (critical slowing, Omori, entropy, Hurst on the book's own prices)
  are F2 fails here and each already has a record: **that direction is closed** (lead's call,
  no further lanes). No download; cached P10 and Yahoo files read as cached. Record
  `research/wide-57.md`.
- tally-2 (#372, meta, descriptive): **one joint simulation for tally-1's range.** The five
  quarterly-dose gates on the 21-market panel (W53, W54, W55, W56, W59) drawn together (one
  Fourier phase per frequency for all five, panel-power-1's PS cell, rule (d), 1,000 joint
  draws), combined with W38, W39 and W57: their t's co-move up to +0.82 and P(all five fail) is
  3 times the independent value at r = 1%. **Lead's headline: a common partial R^2 of about
  0.8-0.9% is ruled out at 95% (card rule 0.81%; post hoc marginal-calibrated ~0.9%), about
  1.1-1.3% with nothing assumed about W38/W39/W57**, superseding tally-1's 0.69-1.77%. Two
  pre-stated checks failed (the zero-filled draw dilutes the dose correlation, repaired post hoc
  by a filled draw, 0.83%; both draws give W56 and W59 more power than their own runs); the
  calibrated reading (0.89-0.91%) is post hoc with no bootstrap. Lead's calls: the PS error
  model (real outcome fixed, doses drawn) is accepted; the "outcomes simulated" variant is
  dropped. Nothing about any single mechanism. Record `research/tally-2.md`.
- shift-wave-4 (#373, methods): **the gate rule is sized below the 0.8 line on W72's (333 rows)
  and W75's (249 rows) 3-month overlapping designs**: "t >= 2 and shifted" passes 1.9-4.7% of
  AR(1) null doses (0 of 16 cell-arms over 5% at 2 SE), "both" 1.7-3.4%; W75's fail (wrong sign)
  is unaffected and its gating rule was sized for its design; "both" below the line would cost
  2-5 points of power. Optional cells: skewed and spiky doses on a 200-row 12-month design hold
  too (3.3-4.8% against 4.88%; the LN80 and J70 cells sit close to the line). The plain NW t
  alone is not sized there (up to 7.1% one-sided on W75's rows). No rule change; **shift-wave-3's
  two follow-ups (the 3-month design; skewed and spiky doses) are both closed as "holds".**
  Record `research/shift-wave-4.md`.
- `BAR.md` regenerated by this update (register, estimate, register) on main after #369:
  5,588 tries (3 new since summary-24's 5,585, open branches included), N 1,189, N_eff 539,
  z 4.72 (unchanged; rows through 2026-12-07 15:31 UTC).

## Verdicts of 2026-12-07 (desktop lead, afternoon, #357-#371)

The desktop lead merged thirteen PRs after summary-23: four gates in three wide lanes (W88, W89,
W90, W91), all failed; six methods or diagnostic lanes (descriptive, nothing re-scored; one
dry-run line adopted in principle, one proposal not adopted), one strategy lane (breadth-ind-1,
dead), one engineering survey and two engineering lanes. Counting calls by the lead, each
reversible by the owner: W88 under W9's mechanism, W89 under W23's, W90 under `ts-carry`'s, W91
new. Counts, checked against `gate-null.md` on main (section "Count after W89"; the verdict
table there holds 79 gates through W79 and R64, the count sections add W80-W91): **132
mechanisms, 29 tested by a strategy, none passed; 91 gates, five kill-only passes (W32, W36,
W45, W53, W73), each killed by its replication; bar 0.10 / 132 = 0.00076.** No other PR of the
afternoon adds a gate or a mechanism. After this fold #370 wide-57 merged (W93 `fear-quake`
fails, t +1.21; a new mechanism by the lead's call): on main now **133 mechanisms, 29 tested,
92 gates, five kill-only passes, bar 0.10 / 133 = 0.00075** ("Count after W93"); folded by
summary-25. W42, W52, W67 and W92 are unused.

- ownvol-gap-1 (#357, diagnostic): **the gap between research own-vol (1.19-1.20 Sharpe, worst
  loss 15.1%) and hedge-books-1's replay of the live `own_vol_70` (1.05, 27.7%) is a replay
  artifact.** `own_vol.py`'s `plan()` returns the 70% target for every month inside `PRIOR`
  ("no sigma yet"), so the replay was `tsmom12` at a fixed 70% (identical daily returns). With
  its inputs present the live code gives 1.205-1.212 / 14.9-15.1% against the research form's
  1.204 / 15.1%; the engines agree exactly. **The live module matches the rule, but the live
  paper book is in that fixed-70% state itself until its own 52-week sigma exists, about
  2027-01** (owner decision below). hedge-books-1's `own_vol_70` row reads "fixed 70%"; its
  kills are unlikely to move. Record `research/ownvol-gap-1.md`.
- fastcap-twin-1 (#358, methods): **the fast cap's rule-X cost on the 26 non-stock markets is
  real at equal share, not "holds less".** Against a share-matched slow twin D -0.057 (SE 0.035,
  -1.62 SE) where #347 had -0.062; the share gap is worth +0.006, 12% of the 0.048 gap between
  rule C and rule X; the reverse match (-0.048) and dropping the first two years (-0.039)
  agree. That is the pooled reading; by class only US Treasuries (-0.236, SE 0.056, 0 of 3
  ahead) and bonds together (-0.162, -3.33 SE) are clearly below zero (currencies -0.014,
  commodities -0.033). Post hoc: 70% of the C-X gap is four short commodity ETFs, where rule C's
  in-sample k flatters the fast book's own Sharpe. #347's verdicts stand. Record
  `research/fastcap-twin-1.md`.
- breadth-ind-1 (#359): **the breadth switch is dead on a book with no havens too.** combo-3's
  `bw-ew`, unchanged, on the French 10 US industries 1927-2025: -0.081 Sharpe against `tsmom12`
  (SE 0.031, z -2.61), behind in all five era blocks and both independent eras, slow-bear
  insurance lost in 4 of 5 (breadth stays above a third through the front of each bear); the
  rebound gain it was built for does not appear (182 days after each trough it equals
  `tsmom12`). combo-3's follow-up 1 (breadth on risk assets only) is **dropped** (lead's call):
  with no havens at all the switch lost more. No mechanism or gate. Record
  `research/breadth-ind-1.md`.
- regime-null-1 (#360, methods): **W86's leaning shifted null is its dose's pre-window regime
  (+3.28 SD before the window) paired with the 2008-2010 crisis rows** (shifted median -1.55 on
  the 77 rows before 2010-09, +0.59 after; -0.34 with the dose kept inside the window). No
  regime-keeping placebo family (window rotation, regime-block rotation, #248's dummy) meets the
  card's bar on W86's, W58's or the W46-shape designs: they fix the rank, not the t. Nothing
  re-scored. **Lead's call (reversible by the owner): the descriptive pre-window dry-run line
  is adopted in principle** (never a pass or kill condition; implementation queued for a small
  engineering lane). Follow-up running as `regime-null-2` (a t-null from within-regime block
  resampling). Record `research/regime-null-1.md`.
- shift-wave-3 (#361, methods): **the 0.8 line for "both" holds on short 12-month overlapping
  designs** (W51's 406 rows, its last 300 and 200, 300 rows 1950-1974; AR(1) null doses phi
  0-0.8): "t >= 2 and shifted" passes 1.9-5.2% (0 of 32 cell-arms over 4.88% at 2 SE), "both"
  1.5-3.9%; extending "both" below the line would cost 1.2-3.6 points of power for no size. No
  rule change; closes Lane queue 19(d) as "holds". Record `research/shift-wave-3.md`.
- tally-1 (#362, meta, descriptive): **the eight failed one-year panel gates (W38, W39, W53-W57,
  W59) jointly rule out a common partial R^2 from somewhere between 0.69% and 1.77% upward at
  95%** (the range is the headline: 0.69% if independent, 1.77% under the cluster bound, 3.34%
  with no assumption; at r = 1% the run of fails has probability 0.013 to 0.21). Up to 5-6 of
  the 8 could still each carry r = 1%. Nothing re-scored, no mechanism resurrected. Follow-up
  running as `tally-2` (one joint simulation for the range). Record `research/tally-1.md`.
- yahoo-alt-1 (#363, engineering survey, no runner change): **for the bill rate a keyless
  source the terms allow exists (the Treasury CSV, with Fed H.15 as fallback); for daily bars,
  distributions and hourly bars none was found** that robots.txt and the terms allow and a
  script can reach. The runner's P9 fallback is robots-disallowed and never served a stored
  row; P8's terms forbid scraping and storing. TLT's 2026-12-01 distribution is missing from
  the record (Yahoo's answer lacks it). Owner decisions below. Record
  `docs/yahoo-alternatives.md`.
- wide-54 (#364): **W88 `dealer-cushion` fails** (dealers' net position / open interest in
  E-mini S&P 500 futures, CFTC TFF, to SPY's next four weeks, predicted b > 0: t +1.42, ranks 20
  of 41 shifted and 8 of 41 phase; without 2008-09 .. 2009-06 t -0.29). Under W9's mechanism
  (the Grossman-Miller premium; lead's call). W89 not used: no other candidate scored above 3.
  The TFF premia are spent. Desktop cache, cached Yahoo files read as cached. Record
  `research/wide-54.md`.
- wide-55 (#365): **W90 `hoard-cost` fails on the sign** (as-known real 10-year yield to gold's
  next month, 1975-2025, predicted b > 0: t -0.61, ranks 6 of 41 shifted, 34 of 41 phase; every
  shifted t below zero, the 1980-2001 gold bear with high real yields) and **W91
  `duration-sink` fails** (the Fed's Treasuries over 10 years / marketable debt held by the
  public to TLT's next four weeks, 2004-2025, predicted b < 0: t -1.88, ranks 10 of 41 shifted,
  2 of 41 IAAFT; the whole slope after 2015, the regime line flags the easy side). W90 under
  `ts-carry`'s mechanism, W91 new (lead's calls). One small keyless download (MSPD, 0.7 MB).
  Record `research/wide-55.md`.
- wide-56 (#367): **W89 `foreign-tide` fails on the sign** (foreigners' net purchases of US
  stocks over their gross trading, Treasury TIC, summed over three flow months and used only
  once published, to the US market's excess return the month after, 1985-12 .. 2023-03,
  predicted b > 0: t -1.11, ranks 38 of 41 shifted and 36 of 41 IAAFT; every shown cell on the
  full rows negative). Under W23's mechanism (foreign capital flow pressure on one US asset
  class; lead's call; the card proposed new). W92 not used. No positioning-report dose (the TFF
  premia are spent); one keyless download (TIC, 3.2 MB). M5 `insider-tell` is parked for the
  owner: SEC's access policy asks for a contact e-mail in the User-Agent, which lane rules
  forbid. Record `research/wide-56.md`.
- regime-null-2 (#371, methods): **a null for the t itself holds size where every placebo
  family failed.** With the real dose kept and the outcome and its controls block-permuted
  within the regimes cut at 2009-01 (rule TN: the true t beyond all but 2/41 of 399 draws), the
  break's share of t sits in the null's centre: D46 step 3.5 / 4.8% (status quo 16.6 / 1.2),
  dip 5.7 / 1.5% (12.1), D86 step 4.5 / 2.8% (8.0 / 0.4); largest rate 7.8% on the record's seed
  (D86f cell R, against the 7.5% line: borderline; about 7.4% pooled over seeds by the lead's
  review). Power against the status quo +8 to +15 points on the weekly designs, -4 to -8 on the
  slow monthly one (not "costly" by the card). W86, W58 and W46 stay dead. **Lead's call: not
  adopted now**; adoption needs a confirmatory run (fresh seed, W88's design, the gate's phase /
  IAAFT legs, the borderline cell) and a pre-stated rule for the regime cut: queued as
  `regime-null-3`. The kill-only variant was not sized: not adopted. Record
  `research/regime-null-2.md`.
- eng-pins-1 (#366, engineering, pure refactor): every date-pinned cache folder is named once in
  `research/lib/snaps.py`; `tests/test_cache_picks.py` fails on a dated literal elsewhere. No
  `src/` change.
- eng-divcheck-1 (#368, engineering): **an offline check for missing ETF distributions**
  (`scripts/check-distributions.py`; learns each ETF's cadence and ex-date window from its own
  stored history). On the 2026-12-07 record it flags TLT 2026-12 as missing. Not wired into the
  runner or a workflow (owner decision below). Known gap: a month counts as present if any
  distribution is stored for it, so TLT's mid-December second distribution would hide a missing
  2026-12-01 row; the fix is to match only distributions near the learned window (queued).
- `BAR.md` regenerated by this update (register, estimate, register) on main after #371:
  5,585 tries (65 new since summary-23's 5,520, open branches included), N 1,189, N_eff 539,
  z 4.72 (unchanged; rows through 2026-12-07 15:29 UTC).

## Verdicts of 2026-12-07 (desktop lead, #341-#355)

The desktop lead took over from the cloud lead at 08:30 UTC and merged thirteen PRs: seven gates
(W81, W82, W83, W84, W85, W86, W87) and one replication (R64), all failed; five methods lanes
(descriptive, nothing re-scored; one descriptive card line adopted), two strategy lanes (fastcap-nonstock-1, combo-3), one
engineering lane. Counting calls by the lead, each reversible by the owner: W82, W83 and W84 new
mechanisms; W81 under W36's, W85, W86 and W87 under W22's, R64 under W64's. Counts after all
eight, checked against `gate-null.md` on main (its section "Count after W86 and W87", on top of
"Count on main after summary-22"): **131 mechanisms, 29 tested by a strategy, none passed; 87
gates, five kill-only passes (W32, W36, W45, W53, W73), each killed by its replication; bar
0.10 / 131 = 0.00076** (combo-3 combines blocks already counted: no new mechanism). W42, W52 and W67 are unused. Lanes make no new
Yahoo Finance requests (its robots.txt disallows all agents; see Decisions).

- wide-50 (#341, cloud run, merged by the desktop lead): **W81 `capacity-drop` fails on the
  sign** (traffic flow's capacity drop read as a kink in the output-gap premium: the positive
  part of real-time manufacturing capacity utilisation minus its past 120-month mean, predicted
  b_H < 0, beside the gap itself; French Mkt-RF m+2..m+13, NW 12, 543 rows 1979-2024). t +1.00,
  ranks 28 of 41 shifted calendars and 27 of 41 phase surrogates; the linear gap alone t -0.55.
  Counted under W36's mechanism (a kink is a shape of the output-gap premium). The desktop could
  not reproduce it without a download (Philadelphia Fed real-time workbook not cached); the
  cloud numbers stand, one small fetch to re-run it is queued for the lead.
- shift-wave-2 (#342, methods, simulation): **on the panel designs of W39, W55 and W56 the
  shifted rank alone is mis-sized for slow doses (13-23% on W55 / W56), the full adopted panel
  rule keeps its size (0.8-3.3%).** The own-norm step lowers the shifted rank's size only where
  it shortens the dose's memory (W39, W55); #284's S kill is what sizes W56's real-dose
  surrogates (10.2% -> 3.3%). No rule change.
- wide-51 (#344): **W82 `serial-test-exit` fails on the sign** (the as-known unemployment gap
  inside trend-negative months, predicted b < 0: t +0.43, ranks 18 and 27 of 41) and **W83
  `slow-variance-load` fails on the t and the phase rank** (twelve-month as-known production
  growth forecasting the next three months' market variance beyond past variance, the first
  variance-outcome gate: t -1.54 against the needed -2, rank 1 of 41 shifted but 3 of 41 phase;
  without the variance controls -3.16, so past variance carries most of it). Both new
  mechanisms by the lead's call, as the card proposed.
- fall-split-1 (#345, descriptive): **neither the depth of the fall before the exit nor the
  series' skew explains why the re-entry phase gap flips sign on commodities and commodity currencies (COM8, CCY4; CCY4's fall-size label by the rule is fragile)** (within series
  deep-minus-shallow +0.08, t 0.80; high-minus-low skew +0.02, t 0.20; the flip shows in almost
  every bin). The main open candidate is now commodity mean reversion after a trend turn on
  futures data (card on new data).
- eng-ci-3 (#346, engineering): **CI's `check` job limit 15 -> 30 minutes; the daily count keys
  a misshapen tries row on its whole line** (+30 strategies tried in the reports' count, all
  panel-tdrop-1 lines and three old cut keys; lead's calls, strict direction, reversible by the owner). Register N and
  bar unchanged.
- fastcap-nonstock-1 (#347): **the 10-day volatility cap and the timed re-share are dead on 26
  non-stock daily markets** (Treasuries, floating FX, euro government bond ETFs, single
  commodities). Fast cap D -0.062 against slow own-vol (SE 0.035), 11 of 26 ahead; it would pass
  all four rules under the one-k rule C (D -0.015), a 0.047 gap between k rules that is larger
  than kfair-1's maximum and is queued as a methods check. The cost sits in government bonds.
- panel-power-1 (#348, methods): **the full panel gate rule detects a true partial R^2 of 1%
  only 32-55% of the time** (W39 / W55 / W56 / W53: 54.5 / 43.2 / 31.5 / 35.8%; 80% power needs
  1.8-3.8%), so a panel fail means "no effect above the design's MDE", not "no effect".
  **Adopted (lead's call, reversible by the owner; descriptive only)**: each new panel gate card states its design's MDE;
  never a pass or kill condition. #284's proposal 2 (shifted + S rank) is not adopted: its pass
  rate appears to rest mostly on its larger size, so a size-matched check comes first.
- wide-52 (#349): **W84 `leverage-load` fails on the shifted rank** (BTC perpetual funding
  forecasting the next four weeks' BTC variance beyond past variance: t +2.46, IAAFT rank 2 of
  41, but 4 of 41 shifted, the 12-14-week calendars beat it) and **W85 `crowding-load` fails on
  the sign** (speculators' absolute net position in gold futures to GLD variance: t -2.13, ranks
  41 of 41). W84 new, W85 under W22's mechanism (the lead's calls). No W84 re-test on other
  windows (a rescue).
- reversal-3rd-1 (#350): **R64, the skip-year country reversal on a third sample (eight
  emerging-market indices, 175 market-years 2003-2024), fails all three conditions** (t -0.96 at
  the 46.6th permutation percentile, book Sharpe -0.03; power on the card about 20%). One more
  gate under W64's mechanism. **The skip-year reversal lead is closed.**
- variance-null-1 (#351, methods, simulation): **on W83's variance design the full gate rule
  keeps its size (2.1-3.5%; 5.0% / 4.2% for trending doses), the phase rank is sized, the
  shifted rank alone is not (9-25%), and the NW t read alone is oversized for persistent doses**
  (P(t <= -2) 6.4% at W83's acf). Proposal (d), a stricter t (about abs 2.4-2.5) for variance
  gates with a persistent dose, is open for the owner; (e) phase-only rejected by the lead (keep
  "both"). W83 unchanged.
- combo-3 (#352): **the breadth switch is dead** (`tsmom12` while a third or less of the book is
  in trend, equal weight otherwise, alone and under the own-vol rule). Killed by the card's
  insurance rule: `bw-ew` +0.012 against `tsmom12` (z 0.19) but -21.2% in the 2008 window
  against -3.6%, because (post hoc) TLT and GLD stayed in trend and kept breadth at a half; `bw-ov` +0.025
  (z 0.29). No mechanism or gate; held-out year unspent.
- wide-53 (#353): **W86 `vol-seller-load` fails on the sign** (leveraged funds' net in US equity implied-volatility index (P10 a)
  futures as a share of open interest, CFTC TFF, to SPY's log return over the next four weeks,
  predicted b > 0 (crowded volatility selling, low premium next): b -0.026, t -0.78, ranks 6 of
  41 shifted and 29 of 41 IAAFT, 848 weekly rows 2008-2025) and **W87 `basis-load` fails on the
  sign** (wide-52's M3: leveraged funds' net short in Treasury note and bond futures to TLT's
  next four weeks' variance, predicted b > 0: b -0.18, t -0.77, ranks 23 and 27 of 41; variance
  null sizing unverified). Both under W22's mechanism (a net position in one COT market, as W85;
  the lead's call, reversible by the owner). Desktop cache only, cached Yahoo files read as
  cached. Record `research/wide-53.md`.
- p2-size-1 (#355, methods, from panel-power-1's stored draws, no new fit): **at matched size
  #284's proposal 2 is not more powerful than the adopted panel rule.** Cut back to the full
  rule's size by a randomised S-rank cut it is 4.6-11.7 points behind at r = 1% (W39 / W55 / W56
  / W53); with a stricter t line instead, -3.3 to +4.8 (no material difference; the two
  matchings disagree, so the gap's size is fragile). Its raw gain in #348 was its larger size.
  Keep the adopted rule; proposal 2 is dropped. Record `research/p2-size-1.md`.
- `BAR.md` regenerated by this update in the order `research/register/README.md` states
  (register, estimate, register), on main 71b2d48 (summary-23): 5,520 tries (2 new since
  summary-22's 5,518), N 1,187, N_eff 538, z 4.72 (unchanged; rows through 2026-12-07 11:02
  UTC). `moments.jsonl` and `trials.json` unchanged by the regeneration.

## Verdicts of 2026-12-07 (cloud lead, #337-#340)

A lead in a cloud container ran while the desktop was off: lanes re-fetched their inputs into a
cloud cache on 2026-12-07 (not the desktop's pinned snapshots; each record reproduces one
earlier number first). Four merged PRs: one engineering lane, one gate (W80, counted as a new
mechanism by its card; the lead's call, reversible by the owner), one methods lane (descriptive,
no verdict or count change, nothing adopted) and the cloud lead's handoff note (#340). Counts
after W80, checked against `gate-null.md` on main: **128 mechanisms, 29 tested by a strategy,
none passed; 79 gates, five kill-only passes (W32, W36, W45, W53, W73), each killed by its
replication; bar 0.10 / 128 = 0.00078** (127 and 0.00079 if W80 is counted under W38's or W44's
mechanism). W42, W52 and W67 are unused.

- eng-rows-1 (#337, engineering; Lane queue 5(h)): **`tests/test_tries_rows.py` fails on a
  `research/tries.md` row that does not have eleven cells.** No escape is supported (both
  parsers split a backslash-bar too), so the rule in the `tries.md` header and
  `research/README.md` is "no vertical bar inside a cell: `abs(t)` or words". Sixteen old rows
  are misshapen, not one (a wide-36 screen, panel-tdrop-1 and panel-dk-size-1 notes; none with a
  Sharpe, so N and the bar are unaffected); they stay as logged, listed by id in the test. Found
  beside it, open: the daily count of visible research tries reads fourteen panel-tdrop-1 rows
  as one key (13 low on `tries.md` alone, 0.25-0.5%, the lenient direction); the lead's call
  (key a misshapen row on its whole line) is taken in eng-ci-3 (pending merge). No parser changed, no row edited.
- wide-49 (#338): **W80 `output-variability` fails on the sign** (cardiology's loss of
  heart-rate variability, read as the macro-volatility premium: the as-known SD of twelve monthly
  changes of US industrial production, P8 vintages 1927 on, minus its own past 60-month
  mean, predicted b > 0, with the cycle as a control in the gate cell; French Mkt-RF m+2..m+13,
  NW 12, 1,011 rows 1940-2024). t -1.20, ranks 41 of 41 shifted calendars and 39 of 41 IAAFT
  surrogates (acf1 0.959). Without the cycle control t -0.44; 1940-1982 -2.63, 1983-2024 +0.96
  (noted only); the crash claim itself shows nothing (t -0.64). W51's gate reproduced from the
  re-fetched files first (t -0.416 against -0.42). Twelve of the lane's thirteen scored
  mechanisms were a tested one in other words or failed a filter. Do not redo W80 with other
  windows or horizons.
- shift-wave-1 (#339, methods, simulation): **card's verdict: the 60-month own-norm step makes
  the wave in k of the shifted family only partly, and the shifted rank alone is mis-sized on
  persistent doses; "both" keeps its size.** Null doses on W80's real rows (and the same rows
  with a 1-month outcome, and W51's 406 rows), with and without the step, 27 cell-arms x 4,000
  draws: level doses with a memory of a year or two wave as much, and a white-noise dose already
  waves on the 12-month outcome. Rank <= 2 of 41 passes 9.8-17.4% of null draws for own-normed
  persistent doses on W80's design (2.0-3.6 times nominal; 10.6-11.4% for W80's own spectrum;
  level arms up to 26.2%) and 6.7-7.5% even for white noise; "both" (with the IAAFT rank)
  1.5-3.8% in every own-norm cell. No shift set tried is sized. W80's own wave
  is ordinary in size (82nd-85th percentile). No rule, verdict or count change; proposed only: a
  wave in k is the expected look of a slow dose on an overlapping outcome, and the shifted rank
  is never rank / 41 there.
- `BAR.md` regenerated by this update in the order `research/register/README.md` states, on main
  faec799: 5,450 tries (12 new since summary-20's 5,438, wide-50's rows included: the
  register reads every pushed branch), N 1,178, N_eff 534, z 4.72 (unchanged; rows through
  2026-12-07 08:16 UTC). `moments.jsonl` and `trials.json` did not change.

## Verdicts of 2026-12-03 (late morning, #330-#336)

Six merged PRs: one gate (W79, counted under `ts-carry`'s mechanism) and five methods lanes
(all descriptive, no verdict or count change, nothing adopted). Counts after W79, checked against
`gate-null.md` on main: **127 mechanisms, 29 tested by a strategy, none passed; 78 gates, five
kill-only passes (W32, W36, W45, W53, W73), each killed by its replication; bar 0.10 / 127 =
0.00079**. W42, W52 and W67 are unused.

- tp-country-1 (#330, methods, descriptive; no gate, no count): **card's label: W78's seen
  per-country cells CH (t +4.13) and US (t +3.40) are "unusual", and so is the panel.** Own IAAFT
  P(t >= obs) 0.8% (CH) and 1.8% (US); no clean shifted calendar (linear or circular) reaches
  either t; max over the four countries under a joint shared-phase null P(max t >= 4.13) 1.9%;
  not trend drift (with a linear trend CH +4.16, US +3.13). CA (+0.60) and GB (+1.25) ordinary.
  Post hoc (not carded): with the country's own term spread as a control CH falls to +1.25 and US
  to +0.94, both ordinary under own IAAFT; the spread alone gives t +2.4 to +5.5 in all four
  countries. So the cells show the term spread's time-series predictability (`ts-carry`'s
  mechanism), not the model term premium. The cells were seen and picked as the largest of four:
  the labels only feed the queue. W78 stays failed.
- era-screen-1 (#331, methods, simulation): **card's verdict: the era-dummy screen holds, its
  threshold moves to |t| 1.0 (in-sample).** A +1.5 AR-SD synthetic dose step at break years 1960,
  1965, ..., 2005 on the five post-1950 JST world designs (50 design-years, 2,000 draws per null
  cell, no remedy; the 1980 cells reproduce era-break-1's NONE rows exactly): 18 of 50
  design-years dangerous, all on the side the era-dummy t's sign names. AUC of |era-dummy t| 0.969
  (cluster SE 0.018); the standardized step ties (0.950); raw shift (0.795) and calendar margin
  (0.859) worse. None dangerous below |t| 1.0 (0 of 25), 4 of 10 at 1.0-1.5; the post hoc 1.5
  (#320) misses 4 (|t| 1.13-1.48, two borderline) with 1 false alarm; at 1.0, 7 false alarms of
  25 flags. The threshold is picked on the same 50 design-years it is scored on, which share five
  outcome histories (the cluster SE is crude); the out-of-sample check is a follow-up. Proposed,
  **not adopted** (Open decision 7 stays open). No verdict changes.
- spread-unseen-1 (#332): **W79 `term-spread-unseen` fails on the US leg** (tp-country-1's WIDER
  follow-up: own term spread y10 - y1 on zero curves predicting the own 10-year zero excess over
  cash, m+2..m+13, OLS NW 18, on two samples this repo had not fitted, joined by a conjunction:
  both must pass). US McCulloch-Kwon 1952-01 .. 1990-01 (457 rows): t +1.70, rank 1 of 41 clean
  earlier-only shifted calendars and 7 of 41 IAAFT surrogates (gating, acf1 0.917): fail. JP
  bootstrapped MoF zeros 1986-07 .. 2024-08 (458 rows): t +3.16, ranks 1 and 1 of 41 (acf1
  0.976): passes its leg, #272 regime line FLAG (easy side). The card's conjunction decided the
  verdict (a JP-only gate would have been a kill-only pass); a leg is not a gate and licenses nothing. Not a
  panel (43 common months), so no #284 S kill. Shown, uncalibrated: two-country stack t +2.62.
  Low prior on a tradable edge. Counted under `ts-carry`'s mechanism (as W76, W78); 78 gates.
- sapower-1 (#333, methods, descriptive; no new fit): **size-adjusted power of W73's rule
  variants, from w73-power-1's cached draws** (one t margin per rule, set so at most 5% of the
  tau-0 draws pass; at margin 0 every rule reproduces w73-power-1 draw by draw). At tau 3 (S /
  IAAFT outer doses, PS / PI): of the IAAFT rank's raw 18.2 / 18.5 points, 11.2 / 18.0 are t
  alone's oversize; its equal-size cost 7.0 (bootstrap SE 2.9) / 0.5 (2.3): moderate in PS, cheap
  in PI (larger read: moderate, not firm). The S kill at equal size costs 2.0 / 0.2 against t
  alone (the card's (b) - (c) is 0 by construction; cheap: its raw 6-9 points are size correction); the shifted family 1.7 / 2.0 (cheap). The
  full rule cannot reach 5% by its t margin (the ranks alone pass 3.7 / 4.0% of tau-0 draws) and
  stays weak (36.7 / 38.0%). t + S (sized line: S 95% minus 0.38-0.53) is the best sized variant,
  +6.7 (2.2 SE) / +2.3 (1.0 SE) over the full rule. Nothing proposed or adopted; W73 stays killed
  by R73.
- si-swap-2 (#334, methods, descriptive): **card's labels: W39, W41 and W41n "unresolved" (no
  S excess to attribute); SI = S on the real outcome in all three, so SI > S holds in 1 of 6
  panel designs (W63 only): not common, no max(S, SI) kill line proposed.** outcome-swap-1's
  S / SI / iid dose x real / iid outcome swap with 2,000 draws per cell: P(|t| >= 2) for S on the
  real outcome W39 5.1%, W41 4.5%, W41n 9.2% (SI 5.1 / 5.0 / 10.8%); W39 and W41 sit at 4.5-7.2%
  in every cell. W41n's design oversizes by itself (iid dose x iid outcome 7.8%, S x iid 11.0%;
  about 31 annual periods with DK 2 lags); its SI 10.8% is on W63's side but not resolved (2 SE
  1.9 points). Tally of the six panel designs: S > SI on W38 and W50, SI > S on W63, SI = S on
  W39, W41, W41n. W39, W41 and W41n stay failed.
- era-oos-1 (#336, methods, simulation): **card's verdict: era-screen-1's frozen |era-dummy t|
  >= 1.0 screen holds out of sample, on a weak test.** 116 design-years not used to pick it
  (+0.75 and +1.0 AR-SD steps on the five post-1950 designs; +1.5 SD on the pre-1939 annual
  designs O68 / O69 at break years 1895-1930; 1,000 draws per null cell): 31 dangerous, 0 missed,
  26 false alarms of 57 flags; AUC 0.946 / 0.981 / 1.000; all 31 on the side the dummy t's sign
  names. Weak because 25 of the 31 catches are in-sample dangerous design-years with the same t
  (guaranteed by era-screen-1's result) and the other 6 sit at |t| >= 2.35; the lowest dangerous
  |t| is 1.41, so the test does not separate 1.0 from 1.25. The post hoc "calendar rank <= 12"
  refinement misses one (borderline) and saves 8 false alarms: not proposed. Proposed only,
  **not adopted** (Open decision 7 stays open). No verdict changes.
- `BAR.md` regenerated by this update in the order `research/register/README.md` states, after
  pushing this update's note row and merging main with #336: 5,438 tries (14 new since
  summary-19's 5,424, one of them summary-20's own note row), N 1,178, N_eff 534, z 4.72
  (unchanged; rows through 2026-12-03 08:42 UTC). `moments.jsonl` and
  `trials.json` did not change.

## Verdicts of 2026-12-03 (morning, #319-#329)

Ten merged PRs: three gates (R76, a confirmation test of W76 run after W76's fail, counted as
one more gate under `ts-carry`'s mechanism; W77, counted under W38's mechanism by the lead's
call; W78, under `ts-carry`'s mechanism),
six methods lanes (all descriptive, no verdict or count change, nothing adopted) and one data
lane. Counts after W78, checked against `gate-null.md` on main: **127 mechanisms, 29 tested by a
strategy, none passed; 77 gates, five kill-only passes (W32, W36, W45, W53, W73), each killed by
its replication; bar 0.10 / 127 = 0.00079**. W42, W52 and W67 are unused.

- par-carry-1 (#319): **R76 fails (t +1.25 < 2), "not confirmed" by the card's reading rule;
  curve carry as a dose is closed on the keyless zero and par panels.** W76's full five-condition
  gate (S kill included) on the par-priced countries JP, SE, DE, NO, one pricing for all, run
  after W76's fail on markets W76 did not use (W76's verdict could not flip either way): b +0.396%
  over twelve months per pp a year of relative carry, DK t +1.25, 1,616 rows 1991-2024; rank 12 of
  41 clean shifted calendars and 9 of 41 IAAFT surrogates (both gating, acf1 0.833); S null
  percentile 82.4, P(|t| >= 2) 14.1%, 95% |t| 2.69 (the four-country DK t is oversized again). b
  is half W76's (+0.75); 2008-2024 t +0.40, no controls t +0.51, carry against its own past t -0.17;
  per country JP +2.50, NO -1.34, SE -1.35. Par carry barely moves with the slope (corr -0.05;
  W76's zero carry -0.52), so "not confirmed" is partly "a different carry measure" (the record's
  caveat; both cards fixed the measure in advance). Shown, post hoc, not leads: pooled eight
  countries t +3.02 (adds W76's own rows, no S null); value dose (relative 5y-10y par slope) t
  +4.48 (W76's same cell +2.89; no S null). Counted under `ts-carry`'s mechanism; 75 gates.
- era-break-1 (#320, methods, simulation): **card's rule: 1973 "no danger"; 1980 "dangerous, DUM
  fixes with a material cost"** on size-post1950-1's five post-1950 JST world designs (synthetic
  AR(1) doses on the real outcomes; NONE reproduces #312's no-step rows exactly). A dose step at
  1980 breaks W62's design on the favoured side (B 7.0-9.2%, SQ 8.1-9.3%) and wrecks bond minus
  bill (B 20.7-30.4%, SQ 24.2-30.6%; bonds lost to bills until about 1981, era-dummy t +4.66); at
  1973 no design-year is over 7.3% (max B 5.7, SQ 6.6). The 1980 dummy brings every dangerous cell
  to B <= 3.8% and SQ <= 5.8% on both signs and lifts no cell; its power cost on no-step cells is
  material in 2 of 36 (W71's design at 2x, phi 0.90 and 0.95: +9.0 / +10.6 points B). **A dummy
  at the wrong year is worse than none** (a 1973 dummy on a 1980 step leaves W62's design at B
  8.8-16.6%; a 1980 dummy on a 1973 step breaks the other side, B up to 9.5% on W62's design and
  SQ up to 12.3% on bond minus bill). Era-dummy screen (|t| >= 1.5, a post hoc threshold) 8 of 10
  right; both misses are false alarms at 1973 on elevated designs, and its sign named the side of
  every elevated cell. Proposed, **not adopted** (Open decision 7 stays open): the dummy year from
  the dose's own dry-run step, never a list of dates. No verdict changes.
- outcome-swap-1 (#321, methods, descriptive): **card's labels: W50 "outcome-panel x
  common-timing driven, like W38"; W63 "outcome-panel driven, not common timing (weak)".**
  P(|t| >= 2) for S / SI / iid doses on the real outcome: W50 11.0 / 7.4 / 7.2%, W63 11.0 / 13.0
  / 7.3%; S doses on an iid outcome W50 7.0%, W63 9.3%; DK floor (iid dose, iid outcome) 7.8% /
  7.1% (W38 8.1%). W50's excess needs the real outcome meeting a dose with the real cross-market
  phase pattern (W38's pattern, smaller); in W63 shared timing does not matter (SI >= S),
  consistent with the dose's persistence (acf1 0.72; iid dose 7.3%), not isolated. For W63 an SI
  null would be stricter than S (95% |t| 2.62 against 2.36); nothing adopted. W50 and W63 stay
  failed.
- w73-power-1 (#322, methods, simulation): **card's labels at a planted tau = 3 (on W73's real
  SE): the full rule is "weak" (28.9% on S doses, 31.6% on IAAFT doses); the S kill costs
  "moderate" (7.5 / 6.2 points), the shifted family "cheap" (0.5), the IAAFT rank "expensive"
  (18.2 / 18.5 over the oversized t alone).** Planted lag-0 links on #317's S and IAAFT doses
  (1,000 draws, 1,000 nested S draws; tau 0 reproduces #317 to 3e-14). On these doses tau 3 is a
  mean t of about 2.4, and the rule needs t above about 3.1 (the S 95%). Once the S kill is in,
  the IAAFT rank costs about 2 points (t + S alone is sized, 2.2 / 2.9%, and passes 31.6 / 33.2%
  at tau 3). On the real B (one world) the full rule passes from tau 3.00; W73's t +3.42 was 0.42
  above that line. Costs are raw, not size-adjusted. Nothing proposed (the card drops the shifted
  family only if it is expensive). W73 stays killed by R73.
- dk-bspec-1 (#323, methods, simulation, descriptive): **by the card's rule no named dose feature
  carries the DK t's oversize for B-spectrum doses** on W73's design (10,000 draws per cell): G
  (B's periodogram, random phases) 22.6% past |2|, S 21.3%, AR(1) 8.0%; gap closure AR(2) -0.08,
  AR(24) +0.26, long memory -0.05, near-unit root -0.29 (3.8%, below nominal); B's slow half and
  fast half each carry the whole gap (+0.96, +1.02). The card's "interaction" label did not fire:
  an iid outcome gives 6.9-7.7% for every dose, a dose-independent DK floor of about 7%. Post hoc
  (not card labels): the oversize comes from where B's power sits against the outcome's sharp
  long-cycle peaks, mainly the 122-month bin (22% of B's power, at 3.2x the outcome's smoothed
  periodogram); the ratio R is 1.80 for the real B, about 0.9-1.0 for AR(1), AR(2) and long
  memory; draws with B's spectrum in expectation and random amplitudes are as oversized (21.6%).
  The S null keeps B's amplitudes and draws the phases, which is why the #284 S kill restores size.
  Proposed, **not adopted**: a descriptive R line in the dry run of common-dose panel cards. W73
  stays killed by R73.
- wide-48 (#324): **W77 `employment-turnover` fails on t and both ranks** (community ecology's
  Bray-Curtis turnover of 13 BLS supersector employment shares between m and m - 12,
  own-detrended in logs over 60 months, read as Lilien's reallocation-risk premium; French Mkt-RF
  over m+2..m+13, 849 rows 1954-2024): b +4.29% per unit of D (+2.0% per SD), NW t +1.42, rank 8
  of 41 shifted calendars and 7 of 41 phase surrogates (gating, acf1 0.939; IAAFT 7 of 41 shown).
  The dose correlates -0.63 with 12-month employment growth, and with that growth as a control
  the slope turns negative (t -0.77): the countercyclical premium, not a separate reallocation
  premium (Abraham and Katz 1986). 1954-1988 t +2.37, 1989-2024 +0.09; the level dose (t +2.18)
  and the 6-month horizon (+2.12) are looked at after the fact, not a pass. No replication
  sample. **Counted under W38's mechanism (business cycle) by the lead's call at review,
  reversible by the owner** (the card counted a new mechanism, with the option to reassign it if
  the cycle cell showed the dose to be the cycle; reversing makes 128 mechanisms, bar 0.00078);
  76 gates.
- nw-fixedb-1 (#325, methods, simulation, descriptive): **card's rule: no correction meets the
  proposal condition; nothing proposed** (single-series annual NW gate designs W62, W65, W68,
  W69, W71; annual-size-1's and size-post1950-1's draws regenerated exactly). Max size over AR
  nulls for abs t >= 2 / fixed-b / wild bootstrap / block wild bootstrap: W62 8.5 / 7.35 / 4.9 /
  5.8%, W65 8.2 / 7.0 / 5.6 / 5.7%, W71 10.9 / 9.3 / 7.7 / 5.4%, W69 50.4 / 46.8 / 37.1 / 19.4%;
  W68 conservative (t2 <= 6.0%). Fixed-b takes about 1 point off the one-year designs' small-T
  floor (W65 sized, W62 0.05 over the line) and barely touches W71's 3-year overlap or W69's slow
  outcome; the block bootstrap sizes W71 but costs material power in 20 of 26 cells; nothing sizes
  W69's bare t (its placebo rules do). In the gates' full rules a fixed-b cut moves size by <= 0.75
  and power by <= 1.9 points: the placebo ranks bind. Bearing on Open decision 8 (fixed-b for
  panels): no reason to adopt it as a gate change here; at most a displayed cut on short samples.
  W70 (a DK panel gate) out of scope. No verdict could change.
- w63-si-1 (#328, methods, descriptive): **card's labels: Q1 "SI stricter"; Q2 "unresolved"; Q3
  "SI premium tied to the real path; no design rule": no SI kill line proposed.** On W63's design
  with 5,000 draws (the first 1,000 reproduce #305 and #321 exactly): on the fresh draws SI 12.22%
  past |2| against S 10.42% (+1.80 points, 2 SE 1.42); 95% |t| on all draws 2.56 against 2.36. An
  AR(1)-matched synthetic outcome changes nothing (S 9.1 / SI 9.3%); a spectral outcome (each
  market's own periodogram) lifts S to 12.0% but SI only to 10.6% (SI below S, the reverse of the
  real outcome); the iid dose stays at 6.1-7.0% in every column. Post hoc, no synthetic outcome
  with the real linear auto- or cross-spectrum gives SI near 12.4% (shared-phase outcome: SI 9.1 >
  S 8.0%, both under the line), so SI's extra strictness comes from the one real path (episodes,
  fat tails or volatility bursts; not isolated). The S kill rule stays as is. W63 stays failed
  (true t -0.70).
- tp-rt-gate-1 (#329): **W78 `tp-realtime-return` fails on sign, t, both ranks and the S kill**
  (tp-realtime-1's R4 applied as the card's own choice: the real-time ACM TP10, expanding fits of
  at least 120 months, relative across CA, CH, GB and the US, as a predictor of W66's relative
  publisher A 10-year excess over the 3-month rate over m+3..m+14; 1,351 rows 1995-2024): b -0.167% per
  pp, DK t -0.35, rank 26 of 41 shifted calendars and 27 of 41 IAAFT surrogates (both gating, acf1
  0.883); S null percentile 40.9, P(|t| >= 2) 24.4%, 95% |t| 3.34. The full-span TP dose (shown,
  look-ahead in its level) gives t +2.57, just under its own S null's 95% |t| 2.58, so it would
  have failed too; the second time a real-time re-estimation turned an ACM-TP cell around on this
  panel (W74's cell 7). 1995-2007 t -3.29 (wrong sign); per-country single-series t's (CH +4.13,
  US +3.40) are uncalibrated. No replication sample. Counted under `ts-carry`'s mechanism (the
  card's call, agreed at review); 77 gates.
- zc-widen-1 (#326, data only, no hypothesis tested): **more keyless zero curves.** JP zeros
  bootstrapped from MoF's constant-maturity yields (2y and 5y from 1974-09, 10y from 1986-07; par
  rebuilt from the zeros matches to 2e-14 pp), US Treasury TNC month-end spot rates from 1976 (vs
  GSW level corr 0.9996-1.0000, but the duration-neutral 10y-5y trade correlates only 0.86 between
  the two fits), US McCulloch-Kwon 1946-12 to 1991-02 (callable bonds treated as non-callable
  before 1985-08) and Israel 2008- (monthly averages: levels and slopes, not returns). The
  uniformly zero-priced panel grows from four to five countries (JP for 10y legs from 1986-07);
  a pre-1986 zero panel for 2y-5y trades has three (US, GB, JP). In JP the pricing basis moves
  the 10y-5y trade's mean by about 0.5 pp a year (zero -0.33%, par +0.14%). Not added: the ECB AAA
  curve and Norges Bank's zero set, whose robots.txt disallows Anthropic/Claude agents (files
  fetched before that was read were deleted unused); this led to Open decision 10 in
  `next-steps.md` (the ECB loaders in eu1/eu8 and zc-curve-1's Norges Bank cache wait for the
  owner). No count change.
- `BAR.md` regenerated by this update in the order `research/register/README.md` states, after
  merging main with #328: 5,424 tries (28 new since summary-18's 5,396, one of them summary-19's
  own note row, which quotes 5,415, the count before itself; the register also reads rows pushed
  by lanes still in flight; none of the 28 are such rows this time), N 1,178, N_eff 534, z 4.72 (unchanged; rows through 2026-12-03 08:10
  UTC). `moments.jsonl` and `trials.json` did not change.

## Verdicts of 2026-12-03 (night, #307-#317)

Eleven merged PRs: six methods lanes (all descriptive, no verdict or count change, nothing
adopted) and five gates (W72-W76; W73 a kill-only pass killed by R73). Counts after W76, checked
against `gate-null.md` on main: **127 mechanisms, 29 tested by a strategy, none passed; 74 gates,
five kill-only passes (W32, W36, W45, W53, W73), each killed by its replication; bar 0.10 / 127 =
0.00079**. W42, W52 and W67 are unused.

- era-fix-1 (#307, methods, simulation): **card's reading rule: "fixes size with a material
  cost: proposed only for gates whose dry run shows the 1914 FLAG on the easy side"; DUM
  preferred.** On annual-size-1's AR cells with its own seeds (synthetic doses only, so no cell-R
  leak), a 1914 dose-year dummy (DUM) or within-era demeaning (DEM) in every fit brings "both" on
  W69's design with the aligned step from 9.7-12.8% to 1.8-3.4% (DUM) / 1.8-3.9% (DEM) on the
  favoured sign, the acf rule from 11.2-19.3% to 3.4-4.0% (DUM) / 3.3-4.2% (DEM); no other cell lifted over the line for
  "both" or the acf rule. Material power cost in 5 of 24 cells (W68's design with the step at 2x,
  +9.6 to +12.9 points; phi 0.70 no step 1x, +6.2); gains of 21-26 points on W69's design without
  a step. The remedies do not fix the slow outcome (|t| >= 2 still 20-44%, the forward calendar
  still oversized at phi >= 0.9): only IAAFT keeps size there. Post hoc: false passes needed a
  large outcome era shift (W69 1.27 SD; W68's 0.38 SD gave none). Proposed, **not adopted**: the
  dummy in every fit for pre-1939 JST world gates with the easy-side FLAG.
- w38-anatomy-2 (#308, descriptive): **card's label (g3) "outcome-panel driven, not the war rows
  alone"; (j3a) card's read "ordinary" (86.7th percentile).** W38's S doses on an iid outcome
  reject 9.0% at |t| >= 2 (every dose family 8.1-9.2%: the 30-year, 2-lag DK floor); on the real
  outcome S 18.8%, independent phases per market 10.1%, an iid dose 8.9%; without the
  war-adjacent outcome years (1920, 1921, 1947) still 16.5%, at the 31st percentile of
  pseudo-episode drops; the dose's heavy tails play no part (normal-score dose 18.7%). The
  excess needs the real outcome's year order meeting a common-timing dose. The true fit puts
  58.0% of b on 1920-1921, at the 86.7th percentile of lomo-null-1's 60 matched null fits. Post
  hoc (not carded): 90.4th against 197 matched S draws, past the card's 90 line (would read
  "unusual"; no label rests on it). A review fix made the iid-dose column reproducible (labels
  unaffected). W38 stays failed.
- affine-tp-1 (#309): **W74 `inflation-uncertainty-tp-level` fails on t, both ranks and the
  S-null condition** (Wright 2011's level claim: an ACM term premium fitted per country on the
  CA/CH/GB/US zero curves, honesty checks H1-H4 hold, US TP10 against the published ACM corr
  0.972; outcome own-detrended relative TP10 at m+2 on W66's dose, 1,636 rows 1991-2025): b
  +0.352 pp per unit of D, DK t +0.54, rank 21 of 41 clean shifts and 18 of 41 IAAFT (gating), S
  percentile 64.1 with 95% |t| 3.20 (the DK t is badly oversized on this level outcome: 22% of S
  draws past |2|). Wright's literal level-on-level cell t -1.77; real-time parameters (cell 7) t
  -2.53. No replication sample. Counted under W24's mechanism.
- size-post1950-1 (#312, methods, simulation): **card's label: the post-war rules "keep their
  size" on W62, W65 and W71's designs without a step** (acf rule <= 3.8 / 3.6 / 4.3%); annual-
  size-1's split holds after 1950 in degree, card's literal label **"partly"** (bond-minus-bill on
  W71's rows |t| >= 2 in 24-43% at phi >= 0.8; the earlier-dose calendar alone 7.8-9.9% at phi
  0.90-0.95; "both" <= 4.4%). A 1984 dose step breaks the rules on the card-favoured side in
  three designs (O62 acf rule 7.8-9.0%, "both" up to 8.9%; equity minus bond "both" 9.7-11.8%;
  bond minus bill up to 12.7%) and on the card's other side in O65 (E 6.9-8.3%): the card's
  screen (sign of the raw outcome shift) misnamed O65. Post hoc: the era-dummy t in each gate's
  own regression names the broken side in all five designs; W71's half-sample pattern is
  ordinary (14.7-20.3% of nulls with a full t of 1-2). Power against W65's own slope is 14-20%
  ("both"). Proposed, not adopted: an era-dummy dry-run line; IAAFT gating at every acf on slow
  outcomes.
- wide-44 (#310): **W72 `storage-premium` fails** (US crude stocks ex SPR against their
  same-month five-year norm as a theory-of-storage dose; WTI futures excess return over m+2..m+4,
  EIA contracts 1 and 2; 333 months 1996-2023): b -4.19% per unit, t -0.28 (predicted < 0), rank
  25 of 41 shifted and 13 of 41 phase surrogates (gating, acf1 0.96); both era lines flagged the
  easy side and the shifted null leaned toward the predicted sign (median -0.71). R72 (natural
  gas) not run. Review fixes: basis cell t -0.56 (first published +0.07 from a one-month-early
  basis); the card's common-last-day month ends give t -0.35. **Counted under W22's mechanism
  (`hedging-pressure`) by the lead's call at review, reversible by the owner**; the card had
  argued a new mechanism.
- wide-45 (#311): **W73 `contraction-prevalence-monthly` passes kill-only (t +3.42, ranks 1/41
  and 1/41, above the S null's 95% |t|) and is killed by its replication R73 (t +0.97, rank 11 of
  41).** Dose: the share of 17 publisher A economies with a higher harmonised unemployment rate than a
  year earlier (P8 vintages from 2013-06, the 2013 vintage with a fixed four-month lag
  before); outcome each of 21 French markets' USD excess over m+1..m+12, 9,691 rows 1984-2024:
  b +21.1% per unit (+5.66% per SD), S percentile 99.0, 95% |t| 2.93, S 20.9% past |2|; shifted
  null median +1.46. R73 (1971-1983, up to ten economies, US outcome, 145 rows): b +18.0, t +0.97. The
  gate re-measured years W71's shown cell had already seen (1984-2016, t +3.53), and the first
  half is t +1.53. Counted under W38's mechanism; the fifth kill-only pass, the fifth killed by
  replication.
- wide-46 (#314): **W75 `rule-intensity` fails on the sign** (year-on-year growth of three months
  of Federal Register final rules as a regulatory-risk premium on French Mkt-RF over m+2..m+4;
  249 months 2004-2025): b -1.16% per unit, t -0.26 (predicted > 0), rank 30 of 41 shifted
  (gating; IAAFT 31 of 41 shown, acf1 0.72). No shown cell reaches |t| 1.2; the slow cells' lean
  (12-month horizon t +1.13) is post hoc with no null. No replication sample. **Counted under
  W27's mechanism (policy-risk premium) by the lead's call at review, reversible by the owner**,
  by the same standard as W72; the card had argued a new mechanism.
- dk-smallt-1 (#313, methods, descriptive): **by the card's rule the S-null kill condition is
  still needed on top of any small-T correction: yes for W38, W39 and W53; no correction meets
  the card's proposal condition.** For an iid dose on an iid outcome the short panel's floor is a
  small-T problem: |t| >= 2 rejects 8.4 / 6.0 / 5.9% (W38 / W39 / W53), fixed-b critical values
  (`forward._ref`, 2.243 / 2.050 / 2.059) 5.8 / 5.4 / 5.1%, a wild bootstrap by period 5.2 / 5.5 /
  5.4%, T - 1 df 8.0 / 6.2 / 6.5%. No correction fixes a slow common-timing dose meeting a
  persistent or real outcome (W38 real best 11.4%; W53 about 30%, about 20% on draws not partly
  aligned with the real dose, a post hoc finding of review); the nested S kill alone keeps size in
  8 of 9 cells. The lane's own suggestion, **outside the card's rule and not adopted**: judge the
  t condition of new panel gates against the fixed-b critical value instead of 2, beside the S
  kill.
- tp-realtime-1 (#315, methods, descriptive): **card's R1 "different series" in all four
  countries; R2 "VAR / price-of-risk drift" in all four; R3 "start-sensitive" in all four (the US
  only just).** Real-time (expanding, >= 120 months) ACM TP10 sits 1.5-3.4 pp below full-span in
  the 1990s and 0.5-0.9 pp above in the 2010s (CH stays below); whole-span level correlations
  0.15-0.61, 12-month changes 0.59-0.91; a rolling 120-month window explodes in CA and GB. The
  shown P / Q / S split is post hoc in form (the card's split blew up in run 1): the drift is the
  P dynamics in CH, GB and the US; in CA P, Q and the basis offset. US real-time against the
  published ACM 0.71 (full-span 0.96). Consistent with W74's cell 7 sign flip. R4, a
  recommendation **not adopted**: any future gate on a model TP takes real-time parameters as
  its gate cell, full-span shown beside. W74 stays failed.
- wide-47 (#316): **W76 `curve-carry` fails on #284's S-null condition alone** (relative carry of
  the duration-neutral 5y-10y zero-curve trade, one pricing convention for all of CA, CH, GB and
  the US; outcome the relative trade return over m+2..m+13, 1,614 rows 1991-2024): b +0.749% per
  pp of carry, DK t +2.67, rank 1 of 41 clean shifts and 1 of 41 IAAFT (both gating), but S
  percentile 96.1 with 95% |t| 2.99 (18.7% of S draws past |2|): the first verdict decided by the
  #284 kill condition alone (this summary's reading of `gate-null.md`'s rows). The reviewer's checks (not carded): other S seeds 2.78-2.88, trimmed
  S doses 3.10 / 2.97, all above 2.67. Without controls t +1.00; 1991-2007 t +2.23, after 2008
  +0.76; Fama-MacBeth +0.74. R76 (par JP, SE, DE, NO) not run. Counted under `ts-carry`'s
  mechanism; 74 gates.
- common-dose-size-1 (#317, methods, simulation, descriptive): **card's label: W73's full rule
  "keeps its size" on its own design**: nested false passes 1.6% (S), 2.1% (IAAFT), 2.0 / 1.9%
  (AR(1) with B's lag-1 / lag-12 acf), leak-free 1.3-2.0%, below the nominal 5%. Components: the
  DK t alone is oversized for doses with B's spectrum (one-sided 9.8-11.8%) but not for AR(1)
  doses (4.3-5.2%); the shifted family alone passes 17-25% for every slow common dose; "t +
  IAAFT" is sized. W73's shifted lean (+1.46) is ordinary under nulls with B's spectrum (9.0-11.4%
  lean as far) and unusual under AR(1) nulls (2.3-4.3%). No power cells. Proposed, not adopted:
  nothing beyond keeping the S kill mandatory for common doses (already the #284 convention).
  W73 stays killed by R73.
- `BAR.md` regenerated by this update in the order `research/register/README.md` states, after
  merging main with #317: 5,396 tries (28 new since summary-17, one of them summary-18's own
  note row, which quotes 5,395, the count before itself), N 1,178, N_eff 534, z 4.72 (unchanged; rows through 2026-12-03 04:15 UTC). `moments.jsonl` and `trials.json` did not
  change.

## Verdicts of 2026-12-02 (late evening, #284, #292-#305)

#291 (W66) and #294 (wide-40) are in the evening section above (summary-16).

- acf-rule-1 (#292, methods, descriptive): **lag-1 acf misses jittery persistence (only W63
  among the six gates whose surrogate family stayed out), but on synthetic doses that does not
  cost the rule its size; no rule change.** Of W40, W41, W18, W58, W62 and W63 only W63 is
  "persistent beneath jitter" (rho1 0.694, rho2/rho1 0.910, phi_12 0.890); all six failed on sign
  or t, and none would change under "both". On W63's own rotation design (clean rerun) shifted
  only gives 9.0% false passes, 5.5% with the IAAFT family also gating (power cost 2.8-4.8
  points); the oversize comes from the panel t (DK t past 2 in 9.0% of rotations). On synthetic
  jittery doses on W60's bond rows lag-1 acf flags under 2% and phi_12 >= 0.8 flags 98-99.7%,
  but shifted-only size is 4.3-5.7% (line 7.3%), so by the card the hypothesis fails. Proposed,
  not adopted: dry runs print rho2/rho1 and phi_L beside the 0.8 test. The first part-2a run had
  a placebo leak (40 draws at the real alignment); no real-aligned t was read, and the clean
  rerun replaces it in every number.
- panel-tdrop-1 (#293, descriptive): **no 1-, 2- or 3-market drop halves W53's in-sample true t
  (weakest triple -1.68; no null; W53 stays dead by R53); 11 of the other 13 panel t's are
  halved by some single or pair drop.** W56 and W57 are not halved by any single or pair drop
  (triples 3.1% / 0.5%). Among the middle t's only W54 is halved by one market (Ireland alone
  -0.52, FWL 67%); Sweden is in all 8 of W38's halving pairs (alone -0.97 against the line
  -0.94, FWL 51%), New Zealand in 6 of W55's 7; W41 needs Japan and New Zealand together. Five
  of the six weak t's (|t| < 1) are halved by one drop, where "rests on few markets" says little.
  The true slopes rest much less than the placebo bands on the bands' carriers (W55: Hong Kong
  96% of the band, -20% of the true b; W53: Ireland 54% against 21%), except Ireland in W54.
  W66, run post hoc with the same code, rests on Germany plus one other market.
- wide-41 (#295): **W68 `credit-boom-breadth` fails** (the share of 12 JST countries whose
  one-sided HP credit-to-GDP gap is in the top tercile of its own past, used from mid t+1; world
  equity minus government bonds over t+2..t+4; kill-only gate on dose years 1889-1909 and
  1919-1934, 37 rows, when neither the dose nor its meaning was public, which sidesteps
  survey-8's F1 dispute): b -0.102 log points a year per unit (-2.25% a year per SD), NW t -1.16
  on the predicted sign, rank 10 of 41 outcome-forward earlier-dose calendars (gating; IAAFT 7
  of 41 shown, acf1 0.69); R68 not run. Without the outcome windows that touch 1929-1932, t
  +2.30 (a carded shown cell, not gating). Counted under W51's mechanism; 65 gates. W67 is
  unused (wide-40 ran no gate).
- w66-capital-1 (#296, descriptive): **by the card's rule (literal), W66's capital part is not
  one episode**: 2021-2023 returns give 42% of b_K (under half); for W63 they give 158%, but
  without 2021-2023 its b_K turns to +1.10, a sign flip the rule did not foresee; family not
  common. Post hoc (beyond the rule): partly 2021-2023 short-rate repricing, not mostly; no
  premium on either side. W66's b_K -6.04 = 3-month-rate part -3.25 (t -0.68) + spread part
  -2.79 (t -0.71); Switzerland, a low-dose country in 2020-2025, carries 43% of b_K; W63's small
  negative is all 2021-2023. No verdict or count change.
- commod-flip-1 (#297, descriptive, seen data): **none of the carded mechanisms explains why the
  re-entry phase gap flips on commodities (COM8) and commodity currencies (CCY4).** The flip is
  in the mean return, not the vol, and survives within frequency (post hoc: COM8 against 14
  monthly series t -2.93; CCY4 against 4 daily FX series t -2.57). Re-entries after big run-ups
  from the trough and jump-like re-entries pay more, which points the other way; FX carry is about a quarter of
  CCY4's gap. Book side (T7): by the card's rule COM8 reads "own-vol timing" and CCY4's "less
  own-vol" is not supported; compared with REST21, COM8's loss sits in the re-entry-specific
  part (Q_RND gap -0.073, t -2.00; COM8's own Q_RND -0.023 against REST21 +0.050), which leans
  on PPI natural gas (without it -0.047, t -1.67; post hoc); CCY4's gain is extra share plus a
  cheaper override, not re-entry timing. T8 reads "mixed" for both groups under
  the card's joint rule (the code had printed "supports" for COM8; a correction row is
  appended). Re-entries cluster in time (60-63% within 45 days of another member's), so the t
  values overstate. No verdict change.
- panel-dk-size-1 (#284, methods): **the panel gates' DK t is oversized, and under a null
  resampled from the gate's own dose the full rule passes falsely about 10% of the time for W53
  and W56.** Under shared-phase surrogates (S: each market's values and autocorrelation kept,
  the timing changed for all markets together; 1,000 draws) |t| >= 2 in 33.0 / 18.6 / 16.9 /
  35.3 / 6.4 / 22.7% (W53 / W54 / W55 / W56 / W57 / W59; null 95% |t| 3.47 / 2.87 / 2.70 / 3.62
  / 2.16 / 3.08), and "both" passes falsely on the predicted side in 10.9% (W53) and 10.3% (W56)
  against the card line 5.9%, 1.7-6.0% for the others. Calendar-year permutation and independent
  timing per market keep "both" at 1.2-4.4%: the excess comes from slow doses that keep their
  real cross-market timing meeting the outcome panel's shared episodes. No feedback (Stambaugh)
  bias of note (the card's bias rule fired on its first clause; traced post hoc to the
  real-start conditioning, not feedback). This qualifies gate-null-5 (#259): its 2.9-3.6% holds for synthetic in-phase
  AR(2) doses, not for W53's own dose. W53 (killed by R53) sits at the 8.3rd percentile of its S
  null and would fail a calibrated threshold (|t| 2.71 against 3.47). No verdict changes.
  **Lead decision after review** (`docs/DECISIONS.md`, reversible by the owner): for panel
  gates whose cards are committed after #284 merged, the card shows the true t's percentile in
  an S null of the gate's own dose beside the DK t (descriptive), and the true |t| must also
  exceed that null's 95% |t| quantile on the predicted side. **Kill-only**: it can only remove
  passes, never add one; past gates are not re-scored; its power is not measured. S surrogates
  in place of the per-market IAAFT family as a gating family stay open, untested.
- chf-drop-1 (#299, descriptive): **the inflation family's lean is not Switzerland's.**
  Leave-one-country-out under the card's half-way rule: W63 (t -0.70) reads "another country
  carries it (JP)" (without Japan t -0.15); W66 (t -1.59) reads "no single country carries it"
  (without Switzerland -1.43, S percentile 7.0 -> 11.9; without Canada it strengthens to
  -2.58). Switzerland's FWL share of W66's b_y is 38%, but its rows are steeper
  than the rest, so the remaining slope keeps its sign and about its t. W63 and W66 stay dead.
- lomo-null-1 (#298, descriptive): **"the true t rests on one or two markets" is what matched
  null fits look like in 6 of 7 gates; W38 (Sweden) is "more concentrated" by the card's rule,
  just** (pair-halving share at the 91st percentile: 54 of 60 null fits below, 1 tie, so one
  more null fit at or above would make it "ordinary"; post hoc, narrower windows give the 79th /
  86th). For the middle t's, matched null fits rest on <= 2 markets 93% (W54), 95% (W55) and 97%
  (W66) of the time; W54's Ireland share of b (67%) is at the 72nd percentile. For W56 and W57
  (true share 0, the floor) the tie convention sets the label: the carded half-tie rule gives
  the 12.5th percentile, "ordinary". No verdict change.
- wide-42 (#300): **W69 `debt-breadth` fails on the IAAFT rank** (the share of 16 JST countries
  whose public debt to GDP is in the top tercile of its own past, used from mid t+1, as a supply /
  sovereign-risk premium dose for the world government-bond-minus-bill return over t+2..t+4;
  kill-only gate on dose years 1880-1909 and 1919-1934, 46 rows): b +0.101 log points a year per
  unit (+1.82% a year per SD), NW t +5.87 on the predicted sign, rank 1 of 41 outcome-forward
  earlier-dose calendars but 3 of 41 IAAFT surrogates (both gating, acf1 0.89; ranks <= 2
  needed); R69 not run. The IAAFT null is very wide (SD 3.95, 62% of surrogates past |2|): with
  a dose this persistent the NW t says little and the surrogate rank decides (about p 0.07,
  resolved only to 1/41); the forward calendars echo or mirror the real pairing, so their rank 1
  says little too. The shown cells are all positive (interwar +0.30). The term-spread cells
  (corr of the dose with the term spread +0.62; slope with the spread t +3.75) pair two
  persistent series on the same rows, so on this null they show neither the channel nor
  information beyond the price. A new mechanism. Counts after W68 and W69: **127 / 29 / 66, four
  kill-only passes, each killed by replication; bar 0.10 / 127 = 0.00079** (`gate-null.md`).
  W42, W52 and W67 are unused.
- w38-sweden-1 (#301, descriptive): **Sweden's weight in W38 is joint (its dose and its returns
  together), from co-movement, and sits mostly in two years (outcomes 1920-1921); the card's
  data rule reads "data quirk"** (Sweden's 1919 consumption-cycle jump falls in a top-3 dose
  year). Replacing Sweden's dose or its returns by its own surrogates puts its contribution
  below half its true value in 87.0% / 95.5% of draws (line 75%): neither series alone carries
  the weight. Co-movement is 78% of it; outcomes 1921 and 1920 give 36% and 25% of Sweden's part.
  Post hoc (not carded): the same 1919 rebound shows in NOR, DNK, DEU, GBR and NLD, so it looks
  like a shared post-WWI episode (a source quirk shared by the Nordic series is not ruled out);
  outcome years 1920-1921 carry 58% of W38's b across all countries, and without them t -0.89.
  W38 stays failed.
- annual-size-1 (#302, methods, simulation, descriptive): **on the pre-1939 JST world gate
  designs whether the NW t means anything depends on the outcome more than on the dose.** With
  synthetic AR(1) doses (phi 0.70-0.95) on the real outcomes, W68's equity-minus-bond design is
  conservative under every rule (t at most 3.1%, the IAAFT rule at most 2.8%, the forward,
  "both" and status-quo rules at most 1.2%); on W69's slow
  bond-minus-bill design |t| >= 2 in 28-50% of nulls (a spurious-regression design where the t
  is no evidence), the outcome-forward calendar alone is oversized (7.1-11.0%), IAAFT keeps its
  size (3.8-5.0%, "both" 3.1-4.0%), and the status-quo acf rule is over the line in one
  borderline cell (8.2%, phi 0.70, where the forward family gates alone). An era step lined up
  with the outcome's own 1914 shift breaks every rule on W69's design ("both" 9.7-12.8% on the
  favoured sign). Power against a W68-sized effect: "both" 24-41% (no step). Cell R (IAAFT
  copies of the real W69 dose) partly re-fits the real alignment, a disclosed leak found at
  review: its rates are an upper reading and the AR rows are the clean ones. No verdict changes
  (W68 and W69 stay dead; R68 and R69 not run); nothing adopted. Proposed for the lead: let the
  IAAFT family gate at every acf on these designs, and read the dry run's 1914 flag as a size
  warning (follow-ups in `next-steps.md` 16(l)).
- wide-43 (#304): **W71 `contraction-prevalence` fails** (wide-35's K4: the share of 16 JST
  economies whose unemployment rate rose from t-1 to t, used from mid t+1, as a world bad-times
  dose for the countercyclical premium; world equity over bills over t+2..t+4; 66 annual rows,
  dose years 1951-2016, a post-war gate because pre-1913 unemployment covers at most 8-9
  countries): b +0.106 log points a year per unit (+2.83% a year per SD), NW t +1.58 on the
  predicted sign, rank 4 of 41 earlier-dose calendars (gating) and 4 of 41 IAAFT surrogates
  (shown, acf1 0.38); R71 not run. The shifted null is centred and ordinary (SD 1.07). Shown
  cell 8 (not gating, about three recessions, not a lead): dose years 1984-2016 t +3.53,
  1951-1983 -0.96. Counted under W38's mechanism (a third dose after W38 and W59); 67 gates.
- zc-curve-1 (#303): **keyless government curves cached for W66's panel, and W70
  `inflation-uncertainty-curve` fails on the wrong side** (W66's dose against a duration-neutral
  5y-10y curve trade, long 10y and short h x 5y, relative to the other countries; 2,471
  country-months 1991-2024): b -2.53% per unit of D, DK t -2.49 against a predicted b > 0, ranks
  41 of 41 earlier-dose calendars and 40 of 41 IAAFT surrogates (both gating); #284's extra
  kill condition fails too (S null percentile 1.5, 95% |t| 2.03; #284 merged six minutes before
  the card, which missed it). The wrong-sign t is post hoc and fragile (1991-2007 t -0.01;
  Switzerland and Germany carry it) and largely comes from mixing zero-curve (roll-down) and par
  (no roll-down) pricing (reviewer's post hoc check: all seven priced as par t -0.24). No
  replication sample exists (curves start 1985-88). Counted under W24's mechanism (after W66).
  Counts after W70 and W71: **127 / 29 / 68, four kill-only passes, each killed by replication;
  bar 0.10 / 127 = 0.00079** (`gate-null.md`). W42, W52 and W67 are unused.
- panel-snull-2 (#305, methods, descriptive): **by the card's dose-side rule five of six older
  panel gates keep their size under the shared-phase (S) null of their own doses; W38's 7.1%
  (an upper bound, three conditions left out) is over the line (5.9%), 4.6% post hoc with its
  full rule.** The DK t is oversized for W38 (18.8% of S draws past |2|, at the "badly" line)
  and just for W50 and W63 (11.0% each, one SE over the 10% line), near nominal for W39, W41
  and W41n (5.0-8.9%); the excess is far smaller than for #284's slow BIS doses, except W38. No
  leak (excluding partly aligned draws moves the rates by at most 0.4 points). The six gates
  were carded before #284, so **none is re-scored**; none passed, so the kill-only condition
  could not have changed them.
- `BAR.md` regenerated by this update in the order `research/register/README.md` states:
  5,368 tries (54 new since summary-16, 53 of them distinct; one duplicate, see below), N 1,178, N_eff 534, z 4.72 (rows through 2026-12-02
  23:21 UTC; summary-17, after merging main with #303-#305; the register reads open
  branches too). One panel-dk-size-1 note row contains `|t|`, whose bars split the markdown
  table, so the register reads its kind as "t"; it has no Sharpe, so N and the bar are
  unaffected. W70's screen row is in the register twice: once with the lane's corrected time
  (23:03) and once with an earlier 23:20 time typo that summary-17's first pass had already
  pushed in `tries.jsonl`; the register only grows, so the stale id stays (one extra screen
  row, no Sharpe; N and the bar unaffected).

## Verdicts of 2026-12-02 (evening, #269-#294)

- calm-drag-2 (#269, open at summary-15, merged 17:41 UTC): **the fast cap's calm drag is a
  return-per-risk cost, not a forecasting error; the carded trend-gated cap is dead (G1).** On
  23 non-US stock markets the sleeve's next 1, 3 and 6 months after a fast-volatility spike
  (`ewma10 / sigma52 >= 1.5`) are not worse than after other days (calm days +0.44%, +0.53%,
  -0.15%; no cell lower by more than one SE), and in weak trends better (3 months +1.73%, SE
  0.64). Realised vol after calm spikes is 1.73-1.80 times sigma52 (post hoc), so the cut gives
  up return at the normal rate. `gc-ewma10` (fast cap only when a spike meets a weak trend):
  D -0.004 (SE 0.015, -0.29 SE against +1.28 needed), 13 of 23 ahead; with an expanding k the
  same tie. Card written before kfair-1's convention (rule C, an old record).
- ownvol-invested-1 (#271): **own-vol sized by the sigma of the last 52 invested weeks is dead
  on all three kill rules, under both k rules** (rule X: pooled-41 -0.010, SE 0.016; US
  1930-1993 -0.092, SE 0.031; crash loss per unit share 1.14 times the twin's). sigma52's
  flat-week zeros are not a defect: they raise the share for about six months after a re-entry,
  months that paid about twice the sleeve's usual return per unit of risk (post hoc; the six
  the reverse, four re-entries).
- reentry-lean-1 (#276): **the re-entry phase replicates descriptively, the lean book is not
  separated from a rebound.** On 25 independent series (four pre-1927 stock markets plus
  pooled-2's 21 bonds and currencies) the sleeve's Sharpe in the half year after a re-entry is
  0.62 against 0.34 on its other invested time (gap +0.28, SE 0.14, z 1.99; 17 of 25); stocks
  alone 2 of 4. The full-slot lean book beats its rule-X twin by +0.023 (z 2.18) and passes its
  kill rules as carded, but holds more (share 0.74 against 0.68): against a share-matched twin
  +0.015 (z 1.42, post hoc). Commodities run the other way (book -0.075, z -3.05, 1 of 8).
- reentry-placebo-1 (#279): **the re-entry lean is dead by its card's kill rule.** Against twins
  share-matched by design, the lean at re-entries gains +0.015 (z 1.41), at depth-matched
  invested dates without a re-entry +0.005 (Q_DEP +0.009, SE 0.020, z 0.47, 14 of 25), at random
  invested dates -0.031 (z -2.73). Nothing specific to re-entries is shown; a full-slot override
  at random times costs Sharpe against a book of the same mean share. The depth match is poor
  by the card's own test (placebo windows start at depth -1.60 against the re-entries' -2.15).
- wide-34 (#274): **W59 `income-growth` fails** (one-year real disposable-income growth from the
  Dallas Fed IHPD releases as known, 18 markets, relative USD returns over twelve months): b
  -0.056% per pp, DK t -0.23, ranks 23 of 41 shifted calendars and 14 of 41 IAAFT surrogates;
  the smoothing-safe dose with one more year of lag t -0.38; R59 not run. Counted under W38's
  mechanism. The dealer repo strain meter (queue 15(b)) scored 2 (5 needed) and was not gated.
- wide-35 (#275): **W60 `inflation-memory` and W61 `claims-slowing` fail** (a cross-field survey;
  every price-based version of the suggested directions was already done or filtered). W60 (the
  DFA long-memory exponent of US CPI inflation against its past five years, the 10-year
  Treasury's excess return over twelve months, 1991-2024): b -4.48% per unit, t -0.62 against a
  predicted b > 0, ranks 15 and 31 of 41; without 2020-2023 the slope is near zero (t -0.22). W61 (the lag-1
  autocorrelation of detrended weekly initial claims, critical slowing down read as a premium,
  US market excess over twelve months): t +0.69 on the predicted sign, ranks 16 and 6 of 41;
  it used today's revised `ETA 539 initial claims SA` vintage (not as-known; the gate fails, so it cannot have made a
  pass), and the as-known `ETA 539 initial claims NSA` check flips the sign (t -1.05). Two new mechanisms.
- wide-36 (#278): **W62 `cycle-sync` fails** (Kuramoto synchronisation of 17 countries' JST
  real GDP cycles, causal phases, GDP of year t used for the world equity excess over bills of
  year t+2, dose years 1950-2018): b -0.016 per unit, NW t -0.21 against a predicted b > 0, ranks
  26 and 20 of 41; R62 not run. A new mechanism.
- infl-memory-xc-1 (#281): **W63, W60's dose across countries, fails** (seven countries' bonds
  over local bills, relative to the others, US left out; 1991-2024): b -1.97% per unit, DK t
  -0.70, ranks 24 and 29 of 41; R63 not run. Counted under W60's mechanism.
- wide-37 (#282): **W64 `country-reversal` fails out of sample** (the 3-5-year reversal of
  country equity markets on JST 1880-1977, four-year relative log return): b -0.014, DK t
  -0.54 at the 59th percentile of a calendar-year permutation null; tercile book Sharpe -0.10
  (z -0.95). A carded shown cell that skips the last year (s-5..s-2) gives t -2.80 and book
  Sharpe +0.19 (z +1.67); its own permutation null and the lead reading are post hoc and it
  needs a third sample. A new mechanism.
- wide-38 (#286): **W65 `fincycle-sync` fails** (Kuramoto synchronisation of 12 countries' JST
  credit-to-GDP cycles, world equity minus bonds of year t+2, dose years 1952-2017): b +0.117, NW
  t +1.13 on the predicted sign, ranks 5 and 7 of 41; R65 not run. Counted under W62's
  mechanism. The smoothing screen flags 8 of 12 credit-to-GDP series after 1985.
- wide-39 (#291): **W66 fails on the wrong side** (inflation uncertainty, the log residual SD
  of an AR(4) on each country's monthly inflation over 120 months against its past five years,
  relative to the panel, on W63's seven-country bond panel and outcome): b -6.24% per unit, DK t
  -1.59 against a predicted b > 0, ranks 40 and 36 of 41; R66 not run. Counted under W24's
  mechanism (`inflation-disagreement`). Counts after W59-W66: **126 / 29 / 64, four kill-only
  passes, each killed by replication; bar 0.10 / 126 = 0.0008** (`gate-null.md`).
- wide-40 (#294, no gate): **Wright's (2011) level claim has no honest fresh tradable test on
  this panel** (10-year and 3-month data only; a duration-neutral 10-year-against-3-month trade
  needs a short-end rate the cache lacks). Descriptively the raw relative spread shows no level
  relation beyond chance (t -0.57 / -1.34), and W66's slope is 97% capital (relative yield
  changes), itself not distinguishable from zero. Counts unchanged.
- dfa-grid-1 (#288, methods): **the rolling DFA dose of W60 and W63 is dominated by box-grid
  jitter**: averaging over box offsets removes 82-91% of its month-to-month movement (panel
  lag-1 acf 0.694 -> 0.990). With a planted link of R^2 1% the gate rule passes more often with
  the averaged dose (clean run: W60 6.5% -> 17.3%, W63 18.6% -> 41.4%); W63's current rule was
  also oversized (null false passes 9.0% against 3.4% with the grid-averaged dose). W60 and W63
  are not reopened (no real-outcome fit on the averaged dose; the first run's placebo leak is
  disclosed, its t-values never read). Recommended, not binding: average over box offsets for
  any future rolling DFA/Hurst dose.
- irish-dose-1 (#289, descriptive): **Ireland's 2015 GDP jump is not behind W53's Irish weight;
  for W54 it depends on the denominator.** With Ireland's BIS ratios rescaled to a denominator
  without the jump (GNI* splice, a 2004-2014 GDP trend, GNI* throughout), Ireland's share of
  W53's leaning band goes 54% -> 53% / 51% / 61%; W54's 17% -> 13% / 10% ("partly") / 19%. No
  variant reaches the card's "artefact" line, and neither true t weakens (W53 -2.71 -> -2.98 /
  -2.80 / -2.60). W54's Irish swings look mostly numerator (corporate debt moved with the
  2015-2018 relocations; post hoc). No verdict changes.
- jst-credit-smooth-1 (#287, descriptive): **JST credit to GDP is not interpolated between
  benchmark years** (at most 2 near-linear years in any country-period against the card's 25%
  line). Of wide-38's ten flagged post-1950 country-periods, six are real persistence by the
  card's rule (BIS shows it too; DNK and USA 1950-1984 only on BIS VR(6)), three are smoother in
  JST than in BIS (CAN, FIN, SWE 1985-2017), one disagrees (DEU). The card's own-country cells
  touch interpolated years in 1-3% (R53 3%, R54 1%, W65 2%), but over the doses actually read
  (post hoc) W65's touches 74% of dose years (92% with its bridged years), R53 28% and R54 7% of
  cells, each touched value at weight about 1/N. No verdict changes; new JST credit cards
  screen the unbridged series.
- gate-null-6 (#272, simulation): **a lean of the shifted null toward the predicted sign is
  ordinary for spike-dominated weekly doses like W58's, and the rule keeps its size** (at least
  5 of 40 shifts past -2 in 14.9% of nulls with W58's dose at random timing, 8.8-12.7% in spike
  cells; false passes 2.9-4.3%); a lean makes a false pass rarer. W58's lean and wrong-sign t
  are reproduced by its 2008 spike (cell P). No threshold change. Its regime-shift line
  (`gatenull6.dry_run_line`, descriptive) is adopted for new single-series gates; over 18 old
  gates it flags six, all failed.
- panel-cycle-1 (#277, descriptive): **no 6-10-year cycle in the 21-market relative-return panel
  beyond small-sample bias.** The card's DK Wald test fired (L6, L9: p 0.011), but a
  calendar-year permutation null centres at about half the real slopes, rejects in 27% and puts
  the real p at its 13th percentile; only years 3-5 may go beyond the null (t -4.48, 1st
  percentile). L6/L9 controls explain none of W53-W56/W59's leans (0 of 5).
- w54-lomo-1 (#280, descriptive): **W54's leaning shifted band is "spread" by the card's
  two-rule reading** (its rank rule never fired). On the t rule alone a few markets in d
  2000-2024 carry it: dropping Hong Kong and Spain moves the band median -3.07 to -1.89, with
  Ireland -1.39.
- panel-lomo-2 (#285, descriptive): **W54's trio (Hong Kong, Spain, Ireland) does not carry the
  other bands by the card's rule**: yes for W53 and W55, no for W56 (no Hong Kong in its panel).
  Own carriers: W53 Ireland (d 2010-2024), W55 Hong Kong, W56 Norway and Japan. 15-17% of random
  three-market drops move each band half-way to its reference.
- conventions-1 (#273): run lead 2's two calls written down (`docs/DECISIONS.md`,
  `research/protocol.md`): kfair-1's k rule X for new own-vol cards, and
  `panelnull.diagnostic_block` (within-market rho_k, drop Japan 1990-98) beside new panel gates,
  descriptive. Both reversible by the owner. No research number moved.
- Engineering (eng-ci-2, #283): a warning-only PR job flags edits to files the daily
  fingerprint hashes; `tests/test_cache_picks.py` fails on cache picks that bypass
  `snaps.latest_dated` (wide33b's one bypass fixed, same file picked); `snaps.YAHOO_1D_PIN`
  names the pinned Yahoo folder. Nothing live changed.
- `BAR.md` regenerated by this update in the order `research/register/README.md` states:
  5,314 tries, N 1,178, N_eff 534, z 4.72 (rows through 2026-12-02 22:45 UTC, after #287;
  summary-16). One wide-36 row (`cycle-sync`, a screen with no Sharpe) contains
  `|mean exp(i theta)|` and `|t| < 1.3`, whose bars split the markdown table, so the register
  reads its kind as "mean exp(i theta)" and its period and end fields as text fragments; N and
  the bar are unaffected.

## Verdicts of 2026-12-02 (afternoon, #258-#268)

- corp-credit-1 (#258): **W54 `corp-credit` fails** (the three-year change of BIS credit to
  non-financial corporations, % of GDP, across 21 markets 1978-2024, as known from P8 vintage
  vintages from 2016, W53's design): b -0.048% over twelve months per pp (-0.59% per SD), t
  -1.20, ranks 21 of 41 earlier-dose calendars and 7 of 41 IAAFT surrogates; R54 not run. With
  W53's household dose in the same regression the corporate slope is zero (t +0.10): what
  little it shows comes through the household channel R53 already killed. With W51 and W53,
  private credit to GDP on these markets is closed (households and firms).
- house-price-1 (#261): **W55 `house-price` fails** (the three-year log change of BIS real
  residential property prices, as known from P8 vintages from 2014, 21 markets): b -0.060
  per pp (-0.77% per SD), t -1.37, ranks 5 of 41 in both families; R55 not run. The sign is the
  predicted one in 10 of 11 shown cells, but the slope is all after 2000 (t -2.01; 1978-2000 t
  -0.29), the as-known rows show nothing (t -0.23) and the equal-weighted cross-sections have
  the wrong sign. It is not W53's channel (t -1.34 with the household dose). The first vintage
  holds short histories: only five markets have rows before 1989.
- house-value-1 (#265): **W56 `house-value` fails** (the house-price-to-income gap to its
  trailing ten-year mean, from the Dallas Fed International House Price Database's 59 archived
  quarterly releases since 2011, as known from 2013Q4, the first release lagged before; 18 markets, 1985-2024): t -2.24
  clears -2, but it ranks 11 of 41 shifted calendars and 4 of 41 IAAFT surrogates; R56 not
  run. It is W55's growth, not a level effect: with W55's dose in the regression the gap's slope
  is -0.003 (t -0.06). The as-known rows have the wrong sign (t +0.97) and the Basel one-sided
  HP gap gives t -0.69. Counted under W55's mechanism: house-price overvaluation is closed on
  this panel. The database is a second keyless vintaged macro panel for later lanes.
- wide-33 (#268): **W57 `deficit-premium` and W58 `settlement-fails` both fail on the
  sign.** W57 (current-account balance against its own past five years, World Bank data with a
  fixed July t+1 lag, 21 markets): b +0.385% over twelve months per pp, t +1.91 against a
  predicted b < 0, -t ranks 21 of 21 and 40 of 41. W58 (primary dealers' Treasury fails to
  deliver against their past year, NY Fed, TLT over the next four weeks, 2004-2025): b +0.372, t
  +1.16, -t ranks 41 of 41 and 34 of 41; without 2008-09 the slope is zero. Two new
  mechanisms: counts 122 / 29 / 56, bar 0.10 / 122 = 0.00082.
- gate-null-5 (#259, simulation): **an off-centre shifted null is ordinary for slow panel
  doses, and the gate keeps its size**; it does not flag false passes. No verdict flips, no
  remedy is needed, none is proposed; W39's lean was the other way (premise corrected). See
  "Borrowed ideas".
- panel-episodes-1 (#262, descriptive): **about half of that lean sits in five shared crisis
  episodes, mostly Japan 1990-1998**; the true t leans on the euro periphery instead. Nothing
  changes. Its suggestion (a within-market rho_k column and a "drop Japan 1990-98" cell beside every
  21-market panel gate) is adopted 2026-12-02 by run lead 2 for new gates, descriptive only
  (`docs/DECISIONS.md`).
- vol-reset-1 (#263): **own-vol's reset frequency is not a Sharpe lever.** Daily against
  monthly sigma52 own-vol, with k rule, fill lag and no-trade band held equal: US 1930-1993
  +0.005 (SE 0.013), 41 markets -0.003 (SE 0.003), the six -0.011 (SE 0.018); weekly the same.
  The test could see the sighted +0.047. That side note splits (post hoc, one order of steps)
  into the in-sample constant k (+0.035) and the frozen book's lag, band and warm-up (+0.023);
  daily resets took 0.011 away. Without the 0.05 band, daily resets lose (41 markets -0.007, z
  -2.00).
- fastcap-stocks-1 (#266): **the fast cap and the re-share timetable are dead on single stock
  markets, each narrowly on a different condition** (23 non-US indices, 429 fast-crash windows,
  against slow own-vol at the same mean share 0.66). Fast cap: crash loss 0.72 of the twin's and
  a net gain through the rebound, pooled d -0.029 (SE 0.032), but ahead in 8 of 23 markets (9
  needed). Re-share: d -0.013 (SE 0.018), ahead in 10, but crash loss 0.77 of the twin's (0.75
  needed). The calm-day drag (2.2 and 1.8 points a year) decides. The US 1994+ sighting does
  not carry to the 10 US industries 1928-2025 (fast cap -0.034, ahead in 4 of 10).
- kfair-1 (#267, methods check): **the in-sample constant k ("rule C") flatters own-vol books a
  little and changes no Sharpe verdict.** Re-scored with an expanding k re-solved monthly from past
  sigmas ("rule X"): own Sharpe +0.03 to +0.06 higher under C on the six (about 2 SE), +0.015
  pooled, about 0 on US 1930-1993; differences move at most 0.026 when both books use C and
  0.035-0.047 when only the twin does (fastcap-1, conformal-1: in the twin's favour). One count
  flips: #266's `fc-ewma10` has 9 of 23 markets ahead under X (K4 would pass, description only;
  pooled D -0.029 both ways). Its convention was adopted 2026-12-02 by run lead 2 for new cards
  (`docs/DECISIONS.md`).
- Engineering (eng-latest-1, #264): research cache loaders now pick only dated snapshot folders
  (`research/lib/snaps.py`; invest-1's picker had been able to take a named folder without
  ^GSPC; invest-1, invest-rescore-1 and ecy-parts-1 rerun identical); the `eu2.fixed_fees`
  wrapper fits the gym's nine parameters again (fee runs had raised an error since the gym's
  G2 change reached main on 2026-11-24; the committed eu records predate it and stand; eu-2 was
  not rerun); tests for #252's research universe; IRX loads pass the research universe. No
  research number moved, nothing live changed.
- `BAR.md` regenerated by this update in the order `research/register/README.md` states:
  5,114 tries, N 1,171, N_eff 531, z 4.72 (rows through 2026-12-02 16:40 UTC; summary-15).

## Verdicts of 2026-12-02 (day run, #242-#257)

- conformal-1 (#251): **an adaptive-conformal loss cap is dead** (K1, K2): against weekly own-vol
  at the same share (0.77), cap breaches 112 against 109 of 1,500 weeks, worst loss 19.8% against
  17.2%, Sharpe d -0.000 (SE 0.027); US 1930-1993 the same way. It cuts after the fall.
- fastcap-1 (#253): **a fast daily loss cap is dead** (K2, K3): it cuts a third of the loss
  inside five fast crashes (about half by entering them at a lower share), gives it back in the
  rebound (crash plus rebound -0.018 against -0.001), calm drag 2.9 points a year, d -0.18 (SE
  0.07); every half-life, reset and cost variant fails the Sharpe rule (K3); US 1930-1993 d -0.12.
- reshare-1 (#256): **a timed re-share after the fast cut is dead, narrowly** (K3 only): crash
  loss 0.164 against 0.278, crash plus rebound +0.040 against -0.001, but d -0.063 (SE 0.054)
  against slow own-vol. It is ahead of the plain fast cap (+0.069, SE 0.043, descriptive) and recovers about 30% of
  its rebound shortfall. With the same k for every book, fastcap-1's verdict stands (d -0.131).
- invest-rescore-1 (#250): **`ecy-trend` stays parked, unchanged**: without Shiller's
  interpolated pre-1953 bond yields its train edge over the trend rule is +0.11 (p 0.001; invest-1
  +0.09), +0.06 (p 0.099) on the clean years from 1953. The rise comes from holding bonds as
  bills before 1953, not from the yields. `ecy-tilt` against 60/40 is **parked, weaker** (from
  1953 +0.03, p 0.24). invest-1's "no slow signal passed" stands; out of sample `ecy-trend`
  against trend is still +0.04 (p 0.13-0.23).
- ecy-parts-1 (#254): **where `ecy-trend`'s train edge comes from**: a real-bond-yield tilt of the
  stock share inside the trend rule. The CAPE yield adds nothing (frozen, 98% / 133% of the gain
  kept); the bond-yield and inflation legs matter but neither carries it alone; no bond returns
  are needed. The simpler `cape-infl-trend` is dead (out of sample +0.011, p 0.37). `ecy-trend`
  stays parked.
- wide-31 (#245): seven mechanisms scored before any price. **W48 `inventory-build` fails on
  its sign** (t +0.58, predicted negative, rank 26 of 41) and **W49 `bank-births` fails** (de novo
  bank waves, t -1.20, rank 14 of 41; without 2009-2013 t +0.84). Counts 116/29/47.
- patent-gate-1 (#244): **W50 `patent-surge` fails** under the lead's fixed-lag convention (a
  year's US patent count usable from 1 July of the next year): a country's patent growth and its
  market against the other 19, t +0.39, rank 4 of 13 annual calendars and 12 of 41 IAAFT
  surrogates. The revision check could not run (web.archive.org refuses this network), so the
  lag is an unverified assumption.
- wide-32 (#249): **W51 `card-credit` fails** on an as-known P8 vintage dose (revolving consumer
  credit growth, 1991-2024: t -0.42, rank 16 of 41 in both families; what sign there is comes
  from 2008-10). Of four more mechanisms, `deficit-premium` and `lending-standards` are parked on
  data and two were filtered; W52 is unused.
- hh-credit-1 (#255): **W53 `hh-credit` passed its kill-only gate, then failed its replication:
  dead**, and with W51 the household-credit mechanism is closed. See "Borrowed ideas" for the
  numbers and warnings.
- gate-null-4 (#248, simulation): **a shared post-2009 break makes the shifted null favour one
  predicted sign**; see "Borrowed ideas". Method note only: no verdict flips, nothing adopted.
- Data quality (smooth-screen-1, #246, descriptive): **606 cached series-periods screened for
  smoothing, averaging, interpolation and staleness**: 45 smoothed or interpolated, 43 stale, 56
  mildly averaged, 461 raw, 1 too short. One past result could carry look-ahead: invest-1's train period used
  Shiller's 10-year yield, a straight line between January values before 1953-04 (rescored in #250: the
  edge stays). Every other scored verdict is unaffected or would only get stronger.
- Data fix (rail-1, #242): **the cached publisher D railroad file (US railroad stock price index, smoothed (P15 b)) is Macaulay's smoothed
  curve, not the price index** (lag-1 autocorrelation +0.96, a two-sided smoother, so a trend rule
  on it has look-ahead). No rule was run; e4-indep-1 had listed it as cached but never ran a rule
  on it. The raw index needs a manual download; the code runs once it is there.
- Engineering. Main's CI was red from 2026-11-26: research imports added symbols to the live
  `data.UNIVERSE` inside the test session, so 23 runner tests saw 33 assets instead of six. #247
  fixed the tests (a reset per test module); #252 removed the cause: research now keeps its own
  universe and passes it to the gym, and importing every research module leaves the live six
  unchanged; #257 skips research modules that need the local data cache in CI. The scheduled
  daily runs never import research code and passed throughout. No research number moved (8
  result scripts rerun byte-identical) and nothing live changed: the live strategy files are
  untouched (a daily dry run gave identical decisions).
- `BAR.md` regenerated by this update in the order `research/register/README.md` states:
  4,873 tries, N 1,162, N_eff 527, z 4.71 (rows through 2026-12-02 13:29 UTC; summary-14).

## Tonight's verdicts (night 6)

- `e4` against `tsmom12` on independent pre-1927 stock data (#198): **contradicted**, by the
  card's rule (D -0.065 a market, z -1.59, upper bound +0.002 below pooled-1's +0.063;
  low power, 0.26). `e4` leaves the open leads; see "What we know now".
- Real-rate currency value (#197): **fail, both primaries** (alpha against `tsmom12` z 1.71;
  in #170's style book z 2.74; bar 4.70). By the kill rules: no more variants of currency value
  on this panel, no more sleeve swaps in #170's book.
- What the calm-market drag is made of (#203, descriptive): false alarms re-entered higher,
  not costs and not late buy-backs; see "What we know now". The short stock whipsaws are the
  only plausible lever, and a weak one (the obvious reducers already failed). The split depends
  on the 25% cut-off.
- Where the early JST autocorrelation comes from (#204, descriptive): **not documented
  averaging; origin open.** Rule from now on: before 1966 a pooled timing test needs a null
  that keeps the autocorrelation (AR(1)-matched or block bootstrap, never rotation or random
  dates); a single-source test may use a standard null only on the cleared rows (Switzerland
  1926-1959, Germany 1871-1889 and 1914-1959).
- wide-22 (#202): **W36 `grid-load-premium` passed its kill-only gate, then failed its
  replication: dead** (t -2.31, rank 1 of 41, 1974-2025; R36 on 1926-1955 t -0.32, rank 13;
  R36 had about 20% power). Post hoc, phase surrogates ranked W36 3rd (#207: they would have
  stopped it).
- wide-23 (#205): **W37 `hack-drift` fails** (ETH after crypto thefts: t +0.68, predicted
  negative, rank 38 of 41; weak kill, expected t only about -1.1).
- survey-8 (#201, literature): 11 listed; nine dead or parked before any data, the other two
  became W38 and W39.
- gate-null-2 (#207, simulation): **the shifted-calendar rank is too liberal for persistent
  doses, but the t >= 2 rule hides almost all of it** (the full gate rule passes a null 0.9-3.1%
  of the time, up to 5.5% with a slow premium). No verdict changes. Proposed, not adopted: for
  doses with lag-1 autocorrelation of 0.8 or more, a pass also needs rank 2 or better among 40
  phase surrogates (W43 and W44 applied it by pre-registration). The 0.8 line rests on one cell.
- rl-7 (#209): **not shown.** A policy gradient on past-price features scored on 56 unseen
  markets: D +0.016 Sharpe a market (z 0.46); it relearns trend. Learning from prices alone
  stays closed; reopen only with other inputs (carry, value, macro).
- data-wide-2 (#206, no rule run): pre-1927 bonds (2,946 new market-years) and stocks (1,620)
  are not used up. The largest pool (P1 London listings, 1869-1929) is
  for academic use only by its terms: an owner decision is needed before any rule runs on it.
- Bank of England UK shares 1709-1866 (#212): **holds; the timing is not separable from
  autocorrelation.** 7 of 7 falls of 25% (sign p 0.008); avoided 0.66 against 0.41 fixed and
  0.38 random; beats AR(1) worlds (p 0.035) but not a block bootstrap (p 0.115). Fails in the
  South Sea crash of 1720. On Consols 4 of 4 falls, no timing.
- jst-gates-1 (#210, kill-only): **W38 `consumption-cycle` and W39 `bank-capital-premium`
  fail** (W38 t -1.88, rank 3 of 21, and -0.57 with a dose known at the time; W39 t +0.17, wrong
  sign). W38's alternative dose form (t -2.71) is a shown cell, not to be retried.
- asset-ledger-1 (#214, descriptive): about paid for itself on the long US stock record, not on
  bonds, gold or coins; see "But it has a price". Dropping timing on those would be a new try,
  chosen with hindsight, and needs its own card and bar.
- wide-24 (#215): **W40 `quake-drift` fails** (t +0.38, predicted negative, rank 24 of 41;
  moderate kill).
- survey-9 (#216, literature only): **agrees where it makes the same comparison**; its two
  artefact checks were run in #220.
- Long government-bond histories (insure-bonds-1, #219, descriptive): **too few 10% falls for
  the card; at 5% (amendment fixed before outcomes) Norway 1823-1984 does not hold, consols
  1867-1926 are in between.** Norway lost less in 4 of 11 falls (sign p 0.34; five are one-month
  falls where the rule was in, four of them administered-yield steps after 1946). Consols 9 of
  10 with 1 tie (sign p 0.002), share avoided 0.42 against 0.24 fixed and 0.20 random (p_rot
  0.069; AR nulls 0.073 / 0.097). The saving is handed back in the rebound in every reading.
  Rebuilt total returns are approximations.
- JST annual government bonds (insure-jstbonds-1, #225): **holds only as lower exposure.** 1,352
  country-years in 14 countries, 1871-2020, that overlap no scored bond series: lost less in 9
  of 12 falls of 10% (sign p 0.011), but avoided 0.70 against 0.68 fixed and 0.65 random; the
  gap is below the AR(1) and block-bootstrap medians (p 0.58 / 0.68). The bonds have no lag-1
  autocorrelation (-0.009): there is no timing to explain away. 1994 caught it fully in.
- Floating currencies 1791-1970 (fx-peg-1, #222): a real-time peg filter (24-month band test;
  agreement with the regime chronology 0.841, under the card's 0.85, the gap almost all
  1946-1970). **Insurance: holds only as lower exposure** (10 of 11 clusters, sign p 0.001; S
  0.63 = fixed 0.63, random 0.61). **Premium: not separable from autocorrelation** (long/short
  +4.2% a year, t 4.7; AR(1) p 0.057, drift kept p 0.50). Price only, no carry.
- Artefact checks on the early insurance results (stale-checks-1, #220): **averaging is real
  but barely moves the 12-month timing; the annual JST timing rests on last year's return.**
  US 1885-1925: averaged Shiller against point Dow Jones prices, lag-1 acf +0.250 against
  +0.015, timing gap +0.435 against +0.380 (dG +0.055, 4 falls). JST 1871-1965 with a year-older
  signal: S 0.72 -> 0.37 (p 0.73), 9 of 9 -> 5 of 9. AQR commodities 1877-1912 with a one-month
  delay: gap +0.186 -> +0.121 (ratio 0.65, "partly"). Not shown: real or artefact; falls are few.
- wide-25 (#221): 14 mechanisms scored before any price. **W41 `cabinet-collapse` fails on its
  sign** (kill-only): a country's market after a mid-term cabinet start, 18 markets 1976-2022,
  171 event months, b -1.66% over six months (t -1.74, predicted > 0), rank 41 of 41. The
  negative side (12 months t -2.60) is post hoc, not shown.
- wide-26 (#223): 14 mechanisms scored before any price. **W43 `drought-food-margin` fails**
  (US food stocks after Corn Belt drought, 1960-2025: t +0.07, rank 22 of 41 shifted and 23 of 41
  phase surrogates). **W18 `elimination-mood` closed dead** (74 knockout eliminations
  2006-2024: next-session b -0.081%, t -0.95, rank 6; the published 0.4-0.5% fall is 3.8-4.9 SE
  away). Three crop-weather channels are now dead (W19, W32/R32, W43).
- wide-27 (#226): 13 mechanisms scored before any price. **W44 `revision-noise` fails**
  (kill-only, both placebo families): payroll revision noise (Philadelphia Fed vintages) and the
  US market over three months, 1990-2025: t +0.24 (predicted > 0), rank 23 of 41 shifted and 19
  of 41 phase surrogates. The top-scored `patent-surge` is parked on data.
- w41-neg-1 (#229, kill-only): **W41's negative side is dead on independent years** (annual
  JST 1921-1959, b < 0 fixed in advance: b -2.9% a year, t -1.27, rank 5 of 21 earlier-dose
  calendars, AR bootstrap p 0.140). The postwar half (t -3.23) is post hoc, not a lead. Power
  about 26% against W41's -3.1%: a weak kill against a small drift.
- wide-28 (#230): 13 mechanisms scored before any price. **W45 `arms-fear` passed its kill-only
  gate, then failed its replication: dead** (FBI NICS gun-check growth and the US market two to
  four months on: t +3.50, rank 2 of 41 in both families; without the pandemic months t +1.95;
  R45 2000-2008 t +0.54, rank 13). `approval-mood` is parked: its only keyless source
  disallows AI agents in robots.txt.
- ownvol-indep-1 (#231): **own-vol on independent pre-1927 stocks: not shown, not
  contradicted** (D -0.007, SE 0.021, upper bound +0.028, below #110's +0.06; +0.010 with US
  dividends; five new markets 1975-2025 +0.010). See "What we know now".
- patent-1 (#233): P8's patent release (P14 data) now answers scripts, but has no as-known vintages (P8's vintage
  real-time period starts 2021-03-19). **`patent-surge` stays parked**, no gate.
- gate-family-1 (#234, descriptive): **three kill-only passes in 40 first gates is the card's
  "ordinary" band**: P(>= 3) 0.12 at #207's 3% false-pass rate (0.046 at 2%), 0.36-0.39 by the
  gates' own rank rules. All three passes are slow monthly US doses (1 time in 80 by chance if
  every gate had the same rate; post hoc), consistent with #207. Nothing is revived.
- wide-29 (#235): six mechanisms scored before any price. **W46 `ipo-heat` fails** (IPO-market
  heat and the US market over the next twelve months, 1991-2024: b -3.45%, t -1.09, rank 10 of
  41 earlier-dose calendars and 14 of 41 phase surrogates; R46 not run). Counts 113/29/44.
- gate-null-3 (#239, descriptive): **#207's proposed surrogate rule, not adopted, would have
  blocked 1 of the 3 replication-killed passes** (W36: dose autocorrelation 0.878, phase
  surrogate rank 3 of 41, one draw of 40, seed 22; IAAFT not drawn). W32 (rank 1) and W45
  (rank 2) pass it and died only in replication, so replication stays the deciding step. It
  changes no failed gate. Three cases; no adoption decision.
- wide-30 (#240): five mechanisms scored before any price. **W47 `payout-ratio` fails**
  (Shiller dividends over earnings and the US market over twelve months, 1991-2023: b +2.44%
  per unit, t +0.80, rank 18 of 41 earlier-dose calendars and 20 of 41 IAAFT surrogates; R47
  not run). What sign there is comes from 2008-09 (without it t -0.62). `card-credit` is parked:
  the script did not reach P8. Counts 114/29/45.
- Data fix (eng-nits-1, #218): `infer_pos` dated a flip on a flat day one session late (78 of
  8,427 flips), and rounding-sized insurance values counted as wins or losses; ties now count
  as ties. Counts regenerated (US market 20 of 20 not tied, 13 developed 17 of 17); no verdict
  changed.
- Data fix (dw2-dates-1, #224): data-wide-2's parser dropped small Excel date serials, so the
  Norges Bank exchange rates started in 1927 instead of 1914, and a one-month spike in the
  BoE $/£ (1857-10) made a false 48% fall; both fixed. Only data-wide-2's counts move (currencies
  379 new market-years, 4 falls); no verdict changed.
- Engineering. The daily check rebuilds cash with the gym's own functions (#196). The daily
  runner fixes #161's findings (#199: source fallback, conflicting bars refused, fetch caps);
  #218 adds a test that an `IncompleteRead` falls back to the next source and documents that a
  Kraken hole repeats as a problem line for about four runs. The forward registry measures
  `lrv` at freeze, sizes lines with an upper value of it (expected power 0.80 in all ten weekly
  cells), and measures skew and kurtosis for Sharpe lines (#200, #208); dependence slower than
  a year still needs a larger `lrv` set by hand. mypy is clean on main again (#228, test
  annotations only), and in CI scope again after #238 (annotation fixes in two `research/lib`
  modules, import ignores in three tests). Nothing live changes.

Night 5's verdicts, in short (records and this file's git history have the detail): the century
long-short style book fails net of costs (#170, z 2.75); managing it by market volatility is
dead (#179); a implied-volatility-call overlay is dead (#167); Hedge across 16 books is killed (#175); the
candidates from physics and control (#169), meteorology and actuarial work (#173), biology and
climate (#171) and history and psychology (#176) all fail; the post-2009 trend break is
inconclusive (#181); an Omori re-entry clock was not run, being a vol-calm re-entry in other
words (#187); on 1870-1965 annual data the 9-of-9 insurance count holds but the timing is not
shown (#186, #192); an e-value test does not change the forward registry's answer (#184); a
dependence-robust standard error for its verdict is adopted as an improvement, not a fix
(#189); `coin-drift-run` is killed on six unseen coins (#190); W32 passed then died in R32 and
W33 fails (#188); W34 `panic-words` and W35 `solar-max-recession` fail (#193, #194); keyless
consumer prices for 11 economies arrived (#174, used by #197); the register stores the current
live code versions (#166).

## Still open or running

- Daily run (`.github/workflows/daily.yml`, cron 22:30 UTC; scheduled runs start late, median
  5.2 h, longest 23.2 h, runner-health-1, #520): every scheduled run through the 2026-12-14 slot
  (started 2026-12-15 16:08 UTC, the first with #522) passed. #538 (register-redact-3) merged on
  2026-12-15 at 16:30 UTC, after that run, so the next scheduled run is the first with it.
- Open at the time of writing (2026-12-16, after #637): this summary (summary-39, #634); gate
  W119 `fraud-revelation` (#477, an owner item); drafts #630 (hand-over addendum) and #631
  (documentation). The
  runner-slot queue, each after a finished daily run, in this order: #552 (visible-bars bisect),
  #608 (stage 4 of the append-only log redaction, with a held step), #597 (open hosts' error
  lines described, not quoted), #606 (the desktop store's first-run seed copies only the coin
  series, a precondition for installing the desktop timers), then the stop rule (#601's card).
  #337-#638 are merged and folded (#632, the SUMMARY trace, #636 and #638, the second reviews of
  #628 and of #625 / #629, through this summary's text; #633, front-door docs, needs no fold;
  #635, a short-hold design sketch, and #637, an `r1guard2` fix, merged after this summary was
  written and are not folded here),
  except #398, #427,
  #435, #442, #464, #503, #529, #539, #540 and #567 (closed unmerged; the one-commit copies #430, #444,
  #439, #445, #465, #508 and #546 are folded; #529's and #539's numbers are withdrawn or were
  never merged) and the open PRs above.
- Queued follow-ups: a comment or test in `own_vol.py` on `plan()`'s replay behaviour, a
  design size check for W84's short earlier-dose family (wide-52), W87's family-width note
  (wide-53), surrogate sizing for step-shaped order-statistic doses (wide-57), a joint draw that
  passes both of tally-2's failed checks and a joint JST W38 / W39 draw (tally-2), why rule X
  costs a fast book on short histories and a DGP where returns co-move with volatility
  (rulec-speed-1); added by summary-26: an as-known rerun of W96 (wide-58), why W93's
  real dose has a wider t than synthetic step doses and the same check for monthly step doses
  (step-dose-1), why a noisy expanding k costs Sharpe (rulec-speed-2); added by summary-27: a
  cheap "order beyond a year" check of the real rule-C gap (trend-dgp-1, low priority; the
  explanation line is otherwise closed), a surrogate family local in time and a second union
  stream for W53 / W54 (tally-joint-1), "nth weekday" payers modelled as anchor offsets in the
  distribution check (eng-divcheck-3), writers' dates tied to their `snaps.py` pins
  (eng-pins-2), W102's dose from primary BEA tables (wide-61), broker-dealer asset growth as a
  quarterly design (wide-60, optional); added by summary-28: a cross-country joint-resampling
  null for p1-bonds-1 (first) and the same card on P1's corporate and railway bonds; the
  stale-price check of the P1 equity index, then own-vol on the P1 equity pool (p1-stocks-1);
  rule (b) sized on the 1-month-outcome designs (regime-null-5); tally-joint-1's J3s8 fallback
  re-run with the corrected W41n draws (tally-6); the alpha-form calibration against
  bootstrapped nulls before any alpha-form pass is believed (osap-bar-1); `jkp-bar-1`
  (deprioritised); the read-side quarantine gate in code for P8 files and P8's names and series
  ids to ids (p8-exit-1, names-to-ids); BEA series and as-known vintages from allowed routes
  (p8-resource-1); correlations measured from the cache instead of an assumed rho and the
  data map in the bar's difference form (data-value-1); `paper-trail`'s stored downloaded bars
  under the owner's rule 2 (cache-rescue-1; the guard test and the private record mode are now
  merged, #425, #444); added by summary-29: install the desktop timers and the owner's two
  market-data secrets (data-exit-2; asked of the owner on 2026-12-08, not set yet); synthetic, neutrally named fixtures in
  place of the eight grandfathered files (data-audit-1); P8 mnemonics of open publishers'
  series relabelled if the CoS wants it, and smooth-screen-1's results refreshed (labels-2);
  W100's shown as-known cell from the Board's weekly H.8 archive (dose-rebuild-1); a gate card
  on EC consumer confidence, a TANKAN fetch by the central bank's API and a release calendar
  for the Record of Policy Actions (inputs-wide-1); a coverage audit of the Lisbon 1900-1973
  share list before any card, and the missing methodology note (x1-structure-1); whether
  `fomc-bond-drift@1` may be frozen while its event code reads P2 minute bars (compliance-1);
  added by summary-30: a lead-lag check of the two-dose survey nulls (sentiment-joint-null-1), a
  crisis-calendar null for the P1 bonds (p1-joint-null-1, optional), the eight libraries that
  still read the old bars directly and a P0 entry in the private registry (p0-held-copy-1),
  "tries logged, of any kind" in the daily reports (ledger-consistency-1), exact release days of
  the CFO Survey 2014-2019 (cfo-survey-1, a dating audit only); added by summary-31: a
  horizon-matched common r, a cross-calendar check E and an R114 adapter that re-scales per
  calendar (tally-8); adapters for the 19 own-statistic gates and the two-way W64 / R64, and a
  card line stating power at IR 0.15 and 0.30 (gate-power-2); browser items for an open gold
  series and an issuer's terms (etf-open-alternatives-1); added by summary-32: adapters on the
  row builders of W121 / W125 and W115, the 15 early own-statistic gates and rule (d) for W123 /
  R123 (gate-power-3); whether a re-test guard states the simulated power beside the analytic
  one (gate-power-3, the lead's call); the lead's F1 call on `demography-xc` (drop unless a
  longer open age panel turns up); the counting call for `turnover-xc` (`top-share-xc`: new, lead's ruling in #532)
  and the remaining source rulings (ideas-hunt-4; WID ruled open by the CoS 2026-12-09); 86 downloaded files kept only in old lane worktrees, to be held
  or the worktrees kept (data-paths-2); the post-run checklist before #502 (runner-health-1);
  added by summary-33: the held gate-power rows rebuilt as open copies land (publisher A, BEA,
  Board G.19 / G.17 archives, Philadelphia Fed monthly CPI, publisher B), outside the aggregates
  (gate-power-custody, gate-power-cure-1; one lane open, #561); publisher A's bond-yield copy by
  hand, then `bondres1_check.py` and the switch of the ids that reproduce (bond-resource-1);
  the monthly BIS snapshot near the 12th, taken by a lane until the owner decides on a timer
  (bis-vintage-1, #564); the
  same audit hook for P0 and P10 (p8-audit-ci; #558 open); stage 3 of the redacted keys and the
  10-year column label swap (names-ids-4, #538 open); a bisect for `data.visible` (ci-speed-2,
  #552 open); counting calls for `carbon-xc` and `country-risk-xc` (ideas-hunt-7); `cycle-fx-xc`
  only with a design of power >= 0.70 at IR 0.30 on a measured N_eff (ideas-hunt-5's ruling);
  `fsr-tone-xc` (a data lane and a power guard first) and `flu-xc` (the CoS reads the terms
  first) (ideas-hunt-6); added by summary-34: R1 figures for the refused power rows once an open
  dose exists, and W97 / W102 as labelled rebuilt rows outside the aggregates (optional) (#591,
  #589); a change of the cure bar only prospectively in `docs/DECISIONS.md` (lead's W48 ruling);
  the railway issuer pool with a dated default flag from the railway file's arrears clock, a
  cluster rule that does not chain, and the tramway and utility debentures as a second pool
  (#577); the one-line fix of #565's `final_verdict` (#577's lead note); #456's joint null on the
  stale-filtered P1 equity index (#571); a true joint simulation of the five under-reached tally
  links and a carded rule for which links a tally bounds (#553); BEA's release archive as the only
  route to as-known BEA doses (#592 open); `parse_once` in the ledger, a runner change that needs
  a slot (#569); a CoS ruling on the three raw workbook values in one append-only tries row
  (#587); the OECD dividend-income rate for the tax wedge only with a design that has pooled-scale
  power (#562); past governance releases from an archive, only if the lead wants
  `country-risk-xc` alive (#560); index rows in `INDEX.md` for the records since summary-33;
  added by summary-35: `inflation-memory` on UK prices, as a new card under the v2 guard
  (`r1guard2.guard_power_v2`, #627; #596's rank 3, a persistent dose);
  the stop rule in the runner, after crypto_mean_reversion's yardstick is confirmed (runner slot;
  a tracking-error leg and a family-wise rate optional) (#601); a sequential design for the
  forward record's looks (optional, #594); the forward record's purpose stated as operational
  (#594's suggestion, the lead's call); three BEA archive files at million precision as a CoS
  browser item, then a cure lane for W97 / W102 only if they carry that precision (#603, #592);
  the seven append-only rows with P8-form codes in the combined documented redaction (#595); the
  `[P8.series]` registry lines and guard words (#605, the lead's); three long-data browser items
  (#596); added by summary-39: **the five recorded PASS rows, flagged, each needing a real-data
  persistence card** (the real series' own short-lag autocorrelation and co-movement, design only,
  then a replication with a null that keeps them) before anyone leans on them (breadth-1,
  reentry-lean-1, p1-bonds-1, p1-joint-null-1, p1-railway-issuer-1; #625, #629); DEEPER from #628:
  W121 and W126 (two-way #284 panels, not run for time), W114 / W117 / R114 / R117 with their panel
  calendar rank, the eight #284 rows with the gates' two-part condition, W64 / R64's
  permutation-plus-book rule; DEEPER from #629 (and #625): more worlds for p1-joint-null-1 and
  p1-railway-issuer-1 (flags within one or two SE of the line), why heavy tails oversize the
  railway rule's per-segment nulls (post hoc t(4) 8 of 48), the railway rule with the insurance
  condition and a cluster rule that does not chain on synthetic calendars, reentry-lean-1 test B,
  breadth-1 on its real dose grid with conditions 2-5, why test A's null D is centred above zero;
  three CoS items from #627: a HAC lag rule for non-monthly (annual or weekly) designs, a minimum
  size of the slow part in a slow-noise cell (the ruling names none; cards state theirs), and
  confirmation of the lead's "own value = max over cells" choice; added by summary-37:
  whether real outcomes carry a slow part (needs a card, #618; open after #628 too); added by
  summary-36: C1 (`enso-commodity`) only after
  NOAA NCEI's terms are read and one named reconstruction is on disk (#612); the 52 series still
  on P8 in the coverage table, publisher A's 33 from bond-resource-1's hand download once it
  lands (#611); varying the guards' main seed and a map axis on the long-run factor (optional,
  #614). Done or dropped in lead 4's hand-over (#626): the Q3 ruling, the slow-noise bar ruling and
  the re-test ruling (all in `docs/DECISIONS.md`, 2026-12-15). Done or dropped since summary-38:
  the HAC Sharpe reading in R1's guard for new cards (#627, `r1guard2.guard_power_v2`), the five
  PASS rows "not checked" (now flagged, #625, #629), the gate's full rule under slow20 with its
  surrogate and joint-null conditions (#628, the card's set: 46 of 50 rows run, only W84 flagged,
  a failed gate; W53, W73, W99, W123 not simulated;
  W121, W126, W64, R64 and the two-part #284 rows stay DEEPER, listed above), the INDEX rows
  (this summary). Done or dropped since summary-37: W41's A1 (step 1 GO at 73.5%, #621; gate W133,
  failed, #623), the INDEX row (this summary). Done or dropped since summary-36: W32's B1 step 2 (gate W132, failed, #620), the size
  check of the kept gates (#618: no recorded pass flagged, five PASS rows not checked), lead 4's
  hand-over rulings (#617), the INDEX rows (this summary). Done or dropped since summary-35: the three BEA archive files and the W97 / W102 cure
  (#613, both cured), the R1-scale columns with W97 and W102 (#615), the table for the R1 reading
  question (#614; the ruling stays open), the coverage table's open re-sources (#611), the INDEX
  rows (this summary). Done or dropped since summary-34: the BEA archive by script (robots-closed, #592), the
  forward record's years (#594), the stop rule's card (#601), #565's verdict-code fix (#598),
  #456's joint null on the filtered P1 equity index (#599, no wording change), the held P0 draws'
  class (#600), why W97 / W102 miss (#603), `drought-inflation` and `cabinet-collapse` on long UK
  data (stopped at step 1, #604, #607), P8's series codes in the current tree (#595, #605),
  register redaction stage 3 (#538), the long-run builders' Treasury reads and daily-row kinds
  (#609), the INDEX rows (#602 and this summary).
  Done or dropped since summary-33: CX1 (does not run), `country-risk-xc` and `tax-wedge-xc`
  (stopped at step 1), `cycle-fx-xc`'s monthly route (parked), `xtsmom` and `fed-hiking` on long
  UK data (stopped, W130 / W131 released), both long-panel proposals (parked), W96 (cured), W48
  (not cured), W82 / W83 / W90 rebuilt rows, R1's synthetic floor and the finer grid (#591), the
  six two-way rows (#570), the audit hook for P0, P10 and P2 (#558), the runner log guard (#522),
  the workbook's licence label (#587), P1's corporate bonds (too few falls) and railway issuers
  (holds, fragile), the P1 equity stale-price check (#571), the joint re-pairing tally (#553),
  the combined country doses (#566). Done or dropped by summary-33's run: W127 and W128 (both dead), `turnover-us-long` (stopped at step 1),
  the R114 adapter (tally-r114) and R117 / W115 on it (#546), the per-market IR (withdrawn),
  the custody re-tally (tally-11-open), the P8 open audit (#551), W82's cure (not a cure; stays
  held), dated BIS snapshots (#555), W95's manifest lines (#564), the private-mode code (#502,
  off); W125 and W126 (both dead), the horizon map, W125's entry and check E
  across calendars (tally-9), gate-power-2's missing rows (gate-power-3), `demography-xc`
  (stopped at step 1), R123 (W123 dead), the catch-up tally (tally-8); the
  joint-resampling null for the P1 bonds (#456), W100's H.8 cell (#454), the EC confidence
  gate (#461), the TANKAN fetch (#463), the Record of Policy Actions calendar (#460), the Lisbon
  coverage audit (parked, #450), `jkp-bar-1` (#458); R99 (W99
  dead), K and the gating flag (rule (b) adopted), W64 / R64 / W74 / R53 in the tallies and the
  DK-lag-robust IR map (tally-5), the P8 exit, the W81 / W90 / W100 doses re-sourced
  (#448), private names and series codes to labels (#445), the distribution check's wiring and the TLT repair
  (#403), the tradable trend-plus-styles follow-up (dropped, #424), the German momentum sketch
  (parked, #437). The desktop lead runs the lanes (`next-steps.md`, "Desktop lead 2026-12-07");
  CI's limit is 30 minutes since #346.
- CFTC data (CoS 2026-12-09): the agency's main host is Tier 1 (no agent, script or browser
  agent; refreshes by hand only); held CFTC files stay fully usable and the source stays open;
  cards using them state the data end date.
- Leads still open: none from the halving family. The halving window's one forward score
  (#137) is spent (halving-score-1, #397): not contradicted, one episode, kill-only; `halving`
  stays failed on train, next unseen window about 2029-10. Parked, not dead: `ecy-trend`
  (#250, #254: a real-bond-yield tilt inside trend; out of sample +0.04, p 0.13-0.23). `e4` is
  closed as a lead (#198); `coin-drift-run` is dead (#157, #190).
- Live: 12 books trade fake money daily, `own_vol_70` included (#135; it holds a fixed 70%
  until its own sigma exists, about 2027-01, #357; the reports label that stretch and count its
  record from the first active sigma, #396). The record is days old: description only.

## Decisions

The owner ruled on 2026-11-24 that agents merge and run this repo. Every open question got its
recommended default as an agent call: see "Answers" in [`owner-decisions.md`](owner-decisions.md)
(for example: `tsmom12` is a risk choice, not an edge; no shorts or perpetual futures for now;
the three presets plus one own-vol 70% paper book). Any answer can be reversed by a later PR that
says why. The risk level stays a preference: [`risk-menu.md`](risk-menu.md) (#101, #105, #110)
is one "if you care most about X, pick Y" table. Example (2007-2025, no look-ahead): own-vol
target aimed at 70% held 61% on average, grew 13.8% a year with a worst loss of 15.7%, against
17.6% and 24.6% for a fixed 70%; holding the six grew most (27% a year) with a 47% worst loss.
None of the rows is a proven edge.

Needs the owner's hands: one list near the top of `next-steps.md` ("## Needs the owner's
hands"), two entries: a GitHub admin setting (stop deleting merged head branches) and the two Actions
secrets of the existing market-data account (P2; the dormant path is merged as #430 and the
licence fix for published state as #444, the private record mode; asked of the owner on
2026-12-08, not set yet). Since 2026-12-07 the agents decide everything technical, the daily runner
included (owner's "Who decides", `docs/DECISIONS.md`); the former owner items are agent items,
each kept in `next-steps.md` with its full text. Done this run: P9 out and the bill rate from
the Treasury with H.15 as fallback (#395); the P8 exit and re-sourcing (#406, #414); the
distribution check wired in as a warning plus the TLT 2026-12-01 repair (#403); `own_vol_70`'s
fixed-70% stretch labelled (#396); the dormant P2 path (#430) and the private record mode with the
market data off GitHub (#444); the guard test against downloaded data in the repo (#425). For
the runner's ETFs no open daily source exists (#508, `research/etf-open-alternatives-1.md`), so
private mode with P2 stays the route. Data rules: the owner's rulings
of 2026-12-07 (P1 usable for non-commercial research with raw files never committed; a project
contact kept in the private folder for hosts that require one; sites that refuse scripts
fetched by the CoS browser agent where the terms allow) and of 2026-12-08 (never delete
downloaded data; downloaded data never on GitHub in any form; private sources named only by id
with a plain-words label; summarised in the 2026-12-08 verdicts above). Rule (b) and the F1
waiver for information classes are in `docs/DECISIONS.md` (2026-12-08).

## Where to read more

- Crash insurance: #87, #90 (`research/insure-2.md`); its gap to holding per series since 2002:
  #162 (`research/gap-2002-1.md`); what the calm drag is made of: #203 (`calm-drag-1.md`);
  buy-back: #94, #96, #103; puts and US equity implied-volatility index (P10 a) calls: #160, #165, #167 (`insure-3.md`, `insure-4.md`,
  `iv-call-1.md`); the early annual data's autocorrelation: #192, #204 (`jst-autocorr-1.md`,
  `jst-autocorr-2.md`).
- Risk levels: #101, #105, #110 (`research/risk-menu.md`); own-vol paper book: #135.
- Is the edge real? #74 (`research/dsr-1.md`), #78; live funds #91 (`research/survey-6.md`).
- The bar: #92, #100, #108, #111 (`research/register/BAR.md`); what could reach it: #150, #170.
- 2026-12-02: `research/conformal-1.md`, `fastcap-1.md`, `reshare-1.md`,
  `invest-rescore-1.md`, `ecy-parts-1.md`, `wide-31.md`, `patent-gate-1.md`, `wide-32.md`,
  `hh-credit-1.md`, `gate-null-4.md`, `smooth-screen-1.md` (table in
  `results/smooth-screen-1.md`), `rail-1.md`, `corp-credit-1.md`, `gate-null-5.md`,
  `house-price-1.md`, `panel-episodes-1.md`, `vol-reset-1.md`, `house-value-1.md`,
  `fastcap-stocks-1.md`, `wide-33.md`, `kfair-1.md`, `calm-drag-2.md`, `ownvol-invested-1.md`,
  `reentry-lean-1.md`, `reentry-placebo-1.md`, `wide-34.md` to `wide-43.md`, `dfa-grid-1.md`, `irish-dose-1.md`, `jst-credit-smooth-1.md`, `gate-null-6.md`,
  `panel-cycle-1.md`, `infl-memory-xc-1.md`, `w54-lomo-1.md`, `panel-lomo-2.md`,
  `acf-rule-1.md`, `panel-tdrop-1.md`, `w66-capital-1.md`,
  `commod-flip-1.md`, `panel-dk-size-1.md`, `chf-drop-1.md`, `lomo-null-1.md`,
  `w38-sweden-1.md`, `annual-size-1.md`, `zc-curve-1.md`, `panel-snull-2.md`; 2026-12-03:
  `era-fix-1.md`, `w38-anatomy-2.md`, `affine-tp-1.md`, `size-post1950-1.md`, `wide-44.md` to
  `wide-47.md`, `dk-smallt-1.md`, `tp-realtime-1.md`, `common-dose-size-1.md`, `par-carry-1.md`, `era-break-1.md`,
  `outcome-swap-1.md`, `w73-power-1.md`, `dk-bspec-1.md`, `wide-48.md`, `zc-widen-1.md`, `nw-fixedb-1.md`, `w63-si-1.md`, `tp-rt-gate-1.md`, `tp-country-1.md`, `era-screen-1.md`,
  `spread-unseen-1.md`, `sapower-1.md`, `si-swap-2.md`, `era-oos-1.md`; 2026-12-07 (cloud):
  `wide-49.md`, `shift-wave-1.md`; 2026-12-07 (desktop): `wide-50.md` to `wide-52.md`,
  `shift-wave-2.md`, `fall-split-1.md`, `fastcap-nonstock-1.md`, `panel-power-1.md`,
  `reversal-3rd-1.md`, `variance-null-1.md`, `combo-3.md`, `wide-53.md` to `wide-55.md`,
  `p2-size-1.md`, `ownvol-gap-1.md`, `fastcap-twin-1.md`, `breadth-ind-1.md`,
  `regime-null-1.md`, `shift-wave-3.md`, `tally-1.md`, `wide-56.md`, `regime-null-2.md`,
  `rulec-speed-1.md`, `wide-57.md`, `tally-2.md`, `shift-wave-4.md`, `wide-58.md`,
  `step-dose-1.md`, `tally-3.md`, `rulec-speed-2.md`, `tally-4.md`, `wide-59.md`,
  `regime-null-3.md`, `trend-dgp-1.md`, `tally-joint-1.md`, `wide-61.md`,
  `wide-60.md`; 2026-12-08: `tally-5.md`, `regime-null-4.md`, `wide-62.md`,
  `halving-score-1.md`, `p1-bonds-1.md`, `data-wide-3.md`, `data-value-1.md`, `r99-1.md`,
  `p8-exit-1.md`, `rail-2.md`, `inputs-map-1.md`, `tally-6.md`, `policy-surprise-1.md`,
  `money-growth-1.md`, `insider-tell-1.md`, `strike-idleness-1.md`, `p8-resource-1.md`,
  `p1-stocks-1.md`, `bsv-bar-1.md`, `eng-latecron-1.md`, `policy-surprise-2.md`,
  `osap-bar-1.md`, `fed-text-1.md`, `aqr-century-bar-1.md`, `regime-null-5.md`,
  `news-uncertainty-1.md`, `bsv-turnover-1.md`, `r111-1.md`, `data-hunt-check-1.md`,
  `german-lit-1.md`, `german-audit-1.md`, `data-wide-4.md`, `eng-stepflag-1.md`,
  `eng-register-n.md`, `inputs-wide-1.md`, `x1-fetch-1.md`, `x1-structure-1.md`,
  `data-audit-1.md`, `dose-rebuild-1.md`; the superseding count in `gate-null.md` ("Current counts (recount-1,
  2026-12-08)", #429);
  `docs/yahoo-alternatives.md`; every gate in
  `gate-null.md`; conventions in `docs/DECISIONS.md` (#272, #273, #284); engineering in PRs #247, #252,
  #257, #264, #283, #346, #366, #368, #377, #384, #393, #376, #395, #396, #403, #426, #430,
  #433, #434, #439, #444, #445, #446, #447; who decides and the owner's data rulings
  in #400 (`docs/DECISIONS.md`).
- 2026-12-09/15 (leads 3 and 4): power on R1's scale `research/power-calib-1.md`,
  `power-scale-recompute-1.md`, `gate-power-4.md`, `power-floor-1.md` (table in
  `results/power-floor-1.md`); step 1 `carbon-xc-1.md`, `country-risk-xc-1-step1.md`,
  `tax-wedge-xc-1-step1.md`, `cycle-fx-modern-1.md`, `ideas-hunt-8.md`, `ideas-hunt-9.md`,
  `xtsmom-uk-long-1.md`, `short-rate-uk-long-1.md`, `longpanel-data-1.md`, `longpanel-data-2.md`,
  `p1-default-split-1.md`; P1 credit `p1-credit-bonds-1.md`, `p1-railway-issuer-1.md`,
  `p1-stale-ownvol-1.md`; custody `held-rows-rebuild-1.md` to `-3.md`, `bea-fetch-1.md`,
  `hook-replay-1.md`, `p8-gap-3.md`, `restricted-audit-2.md`; methods `tally-12-joint.md`,
  `combine-xc-1.md`; tools `log-guard-1.md`, `ci-speed-3.md`, `names-ids-5.md`.
- Night 6: `research/e4-indep-1.md`, `fx-value-real-1.md`, `calm-drag-1.md`,
  `jst-autocorr-2.md`, `wide-22.md`, `wide-23.md`, `survey-8.md`, `registry-moments-1.md`,
  `gate-null-2.md`, `data-wide-2.md`, `rl-7.md`, `insure-1709-1.md`, `jst-gates-1.md`,
  `asset-ledger-1.md`, `wide-24.md`, `survey-9.md`, `insure-bonds-1.md`, `stale-checks-1.md`,
  `fx-peg-1.md`, `insure-jstbonds-1.md`, `wide-25.md`, `wide-26.md`, `wide-27.md`,
  `w41-neg-1.md`, `wide-28.md`, `ownvol-indep-1.md`, `patent-1.md`, `gate-family-1.md`,
  `wide-29.md`, `gate-null-3.md`, `wide-30.md`;
  engineering in `docs/DECISIONS.md` and `docs/forward-registry.md`.
- Night 5: `research/xs-century-1.md`, `vm-style-1.md`, `iv-call-1.md`, `hedge-books-1.md`,
  `e4-anatomy-1.md`, `reentry-reconcile-1.md`, `ownvol-anatomy-1.md`, `rev-costloss-1.md`,
  `tick-tier-1.md`, `omori-1.md`, `insure-1870-1.md`, `evalue-forward-1.md`,
  `breadth-anatomy-1.md`, `wide-17.md` to `wide-20.md`, `survey-7b.md`, `data-long-4.md`,
  `parked-gates-1.md`, `forward-se-1.md`, `coin-drift-2.md`, `jst-autocorr-1.md`,
  `panic-words-1.md`, `wide-21.md`.
- Shorts: #83, #89. Coins: #69, #82. Euro books: #59, #62, #63, #68, #73, #77, #80, #85.
- Corrections after the independent review (#119): [`errata-2.md`](errata-2.md).
- Earlier runs (machine learning, macro, carry, papers): [`README.md`](README.md) and this
  file's git history.
