# survey-mfg-1 card: do factory managers' six-months-ahead expectations (Philadelphia Fed Manufacturing Business Outlook Survey, unadjusted, never revised) forecast the US market's next-month excess return? Gate `survey-mfg`, fixed here

Lane `survey-mfg-1` (desktop lead 2, 2026-12-08 evening; inputs-wide-1's find 2, PR on
`inputs-wide-1`). Written 2026-12-08 (UTC), **before any dose value was printed and before any
dose-outcome number was computed**. Gate id: **not given in the brief**; the record calls the
gate `survey-mfg` until the lead assigns a W number. No replication leg is carded here (the
survey is US only; see Follow-ups).

## What was read before this card (coverage only; no values)

- **Manufacturing Business Outlook Survey, all-series file** (Federal Reserve Bank of
  Philadelphia), `bos_history.csv`, cached by inputs-wide-1 at
  `<cache root>/inputs-wide-1/2026-12-08/philly-mbos/` (581,297 bytes, sha256 `3bdc12e5...7305`
  in that lane's `manifest.jsonl`; not re-fetched). Coverage printed (labels, counts; no value):
  703 monthly rows, `DATE` as `Mon-YY` from May-68 to Nov-26, 168 series; the columns used below
  (`gafdfna`, `gafdfsa`, `gacdfna`, `cefdfna`, `gafina`, `gafdna`) have no blank or non-numeric
  cell. Naming read from the header: `ga` general activity, `ce` capital expenditures; `c`
  current, `f` future (six months ahead); `i` / `n` / `d` the shares answering increase / no
  change / decrease, `df` the diffusion index (increase minus decrease); `na` not seasonally
  adjusted, `sa` adjusted.
- **Terms** (as inputs-wide-1 and money-growth-1 quote them, same host): "The content provided on
  this website may be used for informational, educational, and research purposes only"; no
  clause on scripts; robots.txt read by inputs-wide-1 (`/api/`, error and search pages only).
  The file is never committed; no row is printed into a record.
- **Revisions** (inputs-wide-1, find 2): the unadjusted answers (respondents' shares) are never
  revised; the adjusted series are re-estimated each January.
- **French factors** monthly and daily (`snaps.FRENCH_PIN`), as W111. No Yahoo file and no
  request to any Yahoo host. No P8 file. No network.
- Records read: `inputs-wide-1.md` (find 2), `wide-62.md` (W103, W104 and the screened survey
  set S1-S11), `news-uncertainty-1.md` and its card (the design copied here), `info-1.md`,
  `survey-6.md` and the other `survey-*` records (literature lanes; no business-survey dose
  tested), `ideas.md` rows of W36, W101, W104, `gate-null.md` (procedure, shift-wave-1,
  recount-1 and R111 counts), `protocol.md`, DECISIONS 2026-12-08 (rule (b), F1 waiver).

**Seen before (the honest list).**
- **W104 `anxious-index`** (wide-62): the SPF forecasters' probability of a fall in real output,
  read as Campbell and Diebold's counter-cyclical premium, before Mkt-RF of m+2: t +0.20 (the
  wrong side), ranks 29/41 shifted and 19/41 IAAFT; counted under W36's mechanism. wide-62 wrote
  "the professional-survey direction looks spent for next-month equity timing" and did not
  recommend S4 (Livingston expected growth). **This gate is the same channel on a different
  survey**: firms rather than professional forecasters, monthly rather than quarterly, known on
  its release day rather than a month or more later, from 1968. The prior is low because of
  W104.
- **W36 `grid-load-premium`** (output-gap meter, counter-cyclical premium): kill-only pass,
  killed by R36. **W101 `invest-rate`** (Lamont 2000's investment channel): dead.
- `consumer-sentiment` (wide-20 P10): filtered on F1 and F2; strategy `gap` dead. Consumer
  sentiment is a household survey; this one is firms.
- No gate, try or record in `research/` reads the Philadelphia Fed factory survey (grep for
  `bos_history`, `MBOS`, `Business Outlook`, `manufactur`: inputs-wide-1 only).

## Literature and the predicted sign

- **Campbell and Diebold (2009)**, "Stock Returns and Expected Business Conditions: Half a
  Century of Direct Evidence", *Journal of Business and Economic Statistics* 27(2), 266-278
  (NBER WP 11736, 2005): Livingston survey expected business conditions predict CRSP
  value-weighted excess returns over **1952:1-2003:2** "in a statistically and economically
  significant counter-cyclical fashion: depressed expected business conditions are associated
  with high expected excess returns" (abstract, via the NBER page and a web search on
  2026-12-08; full text not read). Their dose is the **level** of expected growth.
- Theory of the sign: expected returns are high in bad times (Fama and French 1989; Campbell and
  Cochrane 1999) `[memory]`; firms' optimism overshoots (Lamont 2000, investment plans predict
  low returns; Greenwood and Shleifer 2014; Bordalo, Gennaioli, La Porta and Shleifer 2024 on
  over-reacting expectations) `[memory]`.
- Against: W104 (the same reading on SPF, wrong side); W101 (Lamont's channel, dead); the survey
  is regional (the Third District's manufacturers), so it is a noisy meter of the US cycle; one
  web search (2026-12-08) found no published test of this survey's expectations against stock
  returns, so there is no in-sample claim to replicate, only Campbell-Diebold's on another
  survey.
- **Predicted sign fixed: b < 0** (managers' six-months-ahead general-activity diffusion index
  higher than its own same-month norm of the past five years, lower US excess return in the
  month after it is released).
- Out of the published sample: the whole series is a new survey for this claim; the rows after
  Campbell-Diebold's sample (survey months from 2003-03) are shown as a cell, not gated (power:
  about 22 years of a persistent dose).

## Channel and filters (F1 as for information-class lanes; F2 kept)

The lead's F1 waiver (DECISIONS 2026-12-08) covers information-class lanes from inputs-map-1;
this lane comes from inputs-wide-1, its data sequel, so the card states the channel as the
waiver asks; the lead confirms or not. Channels: (1) **a time-varying risk premium** (primary:
the predicted sign); (2) slow diffusion of a regional survey few investors read as a premium
signal (Hong and Stein 1999 `[memory]`); (3) limits to arbitrage in timing the whole market on a
noisy monthly number (Shleifer and Vishny 1997 `[memory]`).

**F2 (not waived): passes with controls.** Managers read the news and the stock market; their
optimism follows the market's recent path. The controls c12, c1 and rv (the market's own
12-month and 1-month excess return and realised variance up to the end of the release month)
take that part out, as in W103/W104/W111.

## Release date, as-known date and timing

- The Philadelphia Fed's FAQ: results are "usually" published at 8:30 a.m. ET on the **third
  Thursday of each month**, barring holidays (read through a web search on 2026-12-08; the
  survey's own page says it began in May 1968). Answers are collected in the first half of the
  survey month `[memory]`; the survey month's file row holds that month's answers.
- **Per era:** the third-Thursday schedule is documented for the current era (FAQ; a 2014
  example in a secondary source); a book excerpt gives a noon release time for an earlier era.
  **No source found gives the publication dates before about 2000.** So the card does two
  things: (i) the gate uses the survey month's own release (third Thursday of month M) as the
  as-known date, so the outcome is month M+1; (ii) a shown cell moves the outcome one month
  later (M+2), which is safe under any publication delay up to a month. Why (i) is not a leak
  in any era: the answers are collected inside month M, before month M+1's returns exist; a late
  publication would only overstate how tradable the dose was in the first days of M+1, it cannot
  carry M+1's outcome into the dose.
- In wide-28's row frame (row m enters at the end of m+1, y = Mkt-RF of m+2): **row m reads the
  survey of month M = m+1** (released on M's third Thursday, inside m+1); c1 = Mkt-RF of m+1 =
  the release month; c12 = m-10 .. m+1; rv over m-1 .. m+1.

## Gate `survey-mfg` (frozen)

- **Series.** G(M) = `gafdfna`: general activity, **future** (six months ahead), **diffusion
  index, not seasonally adjusted** (never revised). One series, picked here.
- **Dose.** **D(M) = G(M) minus the mean of G(M-12), G(M-24), ..., G(M-60)** (the same calendar
  month in each of the five previous years; all five needed). Why: Campbell and Diebold read the
  **level** of expected conditions; the unadjusted index carries a seasonal pattern, and the
  only seasonal correction that uses no later data and no revised factor is a same-month norm
  from the past; five years is about one business cycle and matches W111's 60-month norm, and it
  also removes slow drift in the panel's average optimism. Defined from survey month 1973-05.
  Row dose: X(m) = D(m+1).
- **Outcome and controls** (wide-28's monthly design, as W103/W104/W111): y(m) = French Mkt-RF
  (%) of month m+2 (h = 1). Controls c12, c1, rv; constant. NW t, 2 lags.
- **Rows.** m from **1973-04** (survey 1973-05) to **2025-08** (survey 2025-09, outcome 2025-10;
  French data read to 2025-10; train only). About 629 rows. Seed **7311**.
- **Placebos** (gate-null steps 1-5). (1) Earlier-dose calendars X(m - k), **k = 25, 27, ...,
  103 months (40, odd)**, controls at m; only earlier doses, because managers' answers respond to
  the market (step 1: no backward shift for a dose prices can move; the lesson note of
  2026-12-08). (2) 40 surrogates (`gatenull2.surrogate_doses`) of X on its full monthly series,
  IAAFT if |end - start| / SD > 1, else phase; **gating if the dry run's lag-1 acf of X >= 0.8**;
  the other family shown.
- **Pass (all; SQ-both).** b < 0; NW t <= -2; rank of t <= 2 of 41 earlier-dose calendars (most
  negative = 1); rank <= 2 of 41 surrogates when gating. **Kill-only**: the smallest rank p
  (1/41 = 0.024) is far above the family bar 0.10 / 141 = 0.00071 and the register's pick bar (N
  1,448, N_eff 656, z 4.78); a pass says "not dead yet", nothing changes in any book. Single
  series: #284's S-null kill does not apply.
- **Rule (b) (regime-step kill, DECISIONS 2026-12-08).** The gate's outcome is **one month**, so
  it is **out of (b)'s scope** ("gates with a 1-month outcome stay on the status-quo rule
  (SQ-both)"); the verdict is SQ-both above. The dry run still prints
  `gatenull6.regime_step_check(X, y, rows, -1, "monthly", 1)` (scope, Delta_x, Delta_y, the
  least-squares break date, STEP, FLAG) and #272's regime line, descriptive. The 12-month shown
  cell (below), which is in the sized class if its dose acf1 >= 0.9, prints the same check with
  `horizon=12` and the cell's NW t standing for SQ-both: descriptive, it cannot touch the verdict.
- **Kill-only verdict rule.** FAIL (any condition missed) kills the idea for this survey and this
  channel; PASS (kill-only) needs a replication carded before any number (an outside-US business
  survey: the EC industry survey, inputs-wide-1 find 3) before anything else.
- **Dry run** (printed and pushed before the real run): coverage of G, X's SD, acf1, end gap,
  family and gating, rows with all 40 shifted doses defined, rho_k for every k, corr(X, c12),
  corr(X, rv), corr(X, c1); regime lines (cut 2009-01-01 with the pre-window line; mid-sample cut
  1999-07-01 shown); `regime_step_check` (h 1 and h 12); smoothing screen.

## Shown cells (not gating; fixed here)

1. Horizon 12 months (Mkt-RF of m+2 .. m+13), NW 12, with the rule (b) line as above.
2. No controls.
3. Rows by era: survey months 1973-05 .. 2003-02 (inside Campbell-Diebold's sample years, a
   different survey) and 2003-03 .. 2025-09 (after their sample).
4. Outcome one month later: survey M before Mkt-RF of M+2 (row m reads D(m); safe under any
   publication delay up to a month).
5. 12-month change G(M) - G(M-12) (inputs-wide-1's sketch) as the dose.
6. The raw unadjusted level G(M) as the dose (no seasonal correction).
7. The adjusted level `gafdfsa` (re-estimated each January: the seasonal factors use later data,
   a mild look-ahead).
8. Future capital expenditures `cefdfna`, same transform (Lamont 2000's investment-plans
   channel; W101 dead).
9. Current general activity `gacdfna`, same transform (not an expectation: a contrast).
10. Without survey months 2008-09 .. 2009-06; without 2020-03 .. 2021-12.

## Tries

The gate is one row in `research/tries.md` (kind `note`, as W103-W111; eleven cells, no vertical
bar inside a cell). The dry run is not a try. Shown cells are reported in the gate row and the
results file.

## Guesses (before any number)

- acf1 of X about 0.80-0.90 (a diffusion index minus a slow same-month norm); end gap below 1,
  so phase surrogates; gating likely.
- t between -1.5 and +1; P(pass) 4%.

## Counting (proposal; the lead decides)

- **Proposed: under W36's mechanism** (the counter-cyclical / output-gap premium; W104, the SPF
  reading of the same Campbell-Diebold channel, was counted there): +1 gate, no mechanism.
- Count carried in (`gate-null.md` on `main` e1ba0e5, after R111): **141 mechanisms, 30 tested by
  a strategy, none passed; 112 gates, seven kill-only passes (W32, W36, W45, W53, W73, W99,
  W111), all seven killed by their replications; bar 0.10 / 141 = 0.00071.**
- Do not redo after the fact: no other survey series, transforms, norms, windows, lags or
  horizons once a gate number is seen; shown cells are shown, not gates.

## Follow-ups (not part of this test)

- A replication outside the US would use the EC industry survey's production expectations
  (inputs-wide-1 find 3; CC BY 4.0), carded before any number, only after a kill-only pass here.
- The other regional Fed factory surveys (New York from 2001, Richmond, Kansas City, Dallas) are
  shorter and overlap the same US cycle: not independent.
