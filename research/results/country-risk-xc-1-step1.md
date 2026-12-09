# country-risk-xc-1 step 1: output of research/lib/countryriskxc1_step1.py

Statistics only (dose side; no return value parsed). Run 2026-12-09 under the p8audit hook.

```text
z at 0.10/150 = 3.209
JKP markets with full return years: 95; last full year 2025
current GE.EST: 205 economies, years 1996-2025
current CC.EST: 207 economies, years 1996-2025
current PV.EST: 207 economies, years 1996-2025
current RQ.EST: 205 economies, years 1996-2025
current RL.EST: 207 economies, years 1996-2025
current VA.EST: 207 economies, years 1996-2025
current G: 205 economies, 5352 values, data years 1996 1998 2000 2002 2003 2004 2005 2006 2007 2008 2009 2010 2011 2012 2013 2014 2015 2016 2017 2018 2019 2020 2021 2022 2023 2024 2025; with JKP returns: 93
== archive vintages with all six series (last vintage of each calendar year)
  202312: 205 economies, data years 1996-2022 (24), latest data year 2022 held by 203; lag 1 years
  202412: 205 economies, data years 1996-2023 (25), latest data year 2023 held by 201; lag 1 years
  202512: 205 economies, data years 1996-2023 (25), latest data year 2023 held by 201; lag 2 years
== revisions: archive vintage against the current release (same market, data year)
  SD of D in the current release (all rows): 0.103
  202312 vs current, G: n 4729, corr 0.9955, median abs diff 0.051, p90 0.142; D: n 4114, corr 0.834, SD of revision 0.060 (SD of D 0.106)
  202412 vs current, G: n 4930, corr 0.9955, median abs diff 0.051, p90 0.141; D: n 4315, corr 0.835, SD of revision 0.060 (SD of D 0.105)
  202512 vs current, G: n 4930, corr 0.9955, median abs diff 0.051, p90 0.141; D: n 4315, corr 0.835, SD of revision 0.060 (SD of D 0.105)
  D 202312 vs 202412: n 4114, corr 1.000
  D 202412 vs 202512: n 4315, corr 1.000
== designs (rows: market x return year with a full JKP year)
-- A1 as-known (archive vintage of Y, return year Y + 1)
   markets 90, rows 177, years 2, mean_pair_corr nan, pairs 0, eff_markets nan, acf1 nan, years_x_eff nan, cap 177.000, n_eff nan
   power IR 0.15 / 0.30 / 0.50 (formula not defined; upper bound N_eff = rows = 177): 0.087 / 0.687 / 0.998
   sensitivity c=0.10: N_eff 18, power IR 0.15 / 0.30: 0.004 / 0.021
   sensitivity c=0.18: N_eff 11, power IR 0.15 / 0.30: 0.003 / 0.011
   return years 2024-2025; markets per year: 2024:89 2025:88
   guard under W27 (line 0.74): power at IR 0.30 0.687: fails
   guard under W41 (line 0.70): power at IR 0.30 0.687: fails
-- A2 current release, return year t + 2 (NOT as-known; size only)
   markets 92, rows 1922, years 22, mean_pair_corr 0.052, pairs 4091, eff_markets 16.163, acf1 0.521, years_x_eff 355.578, cap 605.813, n_eff 355.578
   power IR 0.15 / 0.30 / 0.50: 0.278 / 0.979 / 1.000
   sensitivity c=0.10: N_eff 200, power IR 0.15 / 0.30: 0.107 / 0.765
   sensitivity c=0.18: N_eff 116, power IR 0.15 / 0.30: 0.044 / 0.416
   return years 2004-2025; markets per year: 2004:79 2005:81 2006:81 2007:83 2008:83 2009:85 2010:89 2011:89 2012:91 2013:91 2014:91 2015:90 2016:91 2017:91 2018:91 2019:91 2020:86 2021:88 2022:88 2023:88 2024:88 2025:87
-- A2 untouched leg (return years 2016-2025)
   markets 91, rows 889, years 10, mean_pair_corr 0.026, pairs 3321, eff_markets 27.496, acf1 0.480, years_x_eff 274.962, cap 312.471, n_eff 274.962
   power IR 0.15 / 0.30 / 0.50: 0.183 / 0.919 / 1.000
   sensitivity c=0.10: N_eff 91, power IR 0.15 / 0.30: 0.030 / 0.288
   sensitivity c=0.18: N_eff 53, power IR 0.15 / 0.30: 0.014 / 0.117
   return years 2016-2025; markets per year: 2016:91 2017:91 2018:91 2019:91 2020:86 2021:88 2022:88 2023:88 2024:88 2025:87
-- A2 annual data years only (data 2003 on, return years 2005 on)
   markets 92, rows 1843, years 21, mean_pair_corr 0.051, pairs 4091, eff_markets 16.202, acf1 0.503, years_x_eff 340.234, cap 609.014, n_eff 340.234
   power IR 0.15 / 0.30 / 0.50: 0.259 / 0.972 / 1.000
   sensitivity c=0.10: N_eff 191, power IR 0.15 / 0.30: 0.099 / 0.737
   sensitivity c=0.18: N_eff 111, power IR 0.15 / 0.30: 0.041 / 0.390
   return years 2005-2025; markets per year: 2005:81 2006:81 2007:83 2008:83 2009:85 2010:89 2011:89 2012:91 2013:91 2014:91 2015:90 2016:91 2017:91 2018:91 2019:91 2020:86 2021:88 2022:88 2023:88 2024:88 2025:87
   check: pooled acf1 of G (current, JKP markets): 0.579; mean pair corr of G: 0.039
```
