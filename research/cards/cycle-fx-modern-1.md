# Card cycle-fx-modern-1: step 1 for the business-cycle currency premium on as-known industrial production (OECD MEI issues 1962-1998 via the Dallas Fed real-time database), monthly, 1974-1998

Lane `cycle-fx-modern-1`, 2026-12-09 UTC, branch `cycle-fx-modern-1` (from `main` 24681687, #556).
**Step 1 only.** Written and pushed **before any statistic of this design was computed**: no
exchange-rate return, no interest differential, no dose value and no dose-outcome number has been
read. Read before this card: the brief, `research/ideas-hunt-5.md` (cycle-fx-xc and the lead's
ruling), `research/ideas-hunt-7.md`, `research/ip-asknown-1.md`, the Dallas Fed database's
documentation (Fernandez, Koenig and Nikolsko-Rzhevskyy 2011, Dallas Fed working paper 96, on
disk), and **coverage only**: each country's issue months (first, last, largest gap) and the
quarters held by its first and last issue; the BIS exchange-rate file's dimensions and each
area's first and last month with a value; the BIS policy-rate file's first and last month per
area. No value was printed.

Label **CFX1** (no gate here; a later lane gates only after the lead's go, id "W-new (lead
assigns)"). Mechanism: `cycle-fx-xc`, the business-cycle currency premium (Colacito, Riddiough and
Sarno, "Business cycles and currency returns", JFE 137(3), 2020): new by the lead's ruling of
2026-12-09, PARKED at power 0.44 (assumed N_eff), reopened only with a design whose power at IR
0.30 is >= 0.70 on a **measured** N_eff before any outcome. This card fixes that design and the
dose-only measurements; its record says whether the bar is met.

## Sources (robots and terms)

- **Dallas Fed Real-Time Historical Database for the OECD** (underlying data: OECD Main Economic
  Indicators). Files already on disk from inputs-wide-1 (2026-12-08, sha256 manifest; checked
  again at every read). **No new request to www.dallasfed.org in this lane.** Robots (inputs-wide-1's
  copy, 2026-12-08): `User-agent: *`, Disallow only `/api/`, `/Search`, `/forms/`; no AI agent
  named. Ruled OPEN by the CoS (2026-12-08 11:42 UTC): cite the Dallas Fed and OECD MEI.
  Industrial production (`*indProd.xls`), one column per MEI issue, quarterly levels; issues are
  quarterly (February, May, August, November), **named by the month the MEI issue was released**
  (the documentation: "We simply named each vintage with the date the Main Economic Indicators'
  publication was released to the public"). Issues run 1962-05 .. 1998-11 for the core
  countries; each issue holds about the last 8 quarters (the first issue from 1956Q1). The
  database ends in 1998; its authors point to the OECD revisions database (monthly vintages
  from 1999, hand download only by the CoS ruling) for later years.
- **BIS US-dollar exchange rates** (`WS_XRU`) and **BIS central-bank policy rates** (`WS_CBPOL`).
  Terms read and quoted in `research/bis-vintage-1.md` (2026-12-09): "The use of the statistics
  is unrestricted, provided that ... the BIS must be cited ..."; open. This lane adds `WS_XRU` to
  `research/lib/bisvintage.py`'s `FLOWS` (the tool re-reads both robots files and both terms
  pages before every data request). Today's snapshot (2026-12-09) is already complete, so the
  first snapshot holding `WS_XRU` is the next run's (UTC 2026-12-10 or later); **the gate lane
  reads `WS_XRU` from that snapshot**. This lane reads only the coverage of data-wide-4's copy
  (2026-12-08, sha256 in its manifest) and none of its values. Policy rates: the bis-vintage
  snapshot of 2026-12-09 (identical to policy-rate-xc-1's copy).

## The dose (fixed here)

For country i, issue v (its month index), quarter q:

1. **As-known chain.** C_v(q) = ln IP(q) as printed in issue v for the quarters that issue holds.
   For an earlier quarter q, C_v(q) = C_v(q + 1) - [ln IP(q + 1) - ln IP(q)], the growth taken
   from the **newest issue on or before v** that holds both quarters (growth is never taken
   across issues, so base-year changes do not enter). The chain stops at the first quarter for
   which no issue on or before v holds the pair. Everything in C_v comes from issues dated v or
   earlier.
2. **Seasonal guard.** S_v(q) = mean of C_v(q - 3 .. q) (a four-quarter average: removes any
   fixed seasonal pattern if a series is not seasonally adjusted; harmless if it is).
3. **One-sided gap.** L = the newest quarter of issue v. G_i(v) = S_v(L) minus the value at L of
   the least-squares line of S_v(q) on q over q = L - 39 .. L (the trailing 10 years, as
   ideas-hunt-5 fixed the rule). All 40 values must exist (43 chained quarters), else missing.
4. **Dated by release.** Issue v counts from month v + 1. At the end of decision month m the
   country's dose uses its newest issue with v <= m - 1, and only if v >= m - 6 (stale issues
   are dropped; the core countries' largest gap is 3 months, two countries' 6).
5. **Relative gap.** x_i(m) = G_i(v_i(m)) - G_US(v_US(m)), in log points (x 100 in tables).
   Predicted sign **b > 0**: a currency whose economy is above trend relative to the US earns a
   higher later excess return against the dollar.
6. For the gate, x is z-scored once over the gate rows and clipped at +-4 (house practice).

**Countries.** The non-US countries with an IP file and more than 3 issues, Luxembourg excluded: Australia,
Austria, Belgium, Canada, Finland, France, Germany, Greece, Ireland, Italy, Japan, Mexico,
Netherlands, New Zealand, Norway, Portugal, Spain, Sweden, Switzerland, Turkey, United Kingdom,
**Luxembourg is out** (its franc was at par with Belgium's in a monetary union: the same currency
return twice). Denmark (3 issues, 1962-1963), Iceland and Korea (no IP file) are out. That is 21
currencies against the dollar.

**Months.** Decision months m = 1974-01 .. 1998-11 (generalised floating from 1973; the euro
legacy rates were fixed on 1998-12-31, so the last outcome month is 1998-12).

## The outcome (fixed here; NOT read in this lane)

rx_i(m + 1) = [ln X_i(m) - ln X_i(m + 1)] + [ln(1 + r_i(m) / 100) - ln(1 + r_US(m) / 100)] / 12,
X = BIS units of currency per US dollar, **end of month** (`COLLECTION` E, `FREQ` M); r = BIS
monthly policy rate (end of period, % a year). One-month horizon (the paper's). Policy rates
stand in for one-month money-market rates (no open long panel of those); after 2008 a covered
interest parity gap exists, but this design ends in 1998.

## Design (fixed here)

- **Primary (binding in a later gate):** pooled OLS of rx_i(m + 1) on z(x_i(m)), carry_i(m) and
  mom12_i(m), with **month fixed effects**; Driscoll-Kraay t by month, 3 lags. With month effects
  the US gap drops out (it is common to every currency in a month), so the test is
  cross-sectional: is a currency of a relatively strong economy followed by a higher excess
  return than the other currencies the same month?
- **Paper's form (descriptive, never binding):** each month with at least 9 currencies, terciles
  on x; HML = mean rx of the top third minus the bottom third; mean, Newey-West t (3 lags).
- **Controls:** carry_i(m) = r_i(m) - r_US(m); mom12_i(m) = ln X_i(m - 12) - ln X_i(m) (12-month
  appreciation against the dollar).
- **Rows:** a currency-month enters when x, both policy rates at m, and X at m - 12, m and m + 1
  all exist. Finland, Ireland and Mexico (and Turkey, rates from 2002) have no BIS policy rate in
  these years, so they drop out of the primary rows; New Zealand enters from 1994 (IP), Norway
  from 1986 and Australia from 1976 (rates). The record gives the exact counts.
- **Seen data:** Colacito, Riddiough and Sarno use monthly data 1983-2016 for 27 developed and
  emerging economies (search snippet in ideas-hunt-5; which 27 is not read here). Most of these
  21 currencies are likely among them, so **decision months 1983-01 .. 1998-11 are probably
  seen**; 1974-01 .. 1982-12 is the unseen part. Their output gaps come from industrial
  production [memory: a recursively estimated trend; not the same issue-by-issue as-known chain].
  The record measures the unseen part separately; a later gate card fixes whether it binds.
- **Regime rule (b)** (DECISIONS 2026-12-08): out of scope, the outcome is one month (sized
  designs are 3- or 12-month outcomes or weekly rows); the gate would stay on SQ-both.

## Step-1 measurements (dose only; this lane computes these and nothing else)

On the primary rows (dose, rates and spot coverage only; no return computed), on all dose rows
(x exists, any rate coverage) and on the unseen 1974-1982 rows:

- coverage: currencies, rows, months, rows per month;
- rho: lag-1 autocorrelation of x per currency (monthly) and pooled; also on quarterly sampling
  (one row per currency per issue quarter) as a sensitivity;
- c: mean pairwise correlation of x across currencies (pairs with at least 120 shared months);
- M_eff = M / (1 + (M - 1) c), M the number of currencies;
- **N_eff by turnover-xc-1's rule**: dose years x M_eff, capped by sum_i T_i (1 - rho_i) /
  (1 + rho_i); **no credit for month effects** (removing month means drives c towards
  -1/(M - 1) by construction; shown, not credited);
- **power**, analytic: P = Phi(IR x sqrt(N_eff) / 1.08 - z), z = 3.209 (bar 0.10 / 150
  mechanisms, recounted on main 24681687 with `ledgerconsistency1.py`: 150 / 30 / 132 / 10), at
  IR 0.15 / 0.30 / 0.50. The planning N_eff is the primary rows' value under the rule.
- rule (b) power via `gatepower2.py`: not applicable (out of scope above; `gatepower2` replays
  recorded gate designs, and this design has none yet). Not run.

**Decision rule for this lane (fixed now):** if the planning power at IR 0.30 is >= 0.70, the
record says the lead's bar is met and proposes the gate (the lead decides); otherwise
`cycle-fx-xc` **stays parked** on this route, and the record names what would raise N_eff (the
1999+ as-known extension from the OECD revisions database, a CoS hand item).

## Not in this lane

No outcome number, no gate, no tries row other than one `note` row, no count change. Code:
`research/lib/cyclefxmodern1.py` (dose and statistics; reads only IP files and the coverage of
the rate and exchange-rate files), tests `tests/test_cyclefxmodern1.py` (synthetic). Record:
`research/cycle-fx-modern-1.md`.
