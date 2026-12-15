# carbon-xc-1 step 1: output as printed

Lane `carbon-xc-1`, 2026-12-09 UTC. Card `research/cards/carbon-xc-1.md` (pushed 22579efd before
any number; amendment 8cd4ce7c, CoS ruling, pushed before this run). Produced by
`uv run python -I research/lib/p8audit.py research/lib/carbonxc1.py step1` on the 37 year-end
WDI Database Archives vintages cached under `<cache>/carbon-xc-1/2026-12-09/api/` (sha256
manifest `manifest.jsonl`, 39 lines). Statistics only: no raw value, and no return value
(the JKP file was read for coverage only: `location`, `date`, `freq`, `n_stocks`, `ret` present).

```
bar: 0.10/151 = 0.000662, z 3.211
== vintages (year-end): series present, economies with a value, data years
  1989: EN.ATM.CO2E.KT 0 (-); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 0 (-); TX.VAL.FUEL.ZS.UN 0 (-)
  1990: EN.ATM.CO2E.KT 0 (-); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 0 (-); TX.VAL.FUEL.ZS.UN 0 (-)
  1991: EN.ATM.CO2E.KT 0 (-); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 0 (-); TX.VAL.FUEL.ZS.UN 0 (-)
  1992: EN.ATM.CO2E.KT 0 (-); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 0 (-); TX.VAL.FUEL.ZS.UN 0 (-)
  1993: EN.ATM.CO2E.KT 0 (-); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 0 (-); TX.VAL.FUEL.ZS.UN 0 (-)
  1994: EN.ATM.CO2E.KT 0 (-); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 114 (1970-1993); TX.VAL.FUEL.ZS.UN 0 (-)
  1995: EN.ATM.CO2E.KT 0 (-); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 0 (-); TX.VAL.FUEL.ZS.UN 0 (-)
  1997: EN.ATM.CO2E.KT 203 (1970-1992); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 0 (-); TX.VAL.FUEL.ZS.UN 0 (-)
  1998: EN.ATM.CO2E.KT 193 (1960-1995); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 0 (-); TX.VAL.FUEL.ZS.UN 183 (1963-1996)
  1999: EN.ATM.CO2E.KT 210 (1960-1996); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 186 (1960-1997); TX.VAL.FUEL.ZS.UN 190 (1963-1997)
  2000: EN.ATM.CO2E.KT 208 (1960-1996); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 196 (1960-1998); TX.VAL.FUEL.ZS.UN 178 (1963-1998)
  2001: EN.ATM.CO2E.KT 211 (1960-1997); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 198 (1960-1999); TX.VAL.FUEL.ZS.UN 199 (1963-1999)
  2002: EN.ATM.CO2E.KT 212 (1960-1998); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 200 (1960-2000); TX.VAL.FUEL.ZS.UN 196 (1962-2000)
  2003: EN.ATM.CO2E.KT 213 (1960-1999); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 200 (1960-2001); TX.VAL.FUEL.ZS.UN 196 (1962-2001)
  2004: EN.ATM.CO2E.KT 209 (1960-2000); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 200 (1960-2002); TX.VAL.FUEL.ZS.UN 204 (1962-2002)
  2005: EN.ATM.CO2E.KT 213 (1960-2000); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 202 (1960-2004); TX.VAL.FUEL.ZS.UN 205 (1962-2003)
  2006: EN.ATM.CO2E.KT 213 (1960-2002); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 204 (1960-2005); TX.VAL.FUEL.ZS.UN 204 (1962-2004)
  2007: EN.ATM.CO2E.KT 214 (1960-2003); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 206 (1960-2006); TX.VAL.FUEL.ZS.UN 205 (1962-2005)
  2008: EN.ATM.CO2E.KT 213 (1960-2004); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 206 (1960-2007); TX.VAL.FUEL.ZS.UN 205 (1962-2006)
  2009: EN.ATM.CO2E.KT 210 (1960-2006); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 208 (1960-2008); TX.VAL.FUEL.ZS.UN 208 (1962-2007)
  2010: EN.ATM.CO2E.KT 224 (1960-2007); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 225 (1960-2009); TX.VAL.FUEL.ZS.UN 221 (1962-2009)
  2011: EN.ATM.CO2E.KT 225 (1960-2008); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 226 (1960-2010); TX.VAL.FUEL.ZS.UN 220 (1962-2010)
  2012: EN.ATM.CO2E.KT 228 (1960-2009); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 231 (1960-2011); TX.VAL.FUEL.ZS.UN 223 (1962-2011)
  2013: EN.ATM.CO2E.KT 229 (1960-2010); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 230 (1960-2012); TX.VAL.FUEL.ZS.UN 223 (1962-2012)
  2014: EN.ATM.CO2E.KT 231 (1960-2010); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 232 (1960-2013); TX.VAL.FUEL.ZS.UN 225 (1962-2013)
  2015: EN.ATM.CO2E.KT 232 (1960-2011); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 232 (1960-2014); TX.VAL.FUEL.ZS.UN 225 (1962-2014)
  2016: EN.ATM.CO2E.KT 251 (1960-2013); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 245 (1960-2015); TX.VAL.FUEL.ZS.UN 237 (1962-2015)
  2017: EN.ATM.CO2E.KT 252 (1960-2014); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 250 (1960-2016); TX.VAL.FUEL.ZS.UN 240 (1962-2016)
  2018: EN.ATM.CO2E.KT 252 (1960-2014); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 249 (1960-2017); TX.VAL.FUEL.ZS.UN 240 (1962-2017)
  2019: EN.ATM.CO2E.KT 252 (1960-2014); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 251 (1960-2018); TX.VAL.FUEL.ZS.UN 242 (1962-2018)
  2020: EN.ATM.CO2E.KT 253 (1960-2016); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 252 (1960-2019); TX.VAL.FUEL.ZS.UN 243 (1962-2019)
  2021: EN.ATM.CO2E.KT 250 (1960-2018); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 258 (1960-2020); TX.VAL.FUEL.ZS.UN 244 (1962-2020)
  2022: EN.ATM.CO2E.KT 239 (1990-2019); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 259 (1960-2021); TX.VAL.FUEL.ZS.UN 245 (1962-2021)
  2023: EN.ATM.CO2E.KT 239 (1990-2020); EN.GHG.CO2.MT.CE.AR5 0 (-); NY.GDP.MKTP.KD 259 (1960-2022); TX.VAL.FUEL.ZS.UN 244 (1962-2022)
  2024: EN.ATM.CO2E.KT 0 (-); EN.GHG.CO2.MT.CE.AR5 251 (1970-2022); NY.GDP.MKTP.KD 260 (1960-2023); TX.VAL.FUEL.ZS.UN 245 (1962-2023)
  2025: EN.ATM.CO2E.KT 0 (-); EN.GHG.CO2.MT.CE.AR5 251 (1970-2024); NY.GDP.MKTP.KD 261 (1960-2024); TX.VAL.FUEL.ZS.UN 244 (1962-2024)
  2026: EN.ATM.CO2E.KT 0 (-); EN.GHG.CO2.MT.CE.AR5 251 (1970-2024); NY.GDP.MKTP.KD 261 (1960-2025); TX.VAL.FUEL.ZS.UN 245 (1962-2025)
== publication lag V - t of the dose, by data year: median / min / n
  1980:19/19/198 1981:18/18/210 1982:17/17/212 1983:16/16/215 1984:15/15/215 1985:14/14/218 1986:13/13/219 1987:12/12/221 1988:11/11/225 1989:10/10/226 1990:9/9/229 1991:8/8/244 1992:7/7/245 1993:6/6/246 1994:5/5/247 1995:4/4/248 1996:3/3/250 1997:4/4/249 1998:4/4/251 1999:4/4/252 2000:4/4/252 2001:5/5/252 2002:4/4/252 2003:4/4/257 2004:4/4/256 2005:4/4/257 2006:4/3/257 2007:3/3/257 2008:3/3/259 2009:3/3/262 2010:3/3/261 2011:4/4/261 2012:4/4/258 2013:3/3/258 2014:3/3/253 2015:5/5/253 2016:4/4/252 2017:4/4/250 2018:3/3/250 2019:3/3/249 2020:3/3/249 2021:3/3/244 2022:2/2/244 2023:2/2/239 2024:1/1/238
JKP markets with a full year (12 months, n_stocks >= 10): 91
as-known rows (all): 4676; gate rows: 1446
  (overlapping) drops: t < 1985 12, R > 2024 485, R - t > 7 21, no JKP R or R-1 3121, no fuel control 806
  markets 88, return years 2000-2024 (22 distinct); rows per R: 2000:57 2001:1 2002:59 2003:63 2004:67 2005:73 2007:71 2008:71 2009:69 2010:72 2011:74 2012:77 2013:79 2014:77 2015:1 2016:78 2017:79 2018:79 2021:72 2022:74 2023:76 2024:77
  R - t: 4:747 5:699
  dose SD 0.0768 raw, 0.0677 winsorised; corr(dose, growth as known) -0.108; corr(dose, fuel share) 0.053
== N_eff and power (z 3.211; no credit for year effects)
-- gate rows (central)
   markets 88, rows 1446, years 22, mean_pair_corr 0.019, pairs 2832, eff_markets 33.557, acf1 -0.073, years_x_eff 738.263, cap 1446.000, n_eff 738.263
   power IR 0.15 / 0.30 / 0.50: 0.713 / 1.000 / 1.000
-- gate rows, R - t <= 4
   markets 86, rows 747, years 10, mean_pair_corr 0.064, pairs 1176, eff_markets 13.398, acf1 -0.058, years_x_eff 133.976, cap 747.000, n_eff 133.976
   power IR 0.15 / 0.30 / 0.50: 0.054 / 0.502 / 0.984
-- as-known rows without the JKP / fuel filters (t >= 1985, R <= 2024, R - t <= 7)
   markets 258, rows 4170, years 25, mean_pair_corr 0.014, pairs 21613, eff_markets 55.743, acf1 -0.078, years_x_eff 1393.581, cap 4170.000, n_eff 1393.581
   power IR 0.15 / 0.30 / 0.50: 0.976 / 1.000 / 1.000
-- gate rows, year-demeaned (upper bound, NOT credited)
   markets 88, rows 1446, years 22, mean_pair_corr -0.009, pairs 2832, eff_markets 88.000, acf1 -0.080, years_x_eff 1936.000, cap 1446.000, n_eff 1446.000
== W29 reference (not a condition after the lead's call), IR 0.30
   analytic_years 0.053, analytic_gp2_neff 0.028, r_at_ir 0.657, gp2_rule_b 0.313, gp2_t319 0.192
   bar (new mechanism): central power at IR 0.30 >= 0.70
```

## Step 1b (card amendment 2, c10a0243; code 80397ab9): simulated power of CX1's own DK t

Produced by `uv run python -I research/lib/p8audit.py research/lib/carbonxc1.py step1b`; synthetic outcomes only, no return or oil value read; one process, about 9 s.

```
step 1b: 1446 rows, 88 markets, 22 return years 2000-2024; z 3.211; DK lags 2; 2000 draws per cell
noise | IR | P(b>0, t>=z) | P(t>=2) | P(|t|>=1.96) | mean t | SD t | mean t/sqrt(years)
central | 0.00 | 0.0110 | 0.0530 | 0.1070 | 0.017 | 1.267 | 0.004
central | 0.15 | 0.9645 | 0.9990 | 0.9990 | 6.146 | 1.952 | 1.310
central | 0.30 | 1.0000 | 1.0000 | 1.0000 | 12.434 | 3.310 | 2.651
iid | 0.00 | 0.0090 | 0.0425 | 0.0915 | 0.022 | 1.200 | 0.005
iid | 0.15 | 0.9695 | 0.9995 | 1.0000 | 5.978 | 1.809 | 1.275
iid | 0.30 | 1.0000 | 1.0000 | 1.0000 | 12.080 | 3.088 | 2.575
guard: the central row at IR 0.30, P(b>0, t>=z) >= 0.70 (card amendment 2)
```

Seeds per cell (erratum 2026-12-09, review of #557): the code seeds each cell with base seed +
round(100 x IR): central 129001 (IR 0), 129016 (IR 0.15), 129031 (IR 0.30, the guard cell);
i.i.d. 129002 (IR 0), 129017 (IR 0.15), 129032 (IR 0.30). Reviewer's check, central noise, yearly
portfolio IR 0.30, 2,000 draws, seed 777001: P(b > 0, t >= 3.211) 0.088, mean t 1.45, P(t >= 2)
0.31; null size at 3.211 0.006 on seed 777002 (0.011 above), Monte Carlo error about +-0.2 points.
