# data-wide-3: coverage of the cached sources (statistics only)

Written by `research/lib/datawide3_run.py` from the pinned cache folders. Counts, spans and series start dates only; no data row is reproduced. A 'series' is a column with at least one value; 'start' is its first dated value.

## osap (`data-wide-3/osap/2026-12-08`): 7 files, 281.5 MB

  - `SignalDoc.csv`: 331 signals, by category {'Predictor': 212, 'Placebo': 114, 'Drop': 5}
  - `DailyPredictor.parquet`: 26,526,206 rows, 4 columns, 1926-01-02..2025-12-31; 212 signals, start years <= 1930: 55, <= 1950: 64, <= 1970: 153
  - `PlaceboPortsFull.parquet`: 523,034 rows, 7 columns, 1926-04-30..2025-12-31; 114 signals, start years <= 1930: 8, <= 1950: 13, <= 1970: 90
  - `PredictorLSretWide.parquet`: 1,200 rows, 213 columns, 1926-01-30..2025-12-31; 212 series, start years <= 1930: 53, <= 1950: 62, <= 1970: 148
  - `PredictorPortsFull.parquet`: 1,242,124 rows, 7 columns, 1926-01-30..2025-12-31; 212 signals, start years <= 1930: 55, <= 1950: 64, <= 1970: 153

## jkp (`data-wide-3/jkp/2026-12-08`): 5 files, 62.6 MB

  - `all_countries_all_factors_monthly_vw_cap.zip`: 2,712,097 rows, columns ['location', 'name', 'freq', 'weighting', 'direction', 'n_stocks', 'n_stocks_min', 'date', 'ret']; 71 locations, 153 factor names; dates 1926-01-31..2025-12-31
    - location start years: <= 1930: 1, <= 1960: 1, <= 1980: 1, <= 1990: 35, <= 2000: 49
  - `all_countries_mkt_daily_vw_cap.zip`: 722,352 rows, columns ['location', 'name', 'freq', 'weighting', 'direction', 'n_stocks', 'n_stocks_min', 'date', 'ret']; 95 locations, 1 factor names; dates 1926-01-02..2025-12-31
    - location start years: <= 1930: 1, <= 1960: 1, <= 1980: 1, <= 1990: 42, <= 2000: 79
  - `all_countries_mkt_monthly_vw_cap.zip`: 36,395 rows, columns ['location', 'name', 'freq', 'weighting', 'direction', 'n_stocks', 'n_stocks_min', 'date', 'ret']; 95 locations, 1 factor names; dates 1926-01-31..2025-12-31
    - location start years: <= 1930: 1, <= 1960: 1, <= 1980: 1, <= 1990: 42, <= 2000: 79
  - `all_regions_all_factors_monthly_vw_cap.zip`: 363,255 rows, columns ['location', 'name', 'freq', 'weighting', 'direction', 'n_countries', 'date', 'ret']; 5 locations, 153 factor names; dates 1926-01-31..2025-12-31
    - location start years: <= 1930: 1, <= 1960: 1, <= 1980: 1, <= 1990: 4, <= 2000: 4

## aqr (`data-wide-3/aqr/2026-12-08`): 8 files, 62.6 MB

- `Century-of-Factor-Premia-Monthly.xlsx`
  - sheet `Century of Factor Premia`: 1196 dated rows, 44 series, monthly, 1926-07-30..2026-02-27; series start min 1926-07-30, median 1926-07-30, max 1987-02-27
  - sheet `Definition`: no dated table found (9 rows)
  - sheet `Data Sources`: no dated table found (10 rows)
  - sheet `Disclosures`: no dated table found (1 rows)
- `Value-and-Momentum-Everywhere-Portfolios-Monthly.xlsx`
  - sheet `VME Portfolios`: 716 dated rows, 48 series, monthly, 1967-02-28..2026-09-30; series start min 1967-02-28, median 1978-01-31, max 1983-01-31
  - sheet `Definitions`: no dated table found (6 rows)
  - sheet `Data Sources`: no dated table found (25 rows)
  - sheet `Disclosures`: no dated table found (1 rows)
- `Value-and-Momentum-Everywhere-Factors-Monthly.xlsx`
  - sheet `VME Factors`: 657 dated rows, 22 series, monthly, 1972-01-31..2026-09-30; series start min 1972-01-31, median 1974-02-28, max 1983-01-31
  - sheet `Definitions`: no dated table found (6 rows)
  - sheet `Data Sources`: no dated table found (23 rows)
  - sheet `Disclosures`: no dated table found (1 rows)
- `Value-and-Momentum-Everywhere-Original-Paper-Data.xlsx`
  - sheet `VME Portfolios`: 475 dated rows, 48 series, monthly, 1972-01-31..2011-07-31; series start min 1972-01-31, median 1978-01-31, max 1982-01-31
  - sheet `VME Factors`: 475 dated rows, 22 series, monthly, 1972-01-31..2011-07-31; series start min 1972-01-31, median 1974-02-28, max 1982-01-31
  - sheet `Disclosures`: no dated table found (1 rows)
- `The-Devil-in-HMLs-Details-Factors-Monthly.xlsx`
  - sheet `HML Devil`: 1203 dated rows, 29 series, monthly, 1926-07-31..2026-09-30; series start min 1926-07-31, median 1990-07-31, max 1997-07-31
  - sheet `Definition`: no dated table found (6 rows)
  - sheet `Data Sources`: no dated table found (46 rows)
  - sheet `--> Additional Global Factors`: no dated table found (0 rows)
  - sheet `MKT`: 1203 dated rows, 29 series, monthly, 1926-07-31..2026-09-30; series start min 1926-07-31, median 1986-01-31, max 1994-12-31
  - sheet `SMB`: 1203 dated rows, 29 series, monthly, 1926-07-31..2026-09-30; series start min 1926-07-31, median 1990-07-31, max 1996-07-31
  - sheet `HML FF`: 1203 dated rows, 29 series, monthly, 1926-07-31..2026-09-30; series start min 1926-07-31, median 1990-07-31, max 1997-07-31
  - sheet `UMD`: 1197 dated rows, 29 series, monthly, 1927-01-31..2026-09-30; series start min 1927-01-31, median 1987-01-31, max 1996-02-29
  - sheet `ME(t-1)`: 1204 dated rows, 29 series, monthly, 1926-07-31..2026-10-31; series start min 1926-07-31, median 1986-01-31, max 1994-12-31
  - sheet `RF`: 1204 dated rows, 1 series, monthly, 1926-07-31..2026-10-31; series start min 1926-07-31, median 1926-07-31, max 1926-07-31
  - sheet `Sources and Definitions`: no dated table found (19 rows)
  - sheet `Disclosures`: no dated table found (1 rows)
- `The-Devil-in-HMLs-Details-Factors-Daily.xlsx`
  - sheet `HML Devil`: 26699 dated rows, 29 series, daily, 1926-07-01..2026-08-31; series start min 1926-07-01, median 1990-07-02, max 1997-07-01
  - sheet `Definition`: no dated table found (6 rows)
  - sheet `Data Sources`: no dated table found (46 rows)
  - sheet `--> Additional Global Factors`: no dated table found (0 rows)
  - sheet `MKT`: 26699 dated rows, 29 series, daily, 1926-07-01..2026-08-31; series start min 1926-07-01, median 1986-01-01, max 1994-12-01
  - sheet `SMB`: 26699 dated rows, 29 series, daily, 1926-07-01..2026-08-31; series start min 1926-07-01, median 1990-07-02, max 1996-07-01
  - sheet `HML FF`: 26699 dated rows, 29 series, daily, 1926-07-01..2026-08-31; series start min 1926-07-01, median 1990-07-02, max 1997-07-01
  - sheet `UMD`: 26549 dated rows, 29 series, daily, 1927-01-03..2026-08-31; series start min 1927-01-03, median 1987-01-01, max 1996-02-01
  - sheet `RF`: 27288 dated rows, 1 series, daily, 1926-07-31..2026-09-30; series start min 1926-07-31, median 1926-07-31, max 1926-07-31
  - sheet `Sources and Definitions`: no dated table found (19 rows)
  - sheet `Disclosures`: no dated table found (1 rows)
- `Momentum-Indices-Monthly.xlsx`
  - FAILED to describe: StatisticsError: no median for empty data

## globalq (`data-wide-3/globalq/2026-12-08`): 2 files, 0.9 MB

  - `q5_factors_daily_2025.csv`: 14,848 rows, columns ['date', 'R_F', 'R_MKT', 'R_ME', 'R_IA', 'R_ROE', 'R_EG'], 1967-01-03..2025-12-31
  - `q5_factors_monthly_2025.csv`: 708 rows, columns ['year', 'month', 'R_F', 'R_MKT', 'R_ME', 'R_IA', 'R_ROE', 'R_EG'], 1967-01-01..2025-12-01

## bsv (`data-wide-3/bsv/2026-12-08`): 2 files, 0.9 MB

- `Baltussen_Swinkels_VanVliet_GlobalFactorPremiums_1800-2016_JFE.xlsx`
  - sheet `Global Factor Premiums`: no dated table found (18 rows)
  - sheet `Data BSV_JFE`: 2604 dated rows, 30 series, monthly, 1800-01-01..2016-12-01; series start min 1800-01-01, median 1800-03-01, max 1879-01-01

## fed (`data-wide-3/fed/2026-12-08`): 31 files, 24.6 MB

  - 29 calendar pages: 194 statement dates (1997..2026), 270 minutes dates (1993..2026), 276 'Released <date>' labels
  - `feds200533.csv`: 9629 dated rows, 40 series, daily, 1990-01-02..2026-11-27; series start min 1990-01-02, median 1990-01-02, max 1990-01-02
  - `feds200805.csv`: 7280 dated rows, 126 series, daily, 1999-01-04..2026-11-27; series start min 1999-01-04, median 1999-01-04, max 2004-01-02

## philly (`data-wide-3/philly/2026-12-08`): 4 files, 6.4 MB

- `livingston-release-dates.xlsx`
  - sheet `Documentation`: no dated table found (0 rows)
  - sheet `Dates`: no dated table found (245 rows)
- `medians.xlsx`
  - sheet `RGDPX`: 161 dated rows, 9 series, semiannual, 1946-06-01..2026-06-01; series start min 1959-06-01, median 1971-12-01, max 1992-06-01
  - sheet `GDPX`: 161 dated rows, 8 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1971-12-01, max 1992-06-01
  - sheet `BFIX`: 161 dated rows, 8 series, semiannual, 1946-06-01..2026-06-01; series start min 1952-06-01, median 1990-12-01, max 1992-06-01
  - sheet `CPAT`: 161 dated rows, 8 series, semiannual, 1946-06-01..2026-06-01; series start min 1971-06-01, median 1971-12-01, max 1992-06-01
  - sheet `IP`: 161 dated rows, 8 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1972-06-01, max 1992-06-01
  - sheet `TPHS`: 161 dated rows, 8 series, semiannual, 1946-06-01..2026-06-01; series start min 1968-12-01, median 1971-12-01, max 1992-06-01
  - sheet `PPI`: 161 dated rows, 8 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1978-12-01, max 1992-06-01
  - sheet `CPI`: 161 dated rows, 9 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1972-06-01, max 1992-06-01
  - sheet `UNPR`: 161 dated rows, 8 series, semiannual, 1946-06-01..2026-06-01; series start min 1961-06-01, median 1971-12-01, max 1992-06-01
  - sheet `WMFG`: 161 dated rows, 8 series, semiannual, 1946-06-01..2026-06-01; series start min 1949-06-01, median 1972-06-01, max 1992-06-01
  - sheet `RTTR`: 161 dated rows, 8 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1972-06-01, max 1992-06-01
  - sheet `AUTODF`: 161 dated rows, 8 series, semiannual, 1946-06-01..2026-06-01; series start min 1966-12-01, median 1971-12-01, max 1992-06-01
  - sheet `PRIME`: 161 dated rows, 7 series, semiannual, 1946-06-01..2026-06-01; series start min 1981-06-01, median 1981-06-01, max 1992-06-01
  - sheet `TBOND`: 161 dated rows, 7 series, semiannual, 1946-06-01..2026-06-01; series start min 1992-06-01, median 1992-06-01, max 1992-12-01
  - sheet `TBILL`: 161 dated rows, 7 series, semiannual, 1946-06-01..2026-06-01; series start min 1992-06-01, median 1992-06-01, max 1992-12-01
  - sheet `SPIF`: 161 dated rows, 7 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1990-12-01, max 1992-06-01
- `means.xlsx`
  - sheet `RGDPX`: 161 dated rows, 9 series, semiannual, 1946-06-01..2026-06-01; series start min 1959-06-01, median 1971-12-01, max 1992-06-01
  - sheet `GDPX`: 161 dated rows, 8 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1971-12-01, max 1992-06-01
  - sheet `BFIX`: 161 dated rows, 8 series, semiannual, 1946-06-01..2026-06-01; series start min 1952-06-01, median 1990-12-01, max 1992-06-01
  - sheet `CPAT`: 161 dated rows, 8 series, semiannual, 1946-06-01..2026-06-01; series start min 1971-06-01, median 1971-12-01, max 1992-06-01
  - sheet `IP`: 161 dated rows, 8 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1972-06-01, max 1992-06-01
  - sheet `TPHS`: 161 dated rows, 8 series, semiannual, 1946-06-01..2026-06-01; series start min 1968-12-01, median 1971-12-01, max 1992-06-01
  - sheet `PPI`: 161 dated rows, 8 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1978-12-01, max 1992-06-01
  - sheet `CPI`: 161 dated rows, 9 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1972-06-01, max 1992-06-01
  - sheet `UNPR`: 161 dated rows, 8 series, semiannual, 1946-06-01..2026-06-01; series start min 1961-06-01, median 1971-12-01, max 1992-06-01
  - sheet `WMFG`: 161 dated rows, 8 series, semiannual, 1946-06-01..2026-06-01; series start min 1949-06-01, median 1972-06-01, max 1992-06-01
  - sheet `RTTR`: 161 dated rows, 8 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1972-06-01, max 1992-06-01
  - sheet `AUTODF`: 161 dated rows, 8 series, semiannual, 1946-06-01..2026-06-01; series start min 1966-12-01, median 1971-12-01, max 1992-06-01
  - sheet `PRIME`: 161 dated rows, 7 series, semiannual, 1946-06-01..2026-06-01; series start min 1981-06-01, median 1981-06-01, max 1992-06-01
  - sheet `TBOND`: 161 dated rows, 7 series, semiannual, 1946-06-01..2026-06-01; series start min 1992-06-01, median 1992-06-01, max 1992-12-01
  - sheet `TBILL`: 161 dated rows, 7 series, semiannual, 1946-06-01..2026-06-01; series start min 1992-06-01, median 1992-06-01, max 1992-12-01
  - sheet `SPIF`: 161 dated rows, 7 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1990-12-01, max 1992-06-01
- `individualdata.xlsx`
  - sheet `RGDPX`: 7241 dated rows, 10 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1971-12-01, max 1992-06-01
  - sheet `GDPX`: 7241 dated rows, 9 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1958-06-01, max 1992-06-01
  - sheet `BFIX`: 7241 dated rows, 9 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1990-12-01, max 1992-06-01
  - sheet `CPAT`: 7241 dated rows, 9 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1971-06-01, max 1992-06-01
  - sheet `IP`: 7241 dated rows, 9 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1962-06-01, max 1992-06-01
  - sheet `TPHS`: 7241 dated rows, 9 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1969-06-01, max 1992-06-01
  - sheet `PPI`: 7241 dated rows, 9 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1978-12-01, max 1992-06-01
  - sheet `CPI`: 7241 dated rows, 10 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1972-06-01, max 1992-06-01
  - sheet `UNPR`: 7241 dated rows, 9 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1965-06-01, max 1992-06-01
  - sheet `WMFG`: 7241 dated rows, 9 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1965-06-01, max 1992-06-01
  - sheet `RTTR`: 7241 dated rows, 9 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1962-06-01, max 1992-06-01
  - sheet `AUTODF`: 7241 dated rows, 9 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1967-06-01, max 1992-06-01
  - sheet `PRIME`: 7241 dated rows, 8 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1981-06-01, max 1992-06-01
  - sheet `TBOND`: 7241 dated rows, 8 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1992-06-01, max 1992-12-01
  - sheet `TBILL`: 7241 dated rows, 8 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1992-06-01, max 1992-12-01
  - sheet `SPIF`: 7241 dated rows, 8 series, semiannual, 1946-06-01..2026-06-01; series start min 1946-06-01, median 1990-12-01, max 1992-06-01

## nyfed (`data-wide-3/nyfed/2026-12-08`): 1 files, 1.3 MB

- `frbny-sce-data.xlsx`
  - sheet `Disclaimer`: no dated table found (13 rows)
  - sheet `License`: no dated table found (55 rows)
  - sheet `Notes`: no dated table found (7 rows)
  - sheet `Inflation expectations`: 162 dated rows, 12 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2022-01-01
  - sheet `Inflation expectations Demo`: 162 dated rows, 47 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2022-01-01
  - sheet `Inflation uncertainty`: 162 dated rows, 3 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2022-01-01
  - sheet `Inflation uncertainty Demo`: 162 dated rows, 47 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2022-01-01
  - sheet `Home price expectations`: 162 dated rows, 5 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2013-06-01
  - sheet `Home price expectations Demo`: 162 dated rows, 47 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2013-06-01
  - sheet `Home price uncertainty`: no dated table found (166 rows)
  - sheet `Home price uncertainty Demo`: 162 dated rows, 15 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2013-06-01
  - sheet `Commodity expectations`: 162 dated rows, 6 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2013-06-01
  - sheet `Earnings growth`: 162 dated rows, 4 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2013-06-01
  - sheet `Earnings growth Demo`: 162 dated rows, 15 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2013-06-01
  - sheet `Earnings uncertainty`: no dated table found (166 rows)
  - sheet `Earnings uncertainty Demo`: 162 dated rows, 15 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2013-06-01
  - sheet `Job separation expectation`: 162 dated rows, 2 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2013-06-01
  - sheet `Job separation expectation Demo`: 162 dated rows, 31 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2013-06-01
  - sheet `Job finding expectations`: no dated table found (166 rows)
  - sheet `Job finding expectations Demo`: 162 dated rows, 15 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2013-06-01
  - sheet `Moving expectations`: no dated table found (166 rows)
  - sheet `Moving expectations Demo`: 162 dated rows, 15 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2013-06-01
  - sheet `Unemployment Expectations`: no dated table found (166 rows)
  - sheet `Unemployment Expectations Demo`: 162 dated rows, 15 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2013-06-01
  - sheet `HH Income Change`: 162 dated rows, 3 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2013-06-01
  - sheet `HH Income Change Demo`: 162 dated rows, 15 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2013-06-01
  - sheet `HH Spending Change`: 162 dated rows, 3 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2013-06-01
  - sheet `HH Spending Change Demo`: 162 dated rows, 15 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2013-06-01
  - sheet `Taxes Change`: 162 dated rows, 3 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2013-06-01
  - sheet `Taxes Change Demo`: 162 dated rows, 15 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2013-06-01
  - sheet `Credit availability`: 162 dated rows, 10 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2013-06-01
  - sheet `Household financial situation`: 162 dated rows, 10 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2013-06-01
  - sheet `Delinquency expectations`: no dated table found (166 rows)
  - sheet `Delinquency expectations Demo`: 162 dated rows, 15 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2013-06-01
  - sheet `Interest rate expectations`: no dated table found (166 rows)
  - sheet `Interest rate expectations Demo`: 162 dated rows, 15 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2013-06-01
  - sheet `Stock Prices`: no dated table found (166 rows)
  - sheet `Stock Prices Demo`: 162 dated rows, 15 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2013-06-01
  - sheet `Government debt`: no dated table found (166 rows)
  - sheet `Government debt Demo`: 162 dated rows, 15 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2013-06-01
  - sheet `Inflation expectations distr`: 162 dated rows, 18 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2022-01-01
  - sheet `Prob of Infl Outcome`: 162 dated rows, 12 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2022-01-01
  - sheet `Prob of Infl Outcome Demo`: 162 dated rows, 121 series, monthly, 2013-06-01..2026-11-01; series start min 2013-06-01, median 2013-06-01, max 2013-06-01

## sffed (`data-wide-3/sffed/2026-12-08`): 4 files, 1.0 MB

- `news_sentiment_data.xlsx`
  - sheet `Methodology`: no dated table found (20 rows)
  - sheet `Data`: 17123 dated rows, 1 series, daily, 1980-01-01..2026-12-06; series start min 1980-01-01, median 1980-01-01, max 1980-01-01
- `monetary-policy-surprises-data.xlsx`
  - sheet `Description`: no dated table found (74 rows)
  - sheet `FOMC (update 2023)`: 361 dated rows, 21 series, ?, 1988-02-04..2023-12-13; series start min 1988-02-04, median 1988-02-04, max 2010-01-27
  - sheet `Monthly (update 2023)`: 431 dated rows, 8 series, monthly, 1988-02-01..2023-12-01; series start min 1988-02-01, median 1988-02-01, max 1988-02-01
  - sheet `FOMC (original)`: 323 dated rows, 21 series, ?, 1988-02-04..2019-12-11; series start min 1988-02-04, median 1988-02-04, max 2010-01-27
  - sheet `Monthly (original)`: 566 dated rows, 14 series, monthly, 1973-01-01..2020-02-01; series start min 1973-01-01, median 1988-02-01, max 1988-02-01
- `USMPD.xlsx`
  - sheet `README`: no dated table found (51 rows)
  - sheet `Statements`: 280 dated rows, 35 series, ?, 1994-02-04..2026-10-28; series start min 1994-02-04, median 1994-02-04, max 2011-08-09
  - sheet `Press Conferences`: 96 dated rows, 33 series, ?, 2011-04-27..2026-10-28; series start min 2011-04-27, median 2011-04-27, max 2011-11-02
  - sheet `Monetary Events`: 280 dated rows, 36 series, ?, 1994-02-04..2026-10-28; series start min 1994-02-04, median 1994-02-04, max 2011-08-09
  - sheet `Minutes`: 207 dated rows, 33 series, ?, 2001-02-01..2026-10-08; series start min 2001-02-01, median 2001-02-01, max 2011-08-30

## epu (`data-wide-3/epu/2026-12-08`): 4 files, 0.9 MB

- `US_Policy_Uncertainty_Data.xlsx`
  - sheet `Main News Index`: 1523 dated rows, 1 series, monthly, 1900-01-01..2026-11-01; series start min 1900-01-01, median 1900-01-01, max 1900-01-01
  - sheet `Legacy Three Component EPU`: 503 dated rows, 5 series, monthly, 1985-01-01..2026-11-01; series start min 1985-01-01, median 1985-01-01, max 1985-01-01
- `Categorical_EPU_Data.xlsx`
  - sheet `Indices`: 503 dated rows, 12 series, monthly, 1985-01-01..2026-11-01; series start min 1985-01-01, median 1985-01-01, max 1985-01-01
  - `All_Daily_Policy_Data.csv`: 15315 dated rows, 1 series, daily, 1985-01-01..2026-12-06; series start min 1985-01-01, median 1985-01-01, max 1985-01-01
- `EMV_Data.xlsx`
  - sheet `EMV Index`: 503 dated rows, 45 series, monthly, 1985-01-01..2026-11-01; series start min 1985-01-01, median 1985-01-01, max 1985-01-01

## ecb (`data-wide-3/ecb/2026-12-08`): 2 files, 59.3 MB

  - `all_ECB_speeches.csv`: 3,099 speeches, 31 speaker strings, 1997-02-07..2026-11-30
- `Dataset_EA-MPD.xlsx`
  - sheet `Notes`: no dated table found (123 rows)
  - sheet `Press Release Window`: 307 dated rows, 45 series, monthly, 1999-01-07..2025-11-09; series start min 1999-01-07, median 1999-01-07, max 2013-10-02
  - sheet `Press Conference Window`: 307 dated rows, 45 series, monthly, 1999-01-07..2025-11-09; series start min 1999-01-07, median 1999-01-07, max 2013-10-02
  - sheet `Monetary Event Window`: 307 dated rows, 45 series, monthly, 1999-01-07..2025-11-09; series start min 1999-01-07, median 1999-01-07, max 2013-10-02

## cftc (`data-wide-3/cftc/2026-12-08`): 11 files, 33.2 MB

  - 188,162 weekly market rows, 901 market names, 2006-06-13..2026-12-01

## mof (`data-wide-3/mof/2026-12-08`): 2 files, 0.3 MB

  - `montha1.csv`: 0 period rows, years -..-
  - `week.csv`: 1143 period rows, years 2005..2026

## bis (`data-wide-3/bis/2026-12-08`): 4 files, 2.4 MB

  - `WS_CREDIT_GAP_csv_flat.zip`: 24,752 observations, 132 series, 44 areas (BORROWERS_CTY), 1947-10-01..2026-04-01
  - `WS_DSR_csv_flat.zip`: 7,248 observations, 66 series, 32 areas (BORROWERS_CTY), 1999-01-01..2026-04-01
  - `WS_GLI_csv_flat.zip`: 23,430 observations, 213 series, 25 areas (BORROWERS_CTY), 1999-01-01..2026-04-01
  - `WS_TC_csv_flat.zip`: 189,532 observations, 2266 series, 48 areas (BORROWERS_CTY), 1940-04-01..2026-04-01
