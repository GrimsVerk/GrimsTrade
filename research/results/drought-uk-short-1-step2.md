# drought-uk-short-1 step 2: gate W132 (W32 re-test, design B1)

Card `research/cards/drought-uk-short-1.md` (dd1ef194) with amendment A (750c5f6f). Code `research/lib/droughtukshort1step2.py`, run once under `p8audit.py`. Statistics only (no series or levels of the Bank of England workbook are published).

- R1 guard from step 1: binding 80.0%, every seed >= 70% in both runs: yes; twice the earlier best 1.2%: held.
- sha256: HadEWP ok, BoE workbook ok.
- Kept rows: **2336** of 2336 (outcome months 1767-05 .. 1961-12); lost: none.

## The gate

- OLS y_out(t) = a + b P(t): b -0.0081 (y_out units per SD of one month's rain), **t -0.353** (dk_bt, Newey-West Bartlett 12 lags, no small-sample factor); predicted b < 0.
- Critical value c = max(z 3.209 at 0.10 / 150, own simulated 3.311, real-null bootstrap 3.211) = **3.311** (binding: own).
- Real-null bootstrap: 100,000 resamples (100,000 finite t), t* median -0.008, SD 1.008, 5% / 95% -1.653 / +1.654.

**Verdict: Fail: W32 stays dead.** Gate W132 counts +1 in N.

## Shown, never deciding

- t with Newey-West 3 lags (W32's lags): -0.357.

| Span | Rows | b | t (12 lags) |
|---|---:|---:|---:|
| to 1846-06 | 950 | -0.0125 | -0.359 |
| 1846-07 on | 1386 | -0.0049 | -0.160 |
| whole span 1767-05 .. 2015-06 | 2978 | -0.0021 | -0.101 |
