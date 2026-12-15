# bond-resource-1: the bond family's P8 inputs, reproduced and made ready for publisher A's open copy

Lane bond-resource-1, 2026-12-09 (data compliance and reproduction; card
`research/cards/bond-resource-1.md`, pushed before any number). Follows p8-exit-1, p8-resource-1,
p8-resource-2 (PR #541) and the CoS ruling of 2026-12-09 08:55 on P8-origin data. No new
mechanism, no gate, no reading re-scored or withdrawn: **counts unchanged**. Loader
`research/lib/bondres1.py`, check `research/lib/bondres1_check.py`, output
`research/results/bond-resource-1.md`, tests `tests/test_bondres1.py`.

## 1. Result in short

- **No scripted download**: publisher A (OECD, P12) is open with attribution, but its data
  downloads are by hand only (CoS 2026-12-08 11:42), its API host answers robots.txt with a bot
  check, and its terms page refused scripts on 2026-12-08. A hand-download item for the CoS is in
  the private repo (`private/grimstrade/bond-resource-1-handdl.md`): one SDMX-CSV export of the
  monthly long-term, three-month interbank and call-money rates for 11 areas.
- **What the gates actually read from P8** (section 3): only W63, W66 and W78 read the ten-year
  yields; W70, W76 and R76 read only the short rates; **W74 reads no P8 input at all** on its
  path to t. Publisher B's (P13) bill and discount rates fill only months before 1986: dropping
  them leaves every reproducible t unchanged (gap 0).
- **Every reproducible recorded t comes out of the P8 copies** (reproduction, 12 decimals):
  W63 -0.697463387871 (2,461 rows), W66 -1.592055148678 (2,461), W74 +0.543913475919 (1,636),
  W76 +2.674230902731 (1,614), W78 -0.349750645712 (1,351); each equals its recorded t to two
  decimals and its row count exactly.
- **W74 is cured**: its t recomputed with every P8 read made to fail equals the P8-path t
  (gap 0, same 1,636 rows); `affinetp1.main` now takes CPI from the new `inflmemxc1.load_cpi`
  (BIS long CPI) and no longer calls `inflmemxc1.load`.
- **W70 and R76 cannot be re-run at all now**: they read Norway's government-bond and bill files
  from a Tier 1 host, moved to quarantine on 2026-12-08 (`zc-curve-1/2026-12-02/no/`). That is
  a separate block, not P8; their recorded results stand.
- **The open side is built and waits for the file**: the loader reads it through
  `snaps.BOND_RES1_FINMARK_PIN`; the check fills the open-copy columns (gap, row counts, pass at
  1e-10) and a per-id value table as soon as it is on disk. `bondres1.SWITCHED` is empty: no id
  is switched before its gates reproduce (card, step 4).

## 2. Sources: robots.txt, terms, ruling (2026-12-09)

Generic User-Agent `grimstrade-research/0.1`, no contact address. robots.txt only (a robots read
is not a data request); copies with sha256 in `<cache root>/bond-resource-1/2026-12-09/robots/`.

| Host | robots.txt, 2026-12-09 13:29 UTC | Reading |
|---|---|---|
| www.oecd.org | real file: `User-agent: *`, `Disallow: /content/dam/oecd/`, `Disallow: /adobe/dynamicmedia/deliver/`; named allows for three crawlers; no AI agent named | not Tier 1 by robots; the terms page answered 403 to scripts on 2026-12-08 (inputs-wide-1), so no lane fetches it |
| data-explorer.oecd.org | 302 to `/assets/oecd/data-explorer/robots.txt`, real file: `User-agent: *`, `Allow: /`, disallows only the archive tenant and the DisseminateArchiveDMZ data space | allowed by robots, but the site shows a human check before downloads (CoS browser round 2, 2026-12-08) |
| sdmx.oecd.org (the data API) | 403, Cloudflare "Just a moment..." page, not a robots file | bot check: Tier 2, no agent access of any kind |

Terms: not re-read by this lane (the page refuses scripts, and a Tier 2 host gets no agent
access). The CoS browser reading of 2026-12-08 (private registry, P12): "you can extract from,
download, copy ... Data for any purpose, even for commercial use", with citation. The CoS ruling
of 2026-12-08 11:42: "OECD (P12, publisher A, MEI) = OPEN with attribution, may be named again;
direct OECD Data Explorer downloads by hand only (no agent)." A re-read of the terms page today
is item 2 of the CoS hand-download item.

Citation for the open copy, once used: OECD (2026), Financial market statistics (short-term
economic statistics, dataflow DSD_STES@DF_FINMARK), OECD Data Explorer, accessed <date>.

## 3. Which P8 inputs sit on each gate's path to t (code reading)

All seven gates call `inflmemxc1.load()`, which returns CPI (BIS long CPI via
`long_macro_build.cpi`: not P8), the local ten-year bond excess (publisher A ten-year yield
publisher A 10-year government bond yield (MEI IRLTLT01; P8 copy) less the lagged local short rate), the yield, and the short rate
(`long_x_build.short_rate`: publisher A three-month interbank, then call money, then publisher B
bill and discount rates; US: publisher A three-month, then H.15, which p8-resource-1 re-sourced).

| Gate | module | markets on the t path | P8-origin input on the t path |
|---|---|---|---|
| W63 | `inflmemxc1` | CA CH DE GB JP NO SE (US loaded, not used for t) | ten-year yield + short rate |
| W66 | `wide39` | as W63 | ten-year yield + short rate |
| W70 | `zccurve1gate` | as W63, curve trades | short rate (trade excess) |
| W74 | `affinetp1` | CA CH GB US | none: BIS CPI dose, term premia fitted on central-bank curves |
| W76 | `wide47` | CA CH GB US, zero curves | short rate (trade excess and carry) |
| R76 | `parcarry1` | DE JP NO SE, par curves | short rate (trade excess and carry) |
| W78 | `tprtgate1` | CA CH GB US | ten-year yield + short rate (dose from central-bank curves) |

Short-rate sources on the P8 side, by span (`short_rate`): CA publisher B bill 1950-55, then
three-month 1956-2025; CH call money 1972-1999/06, three-month after; DE publisher B discount
1950-59, three-month from 1960; GB publisher B 1959-1977, call money 1978-85, three-month from
1986; JP publisher B 1953-1985/06, call money 1985/07-2002/03, three-month after; NO three-month
from 1979; SE call money 1955-81, three-month from 1982. The gates' rows start in 1991, so
publisher B never reaches a gate.

## 4. Reproduction (2026-12-09; `GRIMSTRADE_P8_REPRODUCE=<gate>` set during each gate's run)

Same code as each gate (the setup lines of each module's `main` up to `inflmemxc1.fit`). #542's
read gate (`snaps.p8_guard`) had not landed when these ran; it has since, and a review re-run of
W63, W66, W76, W78 under it gave the same t and rows. "Without publisher B": the same run with publisher B's series read as empty.

| Gate | recorded t, rows | t, P8 copies | rows | without publisher B (gap) | open copy | verdict |
|---|---|---:|---:|---|---|---|
| W63 | -0.70, 2461 | -0.697463387871 | 2461 | same t, same rows (0) | file not on disk | P8 side reproduces |
| W66 | -1.59, 2461 | -1.592055148678 | 2461 | same (0) | file not on disk | P8 side reproduces |
| W70 | -2.49, 2471 | blocked | - | - | - | Norway curve files quarantined (Tier 1 host); not re-runnable |
| W74 | +0.54, 1636 | +0.543913475919 | 1636 | - | P8-free run: +0.543913475919, 1636 rows, gap 0 | **cured** (no P8 input) |
| W76 | +2.67, 1614 | +2.674230902731 | 1614 | same (0) | file not on disk | P8 side reproduces |
| R76 | +1.25, 1616 | blocked | - | - | - | Norway curve files quarantined; not re-runnable |
| W78 | -0.35, 1351 | -0.349750645712 | 1351 | same (0) | file not on disk | P8 side reproduces |

The 12-decimal values are the reference for the open-copy run. When the file is on disk, the
check swaps every publisher A id the P8 vintage held for the open series (cut at the P8 copy's
last month; publisher B empty) and reports gap and rows per gate, plus months in both, only in
one copy, differing by more than 1e-9 and the largest gap per id. Expected: MEI-era histories
can be revised or re-based at the publisher since P8's 2025-11-10 vintage; any gap is then
documented with both numbers and row counts, as p8-resource-2 did, and those ids stay on the P8
path (reproduction only).

## 5. Loaders

- `bondres1.parse_sdmx_csv` reads the export (plain or with labels; code columns by name; FREQ
  M; measures IRLT, IR3TIB, IRSTCI; areas mapped to P8's two-letter codes; a second series key
  or a second value for one month fails loudly). `load_open(root)` reads every CSV in
  `<cache root>/<BOND_RES1_FINMARK_PIN>/` and fails with a clear message if none is there.
- `long_x_build.p8v` and `has` read an id from the open copy only when it is in
  `bondres1.SWITCHED` (id -> last month kept, the P8 copy's last observation). Empty now; the
  next step fills it from the check's output for the ids whose gates reproduce to 1e-10.
  Everything else stays on the P8 path, reproduction only.
- `inflmemxc1.load_cpi(markets)`: the P8-free part of `load` (BIS CPI); `load` uses it, so its
  output is unchanged; `affinetp1.main` reads only it (W74).

## 6. What stays quarantined; not done

- W63, W66, W78 (ten-year yield and short rate) and W76 (short rate): P8 path, reproduction
  only, until the hand download lands and the check passes.
- W70 and R76: also need Norway's quarantined curve files (owner's hand download from a Tier 1
  host); until then not re-runnable at all. Their recorded results stay usable as results.
- The long_x panel's other publisher A uses (AU, NZ, EUR lines) and publisher B: not in the
  bond family; the hand download includes AU, NZ and EA20 so a later lane can switch them.

## 7. Requests and downloads

Four robots.txt requests (www.oecd.org, data-explorer.oecd.org and its redirect target,
sdmx.oecd.org), 3 s apart. No data request, no terms page, no P8 host, no Yahoo host. Nothing
committed but code, tests and statistics.

## 8. Follow-ups

- CoS: hand-download item (private repo, `private/grimstrade/bond-resource-1-handdl.md`).
- Next lane once the file is on disk: run `uv run python -I research/lib/bondres1_check.py`,
  fill `bondres1.SWITCHED` for the ids whose gates reproduce, record the gaps.
- Owner (only if W70/R76 must be re-runnable): Norway's five curve files by hand.
