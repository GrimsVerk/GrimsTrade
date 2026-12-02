# Wide 42: W69 `debt-breadth` (share of countries with public debt high against their own past as a world bond-minus-bill dose)

Research run wide-42, 2026-12-02 (WIDER lane, from about 22:30 UTC). Branch `wide-42` (from
`main` 001b934 plus `wide-41` for `research/lib/wide41.py`), PR #300 into `main`. Research only:
fake money, cached keyless data (JST R6, new downloads 0 bytes), no change to the gym, the daily
runner or the live strategies.

Card [`cards/wide-42.md`](cards/wide-42.md) pushed before any value of the dose or the outcome
(9c0abd6); code `research/lib/wide42.py` and ten offline tests `tests/test_wide42.py` pushed
before the first run (0e0169d).

## Step 1. Dry run (2026-12-02 22:35 UTC; counts, screen, acf, echoes, regime lines; no b or t)

- 46 gate rows: dose years 1880-1909 (30) and 1919-1934 (16). 9-16 countries with a flag per
  gate year. Bridged years used: 0.
- B on 1880-1934: mean 0.516, SD 0.180, **lag-1 acf 0.89 (>= 0.8): by the acf rule the IAAFT
  family gates together with the outcome-forward shifted calendars.** |end - start| / SD 1.08;
  mean on pre-war rows 0.503, interwar 0.673. Shifted placebos keep 35-44 rows (the true fit 46).
- Echo rho_k = corr(B(t), B(t+k)): +0.69 to +0.77 for k 3-10, falling to about 0 at k 15-17 and
  -0.5 to -0.68 for k 24-42. The small-k placebos partly repeat the real pairing (a persistent
  dose); that makes a high rank harder, not easier (kill-only: conservative). Written down before
  the real run.
- Smoothing screen (unbridged `debtgdp`): `smoothed` before 1950 in ESP (1871-1913), GBR, JPN,
  NOR, USA (1914-1949); shown cell 9 drops these five. Many post-1950 series are smoothed or
  stale (DEU `stale` in three periods: annual debt ratios with repeated values). Table in
  [`results/debt-breadth.md`](results/debt-breadth.md).
- Regime line (`gatenull6.dry_run_line`, cut 2009): **n/a** (no gate row after 1938).
- **Warning (descriptive, cut 1914, 12 rows a side): FLAG (easy side).** B is 1.11 SD higher
  after 1914 and the outcome 1.27 SD higher, so the pre-war / interwar level shift alone favours
  the predicted sign b > 0 (the card expected the step). Written down before the real run: a
  positive gate t must be read against shown cells 5 (rolling 30-year past), 7a and 7b (each era
  alone), and the IAAFT family (which gates here) is the null for a slow wave lining up with a
  slow outcome.
