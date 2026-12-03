# Wide 46: W75 `rule-intensity` (bursts of final federal rules as a regulatory-risk premium on the US market)

Research run wide-46, 2026-12-03 (WIDER lane, from about 03:00 UTC). Branch `wide-46` (from
`main` ecd019d), PR #314 into `main`. Research only: fake money, keyless Federal Register API
data (38 KB in the local cache `wide-46/fedreg/2026-12-03/`, nothing raw in git), no change to
the gym, the daily runner or the live strategies.

Card [`cards/wide-46.md`](cards/wide-46.md) pushed before any number (d3c44e1). Code
`research/lib/wide46.py` and five offline tests `tests/test_wide46.py` pushed before the first
run (aeef2fd).

## Dry run (before the real run; no b or t)

- Counts 1995-01 .. 2026-11 (383 months, contiguous); significant-flag counts 1996-01 .. 2026-11.
- Dose 1996-03 .. 2026-11 (369, contiguous); **gate rows 249 (2004-10 .. 2025-06)**; all 40
  shifts defined.
- D: mean -0.017, SD 0.117 (gate rows -0.019, 0.109); **lag-1 acf 0.718** (below 0.8: the
  surrogates are shown only, not gating); |end - start| / SD 2.29, so the surrogate family is
  IAAFT (phase shown).
- rho_k on the gate rows: between -0.28 and +0.29 (largest k 83-85 -0.27/-0.28, k 93-97
  +0.21..+0.29; k 25-33 within +-0.07).
- **Era lines** (`gatenull6.regime_flag`, descriptive): cut 2009-01-01: dose +0.09 SD, outcome
  +0.77 SD, r_break +0.012, favours b > 0, **no flag** (dose shift below 0.25 SD; the outcome's
  shift is the 2008 crash in the early rows); cut 2017-01-01: dose -0.21 SD, outcome +0.16 SD,
  favours b < 0, **no flag**.
- Smoothing screen (monthly ln N): 1995-2009 acf1 -0.53, 2010-2025 -0.51: raw (a noisy count).
