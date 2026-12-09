# Card policy-rate-xc-1: do a country's stock returns fall after its central bank has been hiking? 57 markets, BIS policy rates, 1996-2025

Lane `policy-rate-xc-1`, 2026-12-09 UTC, branch `policy-rate-xc-1` (from `main` 85dd8759, #513).
Written and pushed **before any statistic of this test was computed or read**: no return, no
dose-outcome number, no control value. Read before this card: BIS robots.txt and terms, the BIS
file's header and per-area monthly coverage (first and last month, count), the JKP file's
location list, first months and last month (coverage, no return value), and the dose-only power
figures below (`research/lib/policyratexc1_step1.py`, output in
`research/results/policy-rate-xc-1-step1.md`). Gate label **PRX1** (gate id: "W-new (lead
assigns)"). Source: `research/ideas-triage-3.md` rank 4 (`policy-rate-xc`) and its "needs a
fetch" note (the full BIS set).

## Step 1

### (a) Host and terms: open

- `data.bis.org/robots.txt` (fetched 2026-12-09, real file, `text/plain`, 496 bytes, sha256
  db683336...): `User-agent: *` `Allow: /`; only query-parameter paths disallowed
  (`/*filter=`, `/*rows=`, ...); no AI agent named. Not Tier 1, not Tier 2. `/static/bulk/` is
  allowed. `www.bis.org/robots.txt` (2,486 bytes, sha256 1b8d27c8...): generic Drupal paths
  only, no AI agent named.
- Terms, `data.bis.org/help/legal` ("Terms of permitted use of BIS statistics"), quoted: "The
  use of the statistics is unrestricted, provided that: if the statistics are reproduced, the
  BIS must be cited in your publication or product as the source of the statistics; ... your use
  of the statistics must not be potentially misleading, for example by implying endorsement or
  affiliation with the BIS ...; nothing in these statistics shall be construed as containing any
  investment recommendation or advice. No other use is permissible." The site terms
  (`www.bis.org/about/terms-conditions`): "Users may download, display, print out, photocopy or
  redistribute any BIS Material for non-commercial purposes."
- Source test: free, no account, terms allow our non-commercial research that publishes derived
  numbers and republishes no data. **Open.** Cite BIS. Copies of both robots files and both
  terms pages are saved under `<cache>/policy-rate-xc-1/2026-12-09/` with a sha256 manifest.

### (b) Fetch

One request: `https://data.bis.org/static/bulk/WS_CBPOL_csv_flat.zip` (4,151,763 bytes, sha256
780aa015...), generic User-Agent, no contact address
(`research/lib/policyratexc1_fetch.py`). Never committed. It holds one monthly end-of-period
policy-rate series for 49 areas (and daily series), monthly spans from 1945-1946 (GB, CH, SE, DK,
IN, JP, euro members to 1998) to the 1990s-2000s for most emerging markets, last month 2025-06 ..
2026-11.

### (c) Power guard (DECISIONS 2026-12-09): passes, on the design with month effects

Method: triage-2/3 and trilemma-shock-xc-1's analytic one, P = Phi(IR x sqrt(N_eff) / 1.08 - z),
z = 3.205 (0.10 / 148 mechanisms). N_eff = years x effective markets, capped by the dose's own
independent observations sum_i T_i (1 - rho_i) / (1 + rho_i). Effective markets measured on the
doses alone (no return read). Dose months 1996-01 .. 2025-09 (29.8 years), 57 markets, 17,988
country-months with a dose (about 50 a month).

| Effective markets, measured how | Effective markets | N_eff | P at IR 0.15 | **IR 0.30** | IR 0.50 |
|---|---:|---:|---:|---:|---:|
| raw hike flag, M / (1 + (M - 1) x mean pairwise corr 0.359) | 2.69 | 80 | 0.025 | 0.236 | 0.826 |
| raw hike flag, participation ratio of the dose correlation matrix | 4.71 | 140 | 0.059 | 0.533 | 0.988 |
| **month-demeaned hike flag (the design: month effects), participation ratio** | **6.64** | **197** | **0.105** | **0.758** | **1.000** |
| month-demeaned hike flag, mean-corr formula (corr 0.021; unstable near 0) | 24.8 | 739 | 0.716 | 1.000 | 1.000 |

Earlier tests of `fed-hiking`'s mechanism (a strategy-tested mechanism; no W gate sits under it),
same method, US Fed dose (the BIS US monthly rate with the card's rule as a proxy of H.15 daily),
one market each:

| Earlier test (`tries.md`, macro-1 and deep-1) | Years | Dose acf1 | N_eff | P at IR 0.30 |
|---|---:|---:|---:|---:|
| `hike-and` / `hike-alone`, train 1994-2025 | 31.8 | 0.915 | 17 | 0.020 |
| `hike-and@GSPC` 1962-1993 | 31.1 | 0.684 | 31 | 0.049 |
| deep-1 `hike-and@idx` 1962-2025 | 63.8 | 0.795 | 64 | **0.162** |
| `hike-and@N225` 1966-2025 | 59.8 | 0.815 | 60 | 0.145 |
| `hike-and@FTSE` 1985-2025 | 40.8 | 0.888 | 29 | 0.044 |
| `hike-and@GDAXI` 1988-2025 | 36.9 | 0.916 | 19 | 0.024 |
| `hike-and@etf` 2001-2025 | 24.5 | 0.919 | 12 | 0.013 |
| `hike-and@coin` 2017-2025 | 8.2 | 0.881 | 6 | 0.006 |

- **Guard: 0.758 >= 0.70 and 0.758 >= 2 x 0.162 = 0.32. Passes** on the design this card fixes
  (country and month effects, as the brief set them before any figure was computed). With month
  effects the regression sees only the month-demeaned dose, so its effective markets are
  measured on that dose; of the two measures the more conservative one (participation ratio) is
  the guard figure.
- **Stated plainly: without month effects the guard fails** (0.24 or 0.53 at IR 0.30). Rate
  cycles move together across countries (mean pairwise correlation of the raw flag 0.36), so
  adding markets alone does not buy power: the raw-dose N_eff saturates near 1/0.36 = 2.8
  effective markets. Triage-3's expected "0.36 -> 0.75" from the wider set holds only because the
  month effects remove the common cycle. The price: this gate tests the **country-relative**
  claim (a central bank hiking more than the others in the same month predicts a lower return of
  its market than of the others), not the common world cycle where the US evidence of
  `fed-hiking` lives. The IR of the relative effect may be smaller than the time-series IR.
- If the lead maps the test under W106's mechanism instead (triage-3's alternative), the guard
  fails: R106 has 0.89 at IR 0.30 (trilemma-shock-xc-1), and 2 x 0.89 is impossible.

## The claim and its sign

- **Claim (fed-hiking, adapted):** while a country's central bank has been raising its policy
  rate, that country's stock market earns lower dollar returns next month than the other markets
  in the same month (month effects) and than its own average (country effects).
- **Predicted sign: b < 0** on the hike flag, as `fed-hiking` (hostile while the Fed hikes).
  Sources: Jensen, Mercer and Johnson (1996, JFE 40(2), "Business conditions, monetary policy,
  and expected security returns"): US expected returns are higher in expansive (last move a
  discount-rate cut) than in restrictive monetary environments `[memory]`; Conover, Jensen and
  Johnson (1999, JBF 23(9), "Monetary environments and international stock returns"): the same
  in 16 countries 1956-1995, with local and US environments both mattering `[memory]`. Not
  re-read in full text in this lane.
- **Prior: low.** `fed-hiking` helped on the S&P 500 1962-1993 (+0.27 Sharpe, p 0.06) and not
  since 1994; this panel starts in 1996. Guess before any number: P(kill-only pass) about 10%.

## Data

- **Dose:** BIS central-bank policy rates (WS_CBPOL), monthly, end of period, the file above.
  The rate at the end of month m is public on the decision day, so it is known at the end of m.
  Policy rates are not revised.
- **Outcome:** Jensen-Kelly-Pedersen country market returns (`snaps.DW3_JKP_PIN`,
  `all_countries_mkt_monthly_vw_cap.zip`, value-weighted, capped, USD, `ret` x 100 = % a month,
  an excess return over the US bill as r111-1 checked); the daily file for the volatility
  control. Cached by data-wide-3; CC BY-NC 4.0 (cite Jensen, Kelly and Pedersen, JF 2023);
  statistics only, no rows printed or committed. Ken French's country files are not used (21
  markets; JKP covers the 57).
- No Yahoo, no P0-P19 file, no P8-origin file, no ECB data API.

## PRX1 design

- **Markets (rule fixed before any return):** every JKP location with a BIS policy rate: its own
  BIS series, and for euro members the euro-area series (XM) from the month they joined (AT, BE,
  DE, ES, FI, FR, IE, IT, LU, NL, PT 1999-01; GR 2001-01; SI 2007-01; CY, MT 2008-01; SK
  2009-01; EE 2011-01; LV 2014-01; LT 2015-01; HR 2023-01), their own BIS series before where BIS
  has one. 57 markets.
- **Dose H(i, m) = 1** if the policy rate at the end of m is more than 0.25 points above its
  value at the end of m - 6, else 0 (fed-hiking's "more than 0.25 points above its level 182
  days earlier", on month ends).
- **Outcome y(i, m)** = JKP `ret` x 100 of month m + 1 (% a month).
- **Controls (own market, known at the end of m):** c12 = sum of monthly returns m-11 .. m; c1 =
  return of m; rv = ln of the sum of squared daily returns over months m-2 .. m; lvl = ln(1 +
  policy rate at m / 100) (separates "hiking" from "high rates", the currency-carry part of a
  dollar return).
- **Fixed effects:** country and month (alternating projections, `partisanxc1.fit`). Month
  effects absorb the US bill, the dollar and the world market.
- **Gate rows:** dose months 1996-01 .. 2025-09 (after the papers' samples; outcome month <=
  2025-10, inside train), every variable present, and JKP `n_stocks` >= 10 in the outcome month
  (a coverage rule for thin markets).
- **Fit:** pooled OLS, Driscoll-Kraay t by month, 12 Bartlett lags. b in % a month for a hiking
  month against a non-hiking month.
- **Joint cross-country null (#284, shared phases):** 1,000 surrogates of H from
  `paneldksize1.shared_phase` (one random phase per frequency common to all markets, rank-remapped
  to each market's own values, so the flag stays 0/1), on the grid of gate months x markets masked
  to the gate rows, `demeaned=False`, seed **1209**; each draw refitted exactly like the true
  dose.
- **Earlier-dose calendars:** H(i, m - s), s = 25, 27, ..., 103 (40), controls at m, on the gate
  rows (rows where the shifted dose does not exist drop from that calendar only; counts printed).
- **Rule (b): out of scope** (a panel with a 1-month outcome; DECISIONS 2026-12-08 sizes it for
  single series with 3- or 12-month outcomes; the month effects remove any common 2009 step).

## Pass (all; kill-only)

1. b < 0;
2. DK t <= -2;
3. rank of t <= 2 of 41 among the earlier-dose calendars (most negative = 1);
4. #284: t below the shared-phase null's 5% quantile and |t| above its 95% |t| quantile.

**PRX1 pass:** "kill-only pass: markets earned less in the month after their central bank had
been hiking, 57 markets 1996-2025, net of month and country effects, past returns, volatility
and the rate level"; no pick (smallest attainable p 1/41 and 1/1,001, both far above 0.10 / 148
= 0.00068). A pass gets a replication card on untouched data before anything else (candidates:
the pre-1996 BIS years 1946-1995 against an annual long-run panel; the papers saw those years, so
the lead decides whether that counts as untouched). **PRX1 fail (any condition missed):** dead;
no re-run on another threshold, horizon, country set, controls or dose form.

## Shown cells (fixed here; never gating)

1. No controls (both fixed effects kept).
2. Without the rate-level control.
3. Country effects only, no month effects (the time-series reading closest to fed-hiking; its
   DK t is the weak one, N_eff about 80).
4. Three-state dose (+1 hiking, -1 cutting by more than 0.25 over six months, 0 otherwise).
5. Jensen-Mercer-Johnson's dose: 1 if the last change of the policy rate was a cut (predicted b >
   0).
6. Developed (the 21 French-file countries, Malaysia included, plus the US, Portugal, Luxembourg) and emerging (the
   rest) separately.
7. Dose months 1986-01 .. 1995-12 (partly the papers' years; seen).
8. Without rows whose policy rate exceeds 20%.
9. Euro members other than Germany dropped (one euro-area dose).
10. Each market alone (NW t, 12 lags, constant, no controls), the count with b < 0.
11. DK lags 2 and 24.

## Effective N (dose only, before any return)

About 197 effective market-years on the month-demeaned dose (participation ratio 6.64 of 57),
the cap from dose persistence 1,858 (median monthly acf1 of the demeaned flag 0.84). Without
month effects about 80-140. 17,988 country-months overstate it about a hundredfold.

## Limits named in advance

- Dollar returns: currency moves add noise; a hiking country's currency may appreciate (carry),
  which works against b < 0; the rate-level control takes part of that out.
- The rule uses month-end rates; a hike late in a month and one early in the next month are
  timed by the month end, never earlier than public.
- Emerging-market rates include high-inflation episodes where hikes follow inflation (shown
  cell 8).
- The country-relative claim is narrower than the papers' time-series claim (above).
- Published signs `[memory]`, not re-read in full.

## Counting

**+1 gate under `fed-hiking`'s mechanism** (lead's mapping in the brief; a strategy-tested,
dead mechanism, so the re-test rule applies), whatever it finds; a pass is kill-only and needs
its own replication. No new mechanism. One gate row "W-new (lead assigns)" in
`research/gate-null.md`, no count section. Counts as carried in: 148 mechanisms, 128 gates, bar
0.10 / 148 = 0.00068.

## Re-read note (power-scale-recompute-1, 2026-12-09; added after the run, post hoc)

The power guard above (0.759) is on the per-row scale. On the pooled per-period scale (CoS
ruling 2026-12-09): 0.058 at IR 0.30 (analytic, 29.75 years, z 3.209). W126's result and count
stand. `research/power-scale-recompute-1.md`.
