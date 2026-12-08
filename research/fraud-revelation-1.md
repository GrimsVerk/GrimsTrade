# fraud-revelation-1: do the SEC's published accounting-fraud actions forecast the US market? Gate `fraud-revelation` (W119)

**Verdict: FAIL. More AAERs than a year earlier were followed by a lower, not higher, market
excess return (t -1.89 against the predicted b > 0). The trust-shock premium is not seen in
2009-2025. Post hoc, the opposite sign proves nothing.**

Lane `fraud-revelation-1` (desktop lead 2, 2026-12-08; ideas-triage-1 CARD-NEXT #4; wide-24 Q8).
Gate **W119** (label `W-new` on the card; the lead assigned the number at review).
Card `research/cards/fraud-revelation-1.md`, pushed in e35dd23 at 17:14:24 UTC before any
release list was downloaded. Amendment 1 (coverage rule, litigation pages; written after a
coverage print, before any dose or market number) pushed in b196651 at 17:24:03 UTC. The
amendment's header says "about 17:35 UTC"; the commit time is the right one. Dry run pushed in
644fe44 (17:30:31 UTC) before the real run (55586b3, 17:30:43 UTC). Code
`research/lib/fraudrev1.py` (gate) and `research/lib/fraudrev1_fetch.py` (fetch); tests
`tests/test_fraudrev1.py` (offline, synthetic pages, dummy contact). Results
`research/results/fraud-revelation.md`, dry run `research/results/fraud-revelation-1-dry.md`.

## What was tested

- **Mechanism** (white-collar criminology x trust): frauds revealed in busts (Povel, Singh and
  Winton 2007) lower trust and participation (Giannetti and Wang 2016; Guiso, Sapienza and
  Zingales 2008). Fewer holders must carry the same risk, so the equity premium rises: **b > 0**.
- **Events**: SEC Accounting and Auditing Enforcement Releases (AAERs), from the SEC's own list
  (34 pages of 100 rows), dated by the list's publish date. One event per AAER number; 3,309
  events, 3,277 to 2025-08. Coverage start M0 2000-01: 1999 had 22 and earlier years almost none.
  The count falls from 140-223 a year in 2000-2009 to 64-111 in 2012-2024, and 16 in 2025 to
  August. Zero months from M0: 2024-07, 2025-07, 2025-08.
- **Dose**: D(m) = ln(1 + A3(m)) - ln(1 + A3(m-12)), with A3 the AAERs of months m-2 .. m. The
  year-on-year ratio removes the September fiscal-year bunching and the trend.
- **Gate**: French Mkt-RF of month m+2 (row m enters at the end of m+1). Controls c12, c1, rv;
  NW 2. 191 rows, 2009-10 .. 2025-08. The protocol's 40 earlier-dose calendars k = 25, 27, ...,
  103 months. 40 IAAFT and 40 phase surrogates, both shown: acf1 0.707 < 0.8, so the surrogates
  do not gate. Seed 5808.

## Results

| | b (per SD) | NW t | rank among 41 |
|---|---:|---:|---|
| **Gate** (AAER YoY, h 1) | -0.59 % (SD 0.455) | **-1.89** | 41 of 41 earlier-dose calendars (most positive = 1; shifted median -0.08, SD 0.88); IAAFT 40 of 41, phase 41 of 41 (shown) |

FAIL on the sign, on t >= +2 and on the rank. The true t is the most negative of the 41
calendars. Read as the other tail, that would be p about 1/41 = 0.024. That is post hoc and far
from the family bar 0.10 / 141 = 0.00071. It is not a finding.

Shown cells (not gating, all the same sign as the gate; post hoc, not a finding):

1. Horizon 12 months, NW 12: t -2.06, n 180.
2. Litigation releases instead of AAERs (11,584 events; M0 1997-01): t -0.96.
3. Twelve-month window YoY: t -1.33.
4. Level ln(1 + A3), no YoY: t -0.14.
5. No controls: t -2.00.
6. All dose rows 2001-03 .. 2025-08 (294 rows, no null): t -1.11.
7. Without 2001-10 .. 2004-12: t -1.89. This cell is **void** because the gate rows start in
   2009-10 and it drops no row. Its effect shows only by comparing cell 6 with the gate.

Dry-run facts: corr(D, c12) -0.12, corr(D, rv) -0.06. The rho_k of earlier doses are all within
±0.23. Regime line (cut 2017-03-01): no flag. Smoothing screen: class raw.

**Rule (b)**: out of scope. The outcome is one month, the dose acf1 is 0.70 (below 0.9), and no
gate row falls before 2009-01-01. The helper printed this for the gate and for cell 1. The #284
S-null kill applies only to panels and is not used here.

**Effective N**: the 191 monthly rows are not 191 independent events. The AAER flow has a few
regimes: the post-2001 wave (before the gate rows), the 2007-2011 high level, the 2012-2022
plateau, and the 2024-2025 collapse. A t near -2 rests on a handful of swings. **Post hoc and
untested:** the 2025 collapse to 16 AAERs, during a rising market, may carry much of the negative
sign. Checking that would be a new look and is not done here.

## Data and access

- SEC pages, 2026-12-08, 129 requests in total (all HTTP 200): robots.txt, 3 policy pages, 3
  format probes, 34 AAER list pages, 25 litigation archive years, 42 + 21 year-filtered
  litigation list pages.
  Each request carried the declared User-Agent "GrimsTrade research <project contact>". The
  contact is read only from `<private_dir>/contact.toml`; it was never printed, logged or
  stored. At most one request every 3 s, a thirtieth of the SEC's 10 a second.
- About 22 MB, cached under `<cache>/sec/fraud-revelation-1/2026-12-08/` with manifest lines
  (path, URL, bytes, SHA-256). Raw pages are never committed.
- robots.txt is the real file, with one `User-agent: *` group, and no path used is disallowed.
  The SEC privacy and security policy says information on sec.gov "may be copied or further
  distributed ... without the SEC's permission" and asks for citation. Source: U.S. Securities
  and Exchange Commission.
- Market data: cached French factors (`snaps.FRENCH_PIN`). No Yahoo request or file, and no P0,
  P2 or P8 input.

## Counting (lead's call at review)

The card proposed a new mechanism (trust and participation shock from revealed corporate fraud).
**Lead's call: W119 is +1 gate and +1 new mechanism, a trust shock from fraud revelation.** The
review searched `research/` for fraud, enforcement and trust: no earlier gate reads such a
series (`fraud-revelation` was only an idea row, parked for data by wide-24, wide-44 and
wide-46; the related `crackdown-shock` idea was never gated). The count section is left to the
summary lane; `gate-null.md` gets only the W119 gate row. At launch main stood at 141
mechanisms and 112 gates; W113-W118 were taken by other lanes while this one ran, so the lead
recounts on main.

## Follow-ups (not done; listed only)

- DEEPER, low value: a dose dated at the first public news of each fraud, not the AAER. One
  option is the first class-action filing date, from an open list if one exists; a lane would
  have to find one and read its terms. The AAER lag is the weakest link of this design.
- WIDER: none proposed. The opposite sign is post hoc and must not be gated as a new idea.
