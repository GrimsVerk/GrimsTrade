# maturity-wall-1 card: when more of US non-financial corporate debt falls due within a year than in the past five years, is the US market's next-year excess return higher? Gate `maturity-wall`, fixed here

Lane `maturity-wall-1` (desktop lead 2, 2026-12-08 evening; ideas-triage-1, PR #468, rank 3:
"Fed Board Z.1, about 9% at the mechanism bar, today's vintage only"; the idea row
`maturity-wall`, `research/ideas.md` L822; wide-50's P2). Written 2026-12-08 (UTC), **before
any value of the dose was printed and before any dose-outcome number was computed** (see "What
was read"). Gate id: **not given in the brief**; the record calls the gate `maturity-wall` until
the lead assigns a W number. No replication leg is carded (none found; see Follow-ups).

## Mechanism (stated precisely)

Scheduling theory's point (wide-50): lateness is driven by how many jobs share a deadline, not
by the total work. In finance terms this is **rollover risk** (He and Xiong 2012, "Rollover Risk
and Credit Risk", JF 67(2); Almeida, Campello, Laranjeira and Weisbenner 2012 on firms whose
long-term debt happened to mature in 2007-08 `[memory]`): debt that matures within a year must
be refinanced at whatever terms the market offers when it matures. When a larger share of the
corporate sector's debt is short-term, the sector's equity is more exposed to a shock in
funding markets (a refinancing shock hits more firms at once, and equity holders absorb the
rollover losses), so equity is riskier and **investors demand a higher premium**.

Claim tested: the short-term share of US non-financial corporate debt, measured against its own
past five years and as it could have been known, **predicts a higher** US market excess return
over the next twelve months, beyond what the market's own past year, its realised variance, the
business cycle and the yield curve explain. **Predicted sign: b > 0.**

Other readings and how the rule treats them:

- **Debt-market timing** (Baker, Greenwood and Wurgler 2003, JF 58(6): the long-term share of
  debt *issues* predicts excess *bond* returns, negatively, largely through the term spread,
  inflation and the short rate `[memory]`; Greenwood, Hanson and Stein 2010 on gap-filling
  `[memory]`): firms borrow short when long rates look high. That also gives b > 0 for stocks if
  stock and bond premia move together. The term spread is a control in the gate cell, so the
  dose counts net of the yield curve.
- **The cycle** (wide-50: the short share is counter-cyclical, Chen, Xu and Yang 2021
  `[memory]`): if the short share is high in bad times, a business-cycle premium (W38's
  mechanism, dead in its own tests) would show as b > 0. The cycle control (industrial
  production growth) is in the gate cell, as wide-50 asked.
- **Opposite sign**: firms with good prospects may borrow short (signalling; Flannery 1986
  `[memory]`), so a high short share could precede lower required returns. It would fail the gate.

F1 (wide-11): passes (b), a risk premium: compensation for holding a risk, earned on public
information. F2 (wide-11): the dose is a ratio of book (par) debt amounts, not a function of
the stock price; but the firms that choose maturities react to the yield curve and the cycle,
and Z.1 is revised with later information, so F2 is met **with controls** (c12, c1, rv for the
market's own path; the term spread and industrial production for the curve and the cycle).

## What was read before this card (coverage only; no values)

- **Federal Reserve Board, Financial Accounts of the United States (Z.1)**, the Board's own Data
  Download Program package `Z1.zip` (all Z.1 series, SDMX XML), cached by p8-resource-1 under
  `<cache>/fed-ddp/z1-2026-12-08/` (37,646,659 bytes; manifest `research/p8-resource-1-manifest.csv`).
  Series read for coverage and description only: **`FL104140006.Q`**, "Nonfinancial corporate
  business; short-term debt as a percentage of total debt" (unit percent; the Board's own short
  and long descriptions, identical): 305 values 1945-12-31 .. 2026-06-30, with 6 gaps longer
  than a quarter (year-end values only before 1952, as wide-50 found); and its two parts
  `FL104140005.Q` (short-term debt, millions of dollars) and `FL104104005.Q` (debt securities
  and loans, millions), same coverage. No value printed.
- **Host checks, www.federalreserve.gov** (re-read in this lane, 2026-12-08): `robots.txt`
  answers **404** (an HTML not-found page, checked: not a redirect or a block page; so no
  restriction). Terms, the Board's site policy (`/disclaimer.htm`, as quoted in
  `research/lib/fedboard.py` by p8-resource-1): "Unless otherwise indicated, information on
  Board's website is in the public domain and may be copied and distributed without permission.
  Please cite to the Board as the source of the information." Open; the raw files are still
  never committed (owner data rule 2). Generic User-Agent, requests at least 3 s apart.
- **The Board's Z.1 release-dates page** (`/releases/z1/release-dates.htm`, 186 KB, read for
  links only): it lists **every Z.1 release from 1996-09-12 to 2026-03-19** with its date in the
  link (119 release PDFs); **39 releases, 2016-09-16 .. 2026-03-19, also carry the release's
  data as `z1_csv_files.zip`** (about 6-8 MB each; sizes of two checked by HEAD). Releases
  2004-2016 also have an HTML table version (not used here). Nothing before 1996-09 is listed.
- **French factors** monthly and daily (`snaps.FRENCH_PIN`), as W106 and W111. No Yahoo file;
  no request to any Yahoo host. No P8 file (the wide-50 coverage check had used P8's copy of
  this series; that copy is retired and not read).
- **Controls' sources** (Board files already cached by p8-resource-1, snapshot 2026-12-08;
  coverage known from that record, no value printed here): H.15 monthly 10-year Treasury
  constant-maturity yield `RIFLGFCY10_N.M` and 3-month Treasury bill secondary-market rate
  `RIFSGFSM03_N.M` (`<cache>/fed-h15/2026-12-08/`); G.17 industrial production, total index,
  `IP.B50001.S` (`<cache>/fed-ddp/g17-2026-12-08/`).
- Records read: `ideas-triage-1.md` (on its branch, PR #468), `ideas.md` L822, `wide-50.md`
  and its card (P2), `data-value-1.md`, `wide-11.md` (F1/F2), `protocol.md`, `docs/DECISIONS.md`
  (rule (b), F1 waiver, P8 exit), `p8-resource-1.md` (Z.1 from the Board's package),
  `parked-gates-1.md` (W33, the other Z.1 gate), the money-growth-1 card and the cfo-survey-1
  card (on its branch; the monthly step-dose design copied here).

**Seen before (the honest list).** I know in broad strokes `[memory]` that the short-term share
of US corporate debt drifted down over the decades as bond markets deepened, that commercial
paper collapsed in 2008 and firms drew credit lines, and that firms termed out their debt in
2020-21. I know the US market's history in broad strokes (the 1970s bear markets, 1987, 2000-02,
2008-09, 2020, 2022). No gate, try or record in `research/` uses this series' values (grep for
`FL104140006`, the P8 copy's series code, `maturity-wall`: wide-50's coverage check and the ideas
rows only). Baker, Greenwood and Wurgler (2003) used issuance shares 1953-2000 for *bond*
returns `[memory]`; I know of no published test of the *outstanding* short share on *stock*
returns `[memory; not checked]`, so 1966-2024 is partly in published samples of nearby variables
only.

## The as-known dating problem and how this card handles it

Z.1 is revised every quarter and in comprehensive revisions (new source data, redefinitions of
instruments), and the Board's archive holds **data files only for releases from 2016-09 on**.
So the gate cannot use first-published values for 1966-2016. The card handles it in three parts:

1. **Publication lag (no look-ahead in time).** Each quarter q is dated **as known on the day of
   the first Z.1 release that carried it**: for quarters whose release is on the release-dates
   page (1996-09-12 on), the first listed release dated more than 45 days after q's end (Z.1
   comes about 10-11 weeks after the quarter; the 45-day floor stops a release from being matched
   to the quarter that has just ended). For earlier quarters (no list): **q's end plus L_max
   days**, where L_max is the longest lag (quarter end to its listed release) on the page,
   printed in the dry run. A quarter released later than L_max before 1996 would be dated too
   early; the shown cell 7 dates every quarter by the L_max rule as a check of how much the
   listed dates matter.
2. **Today's vintage for the values, with the revision caveat stated.** The dose uses the
   values in today's package (2026-12-08). Revised values carry information that was not public
   when the quarter was first released (look-ahead through revisions, as W77 carried it). The
   bias usually runs toward a pass (a cleaner dose fits better), so: **a FAIL is read as a kill;
   a PASS is at most kill-only and carries the caveat on its face.**
3. **Real-time check on the archived sub-sample (part of the verdict, kill-only).** From the 39
   archived releases (2016-09 .. 2026-03; fetched after this card is pushed, sha256 manifest),
   the share of each quarter as first published, and the dose **as computed in that release**
   (its own last value minus the mean of its own previous 20 quarters). The dry run prints the
   revision statistics (first-release against today: correlation, mean and largest absolute
   difference of the share and of the dose, in dose SD). The gate's fit on the rows whose dose
   comes from an archived release, with the real-time dose, is **a condition of the pass**: its
   b must be > 0 (sign only; about eight years, so no t condition). If the archived files do not
   carry `FL104140006`, the share is computed there as 100 x `FL104140005` / `FL104104005`, and
   the dry run prints the largest difference between this ratio and `FL104140006` in today's
   vintage (it should be rounding only).

## Gate `maturity-wall` (frozen)

- **Dose.** s(q) = `FL104140006.Q` (percent), today's vintage, quarterly from the first quarter
  after which no quarter is missing (expected 1951Q4 or 1952Q1). **D(q) = s(q) minus the mean of
  s over q-20 .. q-1** (its own past five years; needs all 20).
- **Monthly frame** (wide-28's, as W106 and cfo-survey): row m enters at the end of month m+1.
  **X(m) = D(q*) for the latest quarter q* whose as-known day is on or before the last day of
  month m+1.** X is a step series that changes once a quarter.
- **Outcome.** y(m) = French Mkt-RF (%) summed over months m+2 .. m+13 (h = 12; wide-50's "next
  four quarters"). NW t, 12 lags.
- **Controls** (all known by the end of m+1): c12 = sum of Mkt-RF over m-10 .. m+1; c1 =
  Mkt-RF of m+1; rv = ln of summed squared daily Mkt-RF over m-1 .. m+1 (wide-28's three); **ts
  = 10-year minus 3-month Treasury yield, monthly averages of month m+1** (H.15; the curve that
  drives maturity choice); **ip = 100 ln(IP(m) / IP(m-12))** (G.17, today's vintage; month m's
  index is published in the middle of m+1; the cycle control). Constant.
- **Rows (gating).** From the first m at which X(m - 103) and all controls exist (expected about
  1966) to the last m whose 12-month outcome ends by 2025-10 (French data read to 2025-10; train
  only; expected 2024-09). About 700 monthly rows, about 58 non-overlapping 12-month outcomes.
  **Effective N:** the dose moves in multi-year waves (quarterly step, five-year demeaning), so
  the independent dose episodes number about 10-20, not 700 (triage: N_eff about 10-20). Seed
  **8220**.
- **Placebos** (gate-null steps 1-5). (1) Earlier-dose calendars X(m - k), **k = 25, 27, ...,
  103 months (40, odd)**, controls at m; **earlier doses only**: firms' maturity choices respond
  to past markets, so backward shifts are not a null (protocol lesson note 2026-12-08). (2) 40
  surrogates (`gatenull2.surrogate_doses`) of X on its full monthly series, IAAFT if |end -
  start| / SD > 1, else phase; **gating if the dry run's lag-1 acf of X >= 0.8**; the other
  family shown.
- **Pass (all).** (i) SQ-both: b > 0; NW t >= +2; rank of t <= 2 of 41 earlier-dose calendars
  (most positive = 1); rank <= 2 of 41 surrogates when gating. (ii) Rule (b) does not kill (below).
  (iii) Real-time check: b > 0 on the archived-vintage rows with the real-time dose (above).
  Single series: #284's S-null kill does not apply.
- **Rule (b) (regime-step kill, DECISIONS 2026-12-08).** Monthly rows with a 12-month outcome
  (the sized class); expected in scope (dose acf1 >= 0.9 likely; rows on both sides of
  2009-01-01 far above 24). `gatenull6.regime_step_check(X, y, rows, +1, "monthly", 12)` is
  printed in the dry run (sq_both None) and applied in the real run: an SQ-both pass **fails** if
  STEP and FLAG both hold. If the dry run finds it out of scope (acf1 < 0.9), the verdict is
  SQ-both plus (iii), and the line is printed as descriptive.
- **Kill-only.** The smallest rank p (1/41 = 0.024) is far above the family bar 0.10 / 141 =
  0.00071 and the register's pick bar (N 1,448, N_eff 656, z 4.78). A pass says "not dead
  yet", changes nothing in any book, and **decides nothing until a replication is carded before
  any number** (another country's financial accounts with dated releases, or US first-release
  values for 1996-2016 from the archived release tables); all seven earlier kill-only passes died
  at replication. FAIL kills the idea for the US.
- **Dry run** (printed and pushed before the real run): dating block (listed releases matched,
  L_max, quarters dated each way, median lag), dose coverage, SD, acf1, end gap, family and
  gating, rows with all 40 shifted doses, rho_k for every k, corr(X, c12 / rv / ts / ip), #272's
  regime line at 2009-01-01 and at the mid-sample cut 1995-07-01 (shown), the pre-window line
  (`pre_window_check`, which fits only shifted and rotated doses), `regime_step_check`, the
  smoothing screen; the revision block from the archive; the ratio check. No fit of the true X.
- Machinery: `wide55.Gate` / `run_gate` / `dose_head` / `cell` / `result_block` and
  `wide28.build` / `fit`, unchanged; the two extra controls are added to each row's control
  dict. Code `research/lib/maturitywall1.py`.

## Shown cells (not gating; fixed here)

1. wide-28's three controls only (no ts, no ip): how much the curve and cycle controls take.
2. No controls.
3. Horizon 3 months (Mkt-RF m+2 .. m+4), NW 3.
4. Halves: rows to 1995-06 / from 1995-07; and rows from 2012-07 (after He and Xiong's
   publication).
5. The archived-vintage rows: real-time dose and today's dose on the same rows (the first is
   condition (iii)).
6. Raw share s (not demeaned) as the dose, with the same dating.
7. Every quarter dated by the L_max rule (no listed release days).
8. Without rows 2007-07 .. 2009-12; without rows 2020-01 .. 2021-12.

## Tries

The gate is one row in `research/tries.md` (kind `note`, as W103-W111; eleven cells, no
vertical bar inside a cell). The dry run is not a try. Shown cells are reported in the gate row
and the results file.

## Guesses (before any number)

- acf1 of X about 0.99 (a quarterly step of a slow series); end gap below 1 after the five-year
  demeaning, so phase surrogates; gating; rule (b) in scope.
- Gate t between -1.5 and +2; P(pass) about 4% (the triage's 9% before the curve and cycle
  controls, the vintage condition and rule (b)).

## Counting (proposal; the lead decides)

- **Proposed new mechanism**: rollover risk of the corporate sector as a priced state (the
  maturity structure of debt outstanding; no gate has used it). Reviewer options: W38's
  (a business-cycle premium) if the cycle carries it, as wide-50 wrote; or the debt-market
  timing reading (Baker, Greenwood and Wurgler), which is W46 `ipo-heat`'s firm-timing
  mechanism on the debt side; or W91's duration-supply mechanism (wide-55) if the term spread
  carries it.
- Count carried in (`gate-null.md` on `main` 08e4f545): **141 mechanisms, 30 tested by a
  strategy, none passed; 112 gates, seven kill-only passes (W32, W36, W45, W53, W73, W99, W111),
  all seven killed by their replications; bar 0.10 / 141 = 0.00071.** As proposed: +1 gate
  (113), +1 mechanism (142), bar 0.10 / 142 = 0.00070 (other lanes running tonight may take the
  next numbers first; the lead counts).
- Do not redo after the fact: no other Z.1 series, windows, horizons, controls, dating rules or
  vintages once the gate number is seen; shown cells are shown, not gates.

## Follow-ups (not part of this test)

- US first-release values 1996-2016 from the archived release tables (PDF 1996-2016, HTML
  2004-2016): a dating-and-revision audit, then a real-time replication on 1997-2016 (about 20
  years) if the gate passes.
- Other countries' financial accounts with release dates (sector short-term debt shares):
  terms and robots first (the ECB data API refuses agents; Eurostat, Bank of Canada, Bank of
  Japan flow-of-funds unread).

## Review note (after the run; the card above is unchanged)

`maturity-wall` on this card is gate **W116** (number assigned by the lead at review,
2026-12-08), counted as a new mechanism (corporate rollover risk).
