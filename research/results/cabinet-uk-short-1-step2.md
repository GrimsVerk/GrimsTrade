# cabinet-uk-short-1 step 2: gate W133 (W41 re-test, design A1)

Card `research/cards/cabinet-uk-short-1.md` (4c0d0579) with amendment A (008c848a; the placebo rank decides). Code `research/lib/cabinetukshort1step2.py`, run once under `p8audit.py`. Statistics only (no series or levels of the Bank of England workbook are published).

- R1 guard from step 1 (both probes and the rank run, 16 figures): lowest 73.5%, every seed >= 70%: yes; twice the earlier best 21.0%: held; own critical value 3.608.
- sha256: dose manifest ok, manifest entries 19 ok, BoE workbook ok.
- check_sources(): 16 pages, 62 appointments, 54 elections: ok.
- Kept rows: **2589** of 2592; held (P = 1) rows 42; lost: 1798-02, 1798-03, 1798-04.

## The gate

- OLS y(t) = a + b P(t) + g1 c1(t) + g12 c12(t): b +0.437 (% a month in a held month), **t +2.197** (Frisch-Waugh, dk_bt, Newey-West Bartlett 12 lags, no small-sample factor); predicted b > 0.
- Critical value c = max(z 3.209 at 0.10 / 150, own simulated 3.608, real-null bootstrap 3.351) = **3.608** (binding: own).
- Placebo rank (deciding): **2 of 41** among the 40 earlier-dose calendars D(t-2-k), k = 25, 27, ..., 103 (1 above the true t; calendar t median +0.351, min -1.818, max +3.003; 40 finite; rows 2544 .. 2589).
- Real-null bootstrap: 100,000 resamples (100,000 finite t), t* median -0.013, SD 1.037, 5% / 95% -1.700 / +1.690.
- Conditions: t >= c no; rank <= 2 of 41 yes.

**Verdict: Fail: W41 stays dead.** Gate W133 counts +1 in N.

## Shown, never deciding

- 40 random-month surrogates (seed 2721): rank 2 of 41 (surrogate t median -0.029, min -2.110, max +2.576).
- t without controls: +2.439; t with Newey-West 3 lags: +2.170.

| Rows shown | Rows | Held rows | b | t (12 lags) |
|---|---:|---:|---:|---:|
| from 1825-04 (stale years out) | 1341 | 21 | +0.439 | +1.483 |
| strict leg (to 1917-12; 1960-01 .. 1975-01) | 2542 | 42 | +0.490 | +2.438 |
| Neal's years alone (to 1811-02) | 1079 | 20 | +0.632 | +2.729 |
| no skip (P(t) = D(t-1)) | 2589 | 42 | +0.378 | +1.639 |
