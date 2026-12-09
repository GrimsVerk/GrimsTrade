# p8-resource-2: open copies of the W50 and W53-W56 inputs

Lane p8-resource-2, 2026-12-09 (data compliance and reproduction; card
`research/cards/p8-resource-2.md`, pushed before any comparison number). Follows p8-exit-1,
p8-resource-1 and the CoS ruling of 2026-12-09 08:55 on P8-origin data. No new mechanism, no
gate, no reading re-scored or withdrawn here: **counts unchanged**. Check code
`research/lib/p8resource2_check.py`, output `research/results/p8-resource-2.md`, open-copy
reader `research/lib/p8resource2.py`, tests `tests/test_p8resource2.py`.

## 1. Result in short

- **Every recorded gate t reproduces** from the inputs its run read (table in section 3): W50
  +0.392313497017 (534 rows), W53 -2.712228933248 (3,114), W54 -1.200999349127 (3,077), W55
  -1.367272543435 (2,500), W56 -2.237795940432 (2,615); each equals the gate-null row to its two
  decimals and its row count exactly. W50 and W53-W55 were read from the quarantined P8 copies
  under `GRIMSTRADE_P8_REPRODUCE` (this check only).
- **W56 needs no P8 copy for its gate**: its dose is the Dallas Fed International House Price
  Database (IHPD), whose release files house-value-1 fetched from the Dallas Fed itself. The gate
  t above is computed on that open copy. Only two of W56's shown cells (W55's and W53's doses as
  controls) read P8 vintages.
- **The three BIS series have an open copy**: household and non-financial-corporate credit to
  GDP (BIS total credit, held by data-wide-3) and real residential property prices (BIS selected
  property prices, fetched here, one file of 306 kB). Source test passed (section 2).
- **W53-W55's gate t cannot be reproduced from the open copy to 1e-10**, because the gates'
  as-known doses are built from P8's dated vintages (a first vintage plus 38 quarter-end
  vintages per market; 840, 840 and 1,008 market-vintages) and the BIS bulk file is one
  current vintage. Both numbers, same rows, with the open copy's values on the gates' own
  as-known calendar: W53 -2.7122 against -2.7166 (gap 0.0044), W54 -1.2010 against -1.5666
  (gap 0.37), W55 -1.3673 against -1.2157 (gap 0.15). The gaps are revisions the BIS made
  after P8's vintages (section 4).
- **Stays quarantined**: W50's patent counts (publisher C, P14: the origin's per-country tables
  are no longer on its site, no open copy found), and the as-known vintage design of W53-W55
  (no open vintage archive). Not done: the ten-year yields behind the bond gates (section 6).

## 2. Sources: robots.txt, terms, ruling (read 2026-12-09, before any request for data)

Generic User-Agent `grimstrade-research/0.1`, no contact address.

| Series (gates) | Origin publisher | robots.txt (2026-12-09) | Terms quote (page, read 2026-12-09) | Ruling |
|---|---|---|---|---|
| Household credit to GDP `Q.<cc>.H.A.M.770.A`, corporate credit to GDP `Q.<cc>.N.A.M.770.A` (W53, W54; controls in W54-W56 shown cells) | BIS, total credit statistics | data.bis.org: `User-agent: *`, `Allow: /`; disallows only query views (`filter=`, `rows=`, `cols=`, `q=`, ...); `/static/bulk/` allowed; no AI agent named | "The use of the statistics is unrestricted, provided that: if the statistics are reproduced, the BIS must be cited in your publication or product as the source of the statistics; ... your use of the statistics must not be potentially misleading ... No other use is permissible." (https://data.bis.org/help/legal); "Users may download, display, print out, photocopy or redistribute any BIS Material for non-commercial purposes." (https://www.bis.org/about/terms-conditions) | **open, cite the BIS** (same as p8-resource-1 section 6 and data-wide-3) |
| Real residential property prices, 2010 = 100, `Q.<cc>.R.628` (W55; control in W56 shown cells) | BIS, selected residential property prices | as above | as above | **open, cite the BIS** |
| IHPD house prices and personal disposable income (W56 dose) | Federal Reserve Bank of Dallas | www.dallasfed.org: `User-agent: *`; disallows `/api/`, `/Search`, `/forms/`; the release files' path allowed | "Reproduction of the Bank's information, data, or materials contained herein may be made without limitation as to quantity, provided it is not distributed for the purpose of private gain and is appropriately credited to the Bank." (https://www.dallasfed.org/fed/disclaimer); the database page asks "that anyone wishing to use this dataset, modified or otherwise, acknowledge the source ... with a citation of the working paper" (https://www.dallasfed.org/research/international/houseprice) | **open, cite Mack and Martinez-Garcia (2011) and the Dallas Fed** |
| Utility patent grants by country (W50), `utility patent grants (P14, P8 copy)` | publisher C (P14) | allowed for the old table paths | the origin's per-country tables answer 404 (2026-12-09, as on 2026-12-02 in `research/patent-gate-1.md`) | **stays private and quarantined**: no open copy of the same counts found; see section 6 |

Citations, as the sources ask: Bank for International Settlements, total credit statistics
and selected residential property prices, BIS Data Portal bulk downloads (accessed 2026-12-08
and 2026-12-09). Mack, A., and E. Martinez-Garcia (2011), "A Cross-Country Quarterly Database
of Real House Prices: A Methodological Note", Globalization and Monetary Policy Institute
Working Paper No. 99, Federal Reserve Bank of Dallas (house-value-1's cached IHPD releases).

## 3. Reproduction (`GRIMSTRADE_P8_REPRODUCE=W50,W53,W54,W55,W56`, run 2026-12-09)

Same code as each gate (functions of `patentgate1`, `hhcredit1`, `corpcredit1`, `houseprice1`,
`houseval1`), same French returns, same specs.

| Gate | input read | t, this run | rows | recorded t, rows | match |
|---|---|---:|---:|---|---|
| W50 `patent-surge` | P8 copies (reproduction flag) | +0.392313497017 | 534 | +0.39, 534 | yes |
| W53 `hh-credit` | P8 vintages (reproduction flag) | -2.712228933248 | 3114 | -2.71, 3114 | yes |
| W54 `corp-credit` | P8 vintages (reproduction flag) | -1.200999349127 | 3077 | -1.20, 3077 | yes |
| W55 `house-price` | P8 vintages (reproduction flag) | -1.367272543435 | 2500 | -1.37, 2500 | yes |
| W56 `house-value` | Dallas Fed IHPD releases (open) | -2.237795940432 | 2615 | -2.24, 2615 | yes |

The recorded t's are published to two decimals, so "match" is the two decimals plus the exact
row count; the 12-decimal values above are the reference for any later reproduction.

**Open BIS copy, W53-W55.** The gate design needs dated vintages, which the open copy does not
have. Two comparisons that the open copy can carry:

Gate design with the open copy's values on the gate's own as-known calendar (each cell ends at
the last quarter of the P8 vintage dated at the end of decision quarter d, or L = d - 3 before
the first as-known quarter, and is kept only where that P8 vintage held both ends of the
three-year change; P8 gives the calendar and coverage, the values are the BIS file's):

| Gate | gate t (P8 vintages), rows | open values on that calendar, t, rows | gap |
|---|---|---|---:|
| W53 | -2.712228933248, 3114 | -2.716585639910, 3114 | 0.0044 |
| W54 | -1.200999349127, 3077 | -1.566576143766, 3077 | 0.37 |
| W55 | -1.367272543435, 2500 | -1.215661870693, 2500 | 0.15 |

Each gate's shown "Latest-vintage dose (2025-11-30), L = d - 2" cell, the one-copy design:

| Gate | recorded cell | P8 2025-11-30 vintage, t, rows | open BIS copy, t, rows | gap |
|---|---|---|---|---:|
| W53 | -2.70, 3128 | -2.697160752693, 3128 | -2.630142511396, 3128 | 0.067 |
| W54 | -1.67, 3092 | -1.666069377225, 3092 | -1.656050751258, 3092 | 0.010 |
| W55 | -1.81, 3537 | -1.810989022455, 3537 | -1.829770613583, 3537 | 0.019 |

The verdicts stay the recorded ones (W53 a kill-only pass killed by R53; W54 and W55 fail).
The placebo ranks were not computed on the open copy: that would be a new reading, not a
reproduction.

## 4. Why the open copy differs (vintage difference)

Values, P8's 2025-11-30 vintage against the BIS file of 2026-12-08/09, over each market's span
in the P8 vintage (21 markets):

| Series | quarters in both | only in P8 | only in BIS | differ (> 1e-9) | markets differing | largest absolute gap | largest relative gap |
|---|---:|---:|---:|---:|---:|---|---|
| Household credit, % GDP | 3806 | 0 | 0 | 1355 | 21 | 6.4 pp (IE 2019Q4) | 16% (IE 2024Q4) |
| Corporate credit, % GDP | 3739 | 0 | 0 | 1605 | 21 | 10.7 pp (IE 2024Q1) | 8.5% (IE 2024Q1) |
| Real residential property prices | 4631 | 0 | 0 | 3749 | 19 | 10.9 index points (DK 2022Q4) | 9.6% (DK 2022Q4) |

The coverage is identical (no quarter on one side only); the values differ by a year of BIS
revisions (GDP denominators and national credit data, and for property prices the deflator
and the national price series). The as-known gate is, by design, the right test for what
investors could know; a later lane that wants an open, vintage-faithful version needs an open
vintage archive (none found for these series) or must date its own snapshots from now on.

## 5. Loaders

- New open-copy readers: `hhcredit1.load_open()` (household credit), `gatenull5.load_w54_open()`
  and `panelepisodes1.load_w55_open()` (each gate's latest-vintage design, L = d - 2, on the
  BIS file), all through `p8resource2.load_open(kind, markets)`; pins `snaps.DW3_BIS_PIN`
  (total credit, held) and the new `snaps.P8R2_BIS_PIN` (property prices).
- The P8 vintage readers (`hhcredit1.load_vintages`, `corpcredit1.load_vintages`,
  `gatenull5.load_w54`, `panelepisodes1.load_w55`, `patentgate1.load_counts`) are left as they
  are on main: lane p8-slip-2 puts its read gate (`snaps.p8_guard`, flag
  `GRIMSTRADE_P8_REPRODUCE`) on exactly these readers, so this lane adds no second guard to
  avoid a conflict. Once p8-slip-2 is on main, the check here runs with the same flag.
- The open readers give one vintage only: the as-known gates W53-W55 are not re-pointed. Any new
  use of these series reads the open readers and states that its dose is a latest-vintage dose.

## 6. What stays quarantined; not done

- **W50 patent counts (P14)**: no open copy. The origin's per-country annual tables are gone from
  its site; an open recount from patent-level public files is possible but would be a new
  dataset (inventor-country assignment and withdrawn grants differ), not a reproduction. W50's
  recorded result (t +0.39, rank 4 of 13, surrogate rank 12 of 41: fail) stays usable as a
  recorded result; its inputs only for reproduction.
- **W53-W55 as-known vintages**: P8-only; reproduction only.
- **Ten-year yields behind the bond gates (W63, W66, W70, W74, W76, W78, R76), publisher A**:
  not done. Publisher A is open with attribution, but its own downloads are by hand only (CoS
  11:42 on 2026-12-08: no agent). Route: a browser/hand item for the CoS (publisher A's monthly
  long-term interest rates for the markets these gates use), then a lane like this one.

## 7. Requests and downloads

robots.txt: data.bis.org, www.bis.org, www.dallasfed.org and the patent publisher's host (one
each). Terms pages: 2 BIS, 2 Dallas Fed, 1 patent publisher, plus 2 table URLs (404). Data: one
BIS bulk file `WS_SPP_csv_flat.zip` (306,089 bytes, sha256 625ddca4...bc0f2, in
`<cache root>/p8-resource-2/bis/2026-12-09/` with `manifest.jsonl`). Nothing raw committed; no
P8 host, no Yahoo host.

## 8. Follow-ups

- CoS: confirm the P14 entry of the private registry (publisher identity of the W50 counts); see
  the lane's hand-back.
- Bond-yield inputs (section 6): CoS hand-download item, then re-source lane.
- A lane that wants open vintages of the BIS series: start dated snapshots of the BIS bulk files
  (quarterly), so later gates have their own as-known copies.
