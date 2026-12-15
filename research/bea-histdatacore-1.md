# bea-histdatacore-1: BEA's data is public domain and nothing in its terms bars scripts, but the release archive's own pages (`/histdata/`) are robots-disallowed; only `/histdatacore/` is open, and its root redirects there. No vintage was listed or fetched. The archive cannot hold a *different* "gate's own vintage" for W97, W102 or W48 unless their P8 copies were stale

**Verdict, plainly:**
- **Terms: open.** BEA's linking policy says: "unless stated otherwise, the information posted on
  the BEA Web site is in the public domain and may be used or reproduced without specific
  permission. A citation such as "Source: U.S. Bureau of Economic Analysis" would be
  appreciated." None of the policy pages read here has a term against automated access (section 2).
  This is the public-domain sentence that bea-fetch-1 (#583) did not find.
- **Robots: split.** apps.bea.gov's robots.txt (read again today, the real file, byte-identical to
  the 2026-12-09 copy) is `User-agent: *` / `Disallow: /` with `Allow: /histdatacore/` and a few
  other paths. No agent is named. But `https://apps.bea.gov/histdatacore/` answers **HTTP 307 to
  `https://apps.bea.gov/histdata/`**, and `/histdata/` is not on the Allow list. The archive's
  browsing pages therefore fall under the generic `Disallow: /`. **Tier:** for `/histdata/` this
  is the CoS's Tier 2 (a generic Disallow, no named agent): no scripted access. `/histdatacore/`
  stays open to scripts (no named agent, and the terms allow it), but only for URLs we already know.
- **What exists: not mapped.** The lane did not follow the redirect and guessed no URLs under
  `/histdatacore/`. So it has not seen which past releases the archive lists for NIPA 2.4.5,
  3.9.5, Fixed Assets 7.1 or the inventory tables (1AU2 and 1BU). From memory `[memory]`: the
  archive lists each NIPA release (advance, second, third, annual update) back to the late 1990s,
  with the tables as section files, and links the files from `/histdata/` pages to paths under
  `/histdatacore/`. Not verified; a browser item (section 4) settles it.
- **Fetched: no vintage file.** 11 requests, 9 files saved (robots copies of two hosts, seven
  policy pages and the redirect stub), 264,167 bytes. Two answers were lost to a cache-path
  collision in the lane's script and were requested again (section 1).
- **Cure lane for W97, W102 and W48 with the gates' own vintage: not opened by the archive.** All
  three gates used "today's vintage" (their records say so). The gates' P8 copies were fetched
  2026-12-02 (W48) and 2026-12-07 (W97, W102). The BEA vintage current then is the 2026-11-25
  NIPA release, the 2026-09-30 Fixed Assets release and the 2023-09-28 1AU2 table. That is the
  same vintage bea-fetch-1's interactive-table copy (fetched 2026-12-09) carries, and
  held-rows-rebuild-3 already ran the gates on that copy and missed the bar. The archive would only
  add *older* vintages. Those can cure a row only if its P8 copy was **stale**, that is, older
  than its fetch date (one of held-rows-rebuild-3's three explanations; it did not test them).
  If the gaps come from rounding or aggregation in the P8 copy, no BEA file cures them. W48's
  1.28e-10 miss is of that kind (the lead's ruling stands), so the archive does not help W48.
- **As-known doses** (what a market knew at each row's date) are a different design from the
  gate's. Built from the archive, they would be a new computation, counting toward N and carded as
  a new try, **not a cure** of a held row.
- No gate, no outcome read, no statistic of any gate computed. Counts unchanged.

Data lane `bea-histdatacore-1`, 2026-12-15 (UTC, about 14:45-15:15; requests 14:58-14:59). Brief: lead 4 (WIDER, data),
from bea-fetch-1's and held-rows-rebuild-3's follow-ups. Code: `research/lib/beahist1.py` (a
robots-checked fetcher for named URLs). Tests: `tests/test_beahist1.py` (offline). No card: this
lane computes no test number, only HTTP statuses, byte counts and quotes.

**Source.** U.S. Bureau of Economic Analysis, "Linking Policy", "Guidelines for Citing BEA",
"Privacy", "Data Dissemination Practices", "Policies and Information", "BEA's Support of Open
Data", https://www.bea.gov/ (accessed 2026-12-15). BEA has not reviewed or endorsed anything in
this repo.

## 1. Robots, requests and files

| Host | robots.txt (2026-12-15) | sha256 (first 16) | Named agent? | Paths this lane needs |
|---|---|---|---|---|
| apps.bea.gov | HTTP 200 text/plain, 335 bytes, 17 lines; `User-agent: *` `Disallow: /`, `Allow:` `/scb/ /eFile/ /efile/ /regional/bearfacts/ /histdatacore/ /fesac/ /well-being/ /api/ /API/ /international/factsheet/ /industry/factsheet/ /iTable/ /itable/ /regional/rims/rimsii/ /surveys/` | 02df0b86cbee06e4 | no | `/histdatacore/` allowed; **`/histdata/` disallowed** |
| www.bea.gov | HTTP 200 text/plain, 2,027 bytes; the standard Drupal file: `User-agent: *`, Disallow only `/core/`, `/profiles/` (except their css/js/images), READMEs, `/admin/`, `/search/`, `/user/...`, `/node/add/`, `/comment/reply/`, `/filter/tips`, oembed | 773fb8d35bb9a39d | no | policy pages allowed |

Both copies are the real files: text/plain, no markup, `User-agent` lines (the script's
`looks_like_robots` check). apps.bea.gov's copy has the same sha256 as bea-fetch-1's and
browser-list-1's. Robots are matched by RFC 9309 (the longest matching rule wins). Python's
`urllib.robotparser` takes the first match and would read `Disallow: /` before `Allow:
/histdatacore/` as a refusal, so `beahist1.can_fetch` does the matching itself (tested).

**Requests: 11**, one at a time, at least 5 s apart, GET only, generic User-Agent, no contact
address, no redirect followed. Every request passed `p8exit.refuse` and `beahist1.allowed`
(https; host apps.bea.gov or www.bea.gov; the saved robots copy allows the path for `*`,
`ClaudeBot` and `Claude-User`; apps.bea.gov only under `/histdatacore/`).

| # | URL | Status | Saved |
|---|---|---|---|
| 1-2 | apps.bea.gov and www.bea.gov `/robots.txt` | 200, 200 | `robots/<host>.txt` |
| 3 | www.bea.gov/about/policies-and-information | 200 | yes |
| 4 | www.bea.gov/help/guidelines-for-citing-bea | 200 | yes |
| 5 | apps.bea.gov/histdatacore/ | **307** to `https://apps.bea.gov/histdata/` (153-byte stub) | yes |
| 6 | www.bea.gov/open-data | 200 | yes |
| 7 | www.bea.gov/about/policies-and-information/linking | 200 | **no**: the folder name collided with page 3's file name, so the script stopped before writing |
| 8 | .../data-dissemination | 200 | **no**, same collision (the script fixed only half of it at first) |
| 9-10 | .../data-dissemination, .../privacy | 200, 200 | yes (flat names) |
| 11 | .../linking | 200 | yes (flat name) |

The script now writes flat file names (`/` becomes `~`), so a page can never collide with a
folder, and it creates the folder **before** sending a request (tested). The two lost answers were
public HTML pages, fetched again. They were never written to disk, so nothing downloaded was
deleted.

**Files.** `<cache>/bea-histdatacore-1/2026-12-15/`: 9 answers, each with a `.status` file
(status and content type), 264,167 bytes in all. Each answer has one line in the cache root's
sha256 manifest and in the folder's `SHA256SUMS`. Never committed, never deleted. Resume rule: the
script skips a file already on disk, so a resumed run does not fetch it again.

## 2. Terms (quotes, read 2026-12-15)

- **Linking Policy** (www.bea.gov/about/policies-and-information/linking, "Page last modified on
  5/9/18"): "Organizations are free to link to the BEA Web site (www.bea.gov), and unless stated
  otherwise, the information posted on the BEA Web site is in the public domain and may be used or
  reproduced without specific permission. A citation such as "Source: U.S. Bureau of Economic
  Analysis" would be appreciated." Also: "Any reference or link that you establish to the BEA Web
  site must not contain information that suggests such an endorsement or recommendation by BEA."
- **Guidelines for Citing BEA**: "Citations are appreciated and appropriate." For interactive
  data: "If applicable, identify the date of the estimates and the "vintage" of the estimate." and
  "The BEA interactive data application does not identify the "vintage" of an estimate. It only
  displays the most recently released data." (This is BEA's own statement of bea-fetch-1's
  one-vintage finding.)
- **Privacy** (modified 4/7/26): "For the protection of users of our Web site, we have safeguards
  in place to identify and prevent unauthorized attempts to access or cause harm to information
  and systems." Server logs keep IP address, browser, date and time, pages requested. This page
  has no term against scripted reading of public pages. Reading pages that robots allows, at 5 s
  intervals, is not an "unauthorized attempt to access".
- **Data Dissemination Practices** (12/19/25) is about simultaneous public release and pre-release
  access, not reuse. **Policies and Information** (2/5/26) lists no terms-of-use page. **Open
  Data** (4/17/24) lists the interactive tables, the API and the downloadable NIPA, underlying
  detail and Fixed Assets datasets. It names no archive and no use condition.
- **Not found:** a separate "terms of use" page, a licence other than the public-domain sentence,
  any rule against automated access. The archive's own pages (`/histdata/`) were not read
  (robots), so a notice on them is still possible. The browser item reports it if there is one.

**Tier decision.** BEA's data is OPEN in our sense: public domain, with citation and no
endorsement. apps.bea.gov names no agent, so it is not Tier 1. Paths the robots file allows
(`/histdatacore/`, `/iTable/`, `/scb/`, ...) are open to a polite script. **`/histdata/` (the
archive's index and release pages) is Tier 2**, a generic `Disallow: /`: no scripted access of
any kind from a lane, and the CoS browser agent may fetch a small number of named pages.

## 3. What the held rows would need from the archive

| Row | Gate (record) | Dose inputs | Vintage the gate used | Gap on BEA's current tables (held-rows-rebuild-3) | Archive vintage that could cure | As-known route |
|---|---|---|---|---|---|---|
| **W97** `shelter-share` | wide-59 | NIPA 2.4.5 annual line 50 Housing over line 1 PCE (Y known by June of Y+1) | "revised NIPA, today's vintage" (P8 copy fetched 2026-12-07) | t gap 4.3e-4; dose differs on all 944 rows, at most 0.0031 | only an **older** release (the 2025 annual update, or the releases between the 2026 annual update and 2026-11-25), and only if the P8 annual copy was stale | possible in principle: each annual update's 2.4.5 for Y. A new design, rows from the archive's first release |
| **W102** `public-capital` | wide-61 | NIPA 3.9.5 quarterly line 3 Gross investment over Fixed Assets 7.1 line 1 yearend stock | "today's NIPA and fixed-asset vintages" (fetched 2026-12-07) | t gap 0.013; dose differs on all 832 rows, at most 0.016 | an older 3.9.5 release and/or the **2025** Fixed Assets release (FA is annual; a stale stock copy would move every row) | before the 1996 comprehensive revision government investment was not published on its own (wide-61), so not before 1996; after it, a new design |
| **W48** `inventory-build` | wide-31 | Underlying detail 1AU2 (SIC, to 1997) + 1BU (NAICS), real M&T inventories, ratio-linked at 1997-01 | "latest vintage of a revised series" (fetched 2026-12-02) | t gap 1.28e-10 (bar 1e-10); dose differs on 140 rows, at most 8.6e-10 | **none**: the miss is input rounding, not a vintage (lead's ruling: stays not cured) | chained-dollar rebasing changes the whole history each comprehensive revision; underlying detail in the archive: unknown |

The cure bar (DECISIONS 2026-12-09; held-rows-rebuild-3's card) needs the gate's own dose: same
rows, t gap below 1e-10. A vintage *other* than the one the P8 copy carried cannot meet it. The
archive cures a row only if it holds exactly the numbers the P8 copy held, which means the P8
copy was an older BEA release than its fetch date suggests.

## 4. Browser item for the CoS (Tier 2, named pages only)

At most 4 pages, read only. Download nothing unless step 3 applies.
1. `https://apps.bea.gov/histdata/` (the root `/histdatacore/` redirects to). Record the
   archive's sections and any terms or notice on the page.
2. The National Accounts (NIPA) release list from that page. For each release from the 2025
   annual update (late September 2025) to 2026-11-25, record its date and label.
3. One release page from step 2 (the 2026-11-25 one). Record the file names and **full URLs**
   for section 2 (PCE), section 3 (government) and, if listed, Fixed Assets section 7 and the
   underlying detail (inventories), and say whether the file links point to `/histdatacore/...`
   (scriptable) or `/histdata/...` (browser only).
4. The Fixed Assets release list (2025 and 2026 releases, dates).

If the file URLs sit under `/histdatacore/`, a fetch lane can then fetch the named files by
script with `beahist1.py get <url> ...` (robots allows it, the terms allow it). Otherwise the
browser agent downloads them into `<cache root>/manual-<date>/bea-histdata/` with a sha256
manifest.

## 5. Design sketch of a cure lane (only if the browser item finds the files)

- **Card first**, before any number. Rows: W97 and W102 only (W48 excluded by the lead's ruling).
  The candidate vintages are fixed on the card in a stated order: for W97, NIPA 2.4.5 annual from
  each release between the 2025 annual update and 2026-11-25. For W102, NIPA 3.9.5 quarterly from
  the same releases crossed with Fixed Assets 7.1 from the 2025 and 2026 releases. All candidates
  are listed before any is run. Bar unchanged: same rows, t gap below 1e-10 against the recorded
  t (`results/gate-power.json`).
- **Matching without P8.** The open run reads only BEA's archive files. The P8 copies stay
  unread except under `GRIMSTRADE_P8_REPRODUCE=<gate>` to re-confirm the recorded t, as in
  held-rows-rebuild-3. Report the result for every candidate, not only the one that matches. Trying several candidates is
  a search over inputs for an exact reproduction, not over test statistics. A match at 1e-10 by
  chance is implausible. Still, the card says how many candidates were tried.
- **Outcome.** A candidate that meets the bar cures the row. That row's power row is then
  re-captured on the open copy (held-rows-rebuild-3's W96 steps). If none matches, the rows stay
  held and the record says the gaps are not a BEA vintage (rounding or aggregation in the P8
  copy). That closes the archive route for them.
- **Cost:** about 4 browser pages, then perhaps 6 to 12 named files (a few MB), then one short
  re-run lane on the existing code (`heldrebuild3`).
- **Expectation, stated plainly:** the stale-copy explanation is a long shot. The P8 copies were
  fetched after the last BEA release before the gates ran, from a mirror of BEA's own releases.
  W97's largest dose gap (0.0031 in ln) is of the order of one-decimal rounding of an early-year
  housing figure in billions (an estimate from memory of the 1940s level, `[memory]`; not checked
  here). So rounding or aggregation is at least as likely, and the archive cannot cure that.

## Follow-ups

- **CoS browser item** (section 4): four named pages of `apps.bea.gov/histdata/`.
- WIDER (only after the browser item, and only if the file links are listed): the cure lane of
  section 5 for W97 and W102. Card first.
- WIDER (optional, a new design and not a cure): as-known versions of W97 (annual-update vintages
  of 2.4.5) or W102 (after 1996), carded as new tries that count toward N, if anyone wants them.
- The public-domain sentence (section 2) can replace "A public-domain sentence was not found on a
  BEA page" in bea-fetch-1's source note in a later text pass (not edited here).

## Rows in `tries.md`

One note row (no gate, no outcome, no count change), following bea-fetch-1's precedent.
