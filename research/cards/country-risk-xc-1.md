# Card country-risk-xc-1 (step 1 only): when a market's governance scores fall against their own past, is its later equity premium higher? Dose side only; the gate waits for the lead

Lane `country-risk-xc-1`, 2026-12-09 UTC, branch `country-risk-xc-1` from `main` 24681687.
Idea: `research/ideas-hunt-7.md` rank 2 (`country-risk-xc`), design A (Worldwide Governance
Indicators). **Written and pushed before any N_eff, persistence, correlation or power number of
this design was computed.** Known when writing: the robots and terms of the design-A host
(below), and which World Bank archive vintages hold the governance series at all (the fetch log:
a vintage holds values or not; no value was printed). **No return series is read in this lane**:
from the JKP country file only `location`, `date`, `freq` and whether `ret` is present are read,
to count coverage (as turnover-xc-1 step 1 did). No gate, no try. Step 2 (the gate) needs the
lead's go.

## Claim and sign

- **Claim (country risk premium):** investors need compensation for a market's expropriation,
  transfer and institutional risk; when a market's governance worsens against its own recent
  past, its risk rises and its later equity excess return should be **higher**.
- **Sign:** with dose D = governance minus its own past (below), **b < 0** (worse governance,
  higher later return). Sources `[search snippet; not re-read in full text]`: Erb, Harvey and
  Viskanta, "Political risk, economic risk and financial risk", FAJ 52(6), 1996 (country risk
  ratings carry information about expected returns; political risk the least of the three);
  Zaremba, "Country risk and expected returns across global equity markets", Czech Journal of
  Economics and Finance 68(4), 2018 (75 markets 1999-2015, risky minus safe about +0.50% a month).
- **F1 (b):** a risk premium earned on public information. **F2:** governance scores are
  perception-based and react to market stress (crises), so the gate needs controls: the market's
  own excess return of the 12 and 24 months before the return window (as W57's card), market and
  year effects.

## Counting (written before any number): a re-test under W27's mechanism

- Nearest mechanisms read: W27 (policy-uncertainty premium: W27 `congress-workload`, W75
  `rule-intensity`, W111 `news-uncertainty`, R111), W41 (`cabinet-collapse`, W41n), W57
  (`deficit-premium`: external financing need), W25 (`act-haven`, geopolitical threat), W30
  (`outbreak-premium`). No gate uses a governance or country-risk score (keyword search of
  `gate-null.md`, `ideas.md`, the wide records and the cards: no hit for governance, country
  risk, political risk, rule of law, expropriation, sovereign or credit rating outside
  ideas-hunt-7's own rows).
- **Precedent:** wide-25's P4 `fragmentation-premium` ("a level of political risk that earns a
  premium") was parked as "same Pastor-Veronesi premium as W27 and W41", and ideas-triage-3
  (#510) read it as W27's policy-uncertainty premium. The WGI composite is mostly political and
  institutional risk (political stability, voice, rule of law, corruption, regulatory quality,
  government effectiveness); it carries no economic or external-financing part, so W57 is not
  the nearest.
- **In doubt, so counted as a re-test under the nearest, W27's mechanism** (the latest
  precedent; the stricter guard). The lead rules; under W41 the guard line is shown too.
- **Re-test guard (DECISIONS 2026-12-09), threshold fixed here before computing:** analytic
  power at IR 0.30 (P = Phi(IR x sqrt(N_eff) / 1.08 - z), z 3.209 at 150 mechanisms, unchanged by a
  re-test) must be **at least 0.70 and at least twice the best earlier gate of the mechanism**.
  Earlier gates' analytic power at IR 0.30 as recorded by ideas-hunt-7 (#556): W27 about 0.05,
  W75 about 0.026, W111 at most 0.32, R111 about 0.37. **Line under W27: 0.74.** Under W41
  (W41 about 0.26, W41n 0.33): 0.70. Under W57 (about 0.58-0.76): above 1, cannot pass.
- The guard is judged on the **as-known design** below (the only design a gate may use), at the
  N_eff measured on its dose. A design that is not as-known is shown for size only and cannot
  carry the guard.

## Dose and its as-known dating

- **Source (design A):** the six WGI estimates (control of corruption, government
  effectiveness, political stability, regulatory quality, rule of law, voice and
  accountability; units of a standard normal, about -2.5 to 2.5), World Bank API: current
  release (source 3, 2026 update) and the WDI Database Archives (source 57, series `CC.EST`,
  `GE.EST`, `PV.EST`, `RQ.EST`, `RL.EST`, `VA.EST`), all labelled `CC BY-4.0` in their series
  metadata.
- **G(m, t)** = the mean of the six estimates of market m for data year t (all six needed).
  **D(m, t) = G(m, t) minus the mean of G over the three previous data years available in the same
  vintage** (1996, 1998, 2000 are biennial: "previous three" means the three previous data
  years the vintage holds). A change, not a level: a level that hardly moves has almost no
  N_eff (ideas-hunt-7). Taken inside one vintage, so a revision between vintages never mixes
  into one dose value.
- **As-known (A1, the gate design):** the last WDI archive vintage of calendar year Y; D of
  the latest data year t it holds for m; return window = calendar year Y + 1 (it starts after
  the vintage date). The fetch found the governance series in **no annual archive vintage
  before 2023-12** (1998-04 to 2022-12: none), so A1 has return years 2024 onward only.
  The WGI's own site posts only the current (2026) release; its FAQ says each update
  "supersedes previous vintages". No other open archive of past WGI releases was ruled in this lane.
- **Current release (A2, size only, not as-known):** D from the 2026 release; data year t is
  released about September-October of t + 1 (the 2026 update holds data to 2025), so the
  return window is calendar year t + 2. Revised values: look-ahead by construction (sources are
  added back in time, and the 2025 methodology revision). Step 1 measures the revision on the
  dose between the archive vintages it holds (2023-12 onward) and the current release, and
  reports it; it never makes A2 a gate design.

## Outcome (step 2 only; not read here)

JKP country market return (USD, value-weighted, monthly file, CC BY-NC 4.0, on disk under
`<cache>/data-wide-3/jkp/2026-12-08/`) over the US bill, compounded over the return window,
rows only where the window is a full JKP year (to 2025). Pooled OLS with market and year
effects, Driscoll-Kraay t by year; earlier-dose calendars and the #284 shared-phase null; rule
(b) out of scope (annual rows).

## Untouched leg (fixed now)

The papers' samples: Erb, Harvey and Viskanta to about 1995; Zaremba 1999-2015. **Untouched
leg: return years 2016 onward** for every market; any replication of a pass uses only those
years (or new years). A1's own rows (return years 2024 onward) all fall in it.

## Step 1 outputs (dose side only)

Coverage (markets, rows, data years per vintage and in the current release, JKP overlap);
as-known lags (data year of the latest values in each archive vintage); revisions (first
published in an archive vintage against the current release, level and D); and on A1 and A2
separately, on the untouched leg too: acf1 of D, mean pairwise correlation of D across markets,
effective markets, cap rows x (1 - rho) / (1 + rho), N_eff = min(cap, years x effective
markets); power at IR 0.15 and 0.30 (and 0.50) at z 3.209; the guard verdict for A1 against
the 0.74 line. WGI estimates are re-normalised every year across countries, so the mean
pairwise correlation of D is expected near zero by construction and is **not** credited as
independence beyond what the formula gives; the record also shows N_eff with the correlation
set to 0.10 and 0.18 (turnover-xc-2's world-cycle level) as a sensitivity.

## Prior

Low for the gate: A1 is expected to be far too short (two or three return years), so the likely
step-1 result is "no as-known route to power". A2 is expected to look powerful (ideas-hunt-7
assumed N_eff about 300) but is not as-known.
