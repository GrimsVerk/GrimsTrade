# held-rows-rebuild-2: no open route rebuilds W73 / R73 (the Dallas Fed real-time OECD files end with the 1998-11 vintage), and W51's Board G.19 archive is open to scripts but prints too few months per release for W51's one-vintage dose

**Verdict, plainly:**
- **W73 / R73: no rebuilt row.** The Dallas Fed Real-Time Historical Database for the OECD ends,
  for unemployment, with the **1998-11** vintage (checked on the US file, `usunemp.xls`): 148 issue vintages
  1962-02 .. 1998-11, quarterly observations 1956Q1 .. 1998Q3. W73 reads monthly harmonised
  unemployment vintages from **2013-06** to 2024-10 (and the 2013-06-03 vintage for its earlier
  months), R73 the 2025-11-30 vintage. Not one vintage W73 or R73 reads is in this database, so
  there is nothing to rebuild from it: **no card, no rebuilt t, no power number** (none was
  computed). W73 / R73 stay held; their only open route left is publisher A's own revisions
  database (fetch-list item 5, owner by hand).
- **W51: the Board's site allows the fetch, but the archive does not give W51's dose.** The
  Board's `robots.txt` does not exist: the server answers **HTTP 404** (the 81,196-byte "Page not
  Found" page saved by inputs-wide-1 is that answer, not a block page), so no robots rule
  applies. The terms: public domain, "may be copied and distributed without permission", cite the
  Board; no clause on scripts or automated access. **Not Tier 1, not Tier 2: scripts allowed.**
  But each archived release prints only **13 periods** of revolving credit (1996: thirteen
  months; 2025: five year-ends, five quarters and three months), while W51's dose needs **73
  months from one vintage** (12-month growth now minus its mean over the previous 60 months).
  A rebuild would have to chain releases (each vintage = the previous one overwritten by the
  months a release prints), which misses the back revisions the Board announces but does not
  print in the release (its revisions page: 2013-10 and 2015-05 revisions back to 2006, seasonal
  factor updates). That would be a rebuilt row with a known gap, not a cure. **Fetch plan below;
  the full fetch waits for the lead's go** (and the lead's call on whether a chained dose is
  worth one).
- **No P8 fetch, no P8-origin file opened.** Every script step ran under the audit hook
  (`research/lib/p8audit.py`), `GRIMSTRADE_P8_REPRODUCE` unset, exit 0 each time. No gate, no
  re-score, no aggregate or count change.
- **No power figure** is computed or quoted here, so the CoS ruling that power figures state
  their IR scale (per row or pooled per-period portfolio IR, #575) has nothing to apply to.

Meta lane `held-rows-rebuild-2`, 2026-12-09 (UTC). Brief: the two WIDER follow-ups of
held-rows-rebuild-1 (#561, section 3 and "Follow-ups"), from `main`, not stacked on #561 (still
open at the time of writing). Code: `research/lib/heldrebuild2_fetch.py` (robots, terms, named
files), `research/lib/heldrebuild2.py` (vintage coverage of a Dallas Fed sheet: counts and spans,
no values); test `tests/test_heldrebuild2.py`.

## 1. Robots and terms (read before any data request)

All copies under `<cache>/held-rows-rebuild-2/2026-12-09/` with manifest lines (sha256); each
`robots/` and `terms/` copy has a `.status` file with the HTTP status and content type.
Generic User-Agent, no contact address, at least 5 s between requests.

| Host | robots.txt (read 2026-12-09) | Terms (read 2026-12-09) | Class |
|---|---|---|---|
| `www.dallasfed.org` | HTTP 200, the real file (177 bytes, "last update: Wednesday, October 12, 2016"): `User-agent: *` with Disallow `/api/`, `/Search`, `/forms/`, `*forms` only; names no AI agent; the data path `/~/media/documents/research/international/oecd/` is open | Terms of Use (`/fed/disclaimer`): "Reproduction of the Bank's information, data, or materials contained herein may be made without limitation as to quantity, provided it is not distributed for the purpose of private gain and is appropriately credited to the Bank." No clause on scripts or automated access | open (ruled open 2026-12-08); small named files by script |
| `www.federalreserve.gov` | **HTTP 404**, `text/html`, 81,196 bytes: no robots.txt exists. Under the robots standard (RFC 9309, 2.3.1.3) an unavailable (4xx) robots.txt means no rule applies. The earlier saved copy is this same answer | Disclaimer (`/disclaimer.htm`): "Unless otherwise indicated, information on Board's website is in the public domain and may be copied and distributed without permission. Please cite to the Board as the source of the information." Also: unlawful to "intentionally cause damage" to it; the site is monitored. No clause on scripts or automated access | **not Tier 1, not Tier 2**: scripts allowed at a polite rate (no crawl delay given; 5 s used) |

## 2. W73 / R73: Dallas Fed coverage

Fetched one named file: `usunemp.xls` (398,848 bytes, HTTP 200), the US page's unemployment rate
file. Read by `heldrebuild2.py` (metadata only):

| File | Sheet | Vintages | First .. last vintage | Observations |
|---|---|---:|---|---|
| `usunemp.xls` | Unemployment Rate | 148 | 1962-02 .. 1998-11 | quarterly, 1956Q1 .. 1998Q3 |

The database is the archive of OECD Main Economic Indicators issues behind Fernandez, Koenig and
Nikolsko-Rzhevskyy (2011); inputs-wide-1 found the same end (1998) for the money supply and
industrial production files of all 26 countries. One file settles it, so no other country's file
was fetched: W73 needs vintages from 2013-06, R73 the 2025-11-30 vintage, and the database stops
14 years earlier. (Its observations are also quarterly, while W73 reads monthly rates.)

What would still rebuild W73 / R73: publisher A's revisions database for the harmonised
unemployment rates (fetch-list item 5; its Data Explorer shows a human check: owner by hand).

Cite: Real-Time Historical Database for the OECD, Federal Reserve Bank of Dallas; underlying data
OECD Main Economic Indicators.

## 3. W51: the Board's G.19 release archive

Named sample fetched (5 requests after robots and terms): the G.19 index page
(`/releases/g19/`), its date list `releaseDates.json` (the index page builds its archive links
from it), two release pages (`/releases/g19/19961206/`, `/releases/g19/20251007/`) and the
revisions page (`/releases/g19/revisions/`).

Found:
- The archive lists **367 releases, 1996-06-11 .. 2026-12-07**, one a month (seven in 1996,
  twelve every year after). Address pattern `https://www.federalreserve.gov/releases/g19/<YYYYMMDD>/`.
- **Two formats.** 1996-12-06: a `<pre>` text table (13,252-byte page); revolving credit,
  seasonally adjusted, billions, **13 months** (1995-10 .. 1996-10, revised marks "r", newest
  "p"). 2025-10-07: HTML tables (134 KB); revolving credit levels for **2020-2024 year-ends, five
  quarters and three months** (13 cells). The year the format switched was not looked up (a full
  fetch would show it).
- **The revisions page** announces back revisions that the releases do not print in full, e.g.
  2013-10-07 and 2015-05-07 (back to 2006-01; seasonal factors and benchmarks).

Why this does not give W51's dose: wide-32's dose is H(e) = g(L) - mean of g(L - 60) .. g(L - 1),
g the 12-month log growth, **all from one vintage**: 73 monthly levels of one vintage. A release
prints 13 periods. The only way to a monthly vintage panel from the archive is chaining (start
from one full series, overwrite with each release's printed months), which carries any revision
the release does not print (benchmarks, seasonal factors) into the wrong months. A row built that
way would be a **rebuilt row** with that gap stated, never a cure (the cure bar is the recorded t
to 1e-10 on the same rows; gate-power-cure-1). The chain also needs a full starting series as
known at 1996-12 (W51's months before 1996-12 use the first vintage's history back to 1968), which
the archive does not hold either.

**Fetch plan (needs the lead's go; not run):**
- Pages: the release pages for vintages known at month ends 1996-12 .. 2025-10 plus 2025-11 (as
  W51), **348 releases** (1996-12-06 .. 2025-11-07); 2 already on disk, so **346 requests**.
- Gap: **5 s** between requests (no crawl delay set; robots 404): about **29 minutes**; size
  about 13-135 KB a page, under **40 MB** in all.
- Addresses: `https://www.federalreserve.gov/releases/g19/<date>/`, dates exactly as listed in
  `releaseDates.json` (on disk). Generic User-Agent; one process; skip existing files; manifest
  line each. Code: add the dates to `heldrebuild2_fetch.py` (stage `g19`), nothing else.
- Before the fetch, the lead decides whether a chained, gap-stated dose is worth a rebuilt row at
  all; if not, W51 stays held with no open route (the Board publishes no vintage file of its own).

No browser item is needed for the Board (scripts allowed).

Lead 2026-12-09: no-go on the G.19 archive fetch; W51 stays held with no open route (the Board publishes no vintage file; a chained dose would miss unprinted back revisions).

## Follow-ups

- LEAD: go / no-go for the G.19 archive fetch (346 pages, about 29 minutes) and for a chained
  W51-rb dose with its stated gap.
  Lead 2026-12-09: no-go on the G.19 archive fetch; W51 stays held with no open route (the Board publishes no vintage file; a chained dose would miss unprinted back revisions).
- W73 / R73: no open route by script; publisher A's revisions database stays the owner's hand
  item (fetch-list item 5).

## Rows in `tries.md`

One note row (no gate, no count change).
