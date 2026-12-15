# TX1 design (dose and coverage only), 2026-12-09 08:17 UTC

Gate keys: 1170 market-years, 84 markets, return years 1999-2022 (23), dose years 1996-2020.
Rows per return year: 1999:18 2000:23 2001:22 2002:21 2003:48 2004:59 2005:61 2006:68 2007:67 2008:41 2009:64 2010:67 2011:68 2012:79 2013:79 2014:78 2016:43 2017:39 2018:43 2019:47 2020:44 2021:48 2022:43.
Return year minus dose year: 2: 913, 3: 254, 7: 1, 9: 2.
Dose years >= 1996 with R <= 2024 before the coverage and one-per-year rules: 1475.
Dose-only N_eff on these keys (step 1's method, own-past-demeaned dose by dose year, no credit for year effects): markets 84, rows 1170, years 25, mean_pair_corr 0.168, pairs 1741, eff_markets 5.634, acf1 0.393, years_x_eff 140.851, cap 509.608, n_eff 140.851
Power at z(149) = 3.207, IR 0.15 / 0.30 / 0.50: measured N_eff 141: 0.060 / 0.536 / 0.989; assumed N_eff 169: 0.081 / 0.657 / 0.998
Dose on gate keys (as-known, year-demeaned): SD 0.532 log points.
Calendar k = 6: 846 keys over 22 return years.
Calendar k = 15: 409 keys over 17 return years.
Calendar k = 25: 128 keys over 12 return years.
