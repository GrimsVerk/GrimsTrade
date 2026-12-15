# Gate null: judge every gate against its own placebos, not N(0, 1)

Method note, wide-9, 2026-11-19. Applies to every event-study gate from now on (and to any
card whose statistic comes from a few clustered events). Written after wide-8 measured the
problem and wide-9's two gates measured it again.
Amended 2026-11-19 by `gate-null-2` (placebo rule in step 1, new step 7, kill-only label):
see "Method change" at the end.

## The problem, in numbers

A gate reads a t from an event study. ann-1 and wide-6/7 read it against a standard normal
(t >= 2 means about 2.5% one-sided). That is only right when the events are independent and
the standard error sees all of the dependence. In this project's designs it often does not:
events cluster in a few years or episodes, a dose (a loss, an index) is autocorrelated, and
the funds or days in one window move together. The spread of the same statistic over placebo
versions of the design (same code, same data, events moved where no story predicts anything)
shows how wide the real null is:

| Design (run) | Placebos | SD of placebo t | Share with \|t\| >= 2 | Why |
|---|---:|---:|---:|---|
| Cross-section of 21 ETFs, 10-day return on 11-month loss, one window (wide-8, turn-of-year) | 153 placebo windows | **2.18** | **35%** | funds in one window move together; few independent bets |
| Monthly 6-month DBC return on lagged ONI, Newey-West 6 lags (wide-9, W19) | 40 year-shifted ONI calendars | **1.74** | **20%** | ENSO episodes last a year; ~8 independent swings in 12 years |
| SPY daily return, six sessions after severe geomagnetic storms, NW 5 lags (wide-8, W16) | 30 shifted Ap calendars | 1.48 * | 20% * | 19 storm days in about a dozen episodes |
| SPY new- minus full-moon days (wide-6, W3) | 28 phase shifts | 1.34 * | 11% * | adjacent shifts overlap; a smooth wave, not independent draws |
| GLD festival runs minus their month's mean (wide-7, W13) | 14 weekly shifts | 0.59 * | 0% * | few placebos |
| ETH minus BTC, ten days into and after 15 upgrades, one-sample t (wide-9, W17) | 40 calendars moved by k x 30 days | **1.05** | **2%** | non-overlapping, roughly independent events: the normal null is right |
| Same-month spread (top fifth minus bottom fifth of 20-year same-month averages), 23 assets, Friday clock, 106 months 2017-2025 (survey-7, `seasonal-20y`) | 40 month-index shifts off the annual cycle (lags 13 months or more) | 0.79 | 2% | non-overlapping monthly spreads: about normal; median +0.58 (every placebo lag carries the assets' long-run mean) |
| TLT open-to-close on the day's Fed purchase dose, HC1, 2,983 days (wide-10, W20) | 40 calendars moved k trading days | 0.99 | 2% | daily, nearly independent days: normal null about right |
| BTC/ETH next-week return on weekly stablecoin issuance, HC1, 339 weeks (wide-10, W21) | 40 calendars moved k weeks | 1.24 | **28%** | persistent dose, high in bull markets: shifted doses share the regime (median +0.85) |
| 4-week return of GLD/TLT/SPY/QQQ on hedging-pressure z, Driscoll-Kraay 4 lags, 1,484 rows (wide-11, W22) | 40 calendars moved k = 27-103 weeks | 1.13 | 8% | persistent dose that follows price at 6-12 months: future-dose shifts lean positive (95% +2.22, max +3.41) |
| 4-week return of TLT/IEF on foreign official custody-flow z, four price controls, Driscoll-Kraay 4 lags, 1,644 rows (wide-12, W23) | 40 calendars moved k = 27-103 weeks | 1.19 | 10% | persistent dose, symmetric null (5/95% -2.07/+1.89): same family as W22, same width |
| Next-quarter return of TLT/IEF on SPF 10-year inflation-dispersion z, Driscoll-Kraay 1 lag, 124 rows (wide-12, W24) | 40 calendars moved k = 7-45 quarters | 0.90 | 0% | non-overlapping quarters, short placebo samples (36-124 rows): narrower than normal |
| UNG next-week return on the gas-weighted 7-day HDD surprise, HC1, 389 weeks, winters 2007-08..2024-25 (weather-1, `hdd-gas`) | 40 winter derangements | 1.12 | 10% | non-overlapping weeks, whole-winter permutation: close to N(0, 1), slightly wide |
| 4-week return of GLD/TLT on GPR acts z from its available-on date, Driscoll-Kraay 4 lags, 2,166 rows (wide-13, W25) | 40 calendars moved k = 27-103 weeks (earlier-dose half only, per review-2: 20) | 1.11 (0.97) | 12% (5%) | index shares slow regimes with safe havens: centred below zero (median -0.96; earlier-only -0.26) |
| 4-week return of XLF on ln(1 + FDIC failed assets), four price controls, Newey-West 4 lags, 1,344 weeks (wide-13, W26) | 40 calendars moved k = 27-103 weeks (earlier-dose half only: 20) | 1.63 (0.48) | 25% (0%) | failures follow XLF at 52 weeks (t -3.87): later-dose shifts carry the whole negative tail (to -4.37), review-2 point (1); about two episodes, kill-only |
| UNG open-to-close on the change of a gas-weighted CPC 6-10/8-14 day cold-outlook index, HC1, 1,327 sessions, 13 winters (weather-2, `cpc-revision`) | 40 winter derangements | 0.95 | 10% | centred above zero (median +0.78): calendar structure shared across winters; 13 winters, kill-only |
| 4-week return of SPY on Anscombe roll-call count, session dummy and four price controls, Newey-West 4 lags, 1,653 weeks (wide-15, W27) | 40 earlier-dose calendars, k = 27-105 weeks (odd) | 1.08 | 5% | weekly count with no price feedback found (t <= 1.01): near normal |
| 4-week return of QQQ/IWM/BTC/ETH on the runoff of the IRS refund surprise, Driscoll-Kraay 4 lags, 2,999 rows (wide-15, W28) | 40 calendars moved k = 27-103 weeks, both ways | **1.92** | **32%** | dose large only about 15 weeks a year, four co-moving assets: about one independent draw per season (about 18) |
| SPY next-but-one month return on GISTEMP 12-month anomaly minus prior decade, Newey-West 3 lags, 393 months (wide-17, W29) | 40 calendars moved k = 13-89 months, both ways | 1.47 | 22% | persistent dose with a few ENSO-paced swings; far shifts carry the upper tail (to +3.11) |
| SPY 4-week return on detrended Anscombe count of WHO outbreak reports, Newey-West 4 lags, 1,082 weeks (wide-17, W30) | 40 calendars moved k = 27-103 weeks, both ways | **1.64** | **22%** | one website re-dating week (2021-06-11, 814 items, x about 23 sd) dominates; 2005-2019 alone SD 1.16, 7% (wide-17 erratum) |
| SPY daily return on log2(deaths / 25) of aviation accidents (>= 50 deaths), days 0-1, HC1, 4,488 days (wide-20, W31) | 40 calendars moved 23k days, wrapped, both ways | 0.91 | 2% | 34 unscheduled, nearly independent events on daily returns: about normal, slightly narrow |
| TLT next-quarter return on -PDSI (contiguous US drought), Newey-West 3 lags, 276 months (parked-gates-1, W32) | 40 calendars moved k = 13-89 months, both ways | 0.94 | 0% | persistent dose, but placebo t stay inside -1.76 / +1.95; the true t -3.71 ranked 1 (the first pass), then failed its replication R32 |
| 10-year yield change over the next quarter on -PDSI, Newey-West 3 lags, 483 months 1962-2002 (parked-gates-1, R32) | 40 calendars moved k = 13-89 months, both ways | 1.19 | 8% | same dose, 40 other years: wider than W32's |
| GSPC next month on this month's fall x detrended ln(broker customer receivables / equity value), four controls, Newey-West 3 lags, 729 months (parked-gates-1, W33) | 40 earlier-dose calendars, k = 25-103 months (odd) | 0.58 | **30%** | **off-centre**: all 40 placebo t positive (median +1.70, 95% +3.06): an earlier-only family can be biased; the rank is the reference |
| US market (French daily) next month on detrended ln share of newspaper articles with "panic", three price controls, Newey-West 3 lags, 438 months 1927-1963 (panic-words-1, W34) | 40 earlier-dose calendars, k = 25-103 months (odd) | 1.18 | 10% | earlier-only family, centred this time (median -0.10, 5/95% -2.03/+1.47); panic peaks cluster in 1929-1933 |
| Shiller S&P 500 next month (monthly averages) on trailing 12-month mean sunspot number, Newey-West 12 lags, 1,831 months 1871-2023 (wide-21, W35) | 40 calendars moved k = 19-95 months, both ways | 1.16 | 25% | **off-centre** (median +1.25, 95% +2.83, max +3.11): a cyclic dose shifted 4-8 years becomes its own anti-phase, so the family repeats one weak pattern with the opposite sign; about 14 cycles |
| French Mkt-RF of month m+3 on year-on-year growth of EIA industrial electricity sales, Newey-West 3 lags, 619 months 1974-2025 (wide-22, W36) | 40 earlier-dose calendars, k = 25-103 months (odd) | 0.91 | 2% | persistent macro dose, centred (median -0.44, 5/95% -1.38/+1.40); 40 phase-randomised surrogates (shown) are wider: SD 1.10, 10%, smallest -2.62, and rank the true t 3, not 1 |
| Same on yoy growth of publisher D utility electricity production (spliced), 357 months 1926-1955 (wide-22, R36) | 40 earlier-dose calendars, k = 25-103 months (odd) | 0.55 | 0% | narrower than N(0, 1) (5/95% -1.36/+0.60, extremes -1.78/+0.66); phase surrogates SD 1.10 |
| ETH 7-day return from the end of day d+1 on log2(USD stolen / 5 m) of DefiLlama non-exchange thefts >= USD 10 m on day d, controls r7 r30, Newey-West 7 lags, 3,412 days 2016-2025 (wide-23, W37) | 40 earlier-dose calendars, k = 23-920 days (step 23) | 1.02 | 5% | 109 nearly independent event days: about normal, slightly left (median -0.60, 5/95% -1.85/+1.19, min -3.61); phase surrogates SD 1.13 (10%), random-day surrogates SD 1.08 (8%); without the one event not public at its date (LuBian, post hoc) placebo SD 1.02, random-day 0.94 |
| JST next-year log equity return over bills on the Hamilton consumption cycle, country dummies and three controls, Driscoll-Kraay 2 lags, 355 country-years 1904-1947, 14 countries (jst-gates-1, W38) | 20 earlier-dose calendars, k = 4-23 years | 1.06 | 5% | centred (median -0.10, 5/95% -2.00/+1.39, extremes -2.29/+1.82); the returns-side AR bootstrap (SD 1.32, median +0.34) and phase surrogates with shared phases (SD 1.49) are wider |
| Same design on JST `lev` minus its trailing 10-year mean, plus a crisis control, 1,285 country-years 1925-2020, 16 countries (jst-gates-1, W39) | 40 earlier-dose calendars, k = 5-44 years | 1.09 | 12% | **off-centre** (median +0.23, 95% +2.16, max +2.37: k = 20-29 sit near +2, as W33); bootstrap SD 1.09 and phase SD 0.89 are centred |
| Hit country's index minus the other 24 cached markets, 20 sessions from the close of s0+1, on log2(1 + % of the country's place population within a magnitude radius) of declustered M >= 6 shallow quakes, controls r2 r20, market dummies, Driscoll-Kraay 30 days, 168,901 rows, 25 markets, 1998-2025 (wide-24, W40) | 40 calendars moved 23k days, k = +-1..20, both ways | 1.09 | 5% | 79 nearly independent (event, market) pairs, dose acf1 +0.008: about normal (median +0.15, 5/95% -1.95/+1.30, extremes -2.29/+1.80); random-day surrogates SD 1.28 (5%), one draw at +4.77 |
| Country's French USD market minus the other 20 over the six months after a ParlGov mid-term cabinet start (binary monthly dose), own excess 1/3/12-month controls, country dummies, Driscoll-Kraay 6 lags, 9,300 country-months 1976-2022, 18 countries, 171 event months (wide-25, W41) | 40 earlier-dose calendars, k = 25-103 months (odd) | 1.24 | 8% | upper side wide (median +0.14, 95% +2.26, max +3.39): shifts of 31-53 months lean positive, perhaps the 3-5 year election clock; random-month surrogates (shown) centred, SD 1.10, 5% |
| US food industry (French 49 VW Food) minus 60-month beta x market, months m+2..m+4, on -PDSI of the Corn Belt (nClimDiv 361), Newey-West 3 lags, 786 months 1960-2025 (wide-26, W43, provisional id) | 40 calendars moved k = 13-89 months, both ways; 40 phase surrogates (both families: dose acf1 0.94) | 1.10 | 8% | persistent physical dose, centred (median +0.03, 5/95% -1.68/+1.52, extremes -2.28/+2.02); phase surrogates wider: SD 1.25, 15%, extremes -2.97/+2.65 |
| Losing country's index next-session return minus the other cached markets on 1 per World Cup / Euro knockout elimination, market dummies, Driscoll-Kraay 5 days, 122,576 rows, 25 markets, 2006-2025 (wide-26, W18, record-closing) | 40 calendars moved 23k days, k = +-1..20, both ways | 0.87 | 0% | 74 sparse one-day events, dose acf1 -0.001: narrower than normal (median -0.20, 5/95% -1.20/+1.37, extremes -1.77/+2.00) |
| Country's French USD market minus the other French markets, July t+1..June t+2, on one-year log growth of US utility patents (P8's patent release (P14 data)) minus the year's cross-country mean, controls own excess 12/36 months, country dummies, Driscoll-Kraay by year 1 lag, 534 country-years 1993-2020, 20 markets (patent-gate-1, W50) | 12 earlier-dose calendars k = 2..13 years (annual data: too few for 40); 40 IAAFT surrogates per country (both gating) | 1.47 | 17% | 28 annual cross-sections with co-moving outcomes: wide (extremes -2.78 / +3.41, k 11 and k 9); IAAFT surrogates SD 1.28, 12%, extremes -4.21 / +2.19; dose acf1 -0.12 |
| Country's French USD market (US: commercial database) minus the other 20, twelve months after quarter d, on the three-year change of BIS household credit to GDP (P8, as-known from 2016Q2, lagged first vintage before) demeaned across markets, controls own excess 12/36 months, market dummies, Driscoll-Kraay by quarter 6 lags, 3,114 market-quarters 1978-2024, 21 markets (hh-credit-1, W53) | 40 earlier-dose calendars k = 13..52 quarters; 40 IAAFT surrogates per market (both gating) | 1.20 | 18% | **off-centre toward the predicted sign** (median -0.91, 5/95% -2.50/+1.70, extremes -2.64/+1.85; k 27-33 all past -2): a slow wave across k, as W33/W39; IAAFT surrogates centred, SD 1.00, 5%, extremes -2.11/+2.23; dose acf1 0.98 |
| JST local equity excess of year s+2 minus the other JST countries, on the three-year change of 100 thh/gdp demeaned by year, controls own relative excess (s+1; s-1..s+1), country dummies, DK by year 2 lags, 415 country-years, outcome years 1880-1977, 13 countries (hh-credit-1, R53) | 40 IAAFT surrogates per country | 1.02 | 5% | centred (median -0.40, 5/95% -1.62/+1.19, extremes -2.39/+2.19); dose acf1 0.81 |
| Country's French USD market (US: commercial database) minus the other 20, twelve months after quarter d, on the three-year change of BIS credit to non-financial corporations to GDP (P8, as-known from 2016Q2, lagged first vintage before) demeaned across markets, controls own excess 12/36 months, market dummies, Driscoll-Kraay by quarter 6 lags, 3,077 market-quarters 1978-2024, 21 markets (corp-credit-1, W54) | 40 earlier-dose calendars k = 13..52 quarters; 40 IAAFT surrogates per market (both gating) | 1.34 | 35% | **far off-centre toward the predicted sign** (median -1.21, 5/95% -3.44/+0.49, extremes -3.51/+0.58; k 24-37 all past -2, trough at k 33): the same 6-9-year wave as W53; IAAFT surrogates centred, SD 1.06, 2%, extremes -2.52/+1.83; dose acf1 0.94 |
| Country's French USD market (US: commercial database) minus the other 20, twelve months after quarter d, on the three-year real log growth of BIS residential property prices (P8 copy, as-known from 2014Q2, lagged first vintage before) demeaned across markets, controls own excess 12/36 months, market dummies, Driscoll-Kraay by quarter 6 lags, 2,500 market-quarters 1978-2024, 21 markets (house-price-1, W55) | 40 earlier-dose calendars k = 13..52 quarters; 40 IAAFT surrogates per market (both gating) | 0.55 | 0% | **narrow and leaning toward the predicted sign** (median -0.74, 5/95% -1.41/+0.49, extremes -1.58/+0.55; troughs k 31-33 and 48-50, none past -2); t_k rises with rho_k (corr +0.62; rho_k +0.19 at k 13 to -0.14 at k 24-30): the opposite of an echo of the negative true t, which would give a negative correlation; IAAFT surrogates SD 1.18, 8%, median +0.32, extremes -1.87/+2.78; dose acf1 0.96 |
| Country's French USD market (US: commercial database) minus the other 17, twelve months after quarter d, on the log gap of house-price-to-income (Dallas Fed IHPD HPI/PDI) to its trailing 40-quarter mean, from the IHPD release known at d (as-known from 2013Q4, lagged first release hp1102 to 2012Q1; no dose 2012Q2-2013Q3, 108 rows) demeaned across markets, controls own excess 12/36 months, market dummies, Driscoll-Kraay by quarter 6 lags, 2,615 market-quarters 1985-2024, 18 markets (house-value-1, W56) | 40 earlier-dose calendars k = 13..52 quarters; 40 IAAFT surrogates per market (both gating) | 0.77 | 28% | **off-centre toward the predicted sign** (median -1.21, 5/95% -2.54/-0.05, extremes -2.60/+0.06; k 32-41 at or below the true -2.24); those shifts have rho_k -0.02 to -0.06, so not echoes (size bound rho_k x b about +0.005, wrong sign; post hoc corr(t_k, rho_k) +0.34); IAAFT surrogates wide, SD 1.53, 20% past 2; dose acf1 0.97 |
| Country's French USD market minus the other French markets, July t+1..June t+2, on the current-account balance (World Bank WDI, % of GDP) minus its own past five-year mean, demeaned by year (usable from 1 July t+1, fixed lag), controls own excess 12/36 months, country dummies, Driscoll-Kraay by year 1 lag, 710 country-years 1977-2023, 21 markets (wide-33, W57) | 20 earlier-dose calendars k = 2..21 years (rank 1 of 21 needed); 40 IAAFT surrogates per market (both gating) | 1.01 | 0% | centred (median +0.17, 5/95% -1.61/+1.33, extremes -1.79/+1.78); IAAFT surrogates SD 1.00, 2%, median +0.12, extremes -1.77/+2.93; dose acf1 0.54; the true t +1.91 is on the wrong side |
| TLT 4-week return from the close of the first bar >= w + 9 days on ln of the primary dealers' weekly Treasury fails to deliver (NY Fed) minus its mean over the past 52 weeks of the same series segment, four TLT past-return controls, Newey-West 4 lags, 1,021 weeks 2004-03..2025-10 (wide-33, W58) | 40 earlier-dose calendars k = 27..105 weeks (odd); 40 IAAFT surrogates (shown only: dose acf1 0.68) | 0.91 | 12% | **off-centre toward the predicted sign** (median -0.30, 5/95% -2.12/+0.69, extremes -2.44/+0.98: five of the six shifts k 95-105, about two years earlier, past -2); IAAFT surrogates wider, SD 1.45, 18%, extremes -3.19/+3.22; the true t +1.16 is on the wrong side |
| Country's French USD market (US: commercial database) minus the other 17, twelve months after quarter d, on the one-year real log growth of household disposable income (Dallas Fed IHPD RPDI) from the IHPD release known at d (as-known from 2013Q4, lagged first release hp1102 to 2012Q1; no dose 2012Q2-2013Q3) demeaned across markets, controls own excess 12/36 months, market dummies, Driscoll-Kraay by quarter 6 lags, 3,030 market-quarters 1978-2024, 18 markets (wide-34, W59) | 40 earlier-dose calendars k = 13..52 quarters; 40 IAAFT surrogates per market (both gating) | 1.07 | 10% | median -0.44, but the extremes on the **positive** side (5/95% -1.18/+2.21, max +2.66; k 24-27, six to seven years earlier, all past +2) with rho_k pooled and within inside +-0.09 (not echoes; post hoc corr(t_k, rho_k) +0.40); IAAFT surrogates SD 1.09, 5%, median +0.34, extremes -2.18/+1.98; dose acf1 0.72 (a one-year growth); the true t -0.23 sits in the middle of both |
| 10-year par bond (end-of-month H.15 RIFLGFCY10_N.B) excess over French RF, months m+2..m+13, on the DFA-1 (Hurst) exponent of trailing-seasonally-adjusted monthly CPI-U inflation over 120 months minus its past 60-month mean, controls c12, c1, rv, Newey-West 12 lags, 405 months 1991-2024 (wide-35, W60) | 40 earlier-dose calendars k = 25..103 (odd); 40 phase surrogates (gating; IAAFT shown) | 1.13 | 17% | **off-centre against the predicted sign** (median -0.97, 5/95% -2.11/+1.73, extremes -2.61/+2.50; k 25-27 at +2.5 share about 95 of the 120 window months, rho_k +0.26/+0.23, partly echoes); phase surrogates SD 1.24, 10%, median -0.14; IAAFT SD 1.44, 15%, max +4.56; dose acf1 0.88; the true t -0.62 is on the wrong side |
| French Mkt-RF months m+2..m+13 on the lag-1 autocorrelation of weekly ln initial claims (ETA 539 initial claims SA, 2026-12-02 vintage) around a linear trend in the last 52 weeks released by the end of m+1, minus its past 60-month mean, controls c12, c1, rv, Newey-West 12 lags, 405 months 1991-2024 (wide-35, W61) | 40 earlier-dose calendars k = 25..103 (odd); 40 IAAFT surrogates (gating; phase shown) | 1.17 | 7% | centred (median +0.13, 5/95% -1.79/+1.84, extremes -2.13/+2.34); IAAFT SD 1.02, 7%, median -0.19; phase SD 1.23, 5%; dose acf1 0.87; the true t +0.69 sits inside both |
| Equal-weight JST world equity excess over bills (16 markets, drop list of jst-gates-1) of year t+2 on the Kuramoto order parameter of 17 countries' causal growth-cycle phases (JST `rgdpmad`) of year t, controls Y(t+1), world GDP growth of t, mean `eq_dp`, Newey-West 2 lags, 69 annual rows, dose years 1950-2018 (wide-36, W62) | 40 earlier-dose calendars k = 3..42 years; 40 IAAFT surrogates (shown only: dose acf1 0.42; phase shown too) | 1.11 | 5% | centred-to-positive (median +0.37, 5/95% -1.70/+1.76, extremes -2.12/+3.08 at k 20); IAAFT SD 1.32, 10%, median -0.28 (a guess: the dose ends on the 2020 spike, which IAAFT draws may move to one extreme year); phase SD 0.98, 2% |
| Country's 10-year government bond (publisher A monthly-average yield, par-bond rebuild) excess over the local 3-month rate minus the other countries' mean, months m+3..m+14, on the DFA-1 (Hurst) exponent of trailing-seasonally-adjusted monthly BIS CPI inflation over 120 months minus its own past 60-month mean, demeaned across countries, controls own relative excess 12/36 months, country dummies, Driscoll-Kraay by month 18 lags, 2,461 country-months 1991-2024, 7 countries (JP, GB, CH, CA, DE, SE, NO; infl-memory-xc-1, W63, W60's mechanism) | 40 earlier-dose calendars k = 25..103 months (odd); 40 IAAFT surrogates per country (shown only: pooled dose acf1 0.69) | 0.75 | 0% | narrow, leaning slightly against the predicted sign (median -0.42, 5/95% -1.38/+0.91, extremes -1.87/+1.28; k 59-63 at -1.2 to -1.9 with rho_k within inside +-0.05; k 25-33 rho_k +0.12/+0.18); drop Japan 1990-98: median -0.13; IAAFT surrogates SD 1.10, 10%, median 0.00; the true t -0.70 is on the wrong side |
| JST local equity excess over bills of year s on the market's own relative log return (minus the equal-weight cross-section) over years s-4..s-1, year and market dummies, Driscoll-Kraay 2 lags, 1,056 market-years, 16 markets, outcome years 1884-1977 (wide-37, W64) | 1,000 calendar-year permutations of the whole 1880-1977 excess-return matrix (gating; keeps each year's cross-section and the market-dummy bias) | 1.16 | 16% (15% one-sided, t <= -2) | **off-centre toward the predicted sign** (mean t -0.84, 5% -2.84; null b mean -0.022, the market-dummy small-sample bias of a 4-year own-return block); permuted panels keep a median 531 of the 1,056 rows (the war years scatter); the true t -0.54 sits at the 59th percentile; post-review null with the war gaps kept (median 812 rows): SD 1.07, 5% -2.65, 14.3% one-sided, true t at pct 59.5 |
| Equal-weight JST world equity minus government bond log return (16 markets, drop list of jst-gates-1) of year t+2 on the Kuramoto order parameter of 12 countries' causal credit-to-GDP cycle phases (JST `tloans`/`gdp`, 5-year change minus its past 10-year mean) of year t, controls Y(t+1), world GDP growth of t, world credit-cycle level, mean `eq_dp`, Newey-West 2 lags, 66 annual rows, dose years 1952-2017 (wide-38, W65, W62's mechanism) | 40 earlier-dose calendars k = 3..42 years; 40 IAAFT surrogates (both gating; phase shown) | 1.05 | 2% | centred-to-negative (median -0.35, 5/95% -1.60/+1.43, extremes -1.94/+2.67 at k 16); IAAFT SD 1.17, 15%, median -0.07; phase SD 1.13, 5%; dose acf1 0.65; the true t +1.13 ranks 5 and 7 |
| Country's 10-year government bond (publisher A monthly-average yield, par-bond rebuild) excess over the local 3-month rate minus the other countries' mean, months m+3..m+14, on the ln residual SD of an AR(4) of trailing-seasonally-adjusted monthly BIS CPI inflation over 120 months (inflation uncertainty) minus its own past 60-month mean, demeaned across countries, controls own relative excess 12/36 months, country dummies, Driscoll-Kraay by month 18 lags, 2,461 country-months 1991-2024, 7 countries (JP, GB, CH, CA, DE, SE, NO; wide-39, W66, W24's mechanism) | 40 earlier-dose calendars k = 25..103 months (odd); 40 IAAFT surrogates per country (both gating: pooled dose acf1 0.97); 1,000 shared-phase surrogates of the own dose (descriptive) | 0.85 | 0% | centred, narrow (median +0.18, 5/95% -1.58/+0.95, extremes -1.65/+1.07; k 25-33 echo the true t through rho_k +0.49/+0.35; k 89-103 at -0.8 to -1.7 with rho_k -0.07/-0.13, not echoes); IAAFT SD 1.17, 8%, median +0.09; shared-phase null P(\|t\| >= 2) 6.2%, 95% \|t\| 2.11 (near nominal, unlike W53/W56); the true t -1.59 is on the wrong side (rank 40/41, shared-phase percentile 7.0) |
| Mean equal-weight JST world equity minus government bond log return over years t+2..t+4 (jst-gates-1 drop list, >= 8 markets) on B(t), the share of 12 countries whose one-sided HP credit-to-GDP gap (JST `tloans`/`gdp`, unbridged) is in the top tercile of its own past; controls Y(t+1), Y(t), world GDP growth of t; Newey-West 3 lags, 37 annual rows, dose years 1889-1909 and 1919-1934 (wide-41, W68, W51's mechanism) | 40 outcome-forward earlier-dose calendars k = 3..42 years (gating: B(t) against the outcome of t+k+2..t+k+4, no dose exists before the gate); 40 IAAFT surrogates shown (acf1 0.69) | 1.50 | 18% | **off-centre away from the predicted sign** (median +0.45, 5/95% -1.90/+2.47, extremes -2.32 (k 40) / +3.51 (k 25); outcomes reach 1980, across WWII); IAAFT SD 1.09, 2%, median +0.12; phase SD 0.97; dose acf1 0.69; the true t -1.16 ranks 10 |
| Mean equal-weight JST world government bond minus bill log return over years t+2..t+4 (jst-gates-1 drop list, >= 8 markets) on B(t), the share of 16 countries whose `debtgdp` (unbridged) is in the top tercile of its own past; controls Y(t+1), Y(t), world GDP growth of t; Newey-West 3 lags, 46 annual rows, dose years 1880-1909 and 1919-1934 (wide-42, W69) | 40 outcome-forward earlier-dose calendars k = 3..42 years (gating: no dose exists before the gate); 40 IAAFT surrogates (gating: acf1 0.89); phase shown | 2.60 | 48% | **off-centre away from the predicted sign** (median -1.51, 5/95% -6.58/+0.87, extremes -7.61 (k 22) / +1.31 (k 4)): a persistent dose echoes (rho_k +0.69..+0.77 at k 3-10) or mirrors (-0.30..-0.68 at k 21-35) the real pairing; IAAFT SD **3.95**, 62%, median -0.52, 5/95% -5.95/+5.79; phase SD 4.64, 68%; the true t +5.87 ranks 1 and 3 |
| Mean equal-weight JST world equity minus bill log return over years t+2..t+4 (jst-gates-1 drop list, >= 8 markets) on B(t), the share of 16 countries whose JST `unemp` rose from t-1 to t (unbridged, >= 8 flags); controls Y(t+1), Y(t), world GDP growth of t; Newey-West 3 lags, 66 annual rows, dose years 1951-2016 (wide-43, W71, W38's mechanism) | 40 earlier-dose calendars k = 3..42 years (gating; B exists from 1905); 40 IAAFT surrogates shown (acf1 0.38); phase shown | 1.07 | 8% | centred (median -0.01, 5/95% -1.66/+1.62, extremes -2.65 (k 41) / +2.75 (k 19)); echo rho_k inside -0.34..+0.21; IAAFT SD 1.14, 2%, median +0.42; phase SD 1.71, 28%; the true t +1.58 ranks 4 and 4 |
| Country's duration-neutral 5y-10y government curve trade (keyless month-end curves; long 10y, short h x 5y, cash at the 3-month rate) minus the other countries' mean, months m+3..m+14, on W66's inflation-uncertainty dose, controls own relative trade 12/36 months, country dummies, Driscoll-Kraay by month 18 lags, 2,471 country-months 1991-2024, 7 countries (zc-curve-1, W70, W24's mechanism) | 40 earlier-dose calendars k = 25..103 months (odd); 40 IAAFT surrogates per country (both gating: pooled dose acf1 0.966); 1,000 shared-phase surrogates (descriptive) | 0.73 | 0% | leans negative (median -0.51, 5/95% -1.41/+0.99; k 25-33 echo through rho_k +0.48/+0.35 at t_k about +1; k 65-103 at -0.5 to -1.5 with rho_k near 0); IAAFT SD 1.14, 12%, median +0.17; shared-phase P(\|t\| >= 2) 5.3%, 95% \|t\| 2.03; the true t -2.49 is on the wrong side (rank 41/41, percentile 1.5) |
| WTI futures excess return (EIA contract 2 held into contract 1, month ends) over months m+2..m+4 on ln US crude stocks ex SPR (EIA weekly, last week of m) minus the mean of the same month's ln stocks in the five previous years, controls own past 12-month and 1-month return and 12-month realised variance, Newey-West 3 lags, 333 months 1996-03..2023-11 (wide-44, W72) | 40 earlier-dose calendars k = 25..103 months (odd); 40 phase surrogates (gating: dose acf1 0.96; IAAFT shown) | 1.00 | 5% | **off-centre toward the predicted sign** (median -0.71, 5/95% -1.95/+1.01, extremes -2.22 (k 39) / +1.08 (k 63); k 25-45 at -1.3 to -2.2 with rho_k +0.14..+0.26, partly echoes; both era lines (cuts 2009 and 2014-07) FLAG the easy side); phase SD 1.30, 17%, median +0.08; IAAFT SD 1.37, 15%; the true t -0.28 ranks 25 and 13 |
| Each of 21 French markets' USD log excess over the US bill (US: French factors), months m+1..m+12, on B(m), the share of 17 economies whose publisher A harmonised unemployment rate (P8, real-time vintages from 2013-06, the 2013-06-03 vintage with L = m - 4 before) is higher than twelve months earlier (>= 12 flags), common to all markets; controls own excess 12/36 months, market dummies, Driscoll-Kraay by month 18 lags, 9,691 market-months, 482 months 1984-2024 (wide-45, W73, W38's mechanism) | 40 earlier-dose calendars k = 13..52 months; 40 IAAFT surrogates of B (both gating, acf1 0.96); 1,000 shared-phase (S) draws of B, not demeaned (#284 kill condition) | 1.04 | 38% | **off-centre toward the predicted sign** (median +1.46, 5/95% -0.62/+2.68, extremes -1.13/+2.75 at k 33); k 26-40 at +2.0 to +2.75 with rho_k -0.12 to -0.18 (not echoes); IAAFT SD 1.57, 20%, median -0.31; S SD 1.56, P(abs t >= 2) 20.9%, 95% abs t 2.93; the true t +3.42 ranks 1 and 1, S percentile 99.0 |
| Country's ACM 10-year term premium (affine model per country on keyless zero curves CA, CH, GB, US; TP from full-sample parameters, not real-time) minus its own mean of the previous 60 months, relative to the other three, at month m+2, on W66's inflation-uncertainty dose demeaned across the four, country dummies, no other control, Driscoll-Kraay by month 18 lags, 1,636 country-months 1991-2025 (affine-tp-1, W74, W24's mechanism) | 40 earlier-dose calendars k = 61..139 months (odd; clean: real and placebo outcome windows disjoint); 40 IAAFT surrogates per country (both gating: pooled dose acf1 0.980); 1,000 shared-phase surrogates (#284 kill) | **2.14** | **52%** | a slow level outcome against a slow dose: t_k swings from -2.6 (k 61) to +3.5 (k 121) with rho_k +0.12 to -0.37; IAAFT SD 1.51, 12%; shared-phase P(\|t\| >= 2) **22.2%**, 95% \|t\| **3.20**; the true t +0.54 sits mid-null (rank 21/41, percentile 64.1) |
| French Mkt-RF over months m+2..m+4 on the year-on-year log growth of three months of Federal Register RULE documents (API monthly facet, complete from 1995), controls past 12-month and 1-month market excess return and 3-month realised variance, Newey-West 3 lags, 249 months 2004-10..2025-06 (wide-46, W75) | 40 earlier-dose calendars k = 25..103 months (odd, gating); 40 IAAFT surrogates shown (acf1 0.72; phase shown) | 0.91 | 5% | centred (median +0.17, 5/95% -1.49/+1.32, extremes -2.34 (k 95) / +2.43 (k 83)); echo rho_k inside -0.28..+0.29; IAAFT SD 1.25 (12% past abs 2), phase 1.01 (3%) |
| Country's mean French local value-weighted Mkt over months m+1..m+12 on the published SA DG ECFIN industry confidence (Q2 - Q4 + Q5) / 3 of month m, z within country, W114's five controls, country dummies, Driscoll-Kraay by month 12 lags, 2,489 country-months 2006-01..2024-12, 11 countries (ec-industry-1, W117, under W114's mechanism (lead's call); kill-only pass) | 1,000 shared-phase joint surrogates of the dose, seed 8112 (gating); 40 earlier-dose calendars s = 25..103 months on the primary rows (gating) | 1.96 | 37% | slow dose common to all markets (participation ratio 1.50 of 11; outcome 1.44) on an overlapping 12-month outcome: about 27 effective country-years; calendars wide too (median +0.05, 5/95% -3.73/+2.78); true t -4.91 at the null's 0.1st percentile (5% -3.15, 95% abs 3.50) |
| Country's mean French USD value-weighted Mkt over months m+1..m+12 on the cabinet left share at the end of m (ParlGov: seat share of cabinet parties with left_right below 5), own past 12/1-month return and 12-month dividend yield, country and month fixed effects, Driscoll-Kraay by month 12 lags, 9,225 country-months 1976-01..2022-12, 18 countries (partisan-xc-1, W121, card label "W-new"; lead's call: new mechanism, partisan risk-aversion premium (which side is in power), not W27's policy uncertainty nor W41's cabinet-change events, +1 mechanism, +1 gate; fail) | 1,000 shared-phase joint surrogates of the dose, seed 2612 (gating); 40 earlier-dose calendars s = 25..103 months on the primary rows (gating) | 1.19 | 9.7% | shared-phase null centred (median -0.06, 5% -2.03, 95% +1.86, 95% \|t\| 2.34); calendars lean negative (median -1.18, range -2.23..+1.44); long regimes (83 majority-side switches in 18 countries); true t +0.52, rank 14/41, 30th percentile from the top |
| Japan's mean French local value-weighted Mkt over months m+1..m+12 on the TANKAN large-manufacturer business-conditions DI (actual, first published, BOJ API) minus its mean over the previous min(40, available) surveys, dated by release (archive from 2004, conservative rule before), held monthly; dp, JGB term spread and detrended 1-year yield, constant, Newey-West 12 lags, 527 months 1981-02..2024-12 (tankan-xc-1, W122, card label "W-new"; lead's call: under W114's mechanism as W117, +1 gate, no new mechanism; the mechanism has no live gate (W114 killed by R114, W117 by R117); kill-only FAIL) | 1,000 phase surrogates of the quarterly dose, seed 8112 (gating); 40 earlier-dose calendars s = 25..103 months on the 443 calendar rows from 1988-02 (gating) | 1.56 | 20% | one slow quarterly dose (n_eff 24 surveys of 177) on an overlapping 12-month outcome, one market: about 44 effective years; true t -1.30 at the null's 19th percentile (5% -2.62, 95% abs 3.10); calendar rank 19/41 |

\* Pseudo-t: the stored placebo effects divided by the true cell's standard error (effect / t,
from rounded stored values, good to about 5%). These gates stored effects, not placebo t.
Not recoverable from stored output: W15 `cat-claims` (true slope +0.01, t 0.09: the implied
standard error is too imprecise); W14 `wash-sale-echo` and W12 `rmd-december` (no shifted
calendars; W12 used a permutation p, which is already an empirical null).

So: **clustered or autocorrelated designs overstate t by 1.5-2x** (35% of placebos past
|t| 2 instead of 5%); independent-event designs do not. Which one a gate is cannot be told in
advance with confidence, so every gate measures it.

## The procedure (every gate from wide-9 on)

1. **Placebo family in the rule, before any number.** Pick one way to move the events where
   the mechanism predicts nothing, and write it into the rule:
   - shifted calendars: the whole event calendar moved by k x a step that is not a multiple of
     the mechanism's own clock (61 days for storms: not a multiple of the 27-day solar
     rotation; 30 days for scheduled upgrades);
   - whole-year shifts when a seasonal cycle must be kept (ONI moved by k years, hurricane days
     moved to the same date k years away);
   - placebo windows: the same construction anchored at other months (wide-8's turn of year);
   - permutation of the event years when there are only a handful (W12).
   Leave out placebos that share part of the true events (W19 dropped k = 1: ENSO episodes
   span two calendar years).
   **No placebo may use information from the outcome window** (rule added 2026-11-19, see
   "Method change" below). A placebo dose, including any window it is built on (a z-score's
   lookback, a moving sum), must end before the outcome it is paired with starts. For a dose
   that can respond to prices (positioning, flows, issuance, failures, anything F2 can find),
   this rules out backward shifts (a later dose, negative k): use only earlier doses, far
   enough back that the placebo is not a lagged copy of the true dose, or whole-year shifts
   that keep the dose before the outcome. Shifts in both directions stay allowed only for doses
   that prices cannot move (calendars, weather, solar activity, scheduled dates).
2. **At least 20 placebos, 40 by default.** The smallest one-sided p is 1 / (1 + N).
3. **Same statistic, same code path.** The placebo t is computed by the very function that
   computes the true t (a `shift` argument, not a copy).
4. **The rank decides.** Pass needs the true statistic among the 2 highest (or lowest, by the
   predicted sign) of 1 + N: empirical one-sided p = rank / (1 + N), about 0.05 at N = 40.
   Keep t >= 2 as an extra necessary condition; it costs nothing.
5. **Report the null's width every time.** Every gate result prints the placebo t's standard
   deviation, the share with |t| >= 2, the 5/50/95% quantiles and the extremes, next to the
   true t. That is the design diagnostic the next reader needs.
6. **Shown cells inherit the null.** A shown cell with |t| 2.5-3.5 in a design whose placebo
   SD is near 2 is ordinary, and is written as "noted only", never as a lead. A shown cell that
   looks like a lead needs its own placebo before anyone writes "lead" (wide-8 did this for the
   turn-of-year cell: t 3.9 in the pooled table, rank 6 of 154 in the one-window null).
7. **State the smallest honest p, and label kill-only gates** (replaces the old step 7,
   2026-11-19). The card's p must beat the family bar (p < 0.00139) and the register's
   (p <= 4.9e-5 at 2,904 tries). A rank among 40 placebos bottoms at 0.024, and reading t
   against the placebos' median and SD at N(0, 1) (the old step 7) extrapolates a 40-draw
   scale about four SDs into a tail this method has measured as heavy (W19's -5.93 among 40,
   the wide-8 null's +8.9 among 153): that p is not valid. A block bootstrap by event cluster
   cannot reach 1e-4 honestly either when there are only 8-20 independent episodes. So each
   gate writes into its rule, before any number: the number of independent episodes (years,
   swings, crises) and the smallest p its design can honestly reach (at best about
   1 / (number of distinct placebo or bootstrap outcomes), and never below what the episode
   count supports). If that p is above the card bar, the gate is labelled **kill-only**: a
   fail kills the idea; a pass only says "not dead yet" and needs a new design with more
   independent episodes (other markets, other periods, more events) before any card. **A
   clustered design with about 10 independent episodes is kill-only.**

## Earlier verdicts re-read under the placebo null

All from the stored outputs (`research/results/*.md`, the write-ups); nothing rerun.

| Gate (run) | Gate statistic as stored | Null used then | Under a placebo null | Verdict |
|---|---|---|---|---|
| FOMC pre-announcement drift (ann-1) | SPY day 0 minus other days 2015-2025: -0.8 bps (Welch t -0.06) | N(0, 1) | negative sign: no placebo can make it pass | dead, unchanged |
| `critical-slowing` (wide-6) | slopes: tauAC1 +0.039 (t 1.44) in-sample, +0.003 (0.12) after; tauVAR -0.019 (-0.53), +0.040 (1.82); needed t >= 2.24 in both periods | N(0, 1) (Driscoll-Kraay) | each indicator misses in at least one period by sign or t below 1.5; a wider null only raises the bar | dead, unchanged |
| `lunar` W3 (wide-6) | +1.6 bps a day (t 0.43) | 28 phase shifts (rank 12 of 29) | already placebo-ranked | dead, unchanged |
| `rmd-december` W12 (wide-7) | excess -0.06% (wrong sign) | permutation p 0.51 | already empirical | dead, unchanged |
| `festival-gold` W13 (wide-7) | -1.9 bps a day (t -0.30) | 15 weekly shifts (rank 10) | already placebo-ranked | dead, unchanged |
| `wash-sale-echo` W14 (wide-7) | echo slope -0.003 (t -0.07) / +0.023 (t 0.43) | N(0, 1), year-clustered | t far below any bar | dead, unchanged |
| `geomagnetic-storm` W16 (wide-8) | +18.2 bps (t +2.46), wrong sign | 30 shifted calendars (rank 29 of 31) | already placebo-ranked | dead, unchanged |
| `cat-claims` W15 (wide-8) | +0.01 per category (t 0.09) | 22 shifted calendars (rank 8 of 23) | already placebo-ranked | dead, unchanged |
| `enso-commodity` W19 (wide-9) | -2.5 points per degree (t -0.92) | 40 placebos (rank 32 of 41) | this procedure | dead |
| `fork-premium` W17 (wide-9) | +0.7% (t 0.23) | 40 placebos (rank 19 of 41) | this procedure | dead |

**No verdict changes.** Every gate failed with its main statistic of the wrong sign or with
|t| < 1.5, and a placebo null at least as wide as N(0, 1) (the only exception measured, W13's
0.59 from 14 placebos, was already rank-judged) can only make a pass harder. The re-reading
changes the weight of the **shown** cells, not the verdicts:

- wide-7's turn-of-year cell (t 3.9): already re-read by wide-8 (rank 6 of 154); kept only as a
  forward test with 8% power.
- ann-1's TLT on FOMC days after 2015 (+26.5 bps, t 2.3, one of about 70 cells, in-sample for
  its own paper) and BTC (t 2.1 with a sign flip): independent daily events, so the normal null
  may be roughly right there, but one of 70 cells at t 2.3 is what chance gives. Noted only, as
  ann-1 said.
- wide-6's raw rising-variance effect (S&P 500 t 2.6, Driscoll-Kraay on overlapping 21-day
  windows, the clustered kind): would need its own placebo; it also vanishes with a volatility
  control. Noted only.
- wide-8's W15 TLT cell (t -3.0, season-clustered landfalls) and wide-9's W19 SLV (t 3.25) and
  GLD (t 2.61): clustered designs, no placebo computed; inside the range of the measured nulls
  (wide-8 95%/2%: +3.33/-4.26; W19 extremes -5.93/+2.84). Noted only.

None of the earlier gates was near a pass, so nothing here asks for a rerun. If a later lane
wants the table above to carry placebo t for W14, W15 and the shown cells, each is one cheap
rerun with a `shift` argument added; that is optional, not a correction.

## Method change, 2026-11-19 (lane `gate-null-2`, from review-2)

The independent review `review-2` (`research/reviews/review-2.md` on branch `review-2`, section
5) found two faults in this note, both fixed above:

1. **Backward shifts look into the outcome.** W22 (wide-11) moved a price-responsive dose (the
   hedging-pressure z, 156-week window) both ways. For negative k the placebo dose is z from
   27-103 weeks *later*, whose window contains the outcome weeks, and hedgers add to their net
   short after rallies. The placebo t are lopsided: the 20 backward shifts average **+0.74**
   (the ten nearest, k = -27..-63, all at least +0.83), the 20 forward shifts **-0.39** (none
   above +0.65), and all three placebos with t >= 2 are backward (k = -27: +2.52, -31: +3.41,
   -55: +2.20) (review-2, 5b). Such a null is too wide on the side a true effect would need,
   so it would fail a real effect. Step 1 now forbids it.
2. **Step 7 was invalid** (extrapolating 40 placebos to p 1e-4). Replaced by "state the
   smallest honest p; kill-only when it is above the card bar".

Old gates are not re-run. The table lists every gate verdict so far, whether its placebos used
backward shifts of a dose that prices can move, and whether the verdict could flip.

| Gate (run, branch) | Placebos | Backward shift of a price-responsive dose? | True statistic | Could the verdict flip? |
|---|---|---|---|---|
| ann-1 FOMC drift | none, N(0, 1) | no | t -0.06 | no: wrong side |
| `critical-slowing` (wide-6) | none, N(0, 1) | no | t < 1.5 or wrong sign in a period | no |
| W3 `lunar` (wide-6) | phase shifts, both ways | no: a calendar | t +0.43 | no: t < 2 |
| W12 `rmd-december` (wide-7) | permutation of years | no | wrong sign | no |
| W13 `festival-gold` (wide-7) | weekly shifts | no: a calendar | t -0.30 | no |
| W14 `wash-sale-echo` (wide-7) | none (year-clustered N(0, 1)) | no | t -0.07 / +0.43 | no |
| W15 `cat-claims` (wide-8) | k = -11..11 shifts | no: landfalls | t +0.09 | no |
| W16 `geomagnetic-storm` (wide-8) | k x 61 days, both ways | no: solar activity | t +2.46, wrong sign | no |
| W17 `fork-premium` (wide-9) | k x 30 days, both ways | no: scheduled upgrades | t +0.23 | no |
| W19 `enso-commodity` (wide-9) | k = 2..41 years, earlier only | no | t -0.92 | no |
| `seasonal-20y` (survey-7) | 40 month-index shifts off the annual cycle, lags 13 months or more | no: earlier lags only | t +0.19, rank 31 | no: t < 2 |
| W20 Fed purchase dose (wide-10) | k = 3..27 days, both ways | judged no: purchases follow a schedule announced ahead | t +0.37, rank 11 | no: t < 2 |
| W21 stablecoin issuance (wide-10) | k = 3..22 weeks, both ways | **yes**: issuance runs high in bull markets (placebo median +0.85) | t +1.06, rank 17 | no: t < 2 |
| W22 hedging pressure (wide-11) | k = 27..103 weeks, both ways | **yes** (above) | t +0.49 | no: t < 2 |
| W23 custody flow (wide-12) | as W22 | **yes**: holdings follow TLT's same-week return | t -1.20, wrong sign | no |
| W24 inflation dispersion (wide-12) | k = 7..45 quarters, both ways | possible (survey dispersion may follow yields) | t -0.75, wrong sign | no |
| W25 `act-haven` (wide-13) | k = 27..103 weeks; earlier half also reported | yes, weakly (26-52-week link) | t -1.02, wrong sign | no |
| W26 `failure-premium` (wide-13) | k = 27..103 weeks; earlier half also reported | **yes**: failures follow XLF (t -3.87) | t -0.48, wrong sign | no |
| weather-1 `hdd-gas` (#116) | 40 derangements of winters | no: weather | t -0.29, rank 19 | no |
| weather-2 `cpc-revision` (#117) | 40 derangements of 13 winters | no: weather forecasts | t -0.68, wrong sign, rank 36 | no |
| W27 `congress-workload` (wide-15) | k = 27..105 weeks, earlier only | not used (earlier only, as step 1 asks) | t -0.19, wrong sign, rank 25 | no |
| W28 `refund-runoff` (wide-15) | k = 27..103 weeks, both ways | no: refunds do not answer prices (feedback t -1.20 .. +1.08) | t +1.44, rank 7 | no: t < 2 |
| W29 `temperature-premium` (wide-17) | k = 13..89 months, both ways | no: temperature does not answer prices | t +1.63, rank 9 | no: t < 2 |
| W30 `outbreak-premium` (wide-17) | k = 27..103 weeks, both ways | no: WHO reporting does not answer prices | t +1.68, rank 9 | no: t < 2 |
| W31 `air-disaster-mood` (wide-20) | 23k days wrapped, k = ±1..20, both ways | no: accidents do not answer prices | t -0.59, rank 10 | no: t > -2 |
| W32 `drought-inflation` (parked-gates-1) | k = 13..89 months, both ways | no: drought does not answer prices | t -3.71, rank 1: **pass (kill-only)** | killed by its replication R32 (1962-2002: t -0.19, rank 21) |
| R32, replication of W32 (parked-gates-1, `cards/parked-gates-1b.md`) | k = 13..89 months, both ways | no: drought does not answer prices | 10-year yield 1962-2002: t -0.19 (predicted > 0), rank 21 | no: t < 2; W32 dead |
| W33 `margin-susceptibles` (parked-gates-1) | k = 25..103 months, earlier only | not used (earlier only, as step 1 asks) | t +0.05, rank 41 | no: t < 2 |
| W34 `panic-words` (panic-words-1) | k = 25..103 months, earlier only | not used (earlier only, as step 1 asks) | t +1.19 (predicted < 0), rank 37 | no: wrong sign |
| W35 `solar-max-recession` (wide-21) | k = +-19..95 months (step 4), both ways | no: the sun does not answer prices | t -0.87, rank 3 | no: t > -2 |
| W36 `grid-load-premium` (wide-22) | k = 25..103 months, earlier only | not used (earlier only, as step 1 asks) | t -2.31, rank 1, post-sample b < 0: **pass (kill-only)** | killed by its replication R36 (1926-1955: t -0.32, rank 13) |
| R36, replication of W36 (wide-22, `cards/wide-22b.md`) | k = 25..103 months, earlier only | not used | t -0.32 (predicted < 0), rank 13 | no: t > -2; W36 dead (low power: see `wide-22.md`) |
| W37 `hack-drift` (wide-23) | k = 23..920 days, earlier only | not used (earlier only, as step 1 asks: the loot scales with prices) | t +0.68 (predicted < 0), rank 38; post hoc without LuBian (USD 3.5 bn, not public at its listed date) t -0.01, rank 31 | no: t near 0 (the positive sign is one event) |
| W38 `consumption-cycle` (jst-gates-1) | k = 4..23 years, earlier only | not used (earlier only, as step 1 asks) | t -1.88, rank 3 of 21 | no: fails t and rank; the predicted sign shows only for the same-year dose, which a real-time reader could not have had (dose of year t-1: t -0.57) |
| W39 `bank-capital-premium` (jst-gates-1) | k = 5..44 years, earlier only | not used | t +0.17 (predicted < 0), rank 19 | no: wrong sign |
| W40 `quake-drift` (wide-24) | k = +-23..460 days, both ways | no: earthquakes do not answer prices | t +0.38 (predicted < 0), rank 24; random-day rank 28 | no: wrong sign |
| W41 `cabinet-collapse` (wide-25) | k = 25..103 months, earlier only | not used (earlier only, as step 1 asks: governments fall after bad markets) | t -1.74 (predicted > 0), rank 41 of 41; random-month rank 39 | no: wrong sign |
| W43 `drought-food-margin` (wide-26) | k = +-13..89 months, both ways, plus 40 phase surrogates | no: drought does not answer stock prices | t +0.07 (predicted < 0), rank 22; surrogate rank 23 | no: wrong sign |
| W18 `elimination-mood` (wide-26, record-closing) | k = +-23..460 days, both ways | no: match results do not answer prices | t -0.95, rank 6 | no: t > -2 |
| W44 `revision-noise` (wide-27) | k = 25..103 months, earlier only, plus 40 phase surrogates (both gating) | not used (earlier only) | t +0.24 (predicted > 0), rank 23; surrogate rank 19 | no: t < 2 |
| W41n `cabinet-drift` (w41-neg-1, counted under W41's mechanism) | k = 2..21 years, earlier only, plus an AR-preserving bootstrap | not used | b -2.895, t -1.27, rank 5 of 21 earlier-dose calendars; bootstrap p 0.140 | no: t > -2; dead |
| W45 `arms-fear` (wide-28) | k = 25..103 months, earlier only, plus 40 IAAFT surrogates (both gating) | not used (earlier only) | t +3.50, rank 2; surrogate rank 2: **pass (kill-only)** | killed by its replication R45 (2000-2008: t +0.54, rank 13) |
| R45, replication of W45 (wide-28, `cards/wide-28.md`) | 40 IAAFT surrogates (shifts cannot be built) | not used | t +0.54 (predicted > 0), rank 13 (17 among phase surrogates) | no: t < 2; W45 dead (phase surrogates would have ranked the gate 1, so IAAFT was the stricter family) |
| W46 `ipo-heat` (wide-29) | k = 25..103 months, earlier only, plus 40 phase surrogates (both gating) | not used (earlier only) | t -1.09 (predicted < 0), rank 10; surrogate rank 14 | no: t > -2 |
| W47 `payout-ratio` (wide-30) | k = 25..103 months, earlier only, plus 40 IAAFT surrogates (both gating) | not used (earlier only) | t +0.80 (predicted > 0), rank 18; surrogate rank 20 | no: t < 2 |
| W48 `inventory-build` (wide-31) | k = 25..103 months, earlier only, plus 40 phase surrogates (both gating) | not used (earlier only) | t +0.58 (predicted < 0), rank 26; surrogate rank 29 | no: wrong sign |
| W49 `bank-births` (wide-31) | k = 25..103 months, earlier only, plus 40 IAAFT surrogates (both gating) | not used (earlier only) | t -1.20 (predicted < 0), rank 14; surrogate rank 6 | no: t > -2 |
| W50 `patent-surge` (patent-gate-1) | k = 2..13 years, earlier only (rank 1 of 13 needed), plus 40 IAAFT surrogates (both gating) | not used (earlier only) | t +0.39 (predicted > 0), rank 4 of 13; surrogate rank 12 of 41 | no: t < 2 |
| W51 `card-credit` (wide-32) | k = 25..103 months, earlier only, plus 40 phase surrogates (both gating) | not used (earlier only) | t -0.42 (predicted < 0), rank 16; surrogate rank 16 | no: t > -2 |
| W53 `hh-credit` (hh-credit-1, counted under W51's mechanism) | k = 13..52 quarters, earlier only, plus 40 IAAFT surrogates per market (both gating) | not used (earlier only) | t -2.71 (predicted < 0), rank 1; surrogate rank 1: **pass (kill-only)**; shifted null off-centre (median -0.91, min -2.64) | killed by its replication R53 (JST 1880-1977: t +0.73, rank 31) |
| R53, replication of W53 (hh-credit-1, `cards/hh-credit-1.md`) | 40 IAAFT surrogates per country | not used | t +0.73 (predicted < 0), rank 31 | no: wrong sign; W53 dead |
| W54 `corp-credit` (corp-credit-1) | k = 13..52 quarters, earlier only, plus 40 IAAFT surrogates per market (both gating) | not used (earlier only) | t -1.20 (predicted < 0), rank 21; surrogate rank 7 | no: fails t and both ranks; R54 not run |
| W55 `house-price` (house-price-1) | k = 13..52 quarters, earlier only, plus 40 IAAFT surrogates per market (both gating) | not used (earlier only) | t -1.37 (predicted < 0), rank 5; surrogate rank 5 | no: fails t and both ranks; R55 not run |
| W56 `house-value` (house-value-1, counted under W55's mechanism) | k = 13..52 quarters, earlier only, plus 40 IAAFT surrogates per market (both gating) | not used (earlier only) | t -2.24 (predicted < 0), rank 11; surrogate rank 4 | no: fails both ranks; R56 not run |
| W57 `deficit-premium` (wide-33) | k = 2..21 years, earlier only (rank 1 of 21 needed), plus 40 IAAFT surrogates per market (both gating) | not used (earlier only) | t +1.91 (predicted < 0), -t rank 21 of 21; surrogate rank 40 of 41 | no: wrong sign; R57 not run |
| W58 `settlement-fails` (wide-33) | k = 27..105 weeks (odd), earlier only; 40 IAAFT surrogates shown only (acf1 0.68) | not used (earlier only) | t +1.16 (predicted < 0), -t rank 41; surrogate rank 34 | no: wrong sign; R58 not run |
| W59 `income-growth` (wide-34, counted under W38's mechanism) | k = 13..52 quarters, earlier only, plus 40 IAAFT surrogates per market (both gating); a dose with one more year of lag for the 8 interpolated markets must pass too | not used (earlier only) | t -0.23 (predicted < 0), rank 23; surrogate rank 14; one more year of lag t -0.38 | no: fails t and both ranks; R59 not run |
| W60 `inflation-memory` (wide-35) | k = 25..103 months (odd), earlier only, plus 40 phase surrogates (both gating; IAAFT shown) | not used (earlier only) | t -0.62 (predicted > 0), rank 15; surrogate rank 31 | no: wrong sign; R60 not run |
| W61 `claims-slowing` (wide-35) | k = 25..103 months (odd), earlier only, plus 40 IAAFT surrogates (both gating; phase shown) | not used (earlier only) | t +0.69 (predicted > 0), rank 16; surrogate rank 6 | no: t < 2; R61 not run |
| W62 `cycle-sync` (wide-36) | k = 3..42 years, earlier only; 40 IAAFT surrogates shown only (acf1 0.42) | not used (earlier only) | t -0.21 (predicted > 0), rank 26 of 41; surrogate rank 20 | no: wrong sign; R62 not run |
| W63 `inflation-memory` across countries (infl-memory-xc-1, counted under W60's mechanism) | k = 25..103 months (odd), earlier only; 40 IAAFT surrogates per country shown only (pooled acf1 0.69) | not used (earlier only) | t -0.70 (predicted > 0), rank 24 of 41; surrogate rank 29 | no: wrong sign; R63 not run |
| W64 `country-reversal` (wide-37) | 1,000 calendar-year permutations (gating) plus a tercile book with a circular block bootstrap (gating) | not used (permutation) | t -0.54 (predicted < 0), percentile 59.3; book Sharpe -0.10, z -0.95 | no: fails all three conditions; no third sample fixed |
| W65 `fincycle-sync` (wide-38, counted under W62's mechanism) | k = 3..42 years, earlier only, plus 40 IAAFT surrogates (both gating; phase shown) | not used (earlier only) | t +1.13 (predicted > 0), rank 5 of 41; surrogate rank 7 | no: t < 2 and both ranks; R65 not run |
| W66 `inflation-uncertainty` across countries (wide-39, counted under W24's mechanism) | k = 25..103 months (odd), earlier only; 40 IAAFT surrogates per country (both gating, pooled acf1 0.97); shared-phase percentile shown | not used (earlier only) | t -1.59 (predicted > 0), rank 40 of 41; surrogate rank 36; shared-phase percentile 7.0 | no: wrong sign; R66 not run |
| W68 `credit-boom-breadth` (wide-41, counted under W51's mechanism) | k = 3..42 years, outcome-forward earlier-dose calendars (gating); 40 IAAFT surrogates shown (acf1 0.69) | not used (earlier only) | t -1.16 (predicted < 0), rank 10 of 41; surrogate rank 7 | no: t > -2 and rank; R68 not run |
| W69 `debt-breadth` (wide-42) | k = 3..42 years, outcome-forward earlier-dose calendars, plus 40 IAAFT surrogates (both gating, acf1 0.89; phase shown) | not used (earlier only) | t +5.87 (predicted > 0), rank 1 of 41; surrogate rank 3 | no: IAAFT rank 3 > 2; R69 not run |
| W70 `inflation-uncertainty-curve` (zc-curve-1, counted under W24's mechanism) | k = 25..103 months (odd), earlier only; 40 IAAFT surrogates per country (both gating, pooled acf1 0.966); shared-phase descriptive percentile; #284 extra kill condition, fails | not used (earlier only) | t -2.49 (predicted > 0), rank 41 of 41; surrogate rank 40; shared-phase percentile 1.5 | no: wrong sign; #284 S-null condition fails too |
| W71 `contraction-prevalence` (wide-43, counted under W38's mechanism) | k = 3..42 years, earlier only (gating); 40 IAAFT surrogates shown (acf1 0.38; phase shown) | not used (earlier only) | t +1.58 (predicted > 0), rank 4 of 41; surrogate rank 4 | no: t < 2 and rank; R71 not run |
| W72 `storage-premium` (wide-44) | k = 25..103 months (odd), earlier only, plus 40 phase surrogates (both gating, acf1 0.96; IAAFT shown) | not used (earlier only) | t -0.28 (predicted < 0), rank 25 of 41; surrogate rank 13 | no: t > -2 and both ranks; R72 not run |
| W73 `contraction-prevalence-monthly` (wide-45, counted under W38's mechanism) | k = 13..52 months, earlier only; 40 IAAFT surrogates of the common dose (both gating, acf1 0.96); #284 S-null kill condition (S 95% abs t 2.93) | not used (earlier only) | t +3.42 (predicted > 0), rank 1 of 41; surrogate rank 1; S percentile 99.0 | **pass (kill-only)**; killed by its replication R73 (1971-1983, US outcome: t +0.97, rank 11) |
| R73, replication of W73 (wide-45, `cards/wide-45.md`) | 40 IAAFT surrogates (shifts cannot be built) | not used | t +0.97 (predicted > 0), rank 11 | no: t < 2 and rank; W73 dead |
| W74 `inflation-uncertainty-tp-level` (affine-tp-1, counted under W24's mechanism) | k = 61..139 months (odd), earlier only, clean offsets; 40 IAAFT surrogates per country (both gating, pooled acf1 0.980); #284 S-null kill (95% \|t\| 3.20) | not used (earlier only) | t +0.54 (predicted > 0), rank 21 of 41; surrogate rank 18; shared-phase percentile 64.1 | no: fails t, both ranks and the S-null condition; no replication sample |
| W75 `rule-intensity` (wide-46, counted under W27's mechanism) | k = 25..103 months (odd), earlier only (gating); 40 IAAFT surrogates shown (acf1 0.72; phase shown) | not used (earlier only) | t -0.26 (predicted > 0), rank 30 of 41; surrogate rank 31 | no: wrong sign; no replication sample |
| W76 `curve-carry` (wide-47, counted under `ts-carry`'s mechanism) | k = 25..103 months (odd), earlier only, clean offsets; 40 IAAFT surrogates per country (both gating, pooled acf1 0.921); #284 S-null kill (95% \|t\| 2.99) | not used (earlier only) | t +2.67 (predicted > 0), rank 1 of 41; surrogate rank 1; shared-phase percentile 96.1 | no: fails the S-null condition alone (t 2.67 <= 2.99); kill-only; R76 not run by wide-47 (run after the fail by par-carry-1, row below) |
| R76, replication-type test of W76 on the par countries (par-carry-1, `cards/par-carry-1.md`; run after W76's fail, W76's full gate incl. the S kill) | k = 25..103 months (odd), earlier only, clean offsets; 40 IAAFT surrogates per country (both gating, pooled acf1 0.833); #284 S-null kill (95% \|t\| 2.69) | not used (earlier only) | t +1.25 (predicted > 0), rank 12 of 41; surrogate rank 9; shared-phase percentile 82.4 | no: fails t, both ranks and the S-null condition; not confirmed; W76 stays dead |
| W77 `employment-turnover` (wide-48, counted under W38's mechanism) | k = 25..103 months (odd), earlier only; 40 phase surrogates (both gating, acf1 0.939; IAAFT shown) | not used (earlier only) | t +1.42 (predicted > 0), rank 8 of 41; surrogate rank 7 | no: t < 2 and both ranks (row added by tp-rt-gate-1 from `wide-48.md`) |
| W78 `tp-realtime-return` (tp-rt-gate-1, counted under `ts-carry`'s mechanism) | k = 25..103 months (odd), earlier only (W66's offsets); 40 IAAFT surrogates per country (both gating, pooled acf1 0.883); #284 S-null kill (95% \|t\| 3.34) | not used (earlier only) | t -0.35 (predicted > 0), rank 26 of 41; surrogate rank 27; shared-phase percentile 40.9 | no: wrong sign, both ranks and the S kill; full-span TP dose (shown, look-ahead) t +2.57 at its own S percentile 98.3, 95% \|t\| 2.58 |
| W79 `term-spread-unseen` (spread-unseen-1, counted under `ts-carry`'s mechanism; two single series, passes only if both pass) | k = 25..103 months (odd), earlier only, clean offsets; 40 IAAFT surrogates per country (both gating, acf1 US 0.917, JP 0.976); no S kill (not a panel); #272 regime line US n/a, JP FLAG (easy side) | not used (earlier only) | US t +1.70 (predicted > 0), rank 1 of 41; surrogate rank 7. JP t +3.16, rank 1 of 41; surrogate rank 1 | no: the US leg fails t and the IAAFT rank; the JP leg passes all its conditions (a JP-only gate would have been a kill-only pass) |
| R64, replication-type test of W64's carded shown skip-year cell (dose s-5..s-2) on a third sample: eight emerging markets outside JST and P21, USD price returns, 175 market-years 2003-2024 (reversal-3rd-1, `cards/reversal-3rd-1.md`; run after W64's fail, W64's three conditions unchanged) | 1,000 calendar-year permutations (gating, seed 3764) plus a tercile book with a circular block bootstrap (gating) | not used (permutation) | t -0.96 (predicted < 0), percentile 46.6 (null centre t -0.89, 5% -2.86); book Sharpe -0.03, z -0.25 | no: fails all three conditions; the skip-year lead is closed (not replicated); W64 stays dead |

W23-W26 rows sit on branches made after this one (`wide-12`, `wide-13`); the facts are read
from their write-ups. weather-2 (#117) uses winter derangements (allowed) but its "bar, if the
gate passes" section leans on the old step 7; with 13 winters it is kill-only.

The table holds all **78 gates** of the family count (`parked-gates-1.md`, "Family count";
family after summary-6's correction: 101 mechanisms, 29 tested by a strategy, 28 gates;
panic-words-1 adds W34, wide-21 adds W35, wide-22 adds W36 and its replication R36, wide-23
adds W37, jst-gates-1 W38 and W39, wide-24 W40, wide-25 W41, wide-26 W43 and the first gate of
wide-8's W18, wide-27 W44, w41-neg-1 W41n, wide-28 W45 and its replication R45, wide-29 W46, wide-30 W47, wide-31 W48 and W49, patent-gate-1 W50, wide-32 W51, hh-credit-1 W53 (W51's mechanism) and its replication R53, corp-credit-1 W54, house-price-1 W55, house-value-1 W56 (W55's mechanism), wide-33 W57 and W58, wide-34 W59 (W38's mechanism), wide-35 W60 and W61, wide-36 W62, infl-memory-xc-1 W63 (W60's mechanism), wide-37 W64, wide-38 W65 (W62's mechanism), wide-39 W66 (W24's mechanism), wide-41 W68 (W51's mechanism), wide-42 W69, zc-curve-1 W70 (W24's mechanism), wide-43 W71 (W38's mechanism), affine-tp-1 W74 (W24's mechanism), wide-44 W72 (W22's mechanism), wide-45 W73 (W38's mechanism) and its replication R73, wide-46 W75 (W27's mechanism), wide-47 W76 (`ts-carry`'s mechanism), par-carry-1 R76 (`ts-carry`'s mechanism, after W76's fail), wide-48 W77 (W38's mechanism), tp-rt-gate-1 W78 (`ts-carry`'s mechanism), spread-unseen-1 W79 (`ts-carry`'s mechanism); W42, W52 and W67 are unused: **127 mechanisms, 29 tested by a strategy, 78 gates,
family bar p < 0.10 / 127 = 0.00079**; the "Count after" paragraphs below give each step):
the 11 through survey-7 (ann-1, wide-6 x 2, wide-7 x 3, wide-8 x 2, wide-9 x 2, survey-7), W20-W26,
weather-1 and weather-2, W27-W41, W41n, W43, W44, W45, W46, W47, W48, W49, W50, W51, W53, W54, W55, W56, W57, W58, W59, W60, W61, W62, W63, W64, W65, W66, W68, W69, W70, W71, W72, W73, W74, W75, W76, W77, W78, W79, W18 and the replications R32, R36, R45, R53 and R73, and the post-fail confirmation R76 (summary-6 added the
`seasonal-20y`, weather-2 and R32 rows from their write-ups, 2026-11-25). Five passed (W32, W36,
W45, W53 and W73, all kill-only), and each was killed by its replication (R32, R36, R45, R53, R73).

**No verdict can flip, and dead ideas stay dead.** A gate passes only if the true t is at least
2 with the predicted sign *and* ranks among the top 2 of 41. Removing contaminated placebos can
only narrow the null on the side that matters, so it could turn a fail into a pass only where
the true t cleared 2 with the right sign and the rank alone failed. No gate is in that position:
every one failed on its own t (wrong sign or t < 2), except W32 (parked-gates-1) and W36
(wide-22), which passed outright and were killed by their replications R32 and R36. W69 (wide-42) cleared t 2 and failed on the IAAFT rank alone; its placebos (outcome-forward k >= 3, IAAFT) contain no outcome-window placebo, so the argument does not touch it. Where a null is widened instead (stricter
placebos, kill-only labels), passing only gets harder. The clustered gates above (few episodes:
W15, W16, W19, W21-W26, weather-1) would be kill-only by the new step 7, so the count "19 tested, none passed" (19 gates then; 40 now, two kill-only passes, both killed by replication) is weaker evidence against
borrowed ideas than it sounds, because several gates had little power by design (review-2, 5d).

## First pass, and what the procedure did with it (parked-gates-1, 2026-11-25)

W32 `drought-inflation` was the first gate in this record to pass (TLT on -PDSI, t -3.71, rank 1
of 41, 2002-2025). Step 7 labels such a pass "not dead yet" and asks for a new design with more
independent episodes. That design (R32, `cards/parked-gates-1b.md`) was carded after the W32
number and before its own: the same dose on the 10-year yield over 1962-2002, the 40 years
before TLT. It failed (t -0.19, rank 21 of 41), and the mechanism's first link (drought, then
higher food prices) was absent in both periods. So a persistent monthly dose passed one
20-year period on a narrow-looking null (placebo SD 0.94) and showed nothing in the 40 years
before: a narrow placebo null does not make a 20-year sample of a slow dose rich in independent
episodes. Keep the replication step for every future pass.

**Count after W34 (panic-words-1, 2026-11-25).** One mechanism and one gate added to the count
above (summary-6, #191: 101 mechanisms, 29 tested by a strategy, 28 gates): **102 mechanisms, 29
tested by a strategy, 29 gates**; W34 failed (wrong sign), so still one kill-only pass (W32,
killed by R32) and every gated idea dead. Family bar p < 0.10 / 102 = 0.00098.

**Count after W35 (wide-21, 2026-11-25; renumbered from W34 at merge, its card says W34
(provisional)).** One more mechanism and gate: **103 mechanisms, 29 tested by a strategy, 30
gates**; W35 failed (t -0.87 > -2), so still one kill-only pass (W32, killed by R32) and every
gated idea dead. Family bar p < 0.10 / 103 = 0.00097.

**Count after W36 (wide-22, 2026-11-25; ids provisional, parallel lanes may take W36).** One
more mechanism and two more gates (W36 and its replication R36, counted as R32 was): **104
mechanisms, 29 tested by a strategy, 32 gates, two kill-only passes (W32, W36), each killed by
its replication (R32, R36)**; every gated idea dead. Family bar p < 0.10 / 104 = 0.00096.
Both passes were persistent monthly macro doses on a narrow placebo null (SD 0.91-0.94); for
W36 a phase-randomised surrogate family (shown, not gating) was wider (SD 1.10) and ranked the
true t 3 of 41, a miss. Suggestion for the lead (not adopted): for persistent macro doses,
require the rank in both families.
#197 `fx-value-real-1` (merged 2026-11-25) is treated as part of #170's style-book mechanism (a
better currency-value definition for the same book), not a new mechanism, so 104 / 29 stands.

**Count after W37 (wide-23, 2026-11-25).** One more mechanism and gate after W36/R36:
**105 mechanisms, 29 tested by a strategy, 33 gates, two kill-only passes (W32, W36), each
killed by its replication (R32, R36)**; W37 failed (t +0.68, rank 38; post hoc t -0.01 without
its one event that was not public at its listed date, so no effect rather than a wrong sign),
so every gated idea is dead. Family bar p < 0.10 / 105 = 0.00095. In this one event gate the
phase-randomised and random-day surrogate families (shown) agreed with the earlier-dose
placebos on width (SD 1.13 and 1.08 against 1.02; without LuBian random-day 0.94) and on the
verdict (ranks 27 and 30). One gate does not say when the families disagree; gate-null-2
(PR #207, open) studies exactly that.

**Count after W38 and W39 (jst-gates-1, 2026-11-25; carded as provisional ids while #205 was
unmerged; #205 then landed with W37, so W38/W39 stand).** Two more mechanisms and two more
gates, no replication (neither gate passed): **107 mechanisms, 29 tested by a strategy, 35
gates, still two kill-only passes (W32, W36), each killed by its replication**. Family bar p <
0.10 / 107 = 0.00093. W38 is a pooled annual JST gate before 1966; W39 spans both sides of it.
Per jst-autocorr-2, the shift family keeps the returns' own and common autocorrelation (the
outcome is the real one) but not a shifted dose's same-year link to returns, so the card added
a returns-side AR(1) bootstrap under H0 (a pass condition) and phase surrogates with shared
phases (shown). W38 (`consumption-cycle`) fails: t -1.88 and rank 3 of 21. That t holds only
for the same-year dose, which a reader at the start of year t+1 could not have had (annual
consumption is published after the year, and these values are later reconstructions); the
dose of year t-1 gives t -0.57 (lags 2 and 3: -0.04, -0.10). A full pass would still only
have been kill-only (p >= 0.048 against 0.00093). W39 (`bank-capital-premium`, t +0.17) fails
on its sign.

**Count after W40 (wide-24, 2026-11-25; carded as a provisional id while #210 held W38/W39;
#210 landed during the lane, so W40 is the next free id and stands).** One more mechanism and
gate after W38/W39: **108 mechanisms, 29 tested by a strategy, 36 gates, two kill-only passes
(W32, W36), each killed by its replication (R32, R36)**; W40 failed (t +0.38, predicted
negative, rank 24 of 41), so every gated idea is dead. Family bar p < 0.10 / 108 = 0.00093.
W40's dose is a sparse event series (pooled lag-1 acf +0.008), so gate-null-2's proposed "both
families" rule (acf >= 0.8) did not apply; the random-day surrogates (shown) agreed with the
shifted calendars on the verdict (rank 28), as in W37.

## Cyclic doses need another placebo family (wide-21, 2026-11-25)

W35 (`solar-max-recession`) moved a dose with its own cycle (the sunspot cycle, about 132
months) by k = +-19..95 months. Shifts of 4-8 years turn the dose into its own anti-phase, so
those placebos repeat the true pattern with the opposite sign: placebo t median +1.25, 95%
+2.83, max +3.11, against a true t of -0.87 that still ranked 3 of 41. The family measured one
weak cyclic pattern 40 times, not 40 nulls; only the t condition (step 4) kept the rank from
deciding. For the next dose with its own clock (a cycle, a season of variable length), write
into the rule a family that keeps the phase relation random rather than systematic: a
phase-randomised surrogate of the dose (same spectrum, random phases; Theiler et al. 1992
`[memory]`) or a permutation of whole cycles, and keep t >= 2 as a necessary condition.


## Proposed rule, not adopted: a second placebo family for persistent doses (gate-null-2, 2026-11-25)

**PROPOSED, for the lead to adopt or reject; no verdict above changes.** `gate-null-2.md`
simulated known nulls. For a dose with lag-1 autocorrelation phi >= 0.8, the shifted-calendar
rank alone is too liberal: P(rank <= 2 of 41) is 5.4-19% against 4.9%, because neighbouring
shifts are near-copies. At phi 0.8 it is 5.4-7.5%, three of four cells under the 7.3% mis-size
line; it is 7.5-10.7% at 0.9 and 13-19% at 0.98-0.99. The t >= 2 condition keeps the full
gate's false passes at 1-3% with GARCH-t or real returns; with a slow premium in returns they
reach 5.5%. Phase-randomised surrogates stay at 4.0-6.0%.

Proposed: for a dose with lag-1 autocorrelation >= 0.8 at its own step, or with its own cycle,
the rule also names 40 phase-randomised surrogates of the dose (IAAFT if skewed or mostly
zeros). For a near-unit-root dose, detrend or end-match the dose first, or use IAAFT. A pass
then needs t >= 2 and rank <= 2 in both families. The cost is 2-3 points of power at phi
0.9-0.95 and 5-8 at 0.98-0.99.

**Caveats, from the write-up.**

- The 0.8 threshold rests on one cell (7.5% against the 7.3% line, about 0.3 SE).
- "Both" was chosen over the surrogate family alone by a margin within noise. The paired power
  gap at R^2 1%, T 600 is 4.79 points (SE 0.17), 1.2 SE under the card's 5-point line. That
  averages phi 0.9-0.99, an averaging the card did not fix; with phi 0.8 the gap is 4.4, and at
  phi 0.98-0.99 alone it is 5-8 points.
- The card's rule governs, so the recommendation stands, adopted by a margin within noise.

Re-scored on main, no verdict changes: W32 ranks 1 in every family, and the other gates fail
their own t. Surrogates centre the off-centre nulls of W33 and W35. W36 (wide-22, #202; not
re-scored here) had phase rank 3 in its own write-up, so it would have failed "both".

## Count after W41 (wide-25, 2026-11-25)

W41 `cabinet-collapse` (comparative politics: a political-uncertainty premium after mid-term
cabinet starts, 18 developed markets 1976-2022) fails on its sign (t -1.74, predicted > 0;
rank 41 of 41). Count after wide-24's #215 (W40), merged before this one: **109 mechanisms, 29 tested by a
strategy, none passed; 37 gates, two kill-only passes (W32, W36), each killed by its
replication; family bar p < 0.10 / 109 = 0.00092.** The dose is a sparse event series (pooled
lag-1 acf -0.007), so gate-null-2's proposed "both families" rule does not apply; the two
families agree. An event calendar tied to a 3-5 year election clock made the earlier-dose
shifts of 31-53 months lean positive (max +3.39): a political gate should report a
random-month family next to the shifts, as W41 did.

## Count after W43 and W18 (wide-26, 2026-11-25)

W43 `drought-food-margin` (agronomy: Corn Belt drought as an input-cost shock to US food
stocks; a provisional id, W42 is unused, so the lead may renumber) fails on its t (+0.07,
predicted < 0; rank 22 of 41 shifted, 23 of 41 phase surrogates). W18 `elimination-mood`
(wide-8's own id, gated for the first time as a record-closing check) fails (t -0.95, rank 6).
Count after wide-25's #221 (W41), merged before this one: one more mechanism (W43; W18 was
counted since wide-8) and two more gates: **110 mechanisms, 29 tested by a strategy, none
passed; 39 gates, two kill-only passes (W32, W36), each killed by its replication; family bar
p < 0.10 / 110 = 0.00091.** W43's dose is persistent (acf1 0.94); gate-null-2's proposed
"both families" rule applied because the card pre-registered it; the two families agreed (surrogates wider, SD 1.25 against
1.10). W18's dose is sparse (acf1 -0.001); its shifted null is narrower than normal (SD 0.87).

## Count after W44 (wide-27, 2026-11-25)

W44 `revision-noise` (statistical-agency revisions: the 12-month mean of first and second
payroll revisions, Philadelphia Fed monthly vintages, detrended by its trailing ten years, as a
data-uncertainty premium on the US market over three months; a provisional id, W42 is unused)
fails on its t (+0.24, predicted > 0; rank 23 of 41 shifted, 19 of 41 phase surrogates).
Count after #223 (W43, W18), merged before this one: one more mechanism and one more gate:
**111 mechanisms, 29 tested by a strategy, none passed; 40 gates, two kill-only passes (W32,
W36), each killed by its replication; family bar p < 0.10 / 111 = 0.00090.** W44's dose is
persistent (acf1 0.969); gate-null-2's proposed "both families" rule applied because the card
adopted it before any number; the two families agreed (shifted SD 1.03 with a wave across
shifts, surrogates centred, SD 0.96). R44 not run.

## Count after W45 (wide-28, 2026-11-26)

W45 `arms-fear` (criminology: year-on-year growth of three months of FBI NICS gun-sales checks as
household fear, US market over months m+2..m+4, controls the market's past return and realised
variance) **passes the kill-only gate** (t +3.50, rank 2 of 41 earlier-dose calendars and 2 of 41
IAAFT surrogates; the dose's end mismatch was 4.46 SD, so IAAFT by the card's switch) and is
**killed by its replication R45** (2000-01..2008-05: t +0.54, rank 13 of 41). Count after #229
(W41n): one more mechanism and two more gate rows: **112 mechanisms, 29 tested by a strategy, none
passed; 43 gates, three kill-only passes (W32, W36, W45), each killed by its replication; family
bar p < 0.10 / 112 = 0.00089.** The dose has a multi-year cycle (election/policy: a guess, not tested): the shifted
null had SD 1.95 with 40% of placebos past |t| 2, the IAAFT null SD 1.52; the rank rule, not a
plain t of 3.50, was the right judge.

## Count after W46 (wide-29, 2026-11-26)

W46 `ipo-heat` (corporate finance: ln(1 + twelve-month net IPO count, Ritter) minus its past
five-year mean, US market over months m+2..m+13, controls the market's past return and realised
variance) **fails**: b -3.45% per unit, t -1.09, rank 10 of 41 earlier-dose calendars and 14 of
41 phase surrogates (end mismatch 0.32 SD; acf1 0.995). R46 not run. Count after wide-28: one more
mechanism and one more gate row: **113 mechanisms, 29 tested by a strategy, none passed; 44
gates, three kill-only passes (W32, W36, W45), each killed by its replication; family bar
p < 0.10 / 113 = 0.00088.** The only strong cell (2008-2024, t -3.08) is a post hoc half.

## Count after W47 (wide-30, 2026-11-26)

W47 `payout-ratio` (accounting: ln(D/E), Shiller, minus its past five-year mean, US market over
months m+5..m+16, controls the market's past return and realised variance) **fails**: b +2.44%
per unit, t +0.80, rank 18 of 41 earlier-dose calendars and 20 of 41 IAAFT surrogates (end
mismatch 1.02 SD; acf1 0.990). R47 not run. Count after wide-29: one more mechanism and one
more gate row: **114 mechanisms, 29 tested by a strategy, none passed; 45 gates, three
kill-only passes (W32, W36, W45), each killed by its replication; family bar p < 0.10 / 114 =
0.00088.** Without 2008-07..2010-06 the sign turns (t -0.62).

## Count after W48 and W49 (wide-31, 2026-12-02)

W48 `inventory-build` (operations management: year-on-year growth of BEA real manufacturing and
trade inventories minus its past five-year mean, US market over months m+4..m+15, controls the
market's past return and realised variance; q-theory, Jones and Tuzel 2013) **fails on the
sign**: b +32.6% per unit (+0.98% per SD), t +0.58, -t rank 26 of 41 earlier-dose calendars
and 29 of 41 phase surrogates (end mismatch 0.94 SD; acf1 0.983). W49 `bank-births` (population
ecology: ln(1 + twelve-month count of de novo commercial banks, FDIC) minus its past five-year
mean, months m+5..m+16) **fails**: b -2.04% per unit, t -1.20, rank 14 of 41 earlier-dose
calendars and 6 of 41 IAAFT surrogates (end mismatch 1.63 SD; acf1 0.991); without 2009-2013
(the de novo drought) the sign turns (t +0.84). R48, R49 not run. Count after wide-30: two
more mechanisms and two more gate rows: **116 mechanisms, 29 tested by a strategy, none
passed; 47 gates, three kill-only passes (W32, W36, W45), each killed by its replication;
family bar p < 0.10 / 116 = 0.00086.** (Based on main's 114/29/45; re-based at merge if
another lane's gate, such as W50, lands first.)

## Count after W50 (patent-gate-1, 2026-12-02)

W50 `patent-surge` (patent administration: a country's one-year growth of US utility-patent
grants, P8's patent release (P14 data), relative to the cross-country mean, usable from 1 July t+1 under the
run lead's fixed-lag convention (`docs/DECISIONS.md`, 2026-12-02: no as-known vintages exist);
the country's French USD market minus the other French markets over the next twelve months,
534 country-years 1993-2020) **fails**: b +2.44% per unit, t +0.39, rank 4 of 13 earlier-dose
calendars and 12 of 41 IAAFT surrogates. R50 not run. **Annual data, too few shifted calendars:**
the dose spans 28 years, so the card used 12 earlier-dose calendars (k = 2..13 years, each
costing k years of rows) with a pass needing rank 1 of 13, and let the 40 surrogates carry the
5% level (rank <= 2 of 41), both gating; written before any number. Count after wide-31 (W48, W49;
re-based at merge from the card's 114 / 29 / 45): one more mechanism and one more gate row:
**117 mechanisms, 29 tested by a strategy, none passed; 48 gates, three kill-only passes (W32,
W36, W45), each killed by its replication; family bar p < 0.10 / 117 = 0.00085.** The revision check of the counts could not be done (no older
USPTO table reachable from this machine; `patent-gate-1.md`).

## Shared regime break: the shifted null favours one sign (gate-null-4, 2026-12-02)

**Method note, no verdict changes, nothing adopted.** `gate-null-4.md` (card
`cards/gate-null-4.md`) simulated slow AR(1) doses against the real 1991-2024 US 12-month
outcome. When the dose steps down 1 SD at 2009-01 (the rally's start), the status-quo "both"
rule falsely passes a b < 0 prediction in 9.3-11.8% of nulls and a b > 0 prediction in
0.4-0.5% (no break: 2.9-4.2%); a 0.5 SD step or a five-year dip gives 6-10% against under 2%.
The earlier-dose calendars (moved 2-9 years) and the phase surrogates (no date) do not share
the true dose's alignment with the break. A gate whose predicted sign agrees with the sign of
its dose's post-2008 shift is on the easy side; W44, W49 and W36 were (W36 passed shifted-only,
and centring its t on the shifted median, -0.44, would have failed it). No 1991-2024 gate
verdict flips under any remedy tried (centring, a post-2008 dummy, pre-2009 rows); none met
the card's size-and-power bar, so none is proposed. Replication in another period stays the
guard.

## Count after W51 (wide-32, 2026-12-02; re-based on `main` 035a2e1 after W48-W50)

W51 `card-credit` (household finance: 12-month growth of revolving consumer credit minus its
past five-year mean, all from the P8 vintage known at the end of the decision month; the
lagged first vintage before 1996-12; US market over the next twelve months, controls the
market's past return and realised variance) **fails**: b -12.4% per unit, t -0.42, rank 16 of 41
earlier-dose calendars and 16 of 41 phase surrogates (end mismatch 0.95 SD; acf1 0.947). R51 not
run. Relative to the count after patent-gate-1 (W50): one more mechanism and one more gate row: **118 mechanisms, 29
tested by a strategy, none passed; 49 gates, three kill-only passes (W32, W36, W45), each killed
by its replication; family bar p < 0.10 / 118 = 0.00085.** The shifted null was narrow (SD 0.96, none
past 2) with a slow wave across k; the phase surrogates were wider (SD 1.53, 23% past 2). What
sign there is comes from 2008-10 (without it t +0.21).

## Count after W53 (hh-credit-1, 2026-12-02; on `main` after W51)

W53 `hh-credit` (W51's household-credit mechanism on a panel: the three-year change of BIS
household credit to GDP, as known at the end of each quarter (P8 vintages from 2016Q2; the
first vintage with a three-quarter lag before), demeaned across 21 markets; the market's French
USD return minus the other markets' over the next twelve months; 3,114 market-quarters
1978-2024) **passed kill-only**: b -0.26% per pp (-1.67% per SD), DK t -2.71, rank 1 of 41
earlier-dose calendars and 1 of 41 IAAFT surrogates. **Killed by R53** (JST, outcome years
1880-1977, 415 country-years, 13 countries): b +0.21% per pp, t +0.73, rank 31 of 41. Warnings
the gate itself showed: the shifted null was off-centre toward the predicted sign (median -0.91,
min -2.64, k 27-33 all past -2), so the true t cleared it by 0.07; without rows whose outcome
overlaps 2008-2010, t -1.61; the as-known rows alone (2016Q2-2024Q3) have the opposite sign (t
+3.16). Counted under W51's mechanism (as W41n under W41): **118 mechanisms, 29 tested by a
strategy, none passed; 51 gates (W53 and its replication R53, counted as R45 was), four kill-only passes (W32, W36, W45, W53), each killed by its
replication; family bar p < 0.10 / 118 = 0.00085.** W52 is unused.

## Count after W54 (corp-credit-1, 2026-12-02; on `main` after W53 and R53)

W54 `corp-credit` (corporate finance / credit cycles: the three-year change of BIS credit to
non-financial corporations to GDP, as known at the end of each quarter (P8 vintages from
2016Q2; the first vintage with a three-quarter lag before), demeaned across 21 markets; W53's
design and outcome; 3,077 market-quarters 1978-2024) **fails**: b -0.048% per pp (-0.59% per
SD), DK t -1.20, rank 21 of 41 earlier-dose calendars and 7 of 41 IAAFT surrogates. R54 (JST
`tbus`) not run. With W53's household dose in the same regression the corporate slope is +0.004
(t +0.10). The shifted null sat further off-centre than W53's (median -1.21, 35% past |2|, k
24-37 all past -2, trough -3.51 at k 33): the second slow BIS credit dose in a row whose
earlier-only calendars lean toward the predicted sign. A new mechanism: **119 mechanisms, 29
tested by a strategy, none passed; 52 gates, four kill-only passes (W32, W36, W45, W53), each
killed by its replication; family bar p < 0.10 / 119 = 0.00084.**

## Slow panel doses: an off-centre shifted null is ordinary (gate-null-5, 2026-12-02)

**Method note, no verdict changes, nothing adopted.** `gate-null-5.md` (card
`cards/gate-null-5.md`) simulated slow panel doses (AR(2) with 8-15-year peaks, or fitted to
W53's own dose; partly common across markets; demeaned by quarter) against W53's real
21-market outcome panel. The shifted family's median sat >= 1 family SD off zero in 3.5-41% of
nulls (41% for the dose most like W53's), yet the status-quo "both" rule kept its size
(2.9-3.6% false passes), and a lean toward the predicted sign was no more common among false
passes than among true ones (under cyclic doses it made a pass less likely). W53's lean came
from shifts nearly orthogonal to its dose (k 27-33, rho -0.08..-0.18), not from echoes. No
remedy was needed; centring would have failed W53 (-1.80) at a power cost of up to 4.7 points;
in-phase shifts have no period to use for W53's dose; per-market circular shifts kept size in
the simulation but were off-centre (+0.97) on W53's real, trending dose. W39's shifted null
leaned away from its predicted sign, not toward it; only W33 and W53 leaned toward theirs.
Post hoc (lead's request): W54 `corp-credit` (#258) shows the same structure (lean -0.90
family SDs from shifts k 25-37 orthogonal to its dose); a W54-calibrated null leans that far in
17% of simulations, with size kept (3.6 / 3.4%).

## Count after W55 (house-price-1, 2026-12-02; on `main` after W54 and gate-null-5)

W55 `house-price` (housing / macro-finance: the three-year real log growth of BIS residential
property prices, as known at the end of each quarter (P8 vintages from 2014Q2; the first
vintage 2014-06-08 with a three-quarter lag before), demeaned across 21 markets; W53's design and
outcome; 2,500 market-quarters 1978-2024) **fails**: b -0.060% per pp (-0.77% per SD of 12.7
pp), DK t -1.37, rank 5 of 41 earlier-dose calendars and 5 of 41 IAAFT surrogates. R55 (JST
`hpnom` / `cpi`) not run. With W53's household dose in the same regression the house-price slope
is unchanged (-0.060, t -1.34). The shifted null was narrow (SD 0.55) and leaned toward the
predicted sign (median -0.74); the leaning shifts (k 24-41, 47-52) are weakly anti-correlated
with the true dose (rho_k -0.06 to -0.14), so they are not echoes of it (an echo is at most about 0.2
t-units with |rho_k| <= 0.19, and of the wrong sign; post hoc: corr(t_k, rho_k) +0.62), as gate-null-5 found for W53 and W54. A new mechanism: **120
mechanisms, 29 tested by a strategy, none passed; 53 gates, four kill-only passes (W32, W36,
W45, W53), each killed by its replication; family bar p < 0.10 / 120 = 0.00083.**

## Count after W56 (house-value-1, 2026-12-02; on `main` after W55)

W56 `house-value` (W55's house-price overvaluation mechanism as a valuation level: the log gap
of house-price-to-income, Dallas Fed International House Price Database, to its trailing
ten-year mean, as known at the end of each quarter (release label <= d - 2 and the file's own
date; as-known from 2013Q4, the first archived release hp1102 lagged three quarters before),
demeaned across 18 markets; W53's design and outcome; 2,615 market-quarters 1985-2024)
**fails**: b -0.084% per pp (-1.04% per SD of 12.4 pp), DK t -2.24, rank 11 of 41 earlier-dose
calendars and 4 of 41 IAAFT surrogates. R56 (JST price-to-rent gap) not run. With W55's growth
dose in the same regression the level's slope is -0.003 (t -0.06). The shifted null was
off-centre (median -1.21; k 32-41, 8-10 years earlier, at or below the true t) with near-zero
rho_k there, so not an echo by the size bound, the slow-panel pattern of W53-W55 again. Counted
under W55's mechanism (a second dose, as W53 under W51): **120 mechanisms, 29 tested by a
strategy, none passed; 54 gates, four kill-only passes (W32, W36, W45, W53), each killed by its
replication; family bar p < 0.10 / 120 = 0.00083.**

## Count after W57 and W58 (wide-33, 2026-12-02; on `main` after W56)

W57 `deficit-premium` (international macroeconomics: the current-account balance, % of GDP,
World Bank WDI, minus its own past five-year mean, demeaned across 21 markets, usable from 1
July t+1 under the run lead's fixed-lag convention; the market's French USD return minus the
other markets' over July t+1 .. June t+2; 710 country-years 1977-2023) **fails on the sign**: b
+0.385% per pp (+1.16% per SD of 3.0 pp), DK t +1.91 against a predicted b < 0, -t rank 21 of 21
earlier-dose calendars and 40 of 41 IAAFT surrogates. A widening deficit was followed by lower,
not higher, relative returns (the adjustment channel the card named and did not test; noted
only). R57 (JST `ca`/`gdp`) not run. Revisions: the WEO April 2005 vintage and today's values
differ by a median 0.21 pp (corr 0.987, 390 country-years). W58 `settlement-fails` (settlement
logistics: ln of the primary dealers' weekly Treasury fails to deliver minus its past-year mean
within a series segment, public from 2004-03; TLT over the four weeks after release; 1,021
weeks 2004-2025) **fails on the sign**: b +0.372% per unit, NW t +1.16, -t rank 41 of 41
earlier-dose calendars and 34 of 41 IAAFT surrogates (shown only, acf1 0.68); without
2008-09 .. 2009-04 the slope is zero (t -0.05). R58 not run. Its shifted null leaned toward the
predicted sign (median -0.30; five of the six shifts k 95-105 past -2), the first weekly dose to do so (post hoc, from the width table); it does not
matter for a wrong-sign result. Two new mechanisms and two gate rows: **122 mechanisms, 29
tested by a strategy, none passed; 56 gates, four kill-only passes (W32, W36, W45, W53), each
killed by its replication; family bar p < 0.10 / 122 = 0.00082.**

## Count after W59 (wide-34, 2026-12-02; on `main` after W57 and W58)

W59 `income-growth` (W38's consumption-based premium on the IHPD panel: the one-year real log
growth of household disposable income, Dallas Fed IHPD `RPDI`, from the release known at d,
demeaned across 18 markets; W53's design and outcome; 3,030 market-quarters 1978-2024) **fails**:
b -0.056% over twelve months per pp (-0.12% per SD of 2.1 pp), DK t -0.23, -t rank 23 of 41
earlier-dose calendars and 14 of 41 IAAFT surrogates; the dose with one more year of lag (the
eight markets `smoothscreen1` flags as interpolated, at L = d - 7 on the fallback rows) t -0.38;
it meets the card's smoothing purpose only in part (a two-sided interpolator also uses the next
year's annual total for quarters Q1-Q3). R59 (JST
real wage growth) not run. Counted under W38's mechanism (a second dose, as W56 under W55).
W60 (`dealer-repo-strain`, Lane queue 15(b)) scored 2 and was not gated: the id W60 is unused.
**122 mechanisms, 29 tested by a strategy, none passed; 57 gates, four kill-only passes (W32,
W36, W45, W53), each killed by its replication; family bar p < 0.10 / 122 = 0.00082.**

## Count after W60 and W61 (wide-35, 2026-12-02; on `main` after W59)

W60 `inflation-memory` (hydrology / statistical physics on a macro series: the DFA-1 (Hurst)
exponent of trailing-seasonally-adjusted monthly CPI-U inflation over 120 months, minus its past
60-month mean, as a term-premium dose; the 10-year par bond's excess return over bills, months
m+2..m+13; 405 months 1991-2024) **fails on the sign**: b -4.48% per unit (SD 0.116), NW t
-0.62 against a predicted b > 0, rank of t 15 of 41 earlier-dose calendars and 31 of 41 phase
surrogates (IAAFT shown, 33 of 41). The shifted null leaned negative (median -0.97), as the slow
monthly doses of W53-W56 did. R60 (1964-1989) not run. `smoothscreen1` flags the CPI series
smoothed in 1962-1999 and 2020-2025 (persistence is the measured property; shelter is a
six-month rent panel). W61 `claims-slowing` (ecology: critical slowing down of the labour
market, the lag-1 autocorrelation of weekly ln initial claims around a linear trend in the last
52 released weeks, minus its past 60-month mean, read as a persistence premium; French Mkt-RF
months m+2..m+13; 405 months 1991-2024) **fails**: b +6.35% per unit (SD 0.180), NW t +0.69,
rank of t 16 of 41 earlier-dose calendars and 6 of 41 IAAFT surrogates (phase shown, 11 of 41);
ETA 539 initial claims SA screens `raw`; `ETA 539 initial claims SA` is the 2026-12-02 vintage, not as-known (seasonal factors revised in
spring 2026), and the unrevised `ETA 539 initial claims NSA` with a past-only seasonal adjustment gives t -1.05
(shown). R61 not run. W60, left unused by wide-34, now names `inflation-memory`. Two new mechanisms and two gate rows: **124 mechanisms, 29
tested by a strategy, none passed; 59 gates, four kill-only passes (W32, W36, W45, W53), each
killed by its replication; family bar p < 0.10 / 124 = 0.00081.**

## Crisis-dominated weekly doses and a regime flag for single-series gates (gate-null-6, 2026-12-02)

**Method note, no verdict changes; one descriptive convention adopted (below).**
`gate-null-6.md` (card `cards/gate-null-6.md`) simulated weekly doses dominated by a few spikes (2 or 5 episodes, acf
0.55-0.78, below the 0.8 "both" line), Gaussian doses at the same acf, and W58's own dose with
random timing (IAAFT), against W58's real TLT rows. A W58-like lean of the earlier-dose null
(5 of 40 shifted t past -2 toward the predicted sign) is **ordinary**: 14.9% of nulls for W58's
resampled dose, 8.8-12.7% for spike doses, 4.7-9.8% for Gaussian ones. The current rule
(shifted calendars only below acf 0.8) **keeps its size**: 2.9-4.3% false passes (two-sign mean;
3.7% for W58's dose); "both" with IAAFT gives 2.3-3.3% at about 5 points of power (R^2 1%), so no
threshold change is proposed. A lean makes a false pass rarer (0.0-1.6% against 3.0-5.2%), not
likelier. Pinning one episode at the real dose's 2008-09 spike (not a pure null) reproduces
W58's pattern: true t about +1.0 and the shifts about two years earlier leaning toward b < 0;
W58's lean and its wrong-sign t are reproduced by that alignment.

Diagnostic (adopted by run lead 2 on 2026-12-02 for new single-series gates, descriptive only,
never a verdict condition; `docs/DECISIONS.md`; the single-series counterpart of the panel
diagnostic adopted the same day):
`gatenull6.regime_flag` / `dry_run_line` print the dose's and the outcome's post-2008 mean
shift on the gate rows and FLAG a gate whose predicted sign is the one those shifts alone
favour (|Delta_x| >= 0.25, |Delta_y| >= 0.10). Over the 22 single-series gates rebuilt (18
computable): flagged W26, W29, W33, W35, W44, W49, all failed; the kill-only passes W32 and W36
were not flagged and W45 is n/a. Panel gates (W38, W39, W41, W50, W53-W57, W59) are out of scope.

## Count after W62 (wide-36, 2026-12-02; on `main` after W60 and W61, #275)

W62 `cycle-sync` (physics of coupled oscillators on national business cycles: the Kuramoto order
parameter r(t) of 17 countries' growth-cycle phases from JST real GDP per capita, phases from a
causal phase plane of growth minus its past ten-year mean; used from mid t+1, so the outcome is
the equal-weight JST world equity excess return over bills of year t+2; controls last year's
world excess return, world GDP growth of year t, mean dividend yield; 69 annual rows, dose years
1950-2018) **fails on the sign**: b -0.016 log points per unit of r (-0.33% per SD of 0.20), NW
t -0.21 against a predicted b > 0, rank of t 26 of 41 earlier-dose calendars and 20 of 41 IAAFT
surrogates (shown only, acf1 0.42). R62 (dose years 1901-1936) not run. Every shown cell has
|t| < 1.3 (two-sided Hilbert phases, not as-known, t -0.94; correlation concordance t -0.09).
One new mechanism and one gate row: **125 mechanisms, 29 tested by a strategy, none passed; 60
gates, four kill-only passes (W32, W36, W45, W53), each killed by its replication; family bar
p < 0.10 / 125 = 0.0008.**

## Count after W63 (infl-memory-xc-1, 2026-12-02; on `main` after W62 and panel-cycle-1, #277)

W63 `inflation-memory` across countries (W60's mechanism on a panel, closer to Wright's 2011
cross-country design: the DFA-1 exponent of trailing-seasonally-adjusted monthly BIS CPI
inflation over 120 months, minus its own past 60-month mean, demeaned across 7 countries by
month (JP, GB, CH, CA, DE, SE, NO; the US left out because W60 saw it; AU and NZ have quarterly
CPI); outcome the country's 10-year government bond excess over its 3-month rate minus the other
countries' mean, months m+3..m+14 (averaged publisher A yields, one-month gap); controls own relative
excess 12/36 months, country dummies, Driscoll-Kraay by month 18 lags; 2,461 country-months
1991-2024) **fails on the sign**: b -1.97% per unit (-0.15% per SD of 0.076), DK t -0.70
against a predicted b > 0, rank of t 24 of 41 earlier-dose calendars and 29 of 41 IAAFT
surrogates (shown only: pooled dose acf1 0.69 < 0.8). R63 (rows 1966-1989) not run. No panel
cell reaches |t| 1.5 (absolute local excess t +0.27, with the US t -0.70, Fama-MacBeth t +0.28,
AR(4)-sum dose t +0.00); per country CH +1.73 and DE -1.56, none past 2. The card's stale rule (more than 25% zero monthly CPI changes in the
window, from index rounding) left DE and NO with 267 and 191 of about 400 rows. Panel diagnostic
(descriptive): drop Japan 1990-98 moves the true t to -0.64 and the shifted median from -0.42 to
-0.13. Counted under W60's mechanism (a second dose, as W56 under W55): **125 mechanisms, 29
tested by a strategy, none passed; 61 gates, four kill-only passes (W32, W36, W45, W53), each
killed by its replication; family bar p < 0.10 / 125 = 0.0008.**

## Count after W64 (wide-37, 2026-12-02; on `main` after W63, #281)

W64 `country-reversal` (the published long-horizon reversal of country equity markets:
Richards 1997; Balvers, Wu and Gilliland 2000; Poterba and Summers 1988), tested out of sample
on JST 1880-1977 because panel-cycle-1 (#277) had seen the modern 21-market panel: next year's
local equity excess over bills on the market's four-year relative log return (years s-4..s-1),
year and market dummies, DK 2 lags, 1,056 market-years, 16 markets, outcome years 1884-1913,
1923-1938, 1950-1977. **Fails all three conditions**: b -0.014 per unit of four-year relative
return, t -0.54 (needed <= -2), at the 59th percentile of 1,000 calendar-year permutations
(needed <= 5th; the null centre is t -0.84, b -0.022: the market-dummy bias); the tercile book
(long the worst third, short the best third, held a year) Sharpe -0.10, block-bootstrap z -0.95.
1950-1977: t -0.55, book Sharpe -0.11. Skipping the most recent year (dose s-5..s-2), carded as a shown
(non-gating) cell, gives t -2.80 and book Sharpe +0.19 (z +1.67); its own permutation null
(percentile 2.7; 2.8 with the war gaps kept) and the lead reading are post hoc; one of five
shown dose forms (about 13.5% after Bonferroni). One new mechanism and one gate row: **126 mechanisms, 29 tested by a
strategy, none passed; 62 gates, four kill-only passes (W32, W36, W45, W53), each killed by its
replication; family bar p < 0.10 / 126 = 0.0008.**

## Count after W65 (wide-38, 2026-12-02; on `main` after W64, #282)

W65 `fincycle-sync` (physics of coupled oscillators on the financial cycle: the Kuramoto order
parameter r(t) of 12 countries' credit-to-GDP cycle phases from JST `tloans`/`gdp`, phases from a
causal phase plane of the 5-year log change minus its past ten-year mean; used from mid t+1, so
the outcome is the equal-weight JST world log return of equities minus government bonds of year
t+2; controls last year's outcome, world GDP growth, the world credit-cycle level, mean dividend
yield; 66 annual rows, dose years 1952-2017) **fails**: b +0.117 log points per unit of r (+2.2%
per SD of 0.19), NW t +1.13 (predicted b > 0), rank of t 5 of 41 earlier-dose calendars and 7 of
41 IAAFT surrogates (both gating). R65 (dose years 1910-1936) not run. Without controls t +0.00;
halves -0.07 / +0.24; regime line n/a (11 rows from 2009). Counted under W62's mechanism (a
second dose of synchronisation as a world premium, as W63 under W60) and one gate row: **126
mechanisms, 29 tested by a strategy, none passed; 63 gates, four kill-only passes (W32, W36, W45,
W53), each killed by its replication; family bar p < 0.10 / 126 = 0.0008.**

## Count after W66 (wide-39, 2026-12-02; on `main` after W65, #286)

W66 `inflation-uncertainty` across countries (Wright's 2011 dose on W63's panel: the ln residual
SD of an AR(4) of trailing-seasonally-adjusted monthly BIS CPI inflation over 120 months, minus
its own past 60-month mean, demeaned across 7 countries by month (JP, GB, CH, CA, DE, SE, NO);
W63's outcome, controls, rows, stale rule and DK 18 unchanged; 2,461 country-months 1991-2024)
**fails on the sign**: b -6.24% per unit (-0.48% per SD of 0.077), DK t -1.59 against a
predicted b > 0, rank of t 40 of 41 earlier-dose calendars and 36 of 41 IAAFT surrogates (both
gating: pooled dose acf1 0.97). R66 (rows 1966-1989) not run. Shared-phase null of the own dose
(panel-dk-size-1's proposal, descriptive, 1,000 draws): true t at the 7.0th percentile,
P(|t| >= 2) 6.2%, 95% |t| 2.11. Pooled shown cells all negative except 1991-2007 (t +0.06; per country CA +0.46, CH +2.92); 2008-2024
t -3.32, without 2020-2023 t -0.48, absolute t -2.18, + 12-month inflation t -1.36, + W63's DFA
dose t -1.60, twelve-month forecast-error dose t -1.60, no stale rule t -0.38. Counted under
W24's mechanism (`inflation-disagreement`, the same inflation-uncertainty premium on US survey
dispersion; a second dose, as W63 under W60): **126 mechanisms, 29 tested by a strategy, none
passed; 64 gates, four kill-only passes (W32, W36, W45, W53), each
killed by its replication; family bar p < 0.10 / 126 = 0.0008.**

## Rolling DFA doses: the box grid is noise, and it cost W60/W63 power (dfa-grid-1, 2026-12-02)

Methods note, descriptive; no count change, W60 and W63 stay closed, W63's FAIL unchanged.
`wide35.dfa_alpha` lays its boxes from the window's first month, so the grid moves each month.
Averaging F^2 over all box offsets cuts the own-detrended dose's month-to-month SD by 82% (US)
and 86-91% (7 countries); W63's pooled dose acf1 goes 0.694 -> 0.990, the US 0.883 -> 0.996
(whole dose span); the current and grid-averaged exponents correlate only 0.42-0.82. On rotated
real outcomes with a planted link of nominal R^2 1% through the grid-free exponent, the gate rule
passed (post-review clean run, offsets o <= n - 127) W60 6.5% -> 17.3% and W63 18.6% -> 41.4%
(current -> grid). The first run's shifted placebos were not all clean: after the wrap, the
placebo D(m - k) met the real outcome at the real alignment in 52 (W60) / 51 (W63) draws; those
t-values entered ranks but were never printed or read, and no fit of the real outcome on the
grid-averaged dose was run. Two points for the procedure: (1) a dose whose acf1 is low only
because of estimator jitter escapes the surrogate family (the 0.8 line) and faces a looser rule:
at R^2 0 the current W63 rule (shifted family alone) passed 9.0% of the clean rotated outcomes
(11.7% in the first run), the grid dose's rule (surrogates gating) 3.4%; these sizes come from
overlapping rotations of one history (effective number far smaller than the draw count), carry no
p-value, and change nothing about W63's FAIL; (2) a future rolling DFA/Hurst dose should average
over box offsets (recommendation; a binding rule needs protocol.md/DECISIONS.md). Record
`dfa-grid-1.md`.

## Is lag-1 acf the right trigger for the surrogate family? (acf-rule-1, 2026-12-02)

**Method note, no verdict changes, nothing adopted.** `acf-rule-1.md` (card
`cards/acf-rule-1.md`). Lag-1 acf misses a dose that is a slow series plus estimator jitter:
on synthetic AR(0.99/0.95) + white-noise doses (mean rho1 0.38-0.67) it flags under 2% of draws,
while a one-year implied root phi_12 = rho_12^(1/12) flags 98-99.7% (AR 0.5/0.7 doses: 9.6% /
17.3%) and the ARMA ratio rho2/rho1 >= 0.9 flags 75-91% (0%). Of the six gates whose surrogate
family stayed out (W40, W41, W18, W58, W62, W63), only **W63** is such a dose (rho1 0.694,
rho2/rho1 0.910, phi_12 0.890); all six failed on sign or t, and the five with a shown family
rank 20-39 of 41 in it (W18 has none), so none would change under "both". On W60's real bond
rows the jittery doses kept the current rule's size (shifted only 4.3-5.7%, "both" 3.4-4.0%;
line 7.3%), so the card's hypothesis fails and **no rule change is proposed**. Proposed only:
dry runs print rho2/rho1 and phi_L (L one year, inside any detrending window) next to the 0.8
test and flag "persistent beneath jitter"; a card may then choose "both" (as W50/W57/W59/W65
did). On W63's own rotation design (clean offsets, 145 draws; a first run with leaky offsets,
inherited from dfa-grid-1's first run, is superseded and disclosed in the record) "both" would
have cut false passes from 9.0% to 5.5% at 2.8-4.8 points of power. Observation: W63's oversize
is its panel DK t (past 2 in 9.0% of rotations, the same draws the shifted-only gate passes),
which neither rule fixes.

## Count after W68 (wide-41, 2026-12-02; on `main` after W66, #291)

W68 `credit-boom-breadth` (W51's mechanism, credit expansion foretells lower equity returns, as a
world dose: the share of 12 JST countries whose one-sided HP credit-to-GDP gap is in the top
tercile of its own past; used from mid t+1; outcome the mean equal-weight JST world log return of
equities minus government bonds over t+2..t+4; controls Y(t+1), Y(t), world GDP growth; 37 annual
rows, dose years 1889-1909 and 1919-1934, gated before the dose was public to sidestep
survey-8's F1 dispute) **fails**: b -0.102 log points a year per unit of B (-2.25% a year per SD
of 0.221), NW t -1.16 (predicted b < 0), rank 10 of 41 outcome-forward earlier-dose calendars
(gating; IAAFT 7 of 41 shown by the acf rule, acf1 0.69). R68 (1950-2016) not run. Without the
outcome windows that touch 1929-1932, t +2.30 (carded shown cell 8, not gating). The forward calendars (no dose exists
before the gate, so each placebo pairs the true dose with a later outcome) gave a wide null (SD
1.50) leaning away from the predicted sign. Counted under W51's mechanism and one gate row:
**126 mechanisms, 29 tested by a strategy, none passed; 65 gates, four kill-only passes (W32,
W36, W45, W53), each killed by its replication; family bar p < 0.10 / 126 = 0.0008.** W67 is
unused (wide-40 ran no gate), as W42 and W52 are.

## Panel gates: the DK t is oversized, and the "both" rule does not hold for W53's and W56's own doses (panel-dk-size-1, 2026-12-02)

**Method note, no verdict changes; one kill-only convention adopted by the lead (below).**
`panel-dk-size-1.md` (card
`cards/panel-dk-size-1.md`, next-steps 14(g)) ran each panel gate (W53-W57, W59; W62 is not a
panel) on its own rows against null doses resampled from its own dose. With shared-phase
surrogates (S: each market's values and autocorrelation kept, the timing changed for all markets
together, so the dose's cross-market leads and lags are kept; 1,000 draws) the gate's DK t is
past |2| in **33.0 / 18.6 / 16.9 / 35.3 / 6.4 / 22.7%** of draws (W53, W54, W55, W56, W57, W59;
null 95% |t| 3.47 / 2.87 / 2.70 / 3.62 / 2.16 / 3.08), and the full "both" rule passes falsely
on the predicted side in **10.9% (W53) and 10.3% (W56)**, 3.6-6.0% for W54, W55, W59 and 1.7%
for W57 (card line 5.9%). Without slow persistence (calendar years permuted) or with
independent timing per market (the gates' own IAAFT design) "both" holds (1.2-4.4%), so the
excess comes from slow doses whose markets keep their real relative timing meeting the outcome
panel's shared episodes; S keeps the real lagged cross-market correlations (corr of real pair
correlations with S's mean, lags 0/4/12 quarters, +0.93 to +1.00; independent timing -0.06 to
+0.27) and is less slow than the real doses. No Stambaugh / feedback bias of note (fitted return
feedback moves the mean t by at most 0.18); an AR(2) dose started at its real first values, the
same in every draw, centres W53's t at -0.82 (a start effect, gone with stationary starts): the
card's bias rule fired by its first clause, traced post hoc to that real-start conditioning. This **qualifies gate-null-5**: its 2.9-3.6% holds for
synthetic AR(2) doses with an in-phase common factor, not for W53's own dose. W53 (the only
pass, killed by R53) sits at the 8.3rd percentile of its S null: it would fail a null-calibrated
threshold (3.47).

Convention (lead decision 2026-12-02 after the review of #284, the owner may reverse;
`docs/DECISIONS.md`): for panel gates whose cards are committed after #284 is merged, (1) the
card shows the true t's percentile in a shared-phase S null of the gate's own dose
(`paneldksize1.shared_phase`, 1,000 draws) beside the DK t, descriptive; (2) **an extra kill
condition**: the true |t| must also exceed that null's 95% |t| quantile on the predicted side.
Kill-only: it can only remove passes, never add one; past gates are not re-scored. In the lane's
draws the threshold brings "both" to 1.6-2.5% (near mechanical: it is the 95% |t| quantile of the
same draws, so the t condition alone passes about 2.5% per side; not a nested calibration);
its power is not measured. Still open, untested: 40 shared-phase surrogates in place of the
per-market IAAFT family as a gating family.

## Count after W69 (wide-42, 2026-12-02; on `main` after W66, #291, plus W68, #295)

W69 `debt-breadth` (public finance x preferred-habitat supply: the share of 16 JST countries whose
public debt to GDP is in the top tercile of its own past, used from mid t+1, as a supply /
sovereign-risk premium dose; outcome the mean equal-weight JST world log return of government
bonds over bills over t+2..t+4; controls Y(t+1), Y(t), world GDP growth; 46 annual rows, dose
years 1880-1909 and 1919-1934) **fails on the IAAFT rank**: b +0.101 log points a year per unit of
B (+1.82% a year per SD of 0.180), NW t +5.87 (predicted b > 0), rank 1 of 41 outcome-forward
earlier-dose calendars and **3 of 41 IAAFT surrogates** (both gating by the acf rule, acf1 0.89).
R69 (1950-2016) not run. The IAAFT null is very wide (SD 3.95, 62% of surrogates past |2|): for an
annual dose this persistent on 46 overlapping rows the NW t alone means little, and the decisive
number is the surrogate rank (3 of 41, about p 0.07, resolved only to 1/41 with a standard error near 0.04). The forward calendars echo or mirror the real
pairing through the dose's persistence (rho_k +0.77 to -0.68), so their rank 1 says little. The
dry run's descriptive 1914 regime line flagged the easy side (dose and outcome both higher after
1914). One new mechanism and one gate row: **127 mechanisms, 29 tested by a strategy, none
passed; 66 gates, four kill-only passes (W32, W36, W45, W53), each killed by its replication;
family bar p < 0.10 / 127 = 0.00079.** W67 is unused.

## Pre-1939 JST world gates: the outcome decides the NW t's size; an aligned era step breaks every rule (annual-size-1, 2026-12-02)

**Method note, no verdict changes, nothing adopted.** `annual-size-1.md` (card
`cards/annual-size-1.md`) simulated synthetic AR(1) doses (phi 0.70-0.95, with or without an
upward 1914 step) and IAAFT copies of W68's and W69's real doses against the real outcome designs
of W68 (equity minus bond, 37 rows) and W69 (bond minus bill, 46 rows); no real dose was fitted
against a real outcome at the real alignment, except that the IAAFT copies of W69's dose stay
partly aligned with it (found at review: corr with B69 at the real alignment SD 0.47, 39% above
0.5 in absolute value, 3.4% near-rotations), so that cell reads high and the AR rows carry the
conclusions; 2,000 nulls and 1,000 planted controls per cell.
(1) On W68's design every rule is conservative (one-sided t <= 3.1%, all rank rules <= 1.2%). On
W69's slow outcome |t| >= 2 in 28-50% of AR nulls (63% when W69's own IAAFT null is re-run, a
reproduction of its 62%): the NW t is no evidence there; the outcome-forward calendar (wide-41's
variant) is oversized (AR 7.1-11.0%; IAAFT copies of W69's dose 15.5-17.7%, 10.2-11.7% among
copies not aligned with it); IAAFT alone (AR 3.8-5.0%) and "both" (AR 3.1-4.0%) keep size; the
acf rule is over the line only at phi 0.70 (8.2%, about 1.5 SE over 7.3%, other sign 7.0%;
forward family gating alone). (2) A 1914 step in the dose
lined up with the outcome's own era shift (W69's configuration) makes the favoured sign pass
"both" in 9.7-12.8% of nulls (status quo 11-19%, t alone about 70%); the other sign under 2%; on
W68's design the step does no harm and moves the forward median to +0.45..+0.61 (W68's real
+0.45; consistent with the step as the cause, not a proof). (3) Power of "both" against a W68-sized effect on W68's design 24-41% (12-25% with the
step); IAAFT alone 33-55%, above the forward family at no size cost; the cost of "both" against
the forward family 2.6-4.5 points at 1x, 3.3-8.9 at 2x (material in 5 of 8 cells). W69-sized on W69's design
43-72%. Proposed only: in pre-1939 JST world gates let IAAFT gate at every acf, and read the dry
run's 1914 easy-side FLAG as a 10-19% false-pass risk on a slow outcome (kill-only). W68 and W69
stay FAIL.

## Count after W71 (wide-43, 2026-12-02; on `main` after W69, #300)

W71 `contraction-prevalence` (wide-35's K4: the share of 16 JST economies whose unemployment
rate rose from t-1 to t, used from mid t+1, as a world bad-times dose for the countercyclical
premium; outcome the mean equal-weight JST world log return of equity over bills over t+2..t+4;
controls Y(t+1), Y(t), world GDP growth; 66 annual rows, dose years 1951-2016; a post-war gate
because pre-1913 `unemp` covers at most 8-9 countries) **fails**: b +0.106 log points a year per
unit of B (+2.83% a year per SD of 0.266), NW t +1.58 (predicted b > 0), rank 4 of 41 earlier-dose
calendars (gating) and 4 of 41 IAAFT surrogates (shown by the acf rule, acf1 0.38). R71
(1905-1934) not run. The shifted null is centred and ordinary (SD 1.07, median -0.01; echo rho_k
small). The descriptive era line (cut 1974) did not flag (dose +0.26 SD, outcome +0.02 SD); shown
cell 8 (not gating, about three recessions, not a lead): dose years 1984-2016 t +3.53, 1951-1983 -0.96. Counted under W38's mechanism (a
third dose after W38 and W59): **127 mechanisms, 29 tested by a strategy, none passed; 67 gates,
four kill-only passes (W32, W36, W45, W53), each killed by its replication; family bar p < 0.10 /
127 = 0.00079.** W67 is unused; W70 (zc-curve-1, #303, counted under W24's mechanism) is in review; when it lands
after W71 the count reads 127 mechanisms, 29 tested by a strategy, none passed; 68 gates.

## zc-curve-1: W70 inflation uncertainty on a duration-neutral curve trade (2026-12-02)

W70 `inflation-uncertainty-curve` (next-steps 16(h); wide-40's missing trade: W66's dose
against a duration-neutral 5y-10y curve trade, long 10y and short h x 5y with h the duration
ratio, cash at W66's 3-month rate, relative to the other countries; keyless month-end curves
cached by the lane: BoC, SNB, BoE zero curves, MoF, P11 SE and DE benchmarks, Norges Bank
par yields; W66's window m+3..m+14, controls form, rows, DK 18) **fails on the sign**: b -2.53%
per unit of D (-0.19% per SD of 0.077), DK t -2.49 against a predicted b > 0, rank 41 of 41
earlier-dose calendars and 40 of 41 IAAFT surrogates (both gating: pooled dose acf1 0.966),
2,471 country-months 1991-2024. Shared-phase S null (#284 merged at 22:54 UTC, six minutes before
the card; the card missed it, see the record; its extra kill condition fails too): percentile 1.5, P(|t| >= 2) 5.3%, 95% |t| 2.03. The wrong-sign t is post hoc and
fragile (1991-2007 t -0.01, absolute t +0.41, Fama-MacBeth t -0.28; CH -2.11 and DE -1.52
carry it, JP +2.03; and largely from mixing zero (roll-down) and par (no roll-down)
pricing: reviewer's post hoc check, all seven priced as par t -0.24, zero-curve countries only
+0.38, par countries only +0.71). No replication sample exists (curves start 1985-88). Counted under W24's
mechanism (a third dose-outcome pairing of the inflation-uncertainty premium, after W66):
**127 mechanisms (unchanged), 29 tested by a strategy, none passed; 68 gates, on `main` after
W71 (#304), four kill-only passes (W32, W36, W45, W53), each killed by its replication; family bar
p < 0.10 / 127 = 0.00079.** Record `zc-curve-1.md`.

## The S null on the older panel gates: oversized for W38, just for W50 and W63; five of six rules keep their size by the card; W38 7.1% upper bound, 4.6% post hoc (panel-snull-2, 2026-12-02)

**Method note, descriptive only; these gates are not re-scored** (the convention above covers
only gates carded after #284). `panel-snull-2.md` (card `cards/panel-snull-2.md`, next-steps
14(g2)) ran #284's shared-phase S null (1,000 draws of each gate's own dose, the gate's own fit,
shifts and, for W50, gating IAAFT family) on W38, W39, W41, W41n, W50 and W63; all six reproduce
their records first. DK t past |2|: **18.8% (W38)**, 6.1% (W39), 5.0% (W41), 8.9% (W41n),
**11.0% (W50)**, **11.0% (W63)**; S 95% |t| 2.88, 2.08, 2.00, 2.50, 2.44, 2.36; true t
percentiles 9.8, 58.6, 3.4, 12.7, 59.4, 30.3. Each gate's dose-side rule on the predicted side:
7.1% for W38 (over the 5.9% line, an upper bound: three conditions left out; post hoc, with
them, 4.6%), 3.4, 2.4, 3.9, 3.2, 4.2% for the others. So #284's size problem is not general:
large for slow doses on the 21-market relative-return panel (W53, W56), present for W38's short
war-time JST panel, small or absent otherwise. No verdict or count changes.

## affine-tp-1: W74 inflation uncertainty against an ACM term-premium level (2026-12-03)

W74 `inflation-uncertainty-tp-level` (next-steps 16(h1); Wright's level claim with a model term
premium: an ACM-style affine model fitted per country on the keyless zero curves of CA, CH, GB
and the US, TP from full-sample parameters (not real-time); four honesty checks on the card all hold, the US TP10 tracks the published ACM at
corr 0.97) **fails**: the country's 10-year TP own-detrended and relative to the other three at
m+2 on W66's dose, b +0.352 pp per unit of D, DK t +0.54, rank 21 of 41 clean earlier-dose
calendars (k = 61..139) and 18 of 41 IAAFT surrogates (both gating, acf1 0.980), shared-phase
percentile 64.1 with **P(|t| >= 2) 22.2% and 95% |t| 3.20** (the #284 kill fails too). The
level outcome makes the DK t far more oversized than W66's return outcome (6.2%, 2.11) and the
clean shifted family very wide (SD 2.14, 52% past |2|). Counted under W24's mechanism: **127
mechanisms (unchanged), 29 tested by a strategy, none passed; 69 gates (W74 on top of `main`'s
68; W72/W73 add when they land), four kill-only passes, each killed by its replication; family
bar p < 0.10 / 127 = 0.00079.** Record `affine-tp-1.md`.

## Pre-1939 JST world gates: a 1914 dummy in every fit removes the aligned-step false passes, at a power cost where the effect itself steps (era-fix-1, 2026-12-03)

**Method note, no verdict changes, nothing adopted.** `era-fix-1.md` (card `cards/era-fix-1.md`,
next-steps 16(l1)) re-ran annual-size-1's AR(1) cells with its own seeds (the no-remedy column
reproduces annual-size-1 exactly; no real dose used) under two remedies applied to every fit
(true, 40 outcome-forward calendars, 40 IAAFT surrogates): DUM, a 1914 dose-year dummy; DEM, dose
and outcome demeaned within era. On W69's design with the aligned 1914 step (favoured sign),
"both" falls from 9.7-12.8% to 1.8-3.4% (DUM) / 1.8-3.9% (DEM), the status quo from 11-19% to
3.3-4.2%; for "both" or the status quo no other cell is lifted over 7.3% (the forward
rule and t alone are, on the step cells' other sign, and W68's |t| >= 2 doubles to 6.0-12.4%). Neither remedy fixes the slow outcome itself (W69
design: |t| >= 2 still 20-44%, the forward rule still 8.2-11.3% at phi >= 0.9), so IAAFT must
still gate. Power cost of "both" (no remedy minus remedy, same draws): material in 5 of 24 cells,
the W68 design with the step at 2x (+9.6 to +12.9 DUM / +9.2 to +12.8 DEM: the planted effect steps with the dose and the
remedy discards it) and W68 phi 0.70 at 1x (+6.2 DUM, +5.7 DEM); gains of 2-4.5 points on the
W68 design with the step at 1x and 21-26 points on W69's design without a step at 1x. Card's
reading: fixes size with a material cost, so **proposed only** for gates whose dry run shows the
1914 easy-side FLAG, with DUM preferred (DUM and DEM within 2 points). Post hoc: the false passes
need a large outcome era shift (W69 1.27 SD; W68's 0.38 SD gave none). W68 and W69 stay FAIL.

## W38's S-null excess: card's label "outcome-panel driven, not the war rows alone"; W38 resting on 1920-1921: card's read "ordinary" (86.7th); post hoc (not carded) 90.4th against 197 matched S draws, past the card's 90 line (would read 'unusual'; no label rests on it) (w38-anatomy-2, 2026-12-03)

**Method note, descriptive only; nothing re-scored.** `w38-anatomy-2.md` (card
`cards/w38-anatomy-2.md`, next-steps 14(g3) and 14(j3a)). On panel-snull-2's 1,000 S draws of
W38's dose (regenerated exactly): an iid outcome gives 9.0% past |2| (every dose family 8.1-9.2%,
the floor of a 2-lag DK t on 30 outcome years); the real outcome gives 18.8% with S, 10.1% with
independent phases per market, 18.7% with normal-score dose values, 8.9% with an iid dose (iid-dose cells corrected after review: a
set-order bug; labels unaffected);
synthetic AR(1), Gaussian common factor and permuted-year outcomes give 11-13%. Without outcome
years 1920, 1921 and 1947 the S rate is 16.5%, an ordinary drop (31st percentile of 200
pseudo-episode drops of the same shape). Card's label: **outcome-panel driven, not the war rows
alone**. The true slope's best adjacent outcome-year pair (1920-1921, 58% of b) sits at the 86.7th
percentile of lomo-null-1's 60 matched null fits (**ordinary**; post hoc (not carded) 90.4th against 197 matched S
draws, past the card's 90 line: would read 'unusual'; no label rests on it). No verdict or count changes.

## Post-1950 JST world gates: the rules keep size; a bond-minus-bill outcome and an aligned 1984 step do not (size-post1950-1, 2026-12-03)

**Method note, no verdict changes, no count change, nothing adopted.** `size-post1950-1.md` (card
`cards/size-post1950-1.md`) simulated synthetic AR(1) doses (phi 0.30-0.95, with or without an
upward step from 1984; no real dose used, not even resampled) against the real outcome designs of
W62, W65 and W71 and two auxiliary W71-shaped designs (equity minus bond, bond minus bill), with
the gates' ordinary earlier-dose calendars and IAAFT; 2,000 nulls and 1,000 planted controls per
cell. (1) Without a step every rule keeps size on the three gate designs (acf-rule status quo
<= 4.3%, "both" <= 3.1%, one-sided t <= 5.7%). (2) annual-size-1's split holds after 1950 in
degree (card label "partly"): on W71's rows a bond-minus-bill outcome gives abs t >= 2 in
23.8-43.3% of nulls at phi >= 0.8 (equity minus bond 9.5-12.0%, equity over bills 6.6-10.8%); the
earlier-dose rule alone is oversized there at phi 0.90-0.95 (7.8-9.9%), "both" and the acf rule
keep size. (3) A 1984 dose step, by the card's favoured sign (sign of the raw outcome shift):
W62's design (b > 0, raw +0.002 SD, by a hair) SQ 7.8-9.0%; equity minus bond (b < 0) "both"
9.7-11.8%; bond minus bill (b > 0) t 56-69% / "both" 7.5-12.7%; W71's design (b < 0) unharmed;
W65's design card-favoured b < 0 all rules <= 0.8%, but its other sign b > 0 broke (E 6.9-8.3%,
oversized at phi >= 0.70; I up to 7.6%; "both" and SQ sized): the card's screen misnamed O65.
Post hoc (five designs): the NW t of a 1984 dummy in each gate's own regression (+1.87, +1.47,
-0.58, -1.89, +3.08) names the side that breaks in all five; post-1950 O62 shows false passes
with a raw shift of 0.00 SD, so era-fix-1's (l1a) trigger should be tested on the era-dummy t,
not the raw shift. (4) Power at the failed gates' slopes is
low on the one-year designs ("both" 13-20%, earlier-dose rule 16-23%); on W71's design 23-48% /
33-54%. (5) W71's half-sample pattern (one half t >= 2, the other negative) appears in 14.7-20.3%
of null draws with a full t in [1, 2), and as often under a planted effect (13.9-18.3%): not a
lead. Proposed
only: an era-dummy t line in post-1950 dry runs. W62, W65, W71 stay FAIL.

## Post-1950 JST world gates: a 1980 dose step is dangerous, 1973 is not; only a dummy at the dose's own year helps (era-break-1, 2026-12-03)

**Method note, no verdict changes, no count change, nothing adopted.** `era-break-1.md` (card
`cards/era-break-1.md`) put synthetic AR(1) doses (phi 0.30-0.95; no real dose used) with an
upward step from 1973 or from 1980 against size-post1950-1's five post-1950 designs, each draw
fitted with no remedy, a 1973 dose-year dummy and a 1980 dose-year dummy in every fit (no-remedy
no-step rows reproduce size-post1950-1 exactly). Favoured side = sign of the era-dummy t.
(1) 1973: no design over 7.3% for "both" or the acf-rule status quo (max 5.7 / 6.6% on the
bond-minus-bill design; elevated over 4.9% on the two auxiliary designs). (2) 1980: W62's design
SQ 8.1-9.3%, bond minus bill "both" 20.7-30.4%; the 1980 dummy brings every cell to "both"
<= 3.8%, SQ <= 5.8% (both signs) and lifts no cell; on doses without a step it costs within
+-3.5 points on the one-year designs and 9-11 points on W71's design at 2x with phi >= 0.9; where
the effect itself steps with the dose it costs 6-32 points. (3) A dummy at the wrong year is
worse than none (1973 dummy on a 1980 step: W62 design "both" 8.8-16.6%; 1980 dummy on a 1973
step breaks the other side, up to 12.3%). (4) The era-dummy screen (|t| >= 1.5) was right on 8 of
10 design-years (two false alarms at 1973, both elevated; none missed). Proposed only: the dry
run prints the era-dummy t at 1973, 1980 and the half cut beside the dose's own step there; a
dummy only at the dose's own step year. W62, W65, W71 stay FAIL.

## Count after W72 (wide-44, 2026-12-03; on `main` after W70, W71 and W74, #303/#304/#309; counted under W22's mechanism)

W72 `storage-premium` (wide-22's E2, score 5; the theory of storage: thin inventories mean a
higher futures risk premium, Gorton, Hayashi and Rouwenhorst 2013) **fails**: WTI futures excess
return (EIA contract 2 held into contract 1, month ends) over months m+2..m+4 on ln US crude
stocks ex SPR (EIA weekly) minus their same-month five-year norm, controls own past returns and
realised variance, NW 3, 333 months 1996-03..2023-11: b -4.19% over three months per unit of D
(-0.40% per SD of 0.096), t -0.28 (predicted b < 0), rank 25 of 41 earlier-dose calendars and 13
of 41 phase surrogates (both gating, dose acf1 0.96; IAAFT 21 shown). Every shown cell is inside
|t| 0.75 (with the basis control -0.56 after the review fix of 2026-12-03, first published +0.07 from a one-month-early basis; halves -0.06 / +0.17). The shifted null leaned toward the
predicted sign (median -0.71) and both era lines flagged the easy side (stocks higher and returns
lower after 2009 and after 2014-07); the true t did not use it. R72 (natural gas) not run. With
month ends on the last day both contracts are quoted (the card's wording; the code took each
series' own last quote, 8 months differ) b -5.07, t -0.35, ranks 25 and 13 (post-review check, not
re-gated). **Counted under W22's mechanism** (`hedging-pressure`, wide-11: Keynes-Hicks normal
backwardation, hedgers pay speculators; lead's decision at review, 2026-12-03, reversible by the
owner): the card's channel is that premium with a new dose, physical stocks. The card and the
first version of this paragraph called it a new mechanism and said no gate had used physical
inventories or a commodity futures premium; that was wrong: W48 used goods inventories and W22
tested a futures premium. One gate row: **127 mechanisms (unchanged), 29 tested by a strategy,
none passed; 70 gates (main's 69 after W74 plus W72), four kill-only passes (W32, W36, W45,
W53), each killed by its replication; family bar p < 0.10 / 127 = 0.00079.** W42, W52 and W67
are unused. If W73 (#311) lands first, the gate count is main's plus one. Record `wide-44.md`.

## Count after W73 (wide-45, 2026-12-03; on `main` after W72, #310)

W73 `contraction-prevalence-monthly` (wide-43's WIDER follow-up: W71's prevalence dose on a
monthly, real-time panel; the share of 17 economies whose publisher A harmonised unemployment rate is
higher than twelve months earlier, from P8 vintages from 2013-06 and the 2013 vintage with a
four-month lag before; outcome the 21 French markets' USD excess over the US bill over the next
twelve months, market dummies, DK t by month; 9,691 market-months, 1984-2024) **passes
kill-only**: b +21.1% per unit of B (+5.7% per SD), DK t +3.42, rank 1 of 41 earlier-dose
calendars and 1 of 41 IAAFT surrogates, above the #284 S null's 95% |t| (2.93; S percentile 99.0,
P(|t| >= 2) 20.9%). The shifted null leans toward the predicted side (median +1.46, k 33 at
+2.75, not echoes). The gate's years are those of W71's seen shown cell 1984-2016 (t +3.53). Its
fixed replication **R73** (dose months 1971-1983, ten economies, US outcome, 145 rows) **fails**:
b +18.0, t +0.97, rank 11 of 41 IAAFT. W73 is dead. Counted under W38's mechanism (a fourth dose
after W38, W59, W71), R73 counted as a gate as R45 and R53 were: **127 mechanisms, 29 tested by
a strategy, none passed; 72 gates (on `main` after W72, #310: main's 70 plus W73 and R73), five
kill-only passes (W32, W36, W45, W53, W73), each killed by its replication; family bar p < 0.10 /
127 = 0.00079.** Write-up `research/wide-45.md`.

## Count after W75 (wide-46, 2026-12-03; on `main` after W73, #311; counted under W27's mechanism)

W75 `rule-intensity` (wide-15's X9, score 4; the regulatory-risk premium: a burst of binding
final federal rules raises the regulatory risk equity holders bear, Kalmenovitz 2023
`[memory]`) **fails on the sign**: French Mkt-RF over months m+2..m+4 on the year-on-year log
growth of three months of Federal Register RULE documents (API monthly facet, complete from
1995), controls c12, c1, rv, NW 3, 249 months 2004-10..2025-06: b -1.16% over three months per
unit of D (-0.14% per SD of 0.117), t -0.26 (predicted b > 0), rank 30 of 41 earlier-dose
calendars (gating); IAAFT 31 and phase 23 of 41 shown (dose acf1 0.72). Every shown cell is
inside |t| 1.15 (12-month horizon +1.13, 12-month window +1.03, halves -1.02 / +0.55, without
the midnight-rule windows -0.68, significant rules only -0.62). Shifted null centred (median
+0.17); era lines (cuts 2009-01 and 2017-01) no flag. No replication sample exists (the API
starts 1995). **Counted under W27's mechanism (policy-risk premium; a second dose: executive final rules instead of roll calls)**, the lead's call at review (2026-12-03), reversible by the owner, by the
standard applied to W72 under W22: W27 defined its own dose as law moving through the floor,
"taxes, spending, regulation", so the card's "no earlier gate uses regulatory output" was
overstated (the card argued a new mechanism: binding executive rules already adopted, not
legislative deliberation). One gate row, on `main` after W73 (#311): **127 mechanisms, 29 tested by a strategy, none passed; 73 gates, five kill-only passes (W32, W36, W45, W53, W73), each killed by its replication; family bar p < 0.10 / 127 = 0.00079**. W42, W52 and W67
are unused. Record `wide-46.md`.

## Method note: small-T corrections for the panel DK t (dk-smallt-1, 2026-12-03; descriptive only; nothing re-scored)

On W38's, W39's and W53's designs (T 30 / 88 / 187 periods, 2 / 2 / 6 DK lags) the fixed-b
Bartlett critical value (`grimstrade.forward._ref`: 2.243 / 2.050 / 2.059) and a restricted wild
bootstrap by period bring an iid dose on an iid outcome from 8.4 / 6.0 / 5.9% (|t| >= 2) to 5.8 /
5.4 / 5.1% and 5.2 / 5.5 / 5.4%; a t with T - 1 or T - k degrees of freedom does not (8.0 / 6.2 /
6.5%). None of them fixes a shared-phase dose on an AR(1) or the real outcome (W38 real best
11.4%; W53 about 30%, about 20% without S draws partly aligned with the real dose; W39 S x AR(1)
11-13%), so the adopted S-null kill condition is still needed for all three; alone it keeps size
in 8 of 9 nested cells (1.8-6.4%; W53 real 7.8%, 5.2% without the aligned draws). No correction
met the card's proposal condition; the lane's own suggestion (judge the t condition against the
fixed-b value instead of 2, beside the kill condition) is not adopted. No gate verdict or count
changes. Record `dk-smallt-1.md`.

## Model term premia: real-time parameters give a different series; full-span TP levels carry look-ahead through the VAR (tp-realtime-1, 2026-12-03)

**Method note, descriptive only; nothing re-scored.** `tp-realtime-1.md` (card
`cards/tp-realtime-1.md`, affine-tp-1's follow-up 1). affine-tp-1's ACM 10-year term premium
re-estimated month by month (expanding window, first value at month 120: CA 1995-12, CH 1997-12,
GB and US 1994-12) against the same model on the whole span, to 2025-09 (CH 2025-07): the card's
rule reads **"different series" in all
four** (decade mean gaps -1.5 to -3.4 pp in the 1990s, +0.5 to +0.9 pp in the 2010s; whole-span
level correlations 0.15-0.61; 12-month changes 0.59-0.91). The gap is VAR / price-of-risk drift
(R2: the VAR and prices of risk together carry it, not the short-rate loadings). The shown,
post-hoc P / Q split puts it in the P dynamics (the VAR's estimated long-run mean and
persistence) in CH, GB and US; in CA the risk-neutral dynamics and the PC basis also matter,
offsetting, driven by its 1990s. A rolling 120-month window is worse (explosive in CA through
Phi^Q, in GB mostly through the P-VAR). US real-time against the published ACM: 0.71,
full-span 0.96. This is consistent with W74's real-time cell flipping sign. **Recommendation (not adopted): a future gate on a model TP level takes
real-time parameters as its gate cell, with full-span shown.** W74 stays FAIL; counts unchanged.

## Count after W76 (wide-47, 2026-12-03; on `main` after W75, #314; counted under `ts-carry`'s mechanism)

W76 `curve-carry` (next-steps 16(h2); the trade's own carry as the dose for its relative return,
**zero curves only** (CA, CH, GB, US), one pricing convention, after #303's lesson) **fails on
#284's S-null condition alone**: b +0.749% over twelve months per pp a year of relative carry,
DK t +2.67, 1,614 rows 1991-2024; rank 1 of 41 clean earlier-dose calendars (k 25..103) and 1 of
41 IAAFT surrogates (both gating, acf1 0.921), but the shared-phase S null puts t at its 96.1th
percentile with **P(|t| >= 2) 18.7% and 95% |t| 2.99**. On `main`, the first gate whose verdict the #284
condition decided: without it W76 would have been a kill-only pass (then R76 on the par
countries). Shown: no controls t +1.00, 2008-2024 +0.76, Fama-MacBeth +0.74. The shifted family
is wide (SD 1.78, 40% past |2|) on this four-country, 12-month overlapping outcome. Counted under
`ts-carry`'s mechanism: **127 mechanisms (unchanged), 29 tested by a strategy, none passed; 74
gates (on `main` after W75, #314: main's 73 plus W76), five kill-only passes (W32, W36, W45, W53,
W73), each killed by its replication; family bar p < 0.10 / 127 = 0.00079.** Record
`wide-47.md`.

## Count after R76 (par-carry-1, 2026-12-03; on `main` after W76, #316/#318; counted under `ts-carry`'s mechanism)

R76 (next-steps 16(h2a); W76's rule on the **par-priced** countries JP, SE, DE, NO, one pricing,
run after W76's fail as a confirmation test with W76's full gate, S kill included) **fails**: b
+0.396% over twelve months per pp a year of relative carry, DK t +1.25, 1,616 rows 1991-2024;
rank 12 of 41 clean earlier-dose calendars and 9 of 41 IAAFT surrogates (both gating, acf1
0.833); S null percentile 82.4, P(|t| >= 2) 14.1%, 95% |t| 2.69. Not confirmed by the card's
reading rule; curve carry as a dose is closed on the keyless zero and par panels; W76 stays dead.
Shown: value dose (relative 5y-10y par slope) t +4.48 (W76's same cell +2.89; both post hoc, no S
null). Counted as one more gate under `ts-carry`'s mechanism: **127 mechanisms (unchanged), 29
tested by a strategy, none passed; 75 gates (main's 74 plus R76), five kill-only passes (W32, W36,
W45, W53, W73), each killed by its replication; family bar p < 0.10 / 127 = 0.00079.** Record
`par-carry-1.md`.

## Count after W77 (wide-48, 2026-12-03; on `main` after R76, #319; counted under W38's mechanism)

W77 `employment-turnover` (community ecology's compositional turnover, the Bray-Curtis
dissimilarity of relative abundances, on 13 BLS supersector employment shares between m and
m - 12, own-detrended in logs over 60 months; read as Lilien's reallocation risk, b > 0) on
French Mkt-RF over m+2 .. m+13, controls c12, c1, rv, NW 12, 849 rows 1954-01 .. 2024-09 **fails**:
b +4.29% per unit of D (+2.0% per SD), t +1.42; rank 8 of 41 earlier-dose calendars (k 25..103)
and 7 of 41 phase surrogates (both gating, acf1 0.939; IAAFT 7 of 41 shown). Shifted family SD
1.54, 30% past |2| (a wave in k on a 12-month overlapping outcome). The dose correlates -0.63 with
12-month employment growth and with that growth as a control the slope turns negative (t -0.77):
turnover carries the countercyclical premium, not a separate reallocation premium (Abraham and
Katz 1986). 1954-1988 t +2.37, 1989-2024 +0.09. The card counted a new mechanism with the option
to reassign; the record recommends **W38 `consumption-cycle`'s mechanism**: **127 mechanisms
(unchanged), 29 tested by a strategy, none passed; 76 gates (main's 75 plus W77), five kill-only
passes (W32, W36, W45, W53, W73), each killed by its replication; family bar p < 0.10 / 127 =
0.00079** (with the card's call instead: 128 mechanisms, bar 0.00078). Record `wide-48.md`.

## Count after W78 (tp-rt-gate-1, 2026-12-03; on `main` after W77, #324; counted under `ts-carry`'s mechanism)

W78 `tp-realtime-return` (affine-tp-1's and tp-realtime-1's WIDER follow-up; the dose is the
**real-time** ACM 10-year term premium, parameters re-estimated each month on the zero curves up
to it with at least 120 months, per tp-realtime-1's R4, demeaned across CA, CH, GB, US; outcome
W66's relative publisher A 10-year excess over bills, m+3..m+14, c12 + c36, dummies, DK 18) **fails**:
b -0.167% over twelve months per pp of relative TP (-0.16% per SD of 0.95 pp), DK t -0.35, 1,351
rows 1995-12 .. 2024-07; rank 26 of 41 earlier-dose calendars (k 25..103) and 27 of 41 IAAFT
surrogates (both gating, acf1 0.883); shared-phase S null percentile 40.9, **P(|t| >= 2) 24.4%,
95% |t| 3.34**. Shown: the **full-span** TP dose (look-ahead in its level) t +2.57, at its own S
percentile 98.3 against a 95% |t| of 2.58, so it too would miss the #284 kill by 0.01; the
real-time and full-span doses correlate +0.50 on the gate rows. Real-time cells: 1995-2007 t
-3.29, 2008-2024 +0.86, Fama-MacBeth +1.36, + term spread -0.79. The shifted family leans
positive (median +1.99, SD 1.92, 55% past |2|). Counted under `ts-carry`'s mechanism (a curve-based
bond risk premium predicting bond excess returns, as W76): **127 mechanisms (unchanged), 29 tested
by a strategy, none passed; 77 gates (main's 76 plus W78), five kill-only passes (W32, W36, W45,
W53, W73), each killed by its replication; family bar p < 0.10 / 127 = 0.00079.** Record
`tp-rt-gate-1.md`.

## Count after W79 (spread-unseen-1, 2026-12-03; on `main` after W78, #329; counted under `ts-carry`'s mechanism)

W79 `term-spread-unseen` (tp-country-1's WIDER follow-up; the own term spread y10 - y1 on zero
curves predicting the own 10-year zero's excess return over cash, m+2..m+13, OLS NW 18, on two
samples this repo had not fitted, as two single series joined by a conjunction: both must pass)
**fails**: US McCulloch-Kwon 1952-01 .. 1990-01 (457 rows) b +3.42% over twelve months per pp,
**t +1.70**, rank 1 of 41 shifted (k 25..103, clean) and **7 of 41 IAAFT** (gating, acf1 0.917):
fail; JP bootstrapped MoF zeros 1986-07 .. 2024-08 (458 rows) b +3.46, **t +3.16**, ranks 1 and
1 of 41 (acf1 0.976): pass, with the #272 regime line FLAG (easy side; US n/a). Shown: US
1952-1970 -0.22, 1971-1990 +1.73, + c12 +2.89, y5 - y1 +2.39; JP halves +1.64 / +2.05, without
1986-1990 +4.07; two-country stack +2.62 (uncalibrated). The card's conjunction decided the
verdict (a JP-only gate would have been a kill-only pass). Counted under `ts-carry`'s mechanism
(as W76, W78): **127 mechanisms (unchanged), 29 tested by a strategy, none passed; 78 gates
(main's 77 plus W79), five kill-only passes (W32, W36, W45, W53, W73), each killed by its
replication; family bar p < 0.10 / 127 = 0.00079.** Record `spread-unseen-1.md`.

## A common world dose: W73's full rule keeps its size on its own design; the DK t alone is oversized for B-spectrum doses, the shifted family alone for every slow common dose (common-dose-size-1, 2026-12-03)

`common-dose-size-1.md` (card `cards/common-dose-size-1.md`, next-steps 16(m1), PR #317) re-ran
W73's whole rule (t >= 2, rank <= 2/41 of the earlier-dose calendars k = 13..52, rank <= 2/41 of
40 IAAFT surrogates, t above the S null's 95% abs t, the S null nested per draw with 1,000 draws)
on W73's own 9,691 rows with null doses in place of B: S surrogates of B, IAAFT of B, AR(1) with
B's lag-1 (0.960) or lag-12 (0.915) persistence, 1,000 draws each. **Full rule false passes on the
predicted side 1.6% / 2.1% / 2.0% / 1.9%** (leak-free 1.3-2.0%; mirrored side 1.4-2.3%): sized.
t >= 2 alone 9.8% / 11.8% for S/I doses but 5.2% / 4.3% for AR doses; shifted rank <= 2 alone
17-25% in every cell (the calendars are a smooth wave in k), t + shifted 8.1% / 9.3% on S/I;
IAAFT rank alone 4.2-6.0%; the S kill alone 2.2-2.9%. The S 95% abs t is 3.04-3.06 (median) for
B-spectrum doses and 2.13-2.31 for AR doses, so it must be re-estimated per dose (the #284
convention). W73's shifted lean +1.46 is ordinary under S/I nulls (9-11% of draws lean further)
and unusual under AR nulls (2-4%). Surrogates of B stay partly aligned with B (r0 SD 0.24, no
near-copies); the AR cells give the same reading. Descriptive: no verdict or count change,
nothing adopted.

## Count after W80 (wide-49, 2026-12-07; on `main` after W79, #332; cloud run; a new mechanism by the card's call)

W80 `output-variability` (physiology's loss of heart-rate variability, read as the
macro-volatility premium: D(m) = ln of the SD of the twelve monthly log changes of US industrial
production, as known at the end of m+1 from the P8 vintage of that month-end, minus its
past 60-month mean; predicted b > 0) on French Mkt-RF over m+2 .. m+13, controls c12, c1, rv and
the cycle (twelve-month production growth, same vintage) **in the gate cell**, NW 12, 1,011 rows
1940-07 .. 2024-09 **fails on the sign**: b -3.36% per unit of D (-1.76% per SD), t -1.20; rank
41 of 41 earlier-dose calendars (k 25..103) and 39 of 41 IAAFT surrogates (both gating, acf1
0.959; phase 33 of 41 shown). Shifted family SD 1.32, median +0.74, 23% past abs 2 (a wave in k,
+2.3 to +3.3 at k 39..55, as in W46, W76, W77); IAAFT SD 0.94. Without the cycle control t
-0.44, without controls -0.31; 1940-1982 -2.63, 1983-2024 +0.96; today's revised series -0.73;
a 20% fall within the year is not rarer after high variability (t -0.64). #272 regime line FLAG
(easy side for b > 0; moot). Inputs fetched in the cloud on 2026-12-07; W51's gate reproduced
from the re-fetched files first (t -0.416 against the published -0.42). The card counts a new
mechanism (the cycle is controlled inside the gate cell): **128 mechanisms, 29 tested by a
strategy, none passed; 79 gates (main's 78 plus W80), five kill-only passes (W32, W36, W45, W53,
W73), each killed by its replication; family bar p < 0.10 / 128 = 0.00078** (if the reviewer
counts it under W38's or W44's mechanism instead: 127, bar 0.00079). Record `wide-49.md`.

## The wave in k: what a slow dose looks like on a 12-month outcome; the shifted rank alone is mis-sized on persistent doses, "both" keeps its size (shift-wave-1, 2026-12-07)

`shift-wave-1.md` (card `cards/shift-wave-1.md`, wide-49's DEEPER follow-up, PR #339; cloud,
simulation, no download) replaced the dose by null doses on W80's real rows (D80: 1,011 rows,
12-month outcome, NW 12), the same rows with a 1-month outcome (D80h1, a constructed contrast)
and W51's 406 rows (D51), each raw series once with W80's 60-month own-norm step (N) and once as
a level (L): white noise, AR(1) 0.90 / 0.96 / 0.99, a random walk, IAAFT surrogates of W80's ln
V; plus one direct cell of IAAFT surrogates of W80's real dose (SD, no N / L pair); 27 cell-arms
x 4,000 draws, nested IAAFT rank on 1,000. **The own-norm
step makes the wave only partly**: it turns the offset family of a near-unit-root series into a
wave (slow-wave size WA 1.5-2.4 times the level arm's), but level doses with a memory of a year
or two wave as much and a white-noise dose already waves on the 12-month outcome (WA 0.74
against 0.30 on the 1-month one). W80's own wave is ordinary in size (WA at the 82nd-85th
percentile), unusually clean (LF at the 97th). **The shifted rank alone (rank <= 2 of 41) is
mis-sized on persistent doses**: 9.8-17.4% on D80 for own-normed persistent doses (2.0-3.6 times
nominal; 10.6-11.4% for W80's spectrum; level arms up to 26.2%), 13.3-17.8% on D51 (own-norm), and 6.7-7.5% even for a white-noise dose on the
12-month outcome (4.4% on the 1-month outcome); the step lowers it against the level arm by
2.0-8.8 points. With t >= 2: 2.0-4.6% on D80, 5.9-6.4% on D51. **"Both" (with the IAAFT rank)
1.5-3.8% in every own-norm cell**; the IAAFT rank alone 4.1-5.5%. No other shift set (near half, far half,
k 125..203) is sized. Post hoc (not carded): the rate is about twice as high in the draws with
the smaller wave (a tight family is the bad case), and the 40 calendars act like about 9
independent placebos for W80's spectrum. Descriptive: no verdict or count change, no rule change,
nothing adopted; proposed only: a wave in k is the expected look of a slow dose on an
overlapping outcome, and the shifted rank is never rank / 41 there.

## Count after W82 and W83 (wide-51, 2026-12-07; on `main` after W80, #338; desktop run; two new mechanisms by the card's call)

W82 `serial-test-exit` (medical screening's serial test applied to the trend rule's exits: inside
months whose US market total return over the past twelve months is negative, French Mkt-RF over
m+2 .. m+4 on the as-known unemployment rate minus its own 12-month mean, P8 vintage of the
end of m+1; controls c12, c1, rv; NW 3 in calendar months; 176 rows in 24 spells 1960-03 ..
2023-02; predicted b < 0) **fails on the sign**: b +0.73% per point, t +0.43; -t rank 18 of 41
earlier-dose calendars and 27 of 41 phase surrogates (both gating, acf1 0.862; IAAFT 28 shown).
Livermore's binary form -1.58 (noted only); the all-months slope +2.65 has the countercyclical
premium's sign (a shown cell, not a finding). W83 `slow-variance-load` (multigrid's coarse-grid
correction / GARCH-MIDAS: ln realised variance of daily Mkt-RF over m+2 .. m+4 on twelve-month
as-known G.17 IP.B50001.S growth, controls rv, rv12, c12, c1, NW 3, 1,020 rows 1940-07 .. 2025-06; predicted
b < 0; the first gate with a variance outcome) **fails on the t and the surrogate rank with the
predicted sign**: b -0.0058 per point of growth, t -1.54; -t rank 1 of 41 shifted (SD 0.97) and 3
of 41 phase surrogates (both gating, acf1 0.953; IAAFT 5 shown); without controls -3.16, so past
variance carries most of what production growth tells; post-sample 2011-2025 +0.12. #272 regime
lines: no flag on either; W83's shifts favour the predicted side (dose shift -0.23 SD, under the
0.25 threshold). Both counted new by the lead's call, as the card proposed. Inputs from the desktop cache (no download). **130 mechanisms, 29
tested by a strategy, none passed; 81 gates (main's 79 plus W82 and W83; 82 with wide-50's W81,
#341, open), five kill-only passes (W32, W36, W45, W53, W73), each killed by its replication;
family bar p < 0.10 / 130 = 0.00077** (if the lead counts W82 under W38's cycle mechanism: 129,
bar 0.00078). Record `wide-51.md`.

## Count after W84 and W85 (wide-52, 2026-12-07; on `main` after W82 and W83, #344; desktop run; W84 new, W85 under W22's mechanism, lead's call)

W84 `leverage-load` (structural engineering's buckling load: ln realised variance of daily BTC
returns over the 28 days after Friday f on the mean Binance BTCUSDT perpetual funding rate over
the 28 days to f, annualised; controls rv4, rv52, c4, c52; NW 4; 249 weekly rows 2021-01 ..
2025-10; predicted b > 0) **fails on the shifted rank with the predicted sign**: b +1.22 per unit
of annual funding, t +2.46; rank of t 4 of 41 earlier-dose calendars (k 9..48 weeks, short
because the funding files start 2020-01; k 12-14 weeks give t +2.73 .. +2.93) and 2 of 41 IAAFT
surrogates (both gating, acf1 0.953; phase 2 shown); #272 regime line at a mid-sample cut
(2023-01-01) FLAG (easy side). W85 `crowding-load` (avalanche science's slab load / Brunnermeier,
Nagel and Pedersen's crowding: ln realised variance of daily GLD returns over T+7 .. T+35 on
abs(non-commercial net) / open interest in COMEX gold futures, CFTC legacy COT; same controls; NW
4; 1,020 weekly rows 2005-11 .. 2025-09; predicted b > 0) **fails on the sign**: b -0.72, t
-2.13, rank 41 of 41 in both gating families (k 27..105 weeks; IAAFT, acf1 0.941; phase 36
shown); without controls +2.26 (crowding coincides with up-trends); the opposite sign is post
hoc, noted only. The first gates with variance outcomes on assets the book holds besides US
stocks. Inputs from the desktop cache (no download). Lead's call after review (reversible by the owner): W84 a new
mechanism, as the card proposed; W85 under W22's mechanism (speculators' net position mirrors
hedgers' net position; same COT family, as W72). **131 mechanisms, 29 tested by a strategy,
none passed; 83 gates (main's 81 plus W84 and W85; 84 with wide-50's W81, #341, open), five
kill-only passes (W32, W36, W45, W53, W73), each killed by its replication; family bar p < 0.10 /
131 = 0.00076.** Record `wide-52.md`.
## Count after R64 (reversal-3rd-1, 2026-12-07; on `main` after W82 and W83 (wide-51); desktop run; counted under W64's mechanism)

R64 runs wide-37's carded, shown skip-year cell of W64 `country-reversal` (relative log return
over s-5..s-2, year and market dummies, DK 2, 1,000 calendar-year permutations, tercile book
with a block-4 bootstrap; all three conditions unchanged) on a third sample: the eight cached
emerging-market indices outside both JST 1880-1977 and the French panel P21 (Brazil, India,
Indonesia, Israel, Korea, Malaysia, Mexico, Taiwan), USD price returns, 175 market-years, outcome
years 2003-2024. It **fails all three conditions**: b -0.039, t -0.96, the real t at the 46.6th
percentile of the permutation null (centre -0.89, 5th percentile -2.86, naive t <= -2 a 16.3%
test); book Sharpe -0.03, z -0.25. Power fixed on the card before the run: 20% to pass at the
JST slope, 9% at half. Kill-only and run after W64's fail, like R76: the skip-year lead is
closed. **130 mechanisms (unchanged), 29 tested by a strategy, none passed; 82 gates (main's 81
plus R64; more once wide-50's W81, #341, and wide-52's W84 and W85, #349, merge; both open), five kill-only passes (W32, W36, W45, W53, W73),
each killed by its replication; family bar p < 0.10 / 130 = 0.00077** (unchanged). Record
`reversal-3rd-1.md`.
## Count after W81 (wide-50, 2026-12-07; on `main` after W82 and W83, #344; cloud run; counted under W36's mechanism)

W81 `capacity-drop` (traffic flow's capacity drop, read as a kink in the output-gap premium:
H(m) = max(G(m), 0) beside G(m), G = capacity utilisation in manufacturing minus its own past
120-month mean, as known at the end of m+1 from the Philadelphia Fed real-time vintage labelled
m+1; predicted b_H < 0) on French Mkt-RF over m+2 .. m+13, controls c12, c1, rv and the gap
itself, NW 12, 543 rows 1979-07 .. 2024-09 **fails on the sign**: b_H +1.69% per point (+2.31%
per SD), t +1.00; -t rank 28 of 41 earlier-dose calendars (k 25..103) and 27 of 41 phase
surrogates (both gating, acf1 0.958; IAAFT 30 of 41 and pair-shifted 17 of 41 shown). Shifted
family SD 0.51, median +0.80, all 40 at or above -0.01 (tight and off-centre: a shifted hinge
beside the current gap); pair-shifted (hinge and gap both moved) SD 1.35, median +1.43; phase SD
1.45, 20% past abs 2; IAAFT SD 1.37. The linear gap alone t -0.55; 2009-2024 -1.53; long sample
1966-2024 +1.77; today's revised series +0.06; wide-49's 90th-percentile hinge +0.21 (42 active
rows, 7 spells); a 20% fall within the year is rarer, not more frequent, above the norm (t
-1.74). H > 0 in 61% of the rows, six spells. #272 regime line: no flag. wide-49's other carried
candidate, M8 `forecaster-switching`, was filtered on the card (F1 and F2), not gated. W80's
result file was rebuilt byte for byte from the cache first. Counted under W36's mechanism (the
card's call: a kink is a shape of the output-gap premium; wide-22's Q1 `kingman-bottleneck` was
the same nonlinearity, filtered as W36's channel): **130 mechanisms (unchanged; 129 if W82 is
counted under W38's), 29 tested by a strategy, none passed; 82 gates (main's 81 after W82 and W83,
#344, plus W81), five kill-only passes (W32, W36, W45, W53, W73), each killed by its replication;
family bar p < 0.10 / 130 = 0.00077** (pending: #349 wide-52 (W84, W85) and #350 reversal-3rd-1
(R64), open). First written on the cloud's main as 128 mechanisms / 80 gates; counts updated by the
desktop lead after merging main on 2026-12-07. Record `wide-50.md`.

## Count on main after summary-22 (2026-12-07; on `main` 8d64e6a, after #341-#352; reconciliation only, no new gate)

The count sections above were written by lanes running side by side, each against the main it
saw, so their totals differ (W82 and W83: 81 gates "82 with W81"; W84 and W85: 83 "84 with W81";
R64: 82; W81: 82, pending W84, W85 and R64). On main after all of them merged: the cloud lead's
79 gates after W80 (#338), plus W81 (#341, under W36's mechanism), W82 and W83 (#344, both new),
W84 (#349, new), W85 (#349, under W22's mechanism) and R64 (#350, under W64's mechanism). No
other merged PR of the day adds a gate or a mechanism (shift-wave-2, fall-split-1, eng-ci-3,
fastcap-nonstock-1, panel-power-1, variance-null-1, combo-3; combo-3 combines blocks already
counted). **131 mechanisms (128 + W82, W83, W84), 29 tested by a strategy, none passed; 85
gates, five kill-only passes (W32, W36, W45, W53, W73), each killed by its replication; family
bar p < 0.10 / 131 = 0.00076.** The counting calls (W80, W82, W83, W84 new; W81 under W36's, W85
under W22's) are the lead's, reversible by the owner. The design table at the top of this file
lists gates through W79, plus R64; W80-W85 are in their count sections.
## Count after W86 and W87 (wide-53, 2026-12-07; on `main` after W81, W84 and W85 and R64, #341, #349, #350; desktop run; W86 and W87 under W22's mechanism, lead's call)

W86 `vol-seller-load` (hydraulics' water hammer / crowded volatility selling: SPY log return over
T+7 .. T+35 on leveraged funds' (long - short) / open interest in US equity implied-volatility index (P10 a) futures, CFTC TFF; controls
rv4, rv52, c4, c52; NW 4; 848 weekly rows 2008-09 .. 2025-09; predicted b > 0) **fails on the
sign**: b -0.026, t -0.78; rank of t 6 of 41 earlier-dose calendars (k 27..105 weeks; all 40
shifted t negative, median -1.28) and 29 of 41 IAAFT surrogates (both gating, acf1 0.966; phase 34
shown); #272 regime line (mid-sample cut 2017-01-01) no flag. W87 `basis-load` (wide-52's M3,
liquefaction / the Treasury basis trade: ln realised variance of daily TLT returns over T+7 ..
T+35 on leveraged funds' net short / open interest summed over the Treasury note and bond
futures; same controls; NW 4; 886 rows 2008-06 .. 2025-09; predicted b > 0; variance outcome,
null sizing unverified) **fails on the sign**: b -0.18, t -0.77; rank 23 of 41 shifted and 27 of
41 IAAFT (both gating, acf1 0.995; phase 27 shown); IAAFT SD 1.93 against shifted 0.59 (rho_k
0.56-0.89). Inputs from the desktop cache (no download; cached Yahoo files only). Lead's
call after review (reversible by the owner): both under W22's mechanism (a net position in one
COT market, as W85). **131 mechanisms, 29 tested by a strategy, none passed; 87 gates (main's 85
after W81, W84, W85 and R64, plus W86 and W87), five kill-only passes (W32, W36, W45, W53, W73),
each killed by its replication; family bar p < 0.10 / 131 = 0.00076**.
Record `wide-53.md`.

## Count after W88 (wide-54, 2026-12-07; on `main` after W86 and W87, #353; desktop run; W88 under W9's mechanism, lead's call)

W88 `dealer-cushion` (wide-53's N4, nephrology's saturating clearance / the Grossman-Miller
inventory premium: SPY log return over T+7 .. T+35 on dealers' (long - short) / open interest in
E-mini S&P 500 futures, CFTC TFF 13874A; controls rv4, rv52, c4, c52; NW 4; 886 weekly rows
2008-06 .. 2025-09; predicted b > 0) **fails**: b +0.040, t +1.42; rank of t 20 of 41
earlier-dose calendars (k 27..105 weeks; shifted median +1.34, SD 0.78) and 8 of 41 phase
surrogates (both gating, acf1 0.969, end gap 0.96; IAAFT 5 shown); #272 regime line (mid-sample
cut 2017-01-01) no flag, at the 2009 cut FLAG easy side (shown); without 2008-09 .. 2009-06 t
-0.29. R88 (CME Bitcoin dealers -> BTC) not run. W89 not used. Inputs from the desktop cache (no
download; cached Yahoo files only). Lead's call after review (reversible by the owner): W88
under W9's mechanism (`dealer-backlog`, the Grossman-Miller premium), not new; W89 returned
unused to the lead. **131 mechanisms, 29 tested by a strategy, none passed; 88 gates (main's 87
plus W88), five kill-only passes (W32, W36, W45, W53, W73), each killed by its replication;
family bar p < 0.10 / 131 = 0.00076.** Record `wide-54.md`.

## Count after W90 and W91 (wide-55, 2026-12-07; on `main` after W88, #364; desktop run; W90 under `ts-carry`'s mechanism, W91 new, lead's call)

W90 `hoard-cost` (rheology's yield stress / gold's opportunity cost: gold's next-month return
ln(G(m+2) / G(m+1)), datahub monthly average, on the as-known real 10-year yield, H.15 RIFLGFCY10_N.B minus the
P8 vintage CPI y/y; controls c1, c12, v12; NW 2; 608 monthly rows 1975-01 .. 2025-08; predicted
b > 0) **fails on the sign**: t -0.61; rank 6 of 41 earlier-dose calendars (k 25..103 months; all
40 shifted t negative, median -1.88) and 34 of 41 phase surrogates (both gating, acf1 0.983, end
gap 0.45; IAAFT 28 shown); regime line (cut 2000-01-01) no flag, favours b < 0. W91
`duration-sink` (semiconductor physics' depletion region / duration supply: TLT's four-week return
on the Fed's Treasuries over 10 years, H.4.1, over marketable debt held by the public, MSPD;
controls rv4, rv52, c4, c52; NW 4; 1,084 weekly rows 2004-12 .. 2025-09; predicted b < 0)
**fails**: t -1.88; rank 10 of 41 shifted (k 27..105 weeks; rho_k 0.81-0.98, all 40 negative,
median -1.53) and 2 of 41 IAAFT (both gating, acf1 1.000; phase 3 shown); regime line (cut
2015-01-01) FLAG (easy side); before 2015 +0.47, from 2015 -4.13. One new download: MSPD table 1
(fiscaldata.treasury.gov, keyless, 0.7 MB). Lead's call after review (reversible by the owner):
W90 under `ts-carry`'s mechanism (wide-1 grouped the real rate for GLD with spot carry), not new;
W91 a new mechanism (duration supply). **132 mechanisms, 29 tested by a strategy, none passed; 90
gates (main's 88 after W88, plus W90 and W91), five kill-only passes (W32, W36, W45, W53, W73),
each killed by its replication; family bar p < 0.10 / 132 = 0.00076.** Record `wide-55.md`.
## Count after W89 (wide-56, 2026-12-07; on `main` after W90 and W91 (wide-55, #365); desktop run; W89 under W23's mechanism, lead's call)

W89 `foreign-tide` (irrigation engineering's routed wave / persistent cross-border flow pressure:
French Mkt-RF of month m+2 on foreigners' net purchases of US corporate stocks over their gross
trading, summed over flow months m-4 .. m-2, Treasury TIC S `s1_globl.txt` Grand Total, row m
entering at the end of m+1; controls c12, c1, rv; NW 2; 448 monthly rows 1985-12 .. 2023-03;
predicted b > 0) **fails on the sign**: b -10.6 % per unit of D, t -1.11; rank of t 38 of 41
earlier-dose calendars (k 25..103 months; shifted median -0.30, SD 0.81) and 36 of 41 IAAFT
surrogates (gating, acf1 0.915, end gap 2.21; phase 33 shown); #272 regime line (mid-sample cut
2005-01-01) no flag. R89 not run. W92 not used. One download (TIC file, 3.2 MB); no Yahoo
request. The card proposed new (no earlier gate read a foreign flow into stocks). Lead's call after
review (reversible by the owner): W89 under W23's mechanism (`custody-selling`, foreign capital
flow price pressure on one US asset class), not new; W92 returned unused to the lead. **132
mechanisms, 29 tested by a strategy, none passed; 91 gates (main's 90 after W90 and W91, plus
W89), five kill-only passes (W32, W36, W45, W53, W73), each killed by its replication; family bar
p < 0.10 / 132 = 0.00076.** Record `wide-56.md`.

## Count after W93 (wide-57, 2026-12-07; on `main` after W89 (wide-56, #367); desktop run; W93 new, lead's call)

W93 `fear-quake` (seismology's Gutenberg-Richter b-value, estimated as the Hill index of the 25
largest of 252 daily US equity implied-volatility index (P10 a) log rises, read as a jump-tail premium: SPY log return over T+1 .. T+29
on that index; controls rv4, rv52, c4, c52; NW 4; 1,652 weekly rows 1994-02 .. 2025-09;
predicted b > 0) **fails on the t and the surrogate rank**: b +0.018, t +1.21; rank of t 1 of
41 earlier-dose calendars (k 27..105 weeks; shifted median -0.63, SD 0.78) and 8 of 41 phase
surrogates (both gating, acf1 0.972, end gap 0.44; IAAFT 12 shown); #272 regime line at the
2009 cut FLAG easy side (2017 cut no flag, shown); halves 1994-2009 +0.33, 2010-2025 +0.45.
R93 (EFA and EEM) not run. W94 not used. Inputs from the desktop cache (no download; cached
Yahoo files only). Lead's call after review (reversible by the owner): W93 counted as a new
mechanism (the jump-tail premium read from the US equity implied-volatility index (P10 a)'s tail shape, not W11's critical slowing);
W94 returned unused to the lead. **133 mechanisms, 29 tested by a strategy, none passed; 92
gates (main's 91 after W90, W91 and W89, plus W93), five kill-only passes (W32, W36, W45, W53,
W73), each killed by its replication; family bar p < 0.10 / 133 = 0.00075.** Record `wide-57.md`.

## Count after W95 and W96 (wide-58, 2026-12-07; on `main` after W93 (wide-57, #370); desktop run; W95 under W23's mechanism, W96 new, lead's call)

W95 `vault-flow` (silo engineering's Janssen curve / official-sector flow pressure on gold: gold's
next-month return ln(G(m+2) / G(m+1)), datahub monthly average, on ln(H(m-3) / H(m-15)), H world
official gold holdings in fine troy ounces, publisher B gold `RGV_REVS`; controls c1, c12, v12; NW 2; 608
monthly rows 1975-01 .. 2025-08; predicted b > 0) **fails on the sign**: b -0.173, t -1.05; rank
of t 36 of 41 earlier-dose calendars (k 25..103 months; shifted median +0.22, SD 1.22) and 29 of
41 phase surrogates (gating, acf1 0.968, end gap 0.78; IAAFT 35 shown); regime line (mid-sample
cut 2000-01-01) FLAG easy side, 2009 cut no flag. W96 `wage-cover` (plant physiology's
source-sink ratio / labour-share premium: French Mkt-RF of month m+2 on ln(wages / PCE) of m-1
minus its trailing 120-month mean, P8 BEA A576RC and BEA DPCERC monthly; controls c12, c1, rv; NW 2; 577 monthly
rows 1977-08 .. 2025-08; predicted b > 0) **fails**: t -0.00; rank 20 of 41 shifted (median
-0.20, SD 0.75) and 24 of 41 IAAFT (gating, acf1 0.960, end gap 2.02; phase 17 shown); regime
line (cut 2001-08-01) no flag, 2009 cut FLAG easy side. No replication fixed for either.
Downloads 5.6 MB (publisher B SDMX, keyless; P8); no Yahoo request. Lead's call after review
(reversible by the owner): W95 under W23's mechanism (official reserve managers' flow pressure
on a reserve asset, as W89), W96 new (labour-share / operating-leverage premium).
**134 mechanisms, 29 tested by a strategy, none passed; 94 gates (main's 92 plus W95 and W96), five kill-only passes (W32, W36, W45, W53, W73), each killed by its
replication; family bar p < 0.10 / 134 = 0.00075.** Record `wide-58.md`.

## Count after W97 and W98 (wide-59, 2026-12-07; on `main` after W95 and W96 (wide-58, #381); desktop run; W97 new, W98 under W36's mechanism, lead's call)

W97 `shelter-share` (housing composition risk, Piazzesi, Schneider and Tuzel 2007: French Mkt-RF
of month m+2 on ln(PCE housing / PCE) of the latest year known by June of Y+1, P8 annual,
today's vintage; controls c12, c1, rv; NW 2; 944 monthly rows 1947-01 .. 2025-08; predicted
b < 0) **fails**: b -1.42, t -1.42 with the predicted sign, but rank of t 41 of 41 earlier-dose
calendars (all 40 more negative, -1.70 .. -2.83; shifted median -2.27, SD 0.30) and 4 of 41
phase surrogates (gating, acf1 0.996, end gap 0.61; IAAFT 8 shown); regime lines no flag. A slow
level whose old values "forecast" better than its current one; detrended +1.02, quarterly
housing-and-utilities +2.27 and 2002-2025 +0.39 have the other sign. W98 `starts-gap` (the
housing cycle as an output-gap meter: French Mkt-RF of month m+2 on ln of the three-month mean of
housing starts minus its prior 120-month mean, as known from Philadelphia Fed RTDSM vintages;
controls c12, c1, rv; NW 2; 529 monthly rows 1981-08 .. 2025-08; predicted b < 0) **fails**:
t -0.17; rank 36 of 41 shifted (median -0.94, SD 0.76) and 15 of 41 IAAFT (gating, acf1 0.991,
end gap 1.30; phase 20 shown); permits -0.03, today's Census NRC starts total SAAR -0.10. No replication fixed for
either. Downloads 1.8 MB (P8; Philadelphia Fed); no Yahoo request. Lead's call after review
(reversible by the owner): W97 new (housing-composition risk, Piazzesi, Schneider and Tuzel),
W98 under W36's mechanism (the output-gap channel). **135 mechanisms, 29 tested by a strategy, none passed; 96 gates (main's 94 plus W97
and W98), five kill-only passes (W32, W36, W45, W53, W73), each killed by its replication;
family bar p < 0.10 / 135 = 0.00074.** Record `wide-59.md`.

## Count after W101 and W102 (wide-61, 2026-12-07; on `main` after W97 and W98 (wide-59, #387); desktop run; W101 under W48's mechanism, W102 new, lead's call)

W101 `invest-rate` (production-based q-theory, Cochrane 1991: French Mkt-RF of month m+2 on
ln(real business fixed investment / real output) minus its prior 40 quarters, as known from
Philadelphia Fed RTDSM quarterly vintages; controls c12, c1, rv; NW 2; 616 monthly rows 1974-05 ..
2025-08; predicted b < 0) **fails**: t -0.54; rank 31 of 41 shifted (median -1.30, SD 0.73) and
17 of 41 phase (gating, acf1 0.984, end gap 0.26; IAAFT 13 shown); regime line (cut 2000-01-01)
no flag, 2009 cut FLAG easy side; halves +1.88 / -2.84. W102 `public-capital` (Belo and Yu 2013:
French Mkt-RF of month m+2 on ln(gross government investment / government net stock of the year
before), P8 today's vintage; controls c12, c1, rv; NW 2; 832 monthly rows 1956-05 .. 2025-08;
predicted b > 0) **fails**: t -0.05; rank 4 of 41 shifted (most positive = 1; a narrow,
all-negative null: median -0.47, SD 0.22) and 18 of 41 IAAFT (gating, acf1 0.995, end gap 2.29;
phase 24 shown); regime lines no flag; 2011-2025 -1.60. No replication fixed for either.
Downloads 0.5 MB (P8; Philadelphia Fed); no Yahoo request. Lead's call after review
(reversible by the owner): W101 under W48's mechanism (q-theory: investment reveals the cost of
capital), W102 new (public capital as a shared input, Belo and Yu 2013).
**136 mechanisms, 29 tested by a strategy, none passed; 98 gates (main's 96 plus W101 and W102),
five kill-only passes (W32, W36, W45, W53, W73), each killed by its replication; family bar
p < 0.10 / 136 = 0.00074.** Record `wide-61.md`.

## Count after W99 and W100 (wide-60, 2026-12-07; on `main` after W101 and W102 (wide-61, #390); desktop run; W99 new, W100 under W99's mechanism, lead's call)

W99 `bank-safe-share` (intermediary balance-sheet quantities: French Mkt-RF of month m+2 on
ln(Treasury and agency securities / bank credit) of month m minus its mean over m-120 .. m-1, H.8
all commercial banks, P8 today's vintage; controls c12, c1, rv; NW 2; 721 monthly rows 1965-08
.. 2025-08; predicted b > 0) **passes kill-only**: b +2.31, t +2.71; rank of t 1 of 41
earlier-dose calendars (k 25..103 months; shifted median +0.56, SD 0.78, max +2.41 at k 25) and 1
of 41 IAAFT surrogates (gating, acf1 0.998, end gap 1.89; phase 1 shown); regime line at
1995-08 no flag, **at 2009 FLAG (easy side)**; as known (P8 vintage, 2000-2025) +2.87. **Unreplicated**
(no replication fixed on the card). Post hoc (not carded): 1965-2008 t +2.41, 2009-2025 t -1.77
(rank 41 of 41). W100 `noncore-funding` (Hahm, Shin and Shin's noncore liabilities: the same
design on (large time deposits + borrowings) / (deposits + borrowings), 409 rows 1991-08 ..
2025-08; predicted b < 0) **fails**: t -1.44; rank 16 of 41 shifted (median -0.90, SD 0.75) and 5
of 41 IAAFT (gating, acf1 0.998, end gap 1.76; phase 8 shown); regime lines FLAG (easy side).
Downloads 8.6 MB (P8, its vintage archive); no Yahoo request. Lead's call after review (reversible by the
owner): W99 new (intermediary risk appetite read from bank portfolio composition), W100 under
W99's mechanism. **137 mechanisms, 29 tested by a strategy, none passed; 100 gates (main's 98
after W101 and W102, plus W99 and W100), six kill-only passes (W32, W36, W45, W53, W73, W99): five
killed by their replications, W99 pending its replication R99 (queued as a lane, carded before
any number: another country's bank government-securities share against that market, pre-2008
rows gating); family bar p < 0.10 / 137 = 0.00073.** W99's smallest rank p (1/41 = 0.024) does
not reach the bar: nothing changes in the book. Record `wide-60.md`.

## Count after W103 and W104 (wide-62, 2026-12-07; on `main` after W99 and W100 (wide-60, #391); desktop run; W103 under W24's mechanism, W104 under W36's mechanism, lead's call)

W103 `profit-disagreement` (an uncertainty premium measured by forecaster disagreement, Anderson,
Ghysels and Juergens 2009: French Mkt-RF of month m+2 on ln of the SPF interquartile range of
next-quarter corporate-profit growth forecasts, a quarterly step entering one month after the
survey quarter (1990Q2 from 1990-08); controls c12, c1, rv; NW 2; 578 monthly rows 1977-07 ..
2025-08; predicted b > 0) **fails**: t -0.13; rank 33 of 41 shifted (median +0.39, SD 0.93) and 24
of 41 phase (gating, acf1 0.834, end gap 0.19; IAAFT 19 shown); real-output disagreement -0.58,
12 months -0.56. W104 `anxious-index` (the counter-cyclical premium through the SPF mean
probability of negative real-output growth next quarter, RECESS2; same design and rows; predicted
b > 0) **fails**: t +0.20; rank 29 of 41 shifted (median +0.61, SD 0.94; k 45..61 at +1.1..+2.6,
the opposite phase of an eight-to-nine-year survey cycle) and 19 of 41 IAAFT (gating, acf1 0.926,
end gap 1.18; phase 19 shown); without 2008-09 .. 2009-06 -0.10. No replication fixed for either.
Downloads 0.82 MB (Philadelphia Fed); no Yahoo request. The card proposed W103 new; lead's call
after review (Desktop lead 2026-12-07, reversible by the owner): W103 under W24's mechanism
(forecaster disagreement as a priced state; profit-growth rather than inflation disagreement is a
different variable, the same mechanism), W104 under W36's mechanism (counter-cyclical / output-gap
premium): 0 mechanisms, +2 gates. **137 mechanisms, 29 tested by a strategy, none passed; 102
gates (main's 100 after W99 and W100, plus W103 and W104), six kill-only passes (W32, W36, W45,
W53, W73, W99): five killed by their replications, W99 pending R99; family bar p < 0.10 / 137 =
0.00073.** Record `wide-62.md`.

## Count after R99 (r99-1, 2026-12-08; on `main` after W103 and W104 (wide-62, #394); desktop run; replication of W99, counted as a gate as R32, R36, R45, R53, R73 and R64 were (R64: verdict-table row and "main's 81 plus R64"), lead's call)

R99, the replication of W99 `bank-safe-share` fixed on its card before any number (country by
a carded rule: the most pre-2009 gate rows among keyless, script-allowed sources): Canada's
local market excess return of month m+2 (French international `Canada.Dat` local value-weight
return minus the publisher B / BoC T-bill) on ln(Government of Canada securities / total Canadian-dollar
assets of chartered banks, Bank of Canada C3) of month m minus its mean over m-120 .. m-1;
controls c12, c1, rv (from monthly returns); NW 2; 374 monthly rows 1977-11 .. 2008-12; predicted
b > 0) **fails**: b +0.36, t +0.60; rank of t 21 of 41 earlier-dose calendars (median +0.58, SD
0.42) and 14 of 41 phase surrogates (gating, acf1 0.982, end gap 0.22; IAAFT 12 shown). **W99 is
dead.** Post-2008 rows shown (decide nothing by the card): t +2.84, n 141, the other sign from
the US's post hoc -1.77. Downloads 5.2 MB; no Yahoo request. **137 mechanisms, 29 tested by a
strategy, none passed; 103 gates (main's 102 after W103 and W104, plus R99), six kill-only passes (W32, W36, W45, W53,
W73, W99), all six killed by their replications; family bar p < 0.10 / 137 = 0.00073.** No new
mechanism. The post-2008 Canadian cell is noted only, no lane (a search after a fail). Record
`r99-1.md`.

## Count after W106 and R106 (money-growth-1, 2026-12-08; on `main` after R99 (r99-1, #405); desktop run; W106 new, R106 one gate, lead's call)

W106 `money-growth` (F1 waived by the lead for this information-class lane: French Mkt-RF of
month m+2 on US M2 12-month growth minus its previous 120 months, as known from the Philadelphia
Fed real-time M2 vintages (the Board's H.6 numbers); controls c12, c1, rv; NW 2; 529 monthly rows
1981-08 .. 2025-08; predicted b > 0) **fails**: t +0.08; rank 10 of 41 shifted (median -0.43, SD
0.75) and 25 of 41 IAAFT (gating, acf1 0.971, end gap 1.13; phase 20 shown); regime lines no
flag; without 2020-03 .. 2021-12 -1.11. R106 (JST broad money growth minus its previous ten years,
15 countries other than the US, outcome year t+2, W39's pooled design; 1,095 country-years,
outcome years 1925-2020 without 1939-1946) **clean kill**: t -1.09 against predicted b > 0, rank
32 of 41 shifted, bootstrap p 0.870. Download 0.72 MB (Philadelphia Fed); no P8 file;
no Yahoo request. The Philadelphia Fed Real-Time Data Set is an allowed vintage source (its own
product under its own terms, research use; not P8 content). The card proposed W106 new and R106
no gate; lead's call after review (Desktop lead 2026-12-07, reversible by the owner): W106 new
(money growth as a priced liquidity state; distinct from W99's bank-portfolio composition and
W51's credit cycles), R106 one gate (no mechanism), as R64 ("Count after R64": 82 gates, main's
81 plus R64) and R99: +1 mechanism, +2 gates. **138 mechanisms, 29 tested by a strategy, none
passed; 105 gates (main's 103 after R99, plus W106 and R106), six kill-only passes (W32, W36,
W45, W53, W73, W99), all six killed by their replications; family bar p < 0.10 / 138 =
0.00072.** No follow-ups in this class; the post hoc JST bond lean (t -2.17) is
noted only. Record `money-growth-1.md`.

## Count after W107 (insider-tell-1, 2026-12-08; on `main` after W106 and R106 (money-growth-1, #411) and bsv-bar-1 (#416); desktop run; W107 a new mechanism, lead's call)

W107 `insider-tell` (insiders' private information, Seyhun 1988, Lakonishok and Lee 2001: French
Mkt-RF of month m+2 on the net purchase ratio (P - S) / (P + S) of original Form 4 filings filed
in months m-2 .. m, P / S = filings with an open-market purchase / sale row, SEC insider
transactions data sets, filing-date dated; controls c12, c1, rv; NW 2; 182 monthly rows 2010-07 ..
2025-08; earlier-dose calendars k 13 .. 52 months because the data start in 2006; predicted b > 0)
**fails**: b +2.35, t +0.86 with the predicted sign; rank of t 17 of 41 earlier-dose calendars
(shifted median -0.18, SD 2.01, max +5.38 at k 16) and 14 of 41 phase surrogates (gating, acf1
0.910, end gap 0.02; IAAFT 9 shown); regime line at 2018-02 no flag. Cells: value-weighted ratio
-2.45 and detrended -1.51 (the other sign), all rows 2006-03 .. 2025-08 +0.02, the protocol's k
25 .. 103 family on 131 rows t +0.45, rank 16. No replication fixed. Downloads 888 MB (SEC bulk
zips; project contact from the private folder, never printed); no Yahoo request. The card
proposed W107 new (reviewer option W46's mechanism); lead's call after review (Desktop lead
2026-12-07, reversible by the owner): W107 a new mechanism (insiders' private information on
corporate cash flows, read from their own-money trades; distinct from W46 `ipo-heat`'s issuance
timing): +1 mechanism, +1 gate. Recounted on the merged head (main after #405 R99, #411 W106 /
R106 and #416 bsv-bar-1, whose BAB counts new and tested by a strategy (its tries count note,
2026-12-08 05:31); #410 W105 not merged): **140 mechanisms, 30 tested by a strategy, none passed;
106 gates (main's 105 after W106 and R106, plus W107), six kill-only passes (W32, W36, W45, W53,
W73, W99), all six killed by their replications; family bar p < 0.10 / 140 = 0.00071.** If #410
merges first, the one merging later recounts. Record `insider-tell-1.md`.

## Count after W108 (strike-idleness-1, 2026-12-08; on `main` after W106 and R106 (money-growth-1, #411) and bsv-bar-1 (#416, BAB new); desktop run; W108 under W96's mechanism, lead's call)

W108 `strike-idleness` (labour sociology: French Mkt-RF of month m+2 on ln(1 + BLS major
work-stoppage days idle over m-12 .. m-1) minus the mean of ln(1 + annual days idle) over the ten
latest published years; controls c12, c1, rv; NW 2; 421 rows 1990-08 .. 2025-08; predicted b > 0)
**fails**: t +0.02; rank 18 of 41 shifted (median -0.17, SD 1.02) and 21 of 41 IAAFT (gating,
acf1 0.975, end gap 1.05; phase 22 shown); regime lines no flag at 2008-02, FLAG (easy side) at
the shown 2009 cut; the long annual step dose on 708 rows from 1966-09 has t +0.86. Downloads
167 KB (BLS flat files, project contact from the private folder); no Yahoo request. The card
proposed W108 under W96's mechanism (reviewer option new: labour-conflict / distribution risk);
lead's call after review (Desktop lead 2026-12-07, reversible by the owner): W108 under W96's
mechanism (labour's claim on output as a priced risk): 0 mechanisms, +1 gate. **139 mechanisms,
30 tested by a strategy, none passed; 106 gates (main's 105 after W106, R106 and bsv-bar-1, plus
W108), six kill-only passes (W32, W36, W45, W53, W73, W99), all six killed by their
replications; family bar p < 0.10 / 139 = 0.00072.** Record `strike-idleness-1.md`.

## Count after W105 (policy-surprise-1, 2026-12-08; on `main` after W106 and R106 (money-growth-1, #411) and bsv-bar-1 (#416); desktop run; W105 counted new, lead's call)

## Count after W105 (policy-surprise-1, 2026-12-08; on `main` after W99 and W100 (wide-60, #391) and #408; desktop run; proposed new, the lead decides)

W105 `policy-surprise-drift` (market-implied policy surprises, a new input class; wide-11's F1
waived by the lead for information-class lanes): 20-year constant-maturity par bond excess
return (US Treasury par curve, minus the 3-month bill's carry) summed over days +2 .. +20 after
each scheduled FOMC day, on the day-0 change of the 2-year par yield; OLS, HC1; 253 events
1994-02-04 .. 2025-09-17; predicted b < 0. **Fails**: b +0.014 % per pp, t +0.00; rank 24 of 41
shifted FOMC calendars (k = +-3 .. +-41 sessions, odd, whole event moved; median -0.26, SD 1.06,
min -2.00) and 31 of 41 same-weekday non-FOMC draws (both gating; median -0.69, SD 0.80, min
-2.72). Dose acf1 +0.06: no surrogate family. Regime line no flag. Shown cells all abs(t) <= 1.14.
Downloads 0 bytes (all inputs cached); no Yahoo request; no P8. The card proposed W105 new;
lead's call after review (Desktop lead 2026-12-07, reversible by the owner): W105 counted **new**
(policy-news drift: the weeks after a signed policy surprise; distinct from `ann-1`'s
announcement-day premium, which is about the day itself): +1 mechanism, +1 gate. **140
mechanisms (main's 139 after bsv-bar-1's BAB, plus W105), 30 tested by a strategy, none passed;
106 gates (main's 105 after W106 and R106, plus W105), six kill-only passes (W32, W36, W45, W53, W73, W99), all six killed by their
replications; family bar p < 0.10 / 140 = 0.00071.** Follow-up decided by the lead: one carded re-test `policy-surprise-2` under W105's
mechanism with a cleaner surprise (USMPD / Bauer-Swanson 30-minute-window surprises, cached by
data-wide-3, #401), allowed because W105's card named the measurement noise in its Limits before
any number; it counts toward N; no further variants. Record `policy-surprise-1.md`.

Downloads 0 bytes (all inputs cached); no Yahoo request; no P8. Proposed: W105 new (policy-news
drift); reviewer options: `ann-1`'s mechanism or bond time-series momentum. **As proposed: 138
mechanisms, 29 tested by a strategy, none passed; 101 gates, six kill-only passes (W32, W36, W45,
W53, W73, W99): five killed by their replications, W99 pending R99; family bar p < 0.10 / 138 =
0.00072.** Record `policy-surprise-1.md`.

## Count after W109 (policy-surprise-2, 2026-12-08; on `main` after R99 (r99-1, #405), with W105 (#410) pending; desktop run; W109 under W105's mechanism, W105 new, lead's call)

W109 `policy-surprise-drift-hf` (W105's hypothesis re-tested once on a cleaner dose, lead's DEEPER
call): the same outcome, window, sign, statistic and 253 events as W105, on the USMPD 30-minute
statement surprise (Acosta et al. 2025 method, rebuilt on statements to 2025-11-09; correlation
+1.000 with SF Fed's published series, +0.56 with W105's daily 2-year change). **Fails**: b -6.29 %
per pp of the one-year yield, t -0.71 (predicted b < 0); rank 14 of 41 shifted FOMC calendars
(carried dose, k = +19 .. +97 odd; median -0.33, SD 0.97, min -2.06) and 12 of 41 same-weekday
non-FOMC draws (carried dose, own window excluded; median -0.17, SD 0.85, min -1.74); both
gating. Dose acf1 -0.09: no surrogate family. Regime line no flag. Shown cells all abs(t) < 2
except the day-0 reaction (-2.37, a validity check); without the five largest surprises -1.91
(step 6, noted only). Power: a drift as large as the day-0 move would give t about -0.5. The
class is closed for daily outcomes (lead's brief). Downloads 0 bytes; no network. Lead's call
(Desktop lead 2026-12-07, after review): W109 under W105's mechanism, W105 new; the carried-dose
placebo change accepted (carded before any number). **On `main` (137 mechanisms, 103 gates after R99): with W105 as
proposed and W109, 138 mechanisms, 29 tested by a strategy, none passed; 105 gates, six kill-only
passes (W32, W36, W45, W53, W73, W99), all six killed by their replications; family bar
p < 0.10 / 138 = 0.00072** (W106-W108 pending in other lanes, not included). Record
`policy-surprise-2.md`.

## Count after W110 (fed-text-1, 2026-12-08; on `main` after W106 and R106 (money-growth-1, #411), with W105 as proposed in #410; desktop run; W110 under W105's mechanism, W105 new, lead's call)

W110 `fed-text-tone` (central-bank text, a new input class; wide-11's F1 waived by the lead for
information-class lanes, channel on the card; F2 not waived): the 20-year constant-maturity par
bond excess return (Treasury par curve) over days +2..+20 after each scheduled FOMC statement, on
the change in the statement's tone against the previous scheduled statement; tone = (H - D) /
(H + D) from a noun-direction word list fixed on the card before any count (no language model);
statements fetched from federalreserve.gov (public domain) and dated by their release; 222 events
1994-03-22 .. 2025-09-17; OLS, HC1 **fails**: b -0.002, t -0.01 (predicted b < 0); rank 37 of 41
shifted FOMC calendars (doses carried; median -1.09, SD 1.50) and 27 of 41 same-weekday non-FOMC
draws (median -0.50, SD 0.92). Dose acf1 -0.20: no surrogate family. Regime line no flag. Shown
cells all abs(t) <= 1.39. Post hoc: backward-shifted windows (the weeks before the statement)
give t down to -5.1: the tone follows the bond's earlier move; for a dose fixed at a date,
backward shifts are not a null (a lesson for later text cards; the verdict does not depend on it).
Downloads 15 MB; no Yahoo request; no P8. Proposed: W110 under W105's mechanism (policy-news
drift). **As proposed, with W105 new: 139 mechanisms, 29 tested by a strategy, none passed; 107
gates (main's 105 after W106 and R106, plus W105 and W110), six kill-only passes, all six killed
by their replications; family bar p < 0.10 / 139 = 0.00072.** Record `fed-text-1.md`.

Lead's calls (Desktop lead 2026-12-07, after review of #420, reversible by the owner): W110
counted under W105's mechanism (policy-news drift), +1 gate, no mechanism; W105 counted new as
#410 proposes. Recount on `main` after #416 (BAB new; 139 mechanisms, 30 tested by a strategy,
105 gates), plus W105 (+1 mechanism, +1 gate) and W110 (+1 gate): **140 mechanisms, 30 tested by
a strategy, none passed; 107 gates, six kill-only passes (W32, W36, W45, W53, W73, W99), all six
killed by their replications; family bar p < 0.10 / 140 = 0.00071** (108 gates if W109, #418,
merges first). The class is closed (no more word lists, windows or tone formulas on FOMC texts);
the backward-shift lesson is a dated lesson note in `protocol.md`, no rule change. This paragraph
supersedes the "as proposed" count above.

## Count after W111 (news-uncertainty-1, 2026-12-08; on `main` after W105, W107-W110 (#410, #412, #413, #418, #420); desktop run; W111 under W27's mechanism, lead's call)

W111 `news-uncertainty` (F1 waived by the lead for this information-class lane; F2 passes with
controls: French Mkt-RF of month m+2 on the Baker-Bloom-Davis news-based EPU, a dictionary count
of newspaper articles with no language model, ln minus its previous 60 months; controls c12, c1,
rv; NW 2; 1,180 monthly rows 1927-05 .. 2025-08; predicted b > 0) **passes, kill-only**: t +2.41;
rank 1 of 41 shifted (median -0.30, SD 0.89, 95th percentile +0.82); IAAFT 1 and phase 2 of 41,
both shown (acf1 0.674 below 0.8, end gap 2.20); regime lines 1976-07 and 1985-01 no flag,
2009-01 FLAG (easy side, shown). Eras: 1927-1984 +1.04, 1985-2012 (Brogaard-Detzel's in-sample
years) +2.70, 2013-2025 +1.53; without 1929-10 .. 1932-12 +1.84; 12-month horizon +1.23. No
download, no network, no P8 file, no Yahoo request. Review re-run: t +2.40 / +2.41 /
+2.21 with NW 6 / 12 / 24 lags, rank 1 of 41 shifted at each. The card proposed W111 new; lead's
call after review (Desktop lead 2026-12-07, reversible by the owner): W111 under W27's mechanism
(the Pastor-Veronesi policy-risk premium; W75 was counted there as a second dose, W41 cites the
same premium; a newspaper count is a third dose): 0 mechanisms, +1 gate. **141 mechanisms, 30
tested by a strategy, none passed; 111 gates (main's 110 after #420, plus W111), seven kill-only
passes (W32, W36, W45, W53, W73, W99, W111), six killed by their replications, W111 pending its
replication R111 (mandatory before any further step; to be carded before any number: BBD country
indices outside the US against each country's market excess return); family bar p < 0.10 / 141
= 0.00071.** W111's smallest rank p (1/41 = 0.024) does not reach the bar: nothing changes in
the book. Record `news-uncertainty-1.md`.

## Current counts (recount-1, 2026-12-08)

Reconciliation only, no new gate or try; on `main` 141ad1c3 (after #423). Twelve PRs merged
between 01:11 and 10:23 UTC, each writing its own "count after this PR" against the main it saw,
so the count sections above disagree (W107: 140 / 106; W108: 139 / 106; W105: 140 / 106, plus an
empty duplicate heading and an orphaned "as proposed 138 / 101" paragraph left by a merge; W109:
138 / 105; W110: 140 / 107). This section supersedes them all. Classifications are the lead's
calls as written in each PR's record (Desktop lead 2026-12-07, reversible by the owner); anchor:
summary-27 (#404), 137 mechanisms, 29 tested by a strategy, 100 gates, six kill-only passes.

| Step | PR (lane) | Classification (lead's call) | Mechanisms | Tested by a strategy | Gates |
|---|---|---|---:|---:|---:|
| anchor | #404 (summary-27) | after W99 / W100 (#391) | 137 | 29 | 100 |
| W103 | #394 (wide-62) | under W24's mechanism (card: new) | 137 | 29 | 101 |
| W104 | #394 (wide-62) | under W36's mechanism | 137 | 29 | 102 |
| R99 | #405 (r99-1) | replication gate, fails: W99 killed | 137 | 29 | 103 |
| W106 | #411 (money-growth-1) | new mechanism (money growth as a priced liquidity state) | 138 | 29 | 104 |
| R106 | #411 (money-growth-1) | one gate, no mechanism (card: no gate) | 138 | 29 | 105 |
| BAB | #416 (bsv-bar-1) | new mechanism, tested by a strategy (failed); no gate | 139 | 30 | 105 |
| osap-bar-1 | #419 | N + 210; no mechanism, no gate | 139 | 30 | 105 |
| aqr-century-bar-1 | #421 | N + 43; defensive under BAB; no mechanism, no gate | 139 | 30 | 105 |
| W107 | #412 (insider-tell-1) | new mechanism (insiders' private information) | 140 | 30 | 106 |
| W108 | #413 (strike-idleness-1) | under W96's mechanism | 140 | 30 | 107 |
| W105 | #410 (policy-surprise-1) | new mechanism (policy-news drift) | 141 | 30 | 108 |
| W109 | #418 (policy-surprise-2) | under W105's mechanism | 141 | 30 | 109 |
| W110 | #420 (fed-text-1) | under W105's mechanism | 141 | 30 | 110 |
| W111 | #423 (news-uncertainty-1) | under W27's mechanism (card: new); kill-only pass, open | 141 | 30 | 111 |
| others | #399, #407, #409, #415, #417, #424 and engineering PRs | counts unchanged (robustness, methods or P1 rows) | 141 | 30 | 111 |

**141 mechanisms, 30 tested by a strategy, none passed; 111 gates; seven kill-only passes (W32,
W36, W45, W53, W73, W99, W111), six killed by their replications (R32, R36, R45, R53, R73, R99), W111
open, pending its replication R111; family bar p < 0.10 / 141 = 0.00071 (mechanism-bar z
3.19).** Gate ids W92 and W94 are unused (held by the lead), as are W42, W52 and W67.

N for a new pick (computed read-only with `grimstrade.register`'s own functions on the fetched
remotes; `BAR.md` not regenerated here, it still shows N 1,189 from 00:30): **1,236** by the
register's rule (1,224 selectable rows plus 12 live; measured N_eff 560, z 4.73). The register
counts only `variant` and `baseline` rows, so the six `search` rows are not in N at all; with
them at their stated N as the lead accepted (osap-bar-1 208, aqr-century-bar-1 9 + 9 + 6 + 7 +
9 = 40): **1,484** (N_eff 673, z 4.79). The second number is the one the lead's calls imply;
`eng-register-n` (Lane queue 5(i)) makes the register produce it.

Disagreements between a card's proposal and the lead's call (the lead's call is used above):
W103 (card new; lead W24's), R106 (card no gate; lead one gate), W111 (card new, reviewer options
W34's or W24's; lead W27's). Merge artefact noted, not edited (append-only): the three W105 rows
stamped 2026-12-08 00:47 in `tries.md` (pick note, gate row, count note) each appear three times
on `main`; all are `note` rows, so N is unaffected, but the register counts each copy as a try.

## Count after R111 (r111-1, 2026-12-08; on `main` 141ad1c after W111 (#423); desktop run; replication of W111, counted as a gate as R32, R36, R45, R53, R73 and R99 were; proposal, the lead decides)

R111, the replication of W111 `news-uncertainty` fixed on its card before any number: the
Baker-Bloom-Davis news-based EPU of the 19 non-US countries of `All_Country_Data.xlsx` (one
fetch; imputed months dropped), ln minus its previous 60 months, against each country's JKP
value-weighted market excess return of month m+2 (USD over the US bill); controls c12, c1, rv
from the country's own JKP series; country dummies; Driscoll-Kraay t by month, 2 lags; 5,791
country-months 1990-01 .. 2025-08; predicted b > 0) **fails**: b +0.50 % a month per log point
(+0.23 per SD), t +1.47; rank of t 4 of 41 earlier-dose calendars (median +0.22, SD 1.01, 95th
percentile +1.51); surrogate panels shown (pooled acf1 0.677): ranks 6 and 5. With W111's US dose
as a control the country slope is t +0.53; 12-month horizon -0.30. **W111 is dead**, killed by
its replication. Downloads 188 KB; no Yahoo request; no P8 file. **141 mechanisms, 30
tested by a strategy, none passed; 112 gates (main's 111 plus R111), seven kill-only passes (W32,
W36, W45, W53, W73, W99, W111), all seven killed by their replications; family bar p < 0.10 /
141 = 0.00071.** No new mechanism. Record `r111-1.md`.

Lead's calls (Desktop lead 2026-12-07, after review of #428, reversible by the owner): R111
counted as one gate under W27's mechanism (W111's), no new mechanism. W111 is killed by its
replication. Recount on `main` after recount-1 (#429; 141 mechanisms, 30 tested by a strategy,
111 gates) plus R111: **141 mechanisms, 30 tested by a strategy, none passed; 112 gates, seven
kill-only passes (W32, W36, W45, W53, W73, W99, W111), all seven killed by their replications
(R32, R36, R45, R53, R73, R99, R111); family bar p < 0.10 / 141 = 0.00071.** No follow-ups on
W111. Review re-ran R111 from cache: identical output.

| Step | PR (lane) | Classification (lead's call) | Mechanisms | Tested by a strategy | Gates |
|---|---|---|---:|---:|---:|
| R106b | #451 (money-asknown-1) | replication of W106's mechanism under a new data vintage (money as first printed, OECD MEI via the Dallas Fed real-time database; R106-AK in the card, results and tries row): one gate, no mechanism; clean kill, wrong sign (t -2.68, phase rank 41 of 41); on main 625ac436 after W112 (#462); count section left to the summary lane | 142 | 30 | 114 |

## W113 `survey-mfg` (survey-mfg-1, #453, 2026-12-08)

| Gate (run, branch) | Placebos | Backward shift of a price-responsive dose? | True statistic | Could the verdict flip? |
|---|---|---|---|---|
| W113 `survey-mfg` (survey-mfg-1, counted under W36's mechanism with W104, lead's call; +1 gate, no new mechanism) | k = 25..103 months (odd), earlier only; 40 IAAFT surrogates (both gating, acf1 0.907; phase shown) | not used (earlier only) | t +0.67 (predicted < 0), rank 28 of 41; surrogate rank 27 | no: wrong sign, t and both ranks; no replication (carded only after a pass) |

## W115 `lending-standards` (lending-standards-1, #476, 2026-12-08)

| Gate (run, branch) | Placebos | Backward shift of a price-responsive dose? | True statistic | Could the verdict flip? |
|---|---|---|---|---|
| W115 `lending-standards` (lending-standards-1, card label `WLS`; counted as a new mechanism, bank credit supply as a cash-flow signal, lead's call: no earlier gate tests lending standards or credit supply, and W39 (bank equity capital) and W38 (consumption) are other mechanisms; +1 gate, +1 mechanism; count section left to the summary lane) | joint earlier-dose calendars k = 8..47 quarters (40, both countries shifted together); joint block bootstrap (999, blocks of 4 quarters) | not used (earlier only) | pooled US + Japan b -1.02 % per SD, DK t -1.31 (predicted < 0), calendar rank 2 of 41, bootstrap p 0.113 | no: t above -2 and bootstrap p above 0.049 (pass needs all four); review re-ran it from cache, identical |

## W116 `maturity-wall` (maturity-wall-1, #471, 2026-12-08)

| Gate (run, branch) | Placebos | Backward shift of a price-responsive dose? | True statistic | Could the verdict flip? |
|---|---|---|---|---|
| W116 `maturity-wall` (maturity-wall-1, card label `maturity-wall`; counted as a new mechanism, corporate rollover risk, lead's call: no earlier gate tests the refinancing risk of corporate debt falling due, and W38 (a business-cycle consumption premium), W46 (firms timing equity issues) and W91 (Treasury duration supply on bond returns) are other channels; +1 gate, +1 mechanism; count section left to the summary lane) | k = 25..103 months (odd), earlier only; 40 phase surrogates (both gating, acf1 0.989, end gap 0.12; IAAFT shown) | not used (earlier only) | b -0.17 % per SD, NW t -0.10 (predicted > 0), rank 17 of 41; surrogate rank 23; real-time check on the 39 archived Z.1 releases b -0.35 (98 rows) | no: wrong sign, t, both ranks and the real-time condition; rule (b) in scope, does not act; review re-ran it from cache, identical |

## W118 `slow-variance-load` outside the US (ip-asknown-1, #475, 2026-12-08)

| Gate (run, branch) | Placebos | Backward shift of a price-responsive dose? | True statistic | Could the verdict flip? |
|---|---|---|---|---|
| W118 `slow-variance-load` (ip-asknown-1; W83's design on industrial production as known in OECD Main Economic Indicators via the Dallas Fed real-time database, 17 non-US markets, JKP daily returns, 2,034 rows 1986-11 .. 1999-01; counted under W83's mechanism, lead's call: +1 gate, no new mechanism; count section left to the summary lane) | k = 25..103 months (odd), earlier only, all countries shifted together; 40 multivariate phase surrogates with shared phases (both gating, pooled acf1 0.927; multivariate IAAFT shown) | not used (earlier only) | DK t +0.24 (predicted < 0), calendar rank 32 of 41; surrogate rank 24 (IAAFT 27) | no: wrong sign, t and both ranks; no replication (carded only after a pass) |

## W120 `fed-record-tone` (fed-record-tone-1, #478, 2026-12-08)

| Gate (run, branch) | Placebos | Backward shift of a price-responsive dose? | True statistic | Could the verdict flip? |
|---|---|---|---|---|
| W120 `fed-record-tone` (fed-record-tone-1, card label "W-new"; number given by the lead, W119 held for another PR; counted under W105's mechanism, policy-news drift, as W110 is, lead's call: +1 gate, no new mechanism; fed-text-1's frozen word list on the FOMC Record of Policy Actions 1967-1992, directive's first paragraph, tone change vs the previous release, dated by policy-calendar-1's printed release dates, first usable close the next session; 10-year par bond excess return days +2..+20, a forced deviation from W110's 20-year stated on the card; no language model; count section left to the summary lane) | forward-shifted calendars k = +21..+99 (odd, doses carried) and 40 same-weekday draws (seed 13101), both gating | no (a text dose; backward shifts shown as a description only, cell 13) | b -0.166 % per unit of tone, HC1 t -0.64 (predicted < 0), n 252 events 1967-07-31..1993-02-05; rank 5 of 41 shifted calendars, rank 8 of 41 same-weekday draws | no: t and both ranks far from the bar (t <= -2, rank <= 2 in both); rule (b) out of scope; review re-ran it from cache, identical |

## R117, replication of W117 `ec-industry` (ec-industry-rep-1, #491, 2026-12-08)

| Gate (run, branch) | Placebos | Backward shift of a price-responsive dose? | True statistic | Could the verdict flip? |
|---|---|---|---|---|
| R117, replication of W117 (ec-industry-rep-1, `cards/ec-industry-rep-1.md`; W117's design frozen on R114's 16 new EC survey countries, JKP USD returns, four controls; main number known before the card from R114's post-hoc cell; one gate, no new mechanism, counted by the lead's call at review) | k = 25..103 months (odd), earlier only; 1,000 shared-phase joint surrogates (#284, seed 8114, gating kill); rule (b) on the cross-country means (STEP yes, FLAG yes; does not act without SQ-both) | not used (earlier only) | t -2.02 (predicted < 0), b -0.45 % a month per SD, rank 15 of 41; joint-null percentile 15.9% (5% quantile -3.27, 95% abs t 3.95) | no: misses conditions 3 and 4; **W117 dead**, killed by its replication |

## R114, replication of W114 `consumer-confidence-xc` (sentiment-eu-rep-1, #480, 2026-12-08)

| Gate (run, branch) | Placebos | Backward shift of a price-responsive dose? | True statistic | Could the verdict flip? |
|---|---|---|---|---|
| R114, replication of W114 (sentiment-eu-rep-1, `cards/sentiment-eu-rep-1.md`; W114's design frozen on 16 EC survey countries W114 and the paper never used, JKP USD returns, four controls; one gate, no new mechanism, the lead decides) | k = 25..103 months (odd), earlier only; 1,000 shared-phase joint surrogates (#284, gating kill); rule (b) on the cross-country means (does not act) | not used (earlier only) | t -2.10 (predicted < 0), b -0.36 % a month per SD, rank 1 of 41; joint-null percentile 5.8% (5% quantile -2.15, 95% abs t 2.42) | no: misses the #284 kill condition; **W114 dead**, killed by its replication |

## W124 `beige-book-tone` (beige-book-tone-1, #497, 2026-12-08)

| Gate (run, branch) | Placebos | Backward shift of a price-responsive dose? | True statistic | Could the verdict flip? |
|---|---|---|---|---|
| W124 `beige-book-tone` (beige-book-tone-1, card label "W-new"; number given by the lead, W123 reserved for news-pessimism-day-1; lead's call: NEW mechanism, slow diffusion of real-activity news, +1 mechanism, +1 gate; not W105's policy news (no policy view, activity words only, stocks) and not W36's counter-cyclical premium (opposite sign, level dose); fed-text-1's direction words and counting rule with activity targets fixed on the card, no language model; tone change of the Beige Book national summary vs the previous Book, dated by the Board's printed release day from 1996-10 and the Board's file-name cover date before, first usable close the next session; French Mkt-RF days +2..+20; count section left to the summary lane) | forward-shifted calendars k = +21..+99 (odd, doses carried) and 40 same-weekday draws (seed 13301), both gating | no (a text dose; backward shifts shown as a description only, cell 9) | b +0.344 % per unit of tone, HC1 t +0.42 (predicted > 0), n 334 events 1983-08-10..2025-09-03; rank 13 of 41 shifted calendars, rank 28 of 41 same-weekday draws | no: t and both ranks far from the bar (t >= +2, rank <= 2 in both); rule (b) out of scope; review re-ran it from cache, identical |

## W112 `cfo-survey` (cfo-survey-1, #462, 2026-12-08)

| Gate (run, branch) | Placebos | Backward shift of a price-responsive dose? | True statistic | Could the verdict flip? |
|---|---|---|---|---|
| W112 `cfo-survey` (cfo-survey-1, card label `cfo-survey`; counted as a new mechanism, survey return expectations, lead's call: W34's panic words and W45's arms fear are other mechanisms; F2 accepted as met with controls c12, c1, rv fixed on the card; +1 gate, +1 mechanism; entry appended by summary-30, ledger-consistency-1 found it missing) | k = 25..103 months (odd), earlier only; 40 phase surrogates (both gating, acf1 0.864, end gap 0.14; IAAFT shown) | not used (earlier only) | b -3.88 % per point of expected return (-4.67 % per SD), NW t -3.21 (predicted < 0), rank 1 of 41; phase-surrogate rank 4 (IAAFT 1, shown); 151 rows 2012-02..2024-08, about 13 effective years | no: gating surrogate rank 4 > 2; kill-only anyway; review re-ran it from cache, identical |

## W114 `sentiment-eu` (sentiment-eu-1, #461, 2026-12-08)

| Gate (run, branch) | Placebos | Backward shift of a price-responsive dose? | True statistic | Could the verdict flip? |
|---|---|---|---|---|
| W114 `sentiment-eu` (sentiment-eu-1, card label SE1; out-of-sample replication of Schmeling 2009 on 2006-2025; counted as a new mechanism, consumer sentiment as a contrarian predictor of country returns, lead's call: not `gap`'s, whose low sentiment is bearish; +1 gate, +1 mechanism; entry appended by summary-30, ledger-consistency-1 found it missing) | earlier-dose calendars s = 25..103 months (gating); 1,000 shared-phase joint surrogates (#284, gating); rule (b) on the cross-country means (in scope, STEP no, FLAG no, does not act) | not used (earlier only) | b -0.44 % a month per SD, DK t -4.67 (predicted < 0), rank 1 of 41; joint-null percentile 0.4 (95% abs t 3.38, P(abs t >= 2) 0.283); 11 countries, 2,486 rows, dose months 2006-01..2024-12, effective N about 27 country-years: **pass (kill-only)** | killed by its replication R114 (#480: t -2.10, rank 1 of 41, joint-null percentile 5.8, misses the #284 kill condition); one-sided p about 0.004 was far above the bar 0.00071 anyway |

## W117 `ec-industry` (ec-industry-1, #482, 2026-12-08)

| Gate (run, branch) | Placebos | Backward shift of a price-responsive dose? | True statistic | Could the verdict flip? |
|---|---|---|---|---|
| W117 `ec-industry` (ec-industry-1, card label EI1; WIDER follow-up of W114 on the EC industry confidence indicator; counted under W114's mechanism, lead's call: same survey programme, sign and years, dose correlation +0.65 with W114's; +1 gate, no new mechanism; entry appended by summary-30, ledger-consistency-1 found it missing) | earlier-dose calendars s = 25..103 months (gating); 1,000 shared-phase joint surrogates (#284, seed 8112, gating); rule (b) on the cross-country means (in scope, STEP no, FLAG yes, does not act) | not used (earlier only) | b -0.65 % a month per SD, DK t -4.91 (predicted < 0), rank 1 of 41; joint-null percentile 0.1 (5% quantile -3.15, 95% abs t 3.50, P(abs t >= 2) 0.369); 11 countries, 2,489 rows, dose months 2006-01..2024-12; with W114's dose in the same fit: industry t -2.93, consumer t -1.31: **pass (kill-only)** | killed by its replication R117 (#491: t -2.02, rank 15 of 41, joint-null percentile 15.9); with W114 one survey-confidence signal, not two independent results |

## W121 `partisan-xc` (partisan-xc-1, #493, 2026-12-08)

| Gate (run, branch) | Placebos | Backward shift of a price-responsive dose? | True statistic | Could the verdict flip? |
|---|---|---|---|---|
| W121 `partisan-xc` (partisan-xc-1, card label W-new, gate PX1; counted as a new mechanism, the partisan risk-aversion premium (which side is in power), lead's call: not W27's policy uncertainty nor W41's cabinet-change events; +1 gate, +1 mechanism; entry appended by summary-30: the tries row starts with the label PX1, so ledger-consistency-1's unlisted-gate check does not see it) | earlier-dose calendars s = 25..103 months (gating); 1,000 shared-phase joint surrogates (#284, seed 2612, gating); rule (b) out of scope (panel with month effects) | not used (earlier only) | b +0.057 % a month per unit left share (+0.69 % a year; predicted > 0), DK t +0.52, rank 14 of 41; 30.1% of joint-null draws at or above the true t (95% quantile +1.86); 18 countries, 9,225 rows, dose months 1976-01..2022-12 | no: fails conditions 2-4; dead, no re-run |


## W122 `tankan-xc` (tankan-xc-1, #492, 2026-12-08)

| Gate (run, branch) | Placebos | Backward shift of a price-responsive dose? | True statistic | Could the verdict flip? |
|---|---|---|---|---|
| W122 `tankan-xc` (tankan-xc-1, card label W-new, gate TK1; W117's design on Japan's TANKAN large-manufacturer business-conditions index as first published; counted under W114's mechanism, lead's call: +1 gate, no new mechanism; entry appended by summary-30: the tries row starts with the label TK1, so the unlisted-gate check does not see it) | earlier-dose calendars (40, on the 443 rows from 1988-02, gating); 1,000 phase surrogates (seed 8112, gating); rule (b) in scope, STEP no, FLAG no, does not act | not used (earlier only) | b -0.33 % a month per SD (predicted < 0), NW t -1.30, rank 19 of 41; phase-null percentile 19.2 (5% quantile -2.62, P(abs t >= 2) 0.197); 527 rows, dose months 1981-02..2024-12, effective N about 44 years | no: fails conditions 2-4 |

## Count after summary-30 (2026-12-08; on `main` 69d38b18 after #462, #451, #461, #453, #476, #471, #482, #475, #478, #491, #493, #492, #480, #497; reconciliation only, no new gate or try)

Recounted with `research/lib/ledgerconsistency1.py` (#466) on this branch after the entries above.
Before them the script gave 143 mechanisms, 30 tested by a strategy, 118 gates and seven kill-only
passes on `main` ae7aa417, and listed W112, W114 and W117 as gates with a `tries.md` row but no
`gate-null.md` entry (the lead's brief named W112 and W114; W117 was missing too). After main
moved to 9741d8d4, R117 (#491) and R114 (#480) had their entries but W121 (#493) and W122 (#492) had none; the
script did not list them, because their `tries.md` rows start with the card labels PX1 and TK1,
not the gate ids. The entries for W112, W114, W117, W121 and W122 are appended above. W124 (#497) merged at review with its own entry above. Classifications are the lead's calls as written in
each PR's record (Desktop lead 2026-12-07, reversible by the owner); anchor: the R111 section
(141 mechanisms, 30 tested by a strategy, 112 gates, seven kill-only passes).

| Step | PR (lane) | Classification (lead's call) | Mechanisms | Tested by a strategy | Gates |
|---|---|---|---:|---:|---:|
| anchor | #428 (r111-1) | after R111; recount-1 (#429) plus R111 | 141 | 30 | 112 |
| W112 | #462 (cfo-survey-1) | new mechanism (survey return expectations); fails | 142 | 30 | 113 |
| R106b | #451 (money-asknown-1) | replication under W106's mechanism, one gate; clean kill | 142 | 30 | 114 |
| W114 | #461 (sentiment-eu-1) | new mechanism (consumer sentiment as a contrarian predictor of country returns); kill-only pass, killed by R114 | 143 | 30 | 115 |
| W113 | #453 (survey-mfg-1) | under W36's mechanism; fails | 143 | 30 | 116 |
| W115 | #476 (lending-standards-1) | new mechanism (bank credit supply); fails | 144 | 30 | 117 |
| W116 | #471 (maturity-wall-1) | new mechanism (corporate rollover risk); fails | 145 | 30 | 118 |
| W117 | #482 (ec-industry-1) | under W114's mechanism; kill-only pass, killed by R117 | 145 | 30 | 119 |
| W118 | #475 (ip-asknown-1) | under W83's mechanism; fails | 145 | 30 | 120 |
| W120 | #478 (fed-record-tone-1) | under W105's mechanism; fails | 145 | 30 | 121 |
| R117 | #491 (ec-industry-rep-1) | replication of W117 under W114's mechanism, one gate; fails, W117 dead | 145 | 30 | 122 |
| W121 | #493 (partisan-xc-1) | new mechanism (partisan risk-aversion premium); fails | 146 | 30 | 123 |
| W122 | #492 (tankan-xc-1) | under W114's mechanism (W117's design on Japan's TANKAN); fails | 146 | 30 | 124 |
| R114 | #480 (sentiment-eu-rep-1) | replication of W114 under W114's mechanism, one gate; fails, W114 dead | 146 | 30 | 125 |
| others | #484, #487 and the records, data and engineering PRs since #449 | counts unchanged (#484 is a kill-only robustness run of W114, not a gate; #487 a calibration note, no gate) | 146 | 30 | 125 |
| W124 | #497 (beige-book-tone-1) | new mechanism (slow diffusion of real-activity news); fails | 147 | 30 | 126 |

**147 mechanisms, 30 tested by a strategy, none passed; 126 gates; nine kill-only passes (W32,
W36, W45, W53, W73, W99, W111, W114, W117), all nine killed by their replications (R32, R36,
R45, R53, R73, R99, R111, R114, R117); family bar p < 0.10 / 147 = 0.00068 (mechanism-bar z
3.20).** W114 and W117 were one survey-confidence signal; both were killed by their replications
(R114, R117); W122 (TANKAN, Japan) under the same mechanism fails too. Gate ids W42,
W52, W67, W92 and W94 are unused; W119 is held for fraud-revelation-1 (#477, not on `main`).

Mechanism list, change since the R111 section: +6, all the lead's calls: survey return
expectations (W112), consumer sentiment as a contrarian predictor of country returns (W114; W117
under it), bank credit supply (W115), corporate rollover risk (W116), partisan risk-aversion
premium (W121), slow diffusion of real-activity news (W124). No mechanism tested by a strategy was added.

N for a new pick: `BAR.md` regenerated on this branch (`uv run python -m grimstrade.register`,
`register2.py estimate`, then the register again, on the remotes as fetched at the start of the
lane): **N 1,761** (1,195 selectable rows, 9 search rows at their stated N 554, 12 live), N_eff
798 at measured rho 0.55, **pick-bar z 4.84**, unchanged since the last regeneration (all of the
day's gate rows are `note` rows).

Pending, not counted: W119 `fraud-revelation` (#477; the PR's own record says it fails; owner
action is open on it). W123 pending (#495): `news-pessimism-day`, kill-only pass, unreplicated, not on `main` at this recount.

## Verdict table after summary-30 (all 126 gates on `main` 69d38b18)

Appended as ledger-consistency-1 proposal 2 asked (lead's call at #466); the table above at the
top of this file, the one-row tables and the "Count after" sections stay as written. The first
79 rows repeat the old table in its order; the rows for W80 to R111 and R106b are new, written
from their "Count after" sections and records; the rows from W112 on repeat the one-row tables.
A row says **pass (kill-only)** only for the nine kill-only passes, all killed.

| Gate (run, branch) | Placebos | Backward shift of a price-responsive dose? | True statistic | Could the verdict flip? |
|---|---|---|---|---|
| ann-1 FOMC drift | none, N(0, 1) | no | t -0.06 | no: wrong side |
| `critical-slowing` (wide-6) | none, N(0, 1) | no | t < 1.5 or wrong sign in a period | no |
| W3 `lunar` (wide-6) | phase shifts, both ways | no: a calendar | t +0.43 | no: t < 2 |
| W12 `rmd-december` (wide-7) | permutation of years | no | wrong sign | no |
| W13 `festival-gold` (wide-7) | weekly shifts | no: a calendar | t -0.30 | no |
| W14 `wash-sale-echo` (wide-7) | none (year-clustered N(0, 1)) | no | t -0.07 / +0.43 | no |
| W15 `cat-claims` (wide-8) | k = -11..11 shifts | no: landfalls | t +0.09 | no |
| W16 `geomagnetic-storm` (wide-8) | k x 61 days, both ways | no: solar activity | t +2.46, wrong sign | no |
| W17 `fork-premium` (wide-9) | k x 30 days, both ways | no: scheduled upgrades | t +0.23 | no |
| W19 `enso-commodity` (wide-9) | k = 2..41 years, earlier only | no | t -0.92 | no |
| `seasonal-20y` (survey-7) | 40 month-index shifts off the annual cycle, lags 13 months or more | no: earlier lags only | t +0.19, rank 31 | no: t < 2 |
| W20 Fed purchase dose (wide-10) | k = 3..27 days, both ways | judged no: purchases follow a schedule announced ahead | t +0.37, rank 11 | no: t < 2 |
| W21 stablecoin issuance (wide-10) | k = 3..22 weeks, both ways | **yes**: issuance runs high in bull markets (placebo median +0.85) | t +1.06, rank 17 | no: t < 2 |
| W22 hedging pressure (wide-11) | k = 27..103 weeks, both ways | **yes** (above) | t +0.49 | no: t < 2 |
| W23 custody flow (wide-12) | as W22 | **yes**: holdings follow TLT's same-week return | t -1.20, wrong sign | no |
| W24 inflation dispersion (wide-12) | k = 7..45 quarters, both ways | possible (survey dispersion may follow yields) | t -0.75, wrong sign | no |
| W25 `act-haven` (wide-13) | k = 27..103 weeks; earlier half also reported | yes, weakly (26-52-week link) | t -1.02, wrong sign | no |
| W26 `failure-premium` (wide-13) | k = 27..103 weeks; earlier half also reported | **yes**: failures follow XLF (t -3.87) | t -0.48, wrong sign | no |
| weather-1 `hdd-gas` (#116) | 40 derangements of winters | no: weather | t -0.29, rank 19 | no |
| weather-2 `cpc-revision` (#117) | 40 derangements of 13 winters | no: weather forecasts | t -0.68, wrong sign, rank 36 | no |
| W27 `congress-workload` (wide-15) | k = 27..105 weeks, earlier only | not used (earlier only, as step 1 asks) | t -0.19, wrong sign, rank 25 | no |
| W28 `refund-runoff` (wide-15) | k = 27..103 weeks, both ways | no: refunds do not answer prices (feedback t -1.20 .. +1.08) | t +1.44, rank 7 | no: t < 2 |
| W29 `temperature-premium` (wide-17) | k = 13..89 months, both ways | no: temperature does not answer prices | t +1.63, rank 9 | no: t < 2 |
| W30 `outbreak-premium` (wide-17) | k = 27..103 weeks, both ways | no: WHO reporting does not answer prices | t +1.68, rank 9 | no: t < 2 |
| W31 `air-disaster-mood` (wide-20) | 23k days wrapped, k = ±1..20, both ways | no: accidents do not answer prices | t -0.59, rank 10 | no: t > -2 |
| W32 `drought-inflation` (parked-gates-1) | k = 13..89 months, both ways | no: drought does not answer prices | t -3.71, rank 1: **pass (kill-only)** | killed by its replication R32 (1962-2002: t -0.19, rank 21) |
| R32, replication of W32 (parked-gates-1, `cards/parked-gates-1b.md`) | k = 13..89 months, both ways | no: drought does not answer prices | 10-year yield 1962-2002: t -0.19 (predicted > 0), rank 21 | no: t < 2; W32 dead |
| W33 `margin-susceptibles` (parked-gates-1) | k = 25..103 months, earlier only | not used (earlier only, as step 1 asks) | t +0.05, rank 41 | no: t < 2 |
| W34 `panic-words` (panic-words-1) | k = 25..103 months, earlier only | not used (earlier only, as step 1 asks) | t +1.19 (predicted < 0), rank 37 | no: wrong sign |
| W35 `solar-max-recession` (wide-21) | k = +-19..95 months (step 4), both ways | no: the sun does not answer prices | t -0.87, rank 3 | no: t > -2 |
| W36 `grid-load-premium` (wide-22) | k = 25..103 months, earlier only | not used (earlier only, as step 1 asks) | t -2.31, rank 1, post-sample b < 0: **pass (kill-only)** | killed by its replication R36 (1926-1955: t -0.32, rank 13) |
| R36, replication of W36 (wide-22, `cards/wide-22b.md`) | k = 25..103 months, earlier only | not used | t -0.32 (predicted < 0), rank 13 | no: t > -2; W36 dead (low power: see `wide-22.md`) |
| W37 `hack-drift` (wide-23) | k = 23..920 days, earlier only | not used (earlier only, as step 1 asks: the loot scales with prices) | t +0.68 (predicted < 0), rank 38; post hoc without LuBian (USD 3.5 bn, not public at its listed date) t -0.01, rank 31 | no: t near 0 (the positive sign is one event) |
| W38 `consumption-cycle` (jst-gates-1) | k = 4..23 years, earlier only | not used (earlier only, as step 1 asks) | t -1.88, rank 3 of 21 | no: fails t and rank; the predicted sign shows only for the same-year dose, which a real-time reader could not have had (dose of year t-1: t -0.57) |
| W39 `bank-capital-premium` (jst-gates-1) | k = 5..44 years, earlier only | not used | t +0.17 (predicted < 0), rank 19 | no: wrong sign |
| W40 `quake-drift` (wide-24) | k = +-23..460 days, both ways | no: earthquakes do not answer prices | t +0.38 (predicted < 0), rank 24; random-day rank 28 | no: wrong sign |
| W41 `cabinet-collapse` (wide-25) | k = 25..103 months, earlier only | not used (earlier only, as step 1 asks: governments fall after bad markets) | t -1.74 (predicted > 0), rank 41 of 41; random-month rank 39 | no: wrong sign |
| W43 `drought-food-margin` (wide-26) | k = +-13..89 months, both ways, plus 40 phase surrogates | no: drought does not answer stock prices | t +0.07 (predicted < 0), rank 22; surrogate rank 23 | no: wrong sign |
| W18 `elimination-mood` (wide-26, record-closing) | k = +-23..460 days, both ways | no: match results do not answer prices | t -0.95, rank 6 | no: t > -2 |
| W44 `revision-noise` (wide-27) | k = 25..103 months, earlier only, plus 40 phase surrogates (both gating) | not used (earlier only) | t +0.24 (predicted > 0), rank 23; surrogate rank 19 | no: t < 2 |
| W41n `cabinet-drift` (w41-neg-1, counted under W41's mechanism) | k = 2..21 years, earlier only, plus an AR-preserving bootstrap | not used | b -2.895, t -1.27, rank 5 of 21 earlier-dose calendars; bootstrap p 0.140 | no: t > -2; dead |
| W45 `arms-fear` (wide-28) | k = 25..103 months, earlier only, plus 40 IAAFT surrogates (both gating) | not used (earlier only) | t +3.50, rank 2; surrogate rank 2: **pass (kill-only)** | killed by its replication R45 (2000-2008: t +0.54, rank 13) |
| R45, replication of W45 (wide-28, `cards/wide-28.md`) | 40 IAAFT surrogates (shifts cannot be built) | not used | t +0.54 (predicted > 0), rank 13 (17 among phase surrogates) | no: t < 2; W45 dead (phase surrogates would have ranked the gate 1, so IAAFT was the stricter family) |
| W46 `ipo-heat` (wide-29) | k = 25..103 months, earlier only, plus 40 phase surrogates (both gating) | not used (earlier only) | t -1.09 (predicted < 0), rank 10; surrogate rank 14 | no: t > -2 |
| W47 `payout-ratio` (wide-30) | k = 25..103 months, earlier only, plus 40 IAAFT surrogates (both gating) | not used (earlier only) | t +0.80 (predicted > 0), rank 18; surrogate rank 20 | no: t < 2 |
| W48 `inventory-build` (wide-31) | k = 25..103 months, earlier only, plus 40 phase surrogates (both gating) | not used (earlier only) | t +0.58 (predicted < 0), rank 26; surrogate rank 29 | no: wrong sign |
| W49 `bank-births` (wide-31) | k = 25..103 months, earlier only, plus 40 IAAFT surrogates (both gating) | not used (earlier only) | t -1.20 (predicted < 0), rank 14; surrogate rank 6 | no: t > -2 |
| W50 `patent-surge` (patent-gate-1) | k = 2..13 years, earlier only (rank 1 of 13 needed), plus 40 IAAFT surrogates (both gating) | not used (earlier only) | t +0.39 (predicted > 0), rank 4 of 13; surrogate rank 12 of 41 | no: t < 2 |
| W51 `card-credit` (wide-32) | k = 25..103 months, earlier only, plus 40 phase surrogates (both gating) | not used (earlier only) | t -0.42 (predicted < 0), rank 16; surrogate rank 16 | no: t > -2 |
| W53 `hh-credit` (hh-credit-1, counted under W51's mechanism) | k = 13..52 quarters, earlier only, plus 40 IAAFT surrogates per market (both gating) | not used (earlier only) | t -2.71 (predicted < 0), rank 1; surrogate rank 1: **pass (kill-only)**; shifted null off-centre (median -0.91, min -2.64) | killed by its replication R53 (JST 1880-1977: t +0.73, rank 31) |
| R53, replication of W53 (hh-credit-1, `cards/hh-credit-1.md`) | 40 IAAFT surrogates per country | not used | t +0.73 (predicted < 0), rank 31 | no: wrong sign; W53 dead |
| W54 `corp-credit` (corp-credit-1) | k = 13..52 quarters, earlier only, plus 40 IAAFT surrogates per market (both gating) | not used (earlier only) | t -1.20 (predicted < 0), rank 21; surrogate rank 7 | no: fails t and both ranks; R54 not run |
| W55 `house-price` (house-price-1) | k = 13..52 quarters, earlier only, plus 40 IAAFT surrogates per market (both gating) | not used (earlier only) | t -1.37 (predicted < 0), rank 5; surrogate rank 5 | no: fails t and both ranks; R55 not run |
| W56 `house-value` (house-value-1, counted under W55's mechanism) | k = 13..52 quarters, earlier only, plus 40 IAAFT surrogates per market (both gating) | not used (earlier only) | t -2.24 (predicted < 0), rank 11; surrogate rank 4 | no: fails both ranks; R56 not run |
| W57 `deficit-premium` (wide-33) | k = 2..21 years, earlier only (rank 1 of 21 needed), plus 40 IAAFT surrogates per market (both gating) | not used (earlier only) | t +1.91 (predicted < 0), -t rank 21 of 21; surrogate rank 40 of 41 | no: wrong sign; R57 not run |
| W58 `settlement-fails` (wide-33) | k = 27..105 weeks (odd), earlier only; 40 IAAFT surrogates shown only (acf1 0.68) | not used (earlier only) | t +1.16 (predicted < 0), -t rank 41; surrogate rank 34 | no: wrong sign; R58 not run |
| W59 `income-growth` (wide-34, counted under W38's mechanism) | k = 13..52 quarters, earlier only, plus 40 IAAFT surrogates per market (both gating); a dose with one more year of lag for the 8 interpolated markets must pass too | not used (earlier only) | t -0.23 (predicted < 0), rank 23; surrogate rank 14; one more year of lag t -0.38 | no: fails t and both ranks; R59 not run |
| W60 `inflation-memory` (wide-35) | k = 25..103 months (odd), earlier only, plus 40 phase surrogates (both gating; IAAFT shown) | not used (earlier only) | t -0.62 (predicted > 0), rank 15; surrogate rank 31 | no: wrong sign; R60 not run |
| W61 `claims-slowing` (wide-35) | k = 25..103 months (odd), earlier only, plus 40 IAAFT surrogates (both gating; phase shown) | not used (earlier only) | t +0.69 (predicted > 0), rank 16; surrogate rank 6 | no: t < 2; R61 not run |
| W62 `cycle-sync` (wide-36) | k = 3..42 years, earlier only; 40 IAAFT surrogates shown only (acf1 0.42) | not used (earlier only) | t -0.21 (predicted > 0), rank 26 of 41; surrogate rank 20 | no: wrong sign; R62 not run |
| W63 `inflation-memory` across countries (infl-memory-xc-1, counted under W60's mechanism) | k = 25..103 months (odd), earlier only; 40 IAAFT surrogates per country shown only (pooled acf1 0.69) | not used (earlier only) | t -0.70 (predicted > 0), rank 24 of 41; surrogate rank 29 | no: wrong sign; R63 not run |
| W64 `country-reversal` (wide-37) | 1,000 calendar-year permutations (gating) plus a tercile book with a circular block bootstrap (gating) | not used (permutation) | t -0.54 (predicted < 0), percentile 59.3; book Sharpe -0.10, z -0.95 | no: fails all three conditions; no third sample fixed |
| W65 `fincycle-sync` (wide-38, counted under W62's mechanism) | k = 3..42 years, earlier only, plus 40 IAAFT surrogates (both gating; phase shown) | not used (earlier only) | t +1.13 (predicted > 0), rank 5 of 41; surrogate rank 7 | no: t < 2 and both ranks; R65 not run |
| W66 `inflation-uncertainty` across countries (wide-39, counted under W24's mechanism) | k = 25..103 months (odd), earlier only; 40 IAAFT surrogates per country (both gating, pooled acf1 0.97); shared-phase percentile shown | not used (earlier only) | t -1.59 (predicted > 0), rank 40 of 41; surrogate rank 36; shared-phase percentile 7.0 | no: wrong sign; R66 not run |
| W68 `credit-boom-breadth` (wide-41, counted under W51's mechanism) | k = 3..42 years, outcome-forward earlier-dose calendars (gating); 40 IAAFT surrogates shown (acf1 0.69) | not used (earlier only) | t -1.16 (predicted < 0), rank 10 of 41; surrogate rank 7 | no: t > -2 and rank; R68 not run |
| W69 `debt-breadth` (wide-42) | k = 3..42 years, outcome-forward earlier-dose calendars, plus 40 IAAFT surrogates (both gating, acf1 0.89; phase shown) | not used (earlier only) | t +5.87 (predicted > 0), rank 1 of 41; surrogate rank 3 | no: IAAFT rank 3 > 2; R69 not run |
| W70 `inflation-uncertainty-curve` (zc-curve-1, counted under W24's mechanism) | k = 25..103 months (odd), earlier only; 40 IAAFT surrogates per country (both gating, pooled acf1 0.966); shared-phase descriptive percentile; #284 extra kill condition, fails | not used (earlier only) | t -2.49 (predicted > 0), rank 41 of 41; surrogate rank 40; shared-phase percentile 1.5 | no: wrong sign; #284 S-null condition fails too |
| W71 `contraction-prevalence` (wide-43, counted under W38's mechanism) | k = 3..42 years, earlier only (gating); 40 IAAFT surrogates shown (acf1 0.38; phase shown) | not used (earlier only) | t +1.58 (predicted > 0), rank 4 of 41; surrogate rank 4 | no: t < 2 and rank; R71 not run |
| W72 `storage-premium` (wide-44) | k = 25..103 months (odd), earlier only, plus 40 phase surrogates (both gating, acf1 0.96; IAAFT shown) | not used (earlier only) | t -0.28 (predicted < 0), rank 25 of 41; surrogate rank 13 | no: t > -2 and both ranks; R72 not run |
| W73 `contraction-prevalence-monthly` (wide-45, counted under W38's mechanism) | k = 13..52 months, earlier only; 40 IAAFT surrogates of the common dose (both gating, acf1 0.96); #284 S-null kill condition (S 95% abs t 2.93) | not used (earlier only) | t +3.42 (predicted > 0), rank 1 of 41; surrogate rank 1; S percentile 99.0 | **pass (kill-only)**; killed by its replication R73 (1971-1983, US outcome: t +0.97, rank 11) |
| R73, replication of W73 (wide-45, `cards/wide-45.md`) | 40 IAAFT surrogates (shifts cannot be built) | not used | t +0.97 (predicted > 0), rank 11 | no: t < 2 and rank; W73 dead |
| W74 `inflation-uncertainty-tp-level` (affine-tp-1, counted under W24's mechanism) | k = 61..139 months (odd), earlier only, clean offsets; 40 IAAFT surrogates per country (both gating, pooled acf1 0.980); #284 S-null kill (95% \|t\| 3.20) | not used (earlier only) | t +0.54 (predicted > 0), rank 21 of 41; surrogate rank 18; shared-phase percentile 64.1 | no: fails t, both ranks and the S-null condition; no replication sample |
| W75 `rule-intensity` (wide-46, counted under W27's mechanism) | k = 25..103 months (odd), earlier only (gating); 40 IAAFT surrogates shown (acf1 0.72; phase shown) | not used (earlier only) | t -0.26 (predicted > 0), rank 30 of 41; surrogate rank 31 | no: wrong sign; no replication sample |
| W76 `curve-carry` (wide-47, counted under `ts-carry`'s mechanism) | k = 25..103 months (odd), earlier only, clean offsets; 40 IAAFT surrogates per country (both gating, pooled acf1 0.921); #284 S-null kill (95% \|t\| 2.99) | not used (earlier only) | t +2.67 (predicted > 0), rank 1 of 41; surrogate rank 1; shared-phase percentile 96.1 | no: fails the S-null condition alone (t 2.67 <= 2.99); kill-only; R76 not run by wide-47 (run after the fail by par-carry-1, row below) |
| R76, replication-type test of W76 on the par countries (par-carry-1, `cards/par-carry-1.md`; run after W76's fail, W76's full gate incl. the S kill) | k = 25..103 months (odd), earlier only, clean offsets; 40 IAAFT surrogates per country (both gating, pooled acf1 0.833); #284 S-null kill (95% \|t\| 2.69) | not used (earlier only) | t +1.25 (predicted > 0), rank 12 of 41; surrogate rank 9; shared-phase percentile 82.4 | no: fails t, both ranks and the S-null condition; not confirmed; W76 stays dead |
| W77 `employment-turnover` (wide-48, counted under W38's mechanism) | k = 25..103 months (odd), earlier only; 40 phase surrogates (both gating, acf1 0.939; IAAFT shown) | not used (earlier only) | t +1.42 (predicted > 0), rank 8 of 41; surrogate rank 7 | no: t < 2 and both ranks (row added by tp-rt-gate-1 from `wide-48.md`) |
| W78 `tp-realtime-return` (tp-rt-gate-1, counted under `ts-carry`'s mechanism) | k = 25..103 months (odd), earlier only (W66's offsets); 40 IAAFT surrogates per country (both gating, pooled acf1 0.883); #284 S-null kill (95% \|t\| 3.34) | not used (earlier only) | t -0.35 (predicted > 0), rank 26 of 41; surrogate rank 27; shared-phase percentile 40.9 | no: wrong sign, both ranks and the S kill; full-span TP dose (shown, look-ahead) t +2.57 at its own S percentile 98.3, 95% \|t\| 2.58 |
| W79 `term-spread-unseen` (spread-unseen-1, counted under `ts-carry`'s mechanism; two single series, passes only if both pass) | k = 25..103 months (odd), earlier only, clean offsets; 40 IAAFT surrogates per country (both gating, acf1 US 0.917, JP 0.976); no S kill (not a panel); #272 regime line US n/a, JP FLAG (easy side) | not used (earlier only) | US t +1.70 (predicted > 0), rank 1 of 41; surrogate rank 7. JP t +3.16, rank 1 of 41; surrogate rank 1 | no: the US leg fails t and the IAAFT rank; the JP leg passes all its conditions (a JP-only gate would have been a kill-only pass) |
| R64, replication-type test of W64's carded shown skip-year cell (dose s-5..s-2) on a third sample: eight emerging markets outside JST and P21, USD price returns, 175 market-years 2003-2024 (reversal-3rd-1, `cards/reversal-3rd-1.md`; run after W64's fail, W64's three conditions unchanged) | 1,000 calendar-year permutations (gating, seed 3764) plus a tercile book with a circular block bootstrap (gating) | not used (permutation) | t -0.96 (predicted < 0), percentile 46.6 (null centre t -0.89, 5% -2.86); book Sharpe -0.03, z -0.25 | no: fails all three conditions; the skip-year lead is closed (not replicated); W64 stays dead |
| W80 `output-variability` (wide-49; a new mechanism by the card's call) | k = 25..103 months, earlier only; 40 IAAFT surrogates (both gating, acf1 0.959; phase shown) | not used (earlier only) | b -3.36 % per unit of dose (predicted > 0), t -1.20, rank 41 of 41; surrogate rank 39 | no: wrong sign |
| W81 `capacity-drop` (wide-50, counted under W36's mechanism) | k = 25..103 months, earlier only; 40 phase surrogates (both gating, acf1 0.958; IAAFT and pair-shifted shown) | not used (earlier only) | b_H +1.69 % per point (predicted < 0), t +1.00, -t rank 28 of 41; surrogate rank 27 | no: wrong sign |
| W82 `serial-test-exit` (wide-51; new mechanism, lead's call) | earlier-dose calendars, earlier only; 40 phase surrogates (both gating, acf1 0.862; IAAFT shown) | not used (earlier only) | b +0.73 % per point (predicted < 0), t +0.43, -t rank 18 of 41; surrogate rank 27; 176 rows in 24 down-market spells | no: wrong sign |
| W83 `slow-variance-load` (wide-51; new mechanism, lead's call; variance outcome) | earlier-dose calendars, earlier only; 40 phase surrogates (both gating, acf1 0.953; IAAFT shown) | not used (earlier only) | b -0.0058 per point of growth (predicted < 0), t -1.54, -t rank 1 of 41; surrogate rank 3 | no: t > -2 and surrogate rank 3 |
| W84 `leverage-load` (wide-52; new mechanism, lead's call; variance outcome) | k = 9..48 weeks (funding files start 2020), earlier only; 40 IAAFT surrogates (both gating, acf1 0.953; phase shown) | not used (earlier only) | b +1.22 per unit of annual funding (predicted > 0), t +2.46, rank 4 of 41; surrogate rank 2; 249 weekly rows 2021-2025 | no: shifted rank 4 |
| W85 `crowding-load` (wide-52, counted under W22's mechanism; variance outcome) | k = 27..105 weeks, earlier only; 40 IAAFT surrogates (both gating, acf1 0.941; phase shown) | not used (earlier only) | b -0.72 (predicted > 0), t -2.13, rank 41 of 41 in both families | no: wrong sign (the opposite sign is post hoc, noted only) |
| W86 `vol-seller-load` (wide-53, counted under W22's mechanism) | k = 27..105 weeks, earlier only; 40 IAAFT surrogates (both gating, acf1 0.966; phase shown) | not used (earlier only) | b -0.026 (predicted > 0), t -0.78, rank 6 of 41; surrogate rank 29 | no: wrong sign |
| W87 `basis-load` (wide-53, counted under W22's mechanism; variance outcome) | k = 27..105 weeks, earlier only; 40 IAAFT surrogates (both gating, acf1 0.995; phase shown) | not used (earlier only) | b -0.18 (predicted > 0), t -0.77, rank 23 of 41; surrogate rank 27 | no: wrong sign |
| W88 `dealer-cushion` (wide-54, counted under W9's mechanism) | k = 27..105 weeks, earlier only; 40 phase surrogates (both gating, acf1 0.969; IAAFT shown) | not used (earlier only) | b +0.040 (predicted > 0), t +1.42, rank 20 of 41; surrogate rank 8 | no: t < 2 and both ranks |
| W89 `foreign-tide` (wide-56, counted under W23's mechanism) | k = 25..103 months, earlier only; 40 IAAFT surrogates (gating, acf1 0.915; phase shown) | not used (earlier only) | b -10.6 % per unit of dose (predicted > 0), t -1.11, rank 38 of 41; surrogate rank 36 | no: wrong sign |
| W90 `hoard-cost` (wide-55, counted under `ts-carry`'s mechanism) | k = 25..103 months, earlier only; 40 phase surrogates (both gating, acf1 0.983; IAAFT shown) | not used (earlier only) | t -0.61 (predicted > 0), rank 6 of 41; surrogate rank 34 | no: wrong sign |
| W91 `duration-sink` (wide-55; new mechanism, lead's call) | k = 27..105 weeks, earlier only; 40 IAAFT surrogates (both gating, acf1 1.000; phase shown) | not used (earlier only) | t -1.88 (predicted < 0), rank 10 of 41; surrogate rank 2; before 2015 +0.47, from 2015 -4.13 | no: t > -2 and shifted rank 10 |
| W93 `fear-quake` (wide-57; new mechanism, lead's call) | k = 27..105 weeks, earlier only; 40 phase surrogates (both gating, acf1 0.972; IAAFT shown) | not used (earlier only) | b +0.018 (predicted > 0), t +1.21, rank 1 of 41; surrogate rank 8 | no: t < 2 and surrogate rank 8 |
| W95 `vault-flow` (wide-58, counted under W23's mechanism) | k = 25..103 months, earlier only; 40 phase surrogates (gating, acf1 0.968; IAAFT shown) | not used (earlier only) | b -0.173 (predicted > 0), t -1.05, rank 36 of 41; surrogate rank 29 | no: wrong sign |
| W96 `wage-cover` (wide-58; new mechanism, lead's call) | earlier-dose calendars, earlier only; 40 IAAFT surrogates (gating, acf1 0.960; phase shown) | not used (earlier only) | t -0.00 (predicted > 0), rank 20 of 41; surrogate rank 24 | no: t near 0 |
| W97 `shelter-share` (wide-59; new mechanism, lead's call) | earlier-dose calendars, earlier only; 40 phase surrogates (gating, acf1 0.996; IAAFT shown) | not used (earlier only) | b -1.42, t -1.42 (predicted < 0), rank 41 of 41 (all 40 calendars more negative); surrogate rank 4 | no: t > -2 and both ranks |
| W98 `starts-gap` (wide-59, counted under W36's mechanism) | earlier-dose calendars, earlier only; 40 IAAFT surrogates (gating, acf1 0.991; phase shown) | not used (earlier only) | t -0.17 (predicted < 0), rank 36 of 41; surrogate rank 15 | no: t > -2 |
| W99 `bank-safe-share` (wide-60; new mechanism, lead's call) | k = 25..103 months, earlier only; 40 IAAFT surrogates (gating, acf1 0.998; phase shown); regime line at 2009 FLAG (easy side) | not used (earlier only) | b +2.31, t +2.71 (predicted > 0), rank 1 of 41; surrogate rank 1; post hoc 1965-2008 +2.41, 2009-2025 -1.77: **pass (kill-only)** | killed by its replication R99 (Canada 1977-2008: t +0.60, rank 21) |
| R99, replication of W99 (r99-1, `cards/r99-1.md`; Canadian banks' government-securities share against the Canadian market, pre-2009 rows) | earlier-dose calendars, earlier only; 40 phase surrogates (gating, acf1 0.982; IAAFT shown) | not used | b +0.36, t +0.60 (predicted > 0), rank 21 of 41; surrogate rank 14; 374 rows 1977-11..2008-12 | no: t < 2; W99 dead |
| W100 `noncore-funding` (wide-60, counted under W99's mechanism) | earlier-dose calendars, earlier only; 40 IAAFT surrogates (gating, acf1 0.998; phase shown) | not used (earlier only) | t -1.44 (predicted < 0), rank 16 of 41; surrogate rank 5 | no: t > -2 and both ranks |
| W101 `invest-rate` (wide-61, counted under W48's mechanism) | earlier-dose calendars, earlier only; 40 phase surrogates (gating, acf1 0.984; IAAFT shown) | not used (earlier only) | t -0.54 (predicted < 0), rank 31 of 41; surrogate rank 17 | no: t > -2 |
| W102 `public-capital` (wide-61; new mechanism, lead's call) | earlier-dose calendars, earlier only; 40 IAAFT surrogates (gating, acf1 0.995; phase shown) | not used (earlier only) | t -0.05 (predicted > 0), rank 4 of 41 (a narrow all-negative null); surrogate rank 18 | no: t near 0 |
| W103 `profit-disagreement` (wide-62, counted under W24's mechanism) | earlier-dose calendars, earlier only; 40 phase surrogates (gating, acf1 0.834; IAAFT shown) | not used (earlier only) | t -0.13 (predicted > 0), rank 33 of 41; surrogate rank 24 | no: wrong sign |
| W104 `anxious-index` (wide-62, counted under W36's mechanism) | earlier-dose calendars, earlier only; 40 IAAFT surrogates (gating, acf1 0.926; phase shown) | not used (earlier only) | t +0.20 (predicted > 0), rank 29 of 41; surrogate rank 19 | no: t < 2 |
| W105 `policy-surprise-drift` (policy-surprise-1; new mechanism, policy-news drift, lead's call) | 41 shifted FOMC calendars (k = +-3..+-41 sessions, odd, whole event moved) and 40 same-weekday non-FOMC draws (both gating); no surrogate family (dose acf1 +0.06) | no: an event dose; shifts move the whole event | b +0.014 % per pp (predicted < 0), t +0.00, rank 24 of 41; same-weekday rank 31; 253 events 1994-2025 | no: t near 0 |
| W106 `money-growth` (money-growth-1; new mechanism, money growth as a priced liquidity state, lead's call) | earlier-dose calendars, earlier only; 40 IAAFT surrogates (gating, acf1 0.971; phase shown) | not used (earlier only) | t +0.08 (predicted > 0), rank 10 of 41; surrogate rank 25 | no: t near 0 |
| R106, cross-country test of W106 (money-growth-1, `cards/money-growth-1.md`; JST broad money, 15 countries other than the US; one gate, no mechanism, lead's call) | earlier-dose calendars, earlier only; AR(1) bootstrap (W39's pooled design) | not used | t -1.09 (predicted > 0), rank 32 of 41; bootstrap p 0.870; 1,095 country-years | no: wrong sign (clean kill) |
| R106b, R106 on money as first printed (money-asknown-1, `cards/money-asknown-1.md`, card label R106-AK; OECD MEI via the Dallas Fed real-time database, 15 countries; one gate, no mechanism, lead's call) | 40 phase surrogates (R106's calendars fall before the first issue); AR(1) bootstrap | not used | b -0.0338 per SD (predicted > 0), DK t -2.68, phase rank 41 of 41; bootstrap p 0.985; 416 country-years, outcome years 1967-1999 | no: wrong sign (clean kill, as R106) |
| W107 `insider-tell` (insider-tell-1; new mechanism, insiders' private information, lead's call) | k = 13..52 months (data from 2006), earlier only; 40 phase surrogates (gating, acf1 0.910; IAAFT shown) | not used (earlier only) | b +2.35, t +0.86 (predicted > 0), rank 17 of 41; surrogate rank 14; 182 rows 2010-07..2025-08 | no: t < 2 |
| W108 `strike-idleness` (strike-idleness-1, counted under W96's mechanism) | earlier-dose calendars, earlier only; 40 IAAFT surrogates (gating, acf1 0.975; phase shown) | not used (earlier only) | t +0.02 (predicted > 0), rank 18 of 41; surrogate rank 21 | no: t near 0 |
| W109 `policy-surprise-drift-hf` (policy-surprise-2, counted under W105's mechanism) | shifted FOMC calendars with the dose carried (k = +19..+97, odd) and 40 same-weekday non-FOMC draws (both gating); no surrogate family (acf1 -0.09) | no: forward shifts, dose carried | b -6.29 % per pp (predicted < 0), t -0.71, rank 14 of 41; same-weekday rank 12; 253 events | no: t > -2 |
| W110 `fed-text-tone` (fed-text-1, counted under W105's mechanism) | shifted FOMC calendars (doses carried) and same-weekday non-FOMC draws (both gating); no surrogate family (acf1 -0.20) | a text dose; post hoc, backward-shifted windows give t down to -5.1 (the tone follows the bond's earlier move), so backward shifts are not a null here | b -0.002 (predicted < 0), t -0.01, rank 37 of 41; same-weekday rank 27; 222 events 1994-2025 | no: t near 0 |
| W111 `news-uncertainty` (news-uncertainty-1, counted under W27's mechanism) | earlier-dose calendars, earlier only (gating); IAAFT and phase surrogates shown (acf1 0.674, below 0.8) | not used (earlier only) | t +2.41 (predicted > 0), rank 1 of 41; IAAFT 1, phase 2 (shown); 1,180 rows 1927-05..2025-08: **pass (kill-only)** | killed by its replication R111 (19 non-US countries: t +1.47, rank 4) |
| R111, replication of W111 (r111-1, `cards/r111-1.md`; news-based EPU of 19 non-US countries against their JKP market excess returns) | 41 earlier-dose calendars (gating); surrogate panels shown (pooled acf1 0.677) | not used | b +0.50 % a month per log point, DK t +1.47 (predicted > 0), rank 4 of 41; surrogate ranks 6 and 5; 5,791 country-months 1990-2025 | no: t < 2 and rank 4; W111 dead |
| W112 `cfo-survey` (cfo-survey-1, card label `cfo-survey`; counted as a new mechanism, survey return expectations, lead's call: W34's panic words and W45's arms fear are other mechanisms; F2 accepted as met with controls c12, c1, rv fixed on the card; +1 gate, +1 mechanism; entry appended by summary-30, ledger-consistency-1 found it missing) | k = 25..103 months (odd), earlier only; 40 phase surrogates (both gating, acf1 0.864, end gap 0.14; IAAFT shown) | not used (earlier only) | b -3.88 % per point of expected return (-4.67 % per SD), NW t -3.21 (predicted < 0), rank 1 of 41; phase-surrogate rank 4 (IAAFT 1, shown); 151 rows 2012-02..2024-08, about 13 effective years | no: gating surrogate rank 4 > 2; kill-only anyway; review re-ran it from cache, identical |
| W113 `survey-mfg` (survey-mfg-1, counted under W36's mechanism with W104, lead's call; +1 gate, no new mechanism) | k = 25..103 months (odd), earlier only; 40 IAAFT surrogates (both gating, acf1 0.907; phase shown) | not used (earlier only) | t +0.67 (predicted < 0), rank 28 of 41; surrogate rank 27 | no: wrong sign, t and both ranks; no replication (carded only after a pass) |
| W114 `sentiment-eu` (sentiment-eu-1, card label SE1; out-of-sample replication of Schmeling 2009 on 2006-2025; counted as a new mechanism, consumer sentiment as a contrarian predictor of country returns, lead's call: not `gap`'s, whose low sentiment is bearish; +1 gate, +1 mechanism; entry appended by summary-30, ledger-consistency-1 found it missing) | earlier-dose calendars s = 25..103 months (gating); 1,000 shared-phase joint surrogates (#284, gating); rule (b) on the cross-country means (in scope, STEP no, FLAG no, does not act) | not used (earlier only) | b -0.44 % a month per SD, DK t -4.67 (predicted < 0), rank 1 of 41; joint-null percentile 0.4 (95% abs t 3.38, P(abs t >= 2) 0.283); 11 countries, 2,486 rows, dose months 2006-01..2024-12, effective N about 27 country-years: **pass (kill-only)** | killed by its replication R114 (#480: t -2.10, rank 1 of 41, joint-null percentile 5.8, misses the #284 kill condition); one-sided p about 0.004 was far above the bar 0.00071 anyway |
| R114, replication of W114 (sentiment-eu-rep-1, `cards/sentiment-eu-rep-1.md`; W114's design frozen on 16 EC survey countries W114 and the paper never used, JKP USD returns, four controls; one gate, no new mechanism, the lead decides) | k = 25..103 months (odd), earlier only; 1,000 shared-phase joint surrogates (#284, gating kill); rule (b) on the cross-country means (does not act) | not used (earlier only) | t -2.10 (predicted < 0), b -0.36 % a month per SD, rank 1 of 41; joint-null percentile 5.8% (5% quantile -2.15, 95% abs t 2.42) | no: misses the #284 kill condition; **W114 dead**, killed by its replication |
| W115 `lending-standards` (lending-standards-1, card label `WLS`; counted as a new mechanism, bank credit supply as a cash-flow signal, lead's call: no earlier gate tests lending standards or credit supply, and W39 (bank equity capital) and W38 (consumption) are other mechanisms; +1 gate, +1 mechanism; count section left to the summary lane) | joint earlier-dose calendars k = 8..47 quarters (40, both countries shifted together); joint block bootstrap (999, blocks of 4 quarters) | not used (earlier only) | pooled US + Japan b -1.02 % per SD, DK t -1.31 (predicted < 0), calendar rank 2 of 41, bootstrap p 0.113 | no: t above -2 and bootstrap p above 0.049 (pass needs all four); review re-ran it from cache, identical |
| W116 `maturity-wall` (maturity-wall-1, card label `maturity-wall`; counted as a new mechanism, corporate rollover risk, lead's call: no earlier gate tests the refinancing risk of corporate debt falling due, and W38 (a business-cycle consumption premium), W46 (firms timing equity issues) and W91 (Treasury duration supply on bond returns) are other channels; +1 gate, +1 mechanism; count section left to the summary lane) | k = 25..103 months (odd), earlier only; 40 phase surrogates (both gating, acf1 0.989, end gap 0.12; IAAFT shown) | not used (earlier only) | b -0.17 % per SD, NW t -0.10 (predicted > 0), rank 17 of 41; surrogate rank 23; real-time check on the 39 archived Z.1 releases b -0.35 (98 rows) | no: wrong sign, t, both ranks and the real-time condition; rule (b) in scope, does not act; review re-ran it from cache, identical |
| W117 `ec-industry` (ec-industry-1, card label EI1; WIDER follow-up of W114 on the EC industry confidence indicator; counted under W114's mechanism, lead's call: same survey programme, sign and years, dose correlation +0.65 with W114's; +1 gate, no new mechanism; entry appended by summary-30, ledger-consistency-1 found it missing) | earlier-dose calendars s = 25..103 months (gating); 1,000 shared-phase joint surrogates (#284, seed 8112, gating); rule (b) on the cross-country means (in scope, STEP no, FLAG yes, does not act) | not used (earlier only) | b -0.65 % a month per SD, DK t -4.91 (predicted < 0), rank 1 of 41; joint-null percentile 0.1 (5% quantile -3.15, 95% abs t 3.50, P(abs t >= 2) 0.369); 11 countries, 2,489 rows, dose months 2006-01..2024-12; with W114's dose in the same fit: industry t -2.93, consumer t -1.31: **pass (kill-only)** | killed by its replication R117 (#491: t -2.02, rank 15 of 41, joint-null percentile 15.9); with W114 one survey-confidence signal, not two independent results |
| R117, replication of W117 (ec-industry-rep-1, `cards/ec-industry-rep-1.md`; W117's design frozen on R114's 16 new EC survey countries, JKP USD returns, four controls; main number known before the card from R114's post-hoc cell; one gate, no new mechanism, counted by the lead's call at review) | k = 25..103 months (odd), earlier only; 1,000 shared-phase joint surrogates (#284, seed 8114, gating kill); rule (b) on the cross-country means (STEP yes, FLAG yes; does not act without SQ-both) | not used (earlier only) | t -2.02 (predicted < 0), b -0.45 % a month per SD, rank 15 of 41; joint-null percentile 15.9% (5% quantile -3.27, 95% abs t 3.95) | no: misses conditions 3 and 4; **W117 dead**, killed by its replication |
| W118 `slow-variance-load` (ip-asknown-1; W83's design on industrial production as known in OECD Main Economic Indicators via the Dallas Fed real-time database, 17 non-US markets, JKP daily returns, 2,034 rows 1986-11 .. 1999-01; counted under W83's mechanism, lead's call: +1 gate, no new mechanism; count section left to the summary lane) | k = 25..103 months (odd), earlier only, all countries shifted together; 40 multivariate phase surrogates with shared phases (both gating, pooled acf1 0.927; multivariate IAAFT shown) | not used (earlier only) | DK t +0.24 (predicted < 0), calendar rank 32 of 41; surrogate rank 24 (IAAFT 27) | no: wrong sign, t and both ranks; no replication (carded only after a pass) |
| W120 `fed-record-tone` (fed-record-tone-1, card label "W-new"; number given by the lead, W119 held for another PR; counted under W105's mechanism, policy-news drift, as W110 is, lead's call: +1 gate, no new mechanism; fed-text-1's frozen word list on the FOMC Record of Policy Actions 1967-1992, directive's first paragraph, tone change vs the previous release, dated by policy-calendar-1's printed release dates, first usable close the next session; 10-year par bond excess return days +2..+20, a forced deviation from W110's 20-year stated on the card; no language model; count section left to the summary lane) | forward-shifted calendars k = +21..+99 (odd, doses carried) and 40 same-weekday draws (seed 13101), both gating | no (a text dose; backward shifts shown as a description only, cell 13) | b -0.166 % per unit of tone, HC1 t -0.64 (predicted < 0), n 252 events 1967-07-31..1993-02-05; rank 5 of 41 shifted calendars, rank 8 of 41 same-weekday draws | no: t and both ranks far from the bar (t <= -2, rank <= 2 in both); rule (b) out of scope; review re-ran it from cache, identical |
| W121 `partisan-xc` (partisan-xc-1, card label W-new, gate PX1; counted as a new mechanism, the partisan risk-aversion premium (which side is in power), lead's call: not W27's policy uncertainty nor W41's cabinet-change events; +1 gate, +1 mechanism; entry appended by summary-30: the tries row starts with the label PX1, so ledger-consistency-1's unlisted-gate check does not see it) | earlier-dose calendars s = 25..103 months (gating); 1,000 shared-phase joint surrogates (#284, seed 2612, gating); rule (b) out of scope (panel with month effects) | not used (earlier only) | b +0.057 % a month per unit left share (+0.69 % a year; predicted > 0), DK t +0.52, rank 14 of 41; 30.1% of joint-null draws at or above the true t (95% quantile +1.86); 18 countries, 9,225 rows, dose months 1976-01..2022-12 | no: fails conditions 2-4; dead, no re-run |
| W122 `tankan-xc` (tankan-xc-1, card label W-new, gate TK1; W117's design on Japan's TANKAN large-manufacturer business-conditions index as first published; counted under W114's mechanism, lead's call: +1 gate, no new mechanism; entry appended by summary-30: the tries row starts with the label TK1, so the unlisted-gate check does not see it) | earlier-dose calendars (40, on the 443 rows from 1988-02, gating); 1,000 phase surrogates (seed 8112, gating); rule (b) in scope, STEP no, FLAG no, does not act | not used (earlier only) | b -0.33 % a month per SD (predicted < 0), NW t -1.30, rank 19 of 41; phase-null percentile 19.2 (5% quantile -2.62, P(abs t >= 2) 0.197); 527 rows, dose months 1981-02..2024-12, effective N about 44 years | no: fails conditions 2-4 |
| W124 `beige-book-tone` (beige-book-tone-1, card label "W-new"; number given by the lead, W123 reserved for news-pessimism-day-1; lead's call: NEW mechanism, slow diffusion of real-activity news, +1 mechanism, +1 gate; not W105's policy news (no policy view, activity words only, stocks) and not W36's counter-cyclical premium (opposite sign, level dose); fed-text-1's direction words and counting rule with activity targets fixed on the card, no language model; tone change of the Beige Book national summary vs the previous Book, dated by the Board's printed release day from 1996-10 and the Board's file-name cover date before, first usable close the next session; French Mkt-RF days +2..+20; count section left to the summary lane) | forward-shifted calendars k = +21..+99 (odd, doses carried) and 40 same-weekday draws (seed 13301), both gating | no (a text dose; backward shifts shown as a description only, cell 9) | b +0.344 % per unit of tone, HC1 t +0.42 (predicted > 0), n 334 events 1983-08-10..2025-09-03; rank 13 of 41 shifted calendars, rank 28 of 41 same-weekday draws | no: t and both ranks far from the bar (t >= +2, rank <= 2 in both); rule (b) out of scope; review re-ran it from cache, identical |

## W123 `news-pessimism-day` (news-pessimism-day-1, #495, 2026-12-08)

| Gate (run, branch) | Placebos | Backward shift of a price-responsive dose? | True statistic | Could the verdict flip? |
|---|---|---|---|---|
| W123 `news-pessimism-day` (news-pessimism-day-1, card label W-new; lead's call: new mechanism, daily news-tone price pressure (Tetlock's daily channel), not W34's monthly single-word panic share, whose monthly result was already seen: +1 mechanism, +1 gate; daily P20 (a published general-purpose negative-word dictionary) negative-word share of keyword-filtered financial articles in American Stories, z over the previous 250 sessions, next-session French Mkt, controls R(t)..R(t-4), vol60, weekday, January, NW 5 lags; the card's frozen floor leaves 2,525 sessions 1927-05 .. 1936-05; word counts only, no language model; no count section) | k = 25..103 sessions (odd), earlier dose only (40; SD 0.97, 2% with abs(t) >= 2, median -0.12) | not used (earlier only) | b -8.15 bp per SD, NW t -2.11 (predicted < 0), rank 2 of 41: kill-only PASS, unreplicated (replication not commissioned) | yes, easily: t just past -2 and rank exactly 2; one placebo (-2.54) beats it; the score loads on the last five returns (t -5 to -11), so a non-linear past-return echo could carry it; no reversal (R(t+2..t+5) -15 bp, t -1.67) |

## R123, replication of W123 `news-pessimism-day` (news-pessimism-rep-1, #504, 2026-12-09)

| Gate (run, branch) | Placebos | Backward shift of a price-responsive dose? | True statistic | Could the verdict flip? |
|---|---|---|---|---|
| R123, replication of W123 (news-pessimism-rep-1, `cards/news-pessimism-rep-1.md`; W123's design frozen on the sessions after its last gate row, 1936-05-19 .. 1963, same American Stories counts and P20 list (a published general-purpose negative-word dictionary); only change the floor, 2 financial articles and 200 tokens a session, fixed from counts only; 7,238 sessions; one gate under W123's mechanism, no new mechanism; no count section) | k = 25..103 sessions (odd), earlier dose only (40; SD 1.12, 8% with abs(t) >= 2, median -0.19, 5-95% -1.61..+1.44) | not used (earlier only) | b +0.07 bp per SD, NW t +0.07 (predicted < 0), rank 24 of 41 | no: misses all three conditions; **W123 dead**, killed by its replication (bridge: W123's own span at the new floor t -2.38, so the years, not the floor, make the gap) |

## Count after summary-31 (2026-12-09; on `main` 493e9ba6 after #495, #485, #501, #508, #506, #509, #489, #504, #510, #505; reconciliation only, no new gate or try)

Recounted with `research/lib/ledgerconsistency1.py` (#466, extended by ledger-consistency-2,
#506) on this branch: **148 mechanisms, 30 tested by a strategy, 128 gates, ten kill-only
passes**, as the brief expected. The script lists no gate with a `tries.md` row but no
`gate-null.md` entry. It lists one row that looks like a gate row but has no id it can read:
W117's frozen row "EI1 (W number by the lead; ...", which ledger-consistency-2 leaves unparsed
on purpose; W117 has its entry. Two gates landed since summary-30, each with its own one-row
table above (W123, #495; R123, #504); neither has a count section, so this section counts them.
Classifications are the lead's calls as written in each PR's record (Desktop lead 2026-12-07,
reversible by the owner). Anchor: "Count after summary-30" (147 mechanisms, 30 tested by a
strategy, 126 gates, nine kill-only passes).

| Step | PR (lane) | Classification (lead's call) | Mechanisms | Tested by a strategy | Gates |
|---|---|---|---:|---:|---:|
| anchor | #494 (summary-30) | after W124; count after summary-30 | 147 | 30 | 126 |
| W123 | #495 (news-pessimism-day-1) | new mechanism (daily news-tone price pressure); kill-only pass, killed by R123 | 148 | 30 | 127 |
| R123 | #504 (news-pessimism-rep-1) | replication of W123 under W123's mechanism, one gate; fails, W123 dead | 148 | 30 | 128 |
| others | #485, #489, #490, #496, #501, #505, #506, #508, #509, #510 | counts unchanged (#489 gate-power-2 and #490 / #505 tally-7 / tally-8 are descriptive power and tally lanes, no gate; #510 ideas-triage-3 a reading lane, no card; #508 a data-source note; #485, #496, #501, #506, #509 engineering) | 148 | 30 | 128 |

**148 mechanisms, 30 tested by a strategy, none passed; 128 gates; ten kill-only passes (W32,
W36, W45, W53, W73, W99, W111, W114, W117, W123), all ten killed by their replications (R32,
R36, R45, R53, R73, R99, R111, R114, R117, R123); family bar p < 0.10 / 148 = 0.00068
(0.000676; mechanism-bar z 3.20, 3.205).** Gate ids W42, W52, W67, W92 and W94 are unused;
W119 is held for fraud-revelation-1 (#477, open, not on `main`; its own record says it fails).

Mechanism list, change since summary-30: +1, the lead's call: daily news-tone price pressure
(W123; R123 under it). No mechanism tested by a strategy was added.

Re-test rule for dead mechanisms (lead's rule after ideas-triage-3, #510, confirmed by the CoS;
no gate has used it yet): a dead mechanism may be re-tested only if the card shows, computed and
pushed before any outcome, power at IR 0.30 of at least 0.70 and at least twice its best earlier
gate's; it counts +1 gate in N whatever it finds, and a pass is only kill-only and needs its own
replication. Full wording (every earlier gate of the mechanism at the same IR, commit order as proof,
replication on untouched data): `docs/DECISIONS.md`, 2026-12-09.

N for a new pick: `BAR.md` regenerated on this branch (`uv run python -m grimstrade.register`,
`register2.py estimate`, then the register again, on the remotes as fetched at the start of the
lane): **N 1,761** (1,195 selectable rows, 9 search rows at their stated N 554, 12 live), N_eff
798 at measured rho 0.55, **pick-bar z 4.84**, unchanged (5,863 distinct tries; the new rows are
gate and `note` rows, none selectable).

## Verdict table rows after summary-31 (W123 and R123)

Appended to "Verdict table after summary-30" (that table and the one-row tables above stay as
written); with them the verdict tables list all 128 gates. A row says **pass (kill-only)** only
for a kill-only pass.

| Gate (run, branch) | Placebos | Backward shift of a price-responsive dose? | True statistic | Could the verdict flip? |
|---|---|---|---|---|
| W123 `news-pessimism-day` (news-pessimism-day-1, card label W-new; counted as a new mechanism, daily news-tone price pressure (Tetlock's daily channel), lead's call: not W34's monthly single-word panic share; +1 gate, +1 mechanism; count section by summary-31; daily P20 (a published general-purpose negative-word dictionary) negative-word share of keyword-filtered financial articles in American Stories, word counts only, no language model) | k = 25..103 sessions (odd), earlier dose only (40, gating) | not used (earlier only) | b -8.15 bp per SD, NW t -2.11 (predicted < 0), rank 2 of 41; 2,525 sessions 1927-05..1936-05: **pass (kill-only)** | killed by its replication R123 (#504: t +0.07, rank 24 of 41); fragile anyway (t just past -2, rank exactly 2, one placebo at -2.54; the score loads on the last five returns) |
| R123, replication of W123 (news-pessimism-rep-1, `cards/news-pessimism-rep-1.md`; W123's design frozen on the sessions after its last gate row, 1936-05-19..1963, same counts and word list; only change the floor, fixed from counts only; one gate under W123's mechanism, no new mechanism) | k = 25..103 sessions (odd), earlier dose only (40, gating) | not used (earlier only) | b +0.07 bp per SD, NW t +0.07 (predicted < 0), rank 24 of 41; 7,238 sessions | no: misses all three conditions; **W123 dead**, killed by its replication (W123's own span at the new floor t -2.38, so the years, not the floor, make the gap) |

## W125 `invest-rate-xc` (invest-rate-xc-1, #512, 2026-12-09)

| Gate (run, branch) | Placebos | Backward shift of a price-responsive dose? | True statistic | Could the verdict flip? |
|---|---|---|---|---|
| W125 `invest-rate-xc` (invest-rate-xc-1, `cards/invest-rate-xc-1.md`, card label W-new, number given by the lead, gate IX1; under W48's mechanism, lead's rulings: +1 gate, no new mechanism, counted whatever it finds; re-test of a dead mechanism allowed by the power guard shown on the card before any number (analytic power 0.83 at IR 0.30 against W48's best 18.8%); JST R6, 16 countries, investment / GDP minus its trailing 10 kept years, outcome the log equity excess return of year t+2, controls own past returns and eq_dp, country and year effects, DK t by year 2 lags; as-known caveat: JST values are later reconstructions; no count section) | earlier-dose calendars k = 5..44 years (gating); 1,000 shared-phase joint surrogates (#284, seed 4801, gating); rule (b) out of scope (annual panel with year effects) | not used (earlier only) | b -0.00211 per pp of GDP (-0.0060 per SD 2.87 pp; predicted < 0), DK t -1.31, rank 5 of 41; shared-phase percentile 17.2 (5% quantile -2.48); 1,585 rows, outcome years 1880-2020 | no: misses t, calendar rank and the shared-phase condition; halves and suspect-free b keep the sign (t -1.60 / -0.57, -1.89); dead, no re-run |

## Count after W125 (invest-rate-xc-1, #512, 2026-12-09; count note appended by ideas-hunt-4 at the lead's request, reconciliation only, no new gate or try; W125 counted under W48's mechanism, lead's call)

W125 `invest-rate-xc` (#512) landed after "Count after summary-31" with only its one-row table
above and no count section, so `research/lib/ledgerconsistency1.py` fell back to "new" and
printed 149 mechanisms. Its row and its record say the lead's rulings: +1 gate, no new
mechanism (under W48's mechanism, re-test of a dead mechanism allowed by the power guard on its
card), counted whatever it finds; it fails. This section only states that count. Anchor:
"Count after summary-31" (148 mechanisms, 30 tested by a strategy, 128 gates, ten kill-only
passes).

| Step | PR (lane) | Classification (lead's call) | Mechanisms | Tested by a strategy | Gates |
|---|---|---|---:|---:|---:|
| anchor | #513 (summary-31) | after R123; count after summary-31 | 148 | 30 | 128 |
| W125 | #512 (invest-rate-xc-1) | under W48's mechanism (re-test of a dead mechanism, power guard passed); fails | 148 | 30 | 129 |

**148 mechanisms, 30 tested by a strategy, none passed; 129 gates; ten kill-only passes**
(unchanged list); family bar p < 0.10 / 148 = 0.00068 (0.000676; mechanism-bar z 3.205).
## W126 `policy-rate-xc` (policy-rate-xc-1, #515, 2026-12-09)

| Gate (run, branch) | Placebos | Backward shift of a price-responsive dose? | True statistic | Could the verdict flip? |
|---|---|---|---|---|
| W126 `policy-rate-xc` (policy-rate-xc-1, `cards/policy-rate-xc-1.md`, card label W-new, number given by the lead, gate PRX1; under `fed-hiking`'s mechanism (lead's mapping in the brief), re-test of a dead strategy-tested mechanism allowed by the power guard on the card before any number: analytic power 0.759 at IR 0.30 on the month-demeaned dose (participation ratio 6.65 of 57) against 0.162 for fed-hiking's best earlier test, deep-1 hike-and@idx 1962-2025; on the raw dose 0.23 (mean-corr formula) or 0.54 (participation ratio); +1 gate whatever it finds, no new mechanism; BIS policy rates (cite BIS), 57 JKP markets, hike flag H = 1 if the rate at the end of m is more than 0.25 points above six months earlier, outcome the JKP USD market return of m+1, controls c12, c1, rv, ln(1 + rate), country and month effects, DK t by month 12 lags; no count section) | 40 earlier-dose calendars s = 25..103 months (odd, gating); 1,000 shared-phase joint surrogates (#284, seed 1209, gating); rule (b) out of scope (panel, 1-month outcome) | not used (earlier only) | b -0.345 % a month (predicted < 0), DK t -2.07, calendar rank 2 of 41 (calendar median +0.14, 5/95% -1.54/+2.12, extremes -3.28/+3.88); shared-phase null median -0.02, SD 1.07, 5% -1.75, 95% abs t 2.14, percentile 2.8; 17,445 rows, dose months 1996-01..2025-09 | no, but narrowly: conditions 1-3 met, the #284 abs t condition missed (2.07 < 2.14); shown cells lean the same way (developed -2.17, emerging -1.92, one euro dose -2.55, no month effects -2.00) but the Jensen-Mercer-Johnson dose (last change a cut, b +0.065, t +0.53) and the three-state dose (t -1.10) do not; third launch (first valid; the NaN launch's shown cells were seen); dead, no re-run |

## Count after W126 (policy-rate-xc-1, #515, 2026-12-09; count note appended at review at the lead's request, reconciliation only, no new gate or try; W126 counted under fed-hiking's mechanism, lead's call)

W126 `policy-rate-xc` (#515) has its one-row table above (card label W-new; number given by the
lead at review). Its row and its record say the lead's rulings: +1 gate, no new mechanism (under
`fed-hiking`'s mechanism, a strategy-tested mechanism with no earlier W gate; re-test of a dead
mechanism allowed by the power guard on its card, 0.759 at IR 0.30 on the month-demeaned dose
against 0.162), counted whatever it finds; it fails (the #284 abs t condition). This section
only states that count. Anchor: "Count after W125" (148 mechanisms, 30 tested by a strategy,
129 gates, ten kill-only passes).

| Step | PR (lane) | Classification (lead's call) | Mechanisms | Tested by a strategy | Gates |
|---|---|---|---:|---:|---:|
| anchor | #512 (invest-rate-xc-1) | after W125; count after W125 | 148 | 30 | 129 |
| W126 | #515 (policy-rate-xc-1) | under fed-hiking's mechanism (re-test of a dead mechanism, power guard passed on the month-demeaned dose); fails | 148 | 30 | 130 |

**148 mechanisms, 30 tested by a strategy, none passed; 130 gates; ten kill-only passes**
(unchanged list); family bar p < 0.10 / 148 = 0.00068 (0.000676; mechanism-bar z 3.205).


## Count after summary-32 (2026-12-09; on `main` 1edeea6c after #514, #512, #516, #517, #511, #520, #521, #519, #518, #515; reconciliation only, no new gate or try)

Recounted with `research/lib/ledgerconsistency1.py` (#466, #506) on this branch: **148
mechanisms, 30 tested by a strategy, 130 gates, ten kill-only passes**, as the brief expected
(148 / 30 / 130); difference recount - stated (0, 0, 0). The script lists no gate with a
`tries.md` row but no `gate-null.md` entry, and the same one unparsed gate-like row as before
(W117's frozen "EI1 (W number by the lead; ..." row, unparsed on purpose). Two gates landed since
summary-31, each with its one-row table and a count note: W125 `invest-rate-xc` (#512; note
"Count after W125", appended by ideas-hunt-4, #521, at the lead's request) and W126
`policy-rate-xc` (#515; note "Count after W126", appended at review); this section confirms both
counts. Classifications are the lead's calls as written in each PR's record (Desktop lead
2026-12-07, reversible by the owner). Anchor: "Count after summary-31" (148 mechanisms, 30
tested by a strategy, 128 gates, ten kill-only passes).

| Step | PR (lane) | Classification (lead's call) | Mechanisms | Tested by a strategy | Gates |
|---|---|---|---:|---:|---:|
| anchor | #513 (summary-31) | after R123; count after summary-31 | 148 | 30 | 128 |
| W125 | #512 (invest-rate-xc-1) | under W48's mechanism (first re-test of a dead mechanism under the re-test rule; power guard 0.83 at IR 0.30 against W48's best 18.8%); fails | 148 | 30 | 129 |
| W126 | #515 (policy-rate-xc-1) | under fed-hiking's mechanism (re-test of a dead strategy-tested mechanism; power guard 0.759 at IR 0.30 on the month-demeaned dose against 0.162; the raw dose would have failed it, 0.24 or 0.53); fails narrowly (DK t -2.07 against the #284 95% abs t 2.14) | 148 | 30 | 130 |
| others | #511, #514, #516, #517, #518, #519, #520, #521 | counts unchanged (#514 trilemma-shock-xc-1 and #516 demography-xc-1 stopped at step 1 with no statistic, no card, no gate; #518 gate-power-3 and #519 tally-9 descriptive power and tally lanes, no gate; #521 ideas-hunt-4 a reading lane, no card; #520 runner-health-1 a read-only audit; #511, #517 engineering) | 148 | 30 | 130 |

**148 mechanisms, 30 tested by a strategy, none passed; 130 gates; ten kill-only passes (W32,
W36, W45, W53, W73, W99, W111, W114, W117, W123), all ten killed by their replications (R32,
R36, R45, R53, R73, R99, R111, R114, R117, R123); family bar p < 0.10 / 148 = 0.00068
(0.000676; mechanism-bar z 3.20, 3.205).** Gate ids W42, W52, W67, W92 and W94 are unused;
W119 is held for fraud-revelation-1 (#477, open, not on `main`).

Mechanism list: unchanged since summary-31 (W125 is under W48's mechanism, W126 under
`fed-hiking`'s). The re-test rule (`docs/DECISIONS.md`, 2026-12-09) has now been used twice
(W125 and W126: power guard passed on the card before any outcome, both gates failed, +1 gate in
N each).

N for a new pick: `BAR.md` regenerated on this branch (`grimstrade.register`, `register2.py
estimate`, then the register again) on a scratch clone holding every remote branch as fetched after
merging #515, except `register-redact-2` (open #507: its register rows are redacted
under a list that `main`'s code does not have yet, so `main`'s register refuses them; the tries
themselves are on other branches too). **N 1,761** (1,195 selectable rows, 9 search rows at
their stated N 554, 12 live), N_eff 798 at measured rho 0.55, **pick-bar z 4.84**, unchanged
(5,876 distinct tries; the eleven new rows since summary-31 are gate and `note` rows, none
selectable).

## Verdict table rows after summary-32 (W125 and W126)

Appended to "Verdict table after summary-30" and its rows after summary-31 (those tables and the
one-row tables above stay as written); with them the verdict tables list all 130 gates. A row
says **pass (kill-only)** only for a kill-only pass.

| Gate (run, branch) | Placebos | Backward shift of a price-responsive dose? | True statistic | Could the verdict flip? |
|---|---|---|---|---|
| W125 `invest-rate-xc` (invest-rate-xc-1, `cards/invest-rate-xc-1.md`, card label W-new, number given by the lead, gate IX1; counted under W48's mechanism; count note "Count after W125" by ideas-hunt-4, count section by summary-32, lead's rulings: +1 gate, no new mechanism, counted whatever it finds; re-test of a dead mechanism allowed by the power guard shown on the card before any number (analytic power 0.83 at IR 0.30 against W48's best 18.8%); JST R6, 16 countries, investment / GDP minus its trailing 10 kept years, outcome the log equity excess return of year t+2, controls own past returns and eq_dp, country and year effects, DK t by year 2 lags; as-known caveat: JST values are later reconstructions) | earlier-dose calendars k = 5..44 years (gating); 1,000 shared-phase joint surrogates (#284, seed 4801, gating); rule (b) out of scope (annual panel with year effects) | not used (earlier only) | b -0.00211 per pp of GDP (-0.0060 per SD 2.87 pp; predicted < 0), DK t -1.31, rank 5 of 41; shared-phase percentile 17.2 (5% quantile -2.48); 1,585 rows, outcome years 1880-2020 | no: misses t, calendar rank and the shared-phase condition; halves and suspect-free b keep the sign (t -1.60 / -0.57, -1.89); dead, no re-run |
| W126 `policy-rate-xc` (policy-rate-xc-1, `cards/policy-rate-xc-1.md`, card label W-new, number given by the lead, gate PRX1; counted under `fed-hiking`'s mechanism; count note "Count after W126" at review, count section by summary-32 (lead's mapping in the brief), re-test of a dead strategy-tested mechanism allowed by the power guard on the card before any number: analytic power 0.759 at IR 0.30 on the month-demeaned dose (participation ratio 6.65 of 57) against 0.162 for fed-hiking's best earlier test, deep-1 hike-and@idx 1962-2025; on the raw dose 0.24 (mean-corr formula) or 0.53 (participation ratio); +1 gate whatever it finds, no new mechanism; BIS policy rates (cite BIS), 57 JKP markets, hike flag H = 1 if the rate at the end of m is more than 0.25 points above six months earlier, outcome the JKP USD market return of m+1, controls c12, c1, rv, ln(1 + rate), country and month effects, DK t by month 12 lags) | 40 earlier-dose calendars s = 25..103 months (odd, gating); 1,000 shared-phase joint surrogates (#284, seed 1209, gating); rule (b) out of scope (panel, 1-month outcome) | not used (earlier only) | b -0.345 % a month (predicted < 0), DK t -2.07, calendar rank 2 of 41 (calendar median +0.14, 5/95% -1.54/+2.12, extremes -3.28/+3.88); shared-phase null median -0.02, SD 1.07, 5% -1.75, 95% abs t 2.14, percentile 2.8; 17,445 rows, dose months 1996-01..2025-09 | no, but narrowly: conditions 1-3 met, the #284 abs t condition missed (2.07 < 2.14); shown cells lean the same way (developed -2.17, emerging -1.92, one euro dose -2.55, no month effects -2.00) but the Jensen-Mercer-Johnson dose (last change a cut, b +0.065, t +0.53) and the three-state dose (t -1.10) do not; third launch (first valid; the NaN launch's shown cells were seen); dead, no re-run |

## W127 `turnover-xc` (turnover-xc-2, #534, 2026-12-09)

| Gate (run, branch) | Placebos | Backward shift of a price-responsive dose? | True statistic | Could the verdict flip? |
|---|---|---|---|---|
| W127 `turnover-xc` (turnover-xc-2, `cards/turnover-xc-2.md`, card label W-new, number given by the lead, gate TX1; lead's rulings: NEW mechanism, market-wide liquidity premium (Amihud-Mendelson 1986, Jones 2002), not W9's order-imbalance reversal and not W114's survey sentiment, +1 mechanism, +1 gate whatever it finds; assumed N_eff 169, power 0.080 / 0.656 / 0.998 at IR 0.15 / 0.30 / 0.50 stated before any outcome (under-powered at IR 0.15; 141 and 0.536 at IR 0.30 measured on the card's exact rows); World Bank WDI turnover ratio of domestic shares (WFE data, CC BY 4.0) as first published in the year-end archive vintages, ln TR minus its own trailing 5-year mean inside one vintage, minus the as-known same-year cross-market mean, dose years >= 1996, entering from the year after first publication; outcome the JKP USD market `ret` (over the US bill) summed over that return year, R <= 2024; controls own excess return of t and t-1, ln realised variance of t; country and year effects, DK t by year 2 lags; no count section) | 20 earlier-dose calendars k = 6..25 years (shifted dose also first published before R; gating, rank 1 of 21 needed); 1,000 shared-phase joint surrogates (#284, seed 2302, gating); rule (b) out of scope (annual panel) | not used (earlier only) | b -1.72 % a year per dose SD (predicted < 0), DK t -1.40, calendar rank 4 of 21 (calendar median +0.24, extremes -2.63/+1.98); shared-phase null median +0.08, SD 1.47, 5% -2.22, 95% abs t 2.60, percentile 19.4; 1,170 rows, 84 markets, return years 1999-2022 | no: misses t, calendar rank and the #284 condition; shown cells mixed (today's revised values t +0.49, developed +0.60, return years >= 2010 -0.09; level form -2.02, emerging -1.53); dead, no re-run |

## Count after W127 (turnover-xc-2, #534, 2026-12-09; count note appended at review at the lead's request, reconciliation only, no new gate or try; W127 counted new, lead's call)

W127 `turnover-xc` (#534) has its one-row table above (card label W-new; number given by the
lead at review). Its card, row and record say the lead's rulings: NEW mechanism, the market-wide
liquidity premium (Amihud and Mendelson 1986, Jones 2002; not W9's order-imbalance reversal, not
W114's survey sentiment), +1 mechanism, +1 gate whatever it finds; it fails (DK t -1.40, calendar
rank 4 of 21, #284 percentile 19.4). This section only states that count. Anchor: "Count after
summary-32" (148 mechanisms, 30 tested by a strategy, 130 gates, ten kill-only passes).

| Step | PR (lane) | Classification (lead's call) | Mechanisms | Tested by a strategy | Gates |
|---|---|---|---:|---:|---:|
| anchor | #526 (summary-32) | after W125 and W126; count after summary-32 | 148 | 30 | 130 |
| W127 | #534 (turnover-xc-2) | new mechanism (market-wide liquidity premium); fails | 149 | 30 | 131 |

**149 mechanisms, 30 tested by a strategy, none passed; 131 gates; ten kill-only passes**
(unchanged list); family bar p < 0.10 / 149 = 0.00067 (0.000671; mechanism-bar z 3.207).

## W128 `top-share-xc` (top-share-xc-2, #535, 2026-12-09)

| Gate (run, branch) | Placebos | Backward shift of a price-responsive dose? | True statistic | Could the verdict flip? |
|---|---|---|---|---|
| W128 `top-share-xc` (top-share-xc-2, `cards/top-share-xc-2.md`, card label W-new, number given by the lead, gate TS1; NEW mechanism "wealth-share heterogeneity premium", lead's ruling on #532: +1 mechanism, +1 gate whatever it finds; Toda, Walsh and Van Nieuwerburgh RFS 2020; WID top 1% income share (fiscal, or pre-tax with quality >= 4, data points only) of year T-3 minus its trailing 10 kept years, on country-years the 2017 working paper's 29-country panel did not use (JST 16 before each span; JKP markets outside the 29 and the 29 outside their span); outcome the log equity excess return of year T (JKP part in USD); controls own past returns per part, eq_dp (JST); country and year effects, DK t by year 2 lags; analytic power 0.826 at IR 0.30 on the card, assumed N_eff 223; count note "Count after W128" at review) | earlier-dose calendars k = 5..44 years (gating); 1,000 shared-phase joint surrogates (#284, seed 9121, gating); rule (b) out of scope (annual panel with year effects) | not used (earlier only) | b +0.00119 per pp (+0.0023 per SD 1.92 pp; predicted < 0), DK t +0.19, calendar rank 24 of 41 (calendar median -0.23, 5/95% -1.47/+1.92); shared-phase null median +0.02, SD 1.54, 5% -2.43, 95% abs t 2.88, percentile 54.8; 801 rows, outcome years 1882-2025 (109 distinct) | no: wrong sign; the JST part leans the paper's way (t -1.21) but the JKP part does not (t +0.77); the paper's own specification on these rows (country effects and a trend) is t +0.90; dead, no re-run |

## Count after W128 (top-share-xc-2, #535, 2026-12-09; count note appended at review at the lead's request, reconciliation only, no new gate or try; W128 counted new, lead's call)

W128 `top-share-xc` (#535) has its one-row table above (card label W-new; number given by the
lead at review). Its card, row and record say the lead's ruling on #532: NEW mechanism, the
wealth-share heterogeneity premium (Toda, Walsh and Van Nieuwerburgh 2020; not W38's aggregate
consumption cycle), +1 mechanism, +1 gate whatever it finds; it fails (b > 0, DK t +0.19,
calendar rank 24 of 41, #284 percentile 54.8). This section only states that count. Anchor:
"Count after W127" (149 mechanisms, 30 tested by a strategy, 131 gates, ten kill-only passes).

| Step | PR (lane) | Classification (lead's call) | Mechanisms | Tested by a strategy | Gates |
|---|---|---|---:|---:|---:|
| anchor | #534 (turnover-xc-2) | after W127; count after W127 | 149 | 30 | 131 |
| W128 | #535 (top-share-xc-2) | new mechanism (wealth-share heterogeneity premium); fails | 150 | 30 | 132 |

**150 mechanisms, 30 tested by a strategy, none passed; 132 gates; ten kill-only passes**
(unchanged list); family bar p < 0.10 / 150 = 0.00067 (0.000667; mechanism-bar z 3.209).

## Count after summary-33 (2026-12-09; on `main` 24681687 after #523, #524, #525, #527, #528, #530, #531, #532, #534, #535, #536, #537, #507, #502, #533, #543, #546, #541, #542, #544, #545, #547, #548, #551, #550, #549, #554, #555, #556; reconciliation only, no new gate or try)

Recounted with `research/lib/ledgerconsistency1.py` (#466, #506) on this branch: **150
mechanisms, 30 tested by a strategy, 132 gates, ten kill-only passes**; difference recount -
stated (0, 0, 0) against "Count after W128". The script lists no gate with a `tries.md` row but
no `gate-null.md` entry, and the same one unparsed gate-like row as before (W117's frozen "EI1 (W
number by the lead; ..." row, unparsed on purpose). Two gates landed since summary-32, each with
its one-row table and a count note appended at review: W127 `turnover-xc` (#534) and W128
`top-share-xc` (#535); this section confirms both counts. Classifications are the lead's calls as
written in each PR's record (Desktop lead 2026-12-07). Anchor: "Count after summary-32" (148
mechanisms, 30 tested by a strategy, 130 gates, ten kill-only passes).

| Step | PR (lane) | Classification (lead's call) | Mechanisms | Tested by a strategy | Gates |
|---|---|---|---:|---:|---:|
| anchor | #526 (summary-32) | after W125 and W126; count after summary-32 | 148 | 30 | 130 |
| W127 | #534 (turnover-xc-2) | new mechanism (market-wide liquidity premium; step 1 #523); fails (DK t -1.40, calendar rank 4 of 21, #284 percentile 19.4) | 149 | 30 | 131 |
| W128 | #535 (top-share-xc-2) | new mechanism (wealth-share heterogeneity premium; step 1 #532); fails (b > 0, DK t +0.19, calendar rank 24 of 41, #284 percentile 54.8) | 150 | 30 | 132 |
| others | #502 (with #467, #483, #499), #507, #523, #524, #525, #527, #528, #530, #531, #532, #533, #536, #537, #541-#551, #554, #555, #556 | counts unchanged (#523, #524, #532 step 1 with no outcome statistic; #531, #536, #556 reading lanes, no card; #527 results withdrawn under p8-exit-1; #528, #545, #546 post hoc tally lanes, no gate; #541, #544, #555 open copies and snapshots of earlier gates' inputs, no new gate; #542, #547, #549, #550, #554 custody: power-table rows held or withdrawn, no gate verdict changed; #502, #507, #525, #530, #533, #537, #543, #548, #551 engineering) | 150 | 30 | 132 |

**150 mechanisms, 30 tested by a strategy, none passed; 132 gates; ten kill-only passes (W32,
W36, W45, W53, W73, W99, W111, W114, W117, W123), all ten killed by their replications (R32,
R36, R45, R53, R73, R99, R111, R114, R117, R123); family bar p < 0.10 / 150 = 0.00067
(0.000667; mechanism-bar z 3.21, 3.209).** Gate ids W42, W52, W67, W92 and W94 are unused;
W119 is held for fraud-revelation-1 (#477, open, not on `main`). The P8 custody lanes (p8-slip-2,
p8-slip-3, gate-power-custody) withdrew or held figures built from P8-origin reads (tally
readings, power-table rows); every gate's recorded verdict stands and is counted as before.

Mechanism list: +2 since summary-32 (W127 market-wide liquidity premium, W128 wealth-share
heterogeneity premium; both new by the lead's calls, both dead).

N for a new pick: `BAR.md` regenerated on this branch (`grimstrade.register`, `register2.py
estimate`, then the register again) after `git fetch origin` with every remote branch (no branch
excluded: register-redact-2, #507, is merged, so its redacted rows now check under `main`'s
list). **N 1,761** (1,195 selectable rows, 9 search rows at their stated N 554, 12 live), N_eff
798 at measured rho 0.55, **pick-bar z 4.84**, unchanged (5,913 distinct tries; the rows added
since summary-32 are gate and `note` rows, none selectable).

## Verdict table rows after summary-33 (W127 and W128)

Appended to "Verdict table after summary-30" and its rows after summary-31 and summary-32 (those
tables and the one-row tables above stay as written); with them the verdict tables list all 132
gates. A row says **pass (kill-only)** only for a kill-only pass.

| Gate (run, branch) | Placebos | Backward shift of a price-responsive dose? | True statistic | Could the verdict flip? |
|---|---|---|---|---|
| W127 `turnover-xc` (turnover-xc-2, `cards/turnover-xc-2.md`, card label W-new, number given by the lead, gate TX1; count note "Count after W127" at review, count section by summary-33; lead's rulings: NEW mechanism, market-wide liquidity premium (Amihud-Mendelson 1986, Jones 2002), not W9's order-imbalance reversal and not W114's survey sentiment, +1 mechanism, +1 gate whatever it finds; assumed N_eff 169, power 0.080 / 0.656 / 0.998 at IR 0.15 / 0.30 / 0.50 stated before any outcome (under-powered at IR 0.15; 141 and 0.536 at IR 0.30 measured on the card's exact rows); World Bank WDI turnover ratio of domestic shares (WFE data, CC BY 4.0) as first published in the year-end archive vintages, ln TR minus its own trailing 5-year mean inside one vintage, minus the as-known same-year cross-market mean, dose years >= 1996, entering from the year after first publication; outcome the JKP USD market `ret` (over the US bill) summed over that return year, R <= 2024; controls own excess return of t and t-1, ln realised variance of t; country and year effects, DK t by year 2 lags; no count section) | 20 earlier-dose calendars k = 6..25 years (shifted dose also first published before R; gating, rank 1 of 21 needed); 1,000 shared-phase joint surrogates (#284, seed 2302, gating); rule (b) out of scope (annual panel) | not used (earlier only) | b -1.72 % a year per dose SD (predicted < 0), DK t -1.40, calendar rank 4 of 21 (calendar median +0.24, extremes -2.63/+1.98); shared-phase null median +0.08, SD 1.47, 5% -2.22, 95% abs t 2.60, percentile 19.4; 1,170 rows, 84 markets, return years 1999-2022 | no: misses t, calendar rank and the #284 condition; shown cells mixed (today's revised values t +0.49, developed +0.60, return years >= 2010 -0.09; level form -2.02, emerging -1.53); dead, no re-run |
| W128 `top-share-xc` (top-share-xc-2, `cards/top-share-xc-2.md`, card label W-new, number given by the lead, gate TS1; NEW mechanism "wealth-share heterogeneity premium", lead's ruling on #532: +1 mechanism, +1 gate whatever it finds; Toda, Walsh and Van Nieuwerburgh RFS 2020; WID top 1% income share (fiscal, or pre-tax with quality >= 4, data points only) of year T-3 minus its trailing 10 kept years, on country-years the 2017 working paper's 29-country panel did not use (JST 16 before each span; JKP markets outside the 29 and the 29 outside their span); outcome the log equity excess return of year T (JKP part in USD); controls own past returns per part, eq_dp (JST); country and year effects, DK t by year 2 lags; analytic power 0.826 at IR 0.30 on the card, assumed N_eff 223; count note "Count after W128" at review, count section by summary-33) | earlier-dose calendars k = 5..44 years (gating); 1,000 shared-phase joint surrogates (#284, seed 9121, gating); rule (b) out of scope (annual panel with year effects) | not used (earlier only) | b +0.00119 per pp (+0.0023 per SD 1.92 pp; predicted < 0), DK t +0.19, calendar rank 24 of 41 (calendar median -0.23, 5/95% -1.47/+1.92); shared-phase null median +0.02, SD 1.54, 5% -2.43, 95% abs t 2.88, percentile 54.8; 801 rows, outcome years 1882-2025 (109 distinct) | no: wrong sign; the JST part leans the paper's way (t -1.21) but the JKP part does not (t +0.77); the paper's own specification on these rows (country effects and a trend) is t +0.90; dead, no re-run |

## W132 `drought-inflation` re-test, design B1 (drought-uk-short-1-step2, #620, 2026-12-15)

| Gate (run, branch) | Placebos | Backward shift of a price-responsive dose? | True statistic | Could the verdict flip? |
|---|---|---|---|---|
| W132 `drought-inflation` re-test of W32, design B1 (drought-uk-short-1, step 2 by lane drought-uk-short-1-step2, `cards/drought-uk-short-1.md` with amendment A; gate id assigned by the lead before any outcome read; counted under W32's mechanism, +1 gate whatever it finds, DECISIONS 2026-12-15; one design per mechanism, B2 and B3 never carded; step 1 R1 guard 80.0% at pooled IR 0.30 on the binding 50,000-draw probe; UK consol monthly excess return over bills scaled by its as-known volatility on one month's England and Wales rainfall (Met Office HadUKP, OGL) standardised by calendar month, held in month m+2, wet positive, predicted b < 0; untouched leg outcome months 1767-05 .. 1961-12) | no calendar placebos on this card; critical value c = the largest of z at the bar (3.209), the design's own simulated null value (3.311, step 1) and a real-null stationary block bootstrap of the outcome rows (100,000 resamples, mean block 12, position fixed: 3.211) | no: rainfall does not follow prices | b -0.0081 per SD of rain, t -0.353 (powercalib1.dk_bt, Newey-West 12 lags), 2,336 of 2,336 rows; c 3.311 (own value binds); **fail** | no: t far inside -c; shown only: 3-lag t -0.357, to 1846-06 t -0.36, from 1846-07 t -0.16, whole span 1767-2015 t -0.10; W32 stays dead, no re-run |

## Count after W132 (drought-uk-short-1-step2, #620, 2026-12-15; reconciliation only; W132 counted under W32's mechanism, lead's call)

W132 (`drought-inflation`, W32's re-test with design B1, #620) has its one-row table above. Card,
amendment A and the lead's rule (DECISIONS 2026-12-15): a re-test that runs step 2 counts +1 gate
in N whatever it finds; no new mechanism. It fails (t -0.353 against c 3.311). Anchor: "Count
after W128" (150 mechanisms, 30 tested by a strategy, 132 gates, ten kill-only passes; recounted
with `ledgerconsistency1` on `main` 2252de69).

| Step | PR (lane) | Classification (lead's call) | Mechanisms | Tested by a strategy | Gates |
|---|---|---|---:|---:|---:|
| anchor | #535 (top-share-xc-2) | after W128; count after W128, unchanged through summary-36 | 150 | 30 | 132 |
| W132 | #620 (drought-uk-short-1-step2) | under W32's mechanism (re-test, design B1); fails | 150 | 30 | 133 |

**150 mechanisms, 30 tested by a strategy, none passed; 133 gates; ten kill-only passes**
(unchanged list); family bar p < 0.10 / 150 = 0.00067 (0.000667; mechanism-bar z 3.209).

## W133 `cabinet-collapse` re-test, design A1 (cabinet-uk-short-1-step2, #623, 2026-12-15)

| Gate (run, branch) | Placebos | Backward shift of a price-responsive dose? | True statistic | Could the verdict flip? |
|---|---|---|---|---|
| W133 `cabinet-collapse` re-test of W41, design A1 (cabinet-uk-short-1, step 2 by lane cabinet-uk-short-1-step2, `cards/cabinet-uk-short-1.md` with amendment A; gate id assigned by the lead before any outcome read; counted under W41's mechanism, +1 gate whatever it finds, DECISIONS 2026-12-15; one design per mechanism, A2 and A3 never carded; step 1 R1 guard 73.5% at pooled IR 0.30, rank modelled, both probes; UK share monthly excess return over the as-known short rate (Bank of England millennium workbook) on the month of a change of Prime Minister outside a general election (cabinet-uk-long-1's event list), held in month m+2 only, predicted b > 0; controls own last-month and last-12-month log change; untouched leg outcome months 1721-01 .. 1920-12 and 1960-01 .. 1975-12) | 40 earlier-dose calendars D(t-2-k), k = 25, 27, ..., 103 (W41's; deciding, rank <= 2 of 41 needed); critical value c = the largest of z at the bar (3.209), the design's own simulated null value (3.608, step 1) and a real-null stationary block bootstrap of (y, c1, c12) jointly (100,000 resamples, mean block 12, position fixed: 3.351); shown only: 40 random-month surrogates (seed 2721) | no: the dose is the political calendar; the controls take out the index's own recent fall | b +0.437 % a month, t +2.197 (powercalib1.dk_bt on Frisch-Waugh residuals, Newey-West 12 lags), 2,589 of 2,592 rows; calendar rank 2 of 41 (calendar median +0.35, max +3.00); c 3.608 (own value binds); **fail** (t below c; the rank condition is met) | no: t well below c; shown only: surrogate rank 2 of 41, no controls t +2.44, 3-lag t +2.17, from 1825-04 t +1.48, strict leg t +2.44, Neal's years alone t +2.73, no skip t +1.64; W41 stays dead, no re-run |

## Count after W133 (cabinet-uk-short-1-step2, #623, 2026-12-15; reconciliation only; W133 counted under W41's mechanism, lead's call)

W133 (`cabinet-collapse`, W41's re-test with design A1, #623) has its one-row table above. Card,
amendment A and the lead's rule (DECISIONS 2026-12-15): a re-test that runs step 2 counts +1 gate
in N whatever it finds; no new mechanism. It fails (t +2.197 against c 3.608; rank 2 of 41).
Anchor: "Count after W132" (150 mechanisms, 30 tested by a strategy, 133 gates, ten kill-only
passes; recounted with `ledgerconsistency1` on `main` 3f91d262).

| Step | PR (lane) | Classification (lead's call) | Mechanisms | Tested by a strategy | Gates |
|---|---|---|---:|---:|---:|
| anchor | #620 (drought-uk-short-1-step2) | after W132; count after W132 | 150 | 30 | 133 |
| W133 | #623 (cabinet-uk-short-1-step2) | under W41's mechanism (re-test, design A1); fails | 150 | 30 | 134 |

**150 mechanisms, 30 tested by a strategy, none passed; 134 gates; ten kill-only passes**
(unchanged list); family bar p < 0.10 / 150 = 0.00067 (0.000667; mechanism-bar z 3.209).
