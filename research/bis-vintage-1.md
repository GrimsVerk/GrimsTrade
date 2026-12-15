# bis-vintage-1: dated open snapshots of the BIS bulk files

Lane bis-vintage-1, 2026-12-09 (data tooling; card `research/cards/bis-vintage-1.md`, pushed
before any comparison number). Follows p8-resource-2 section 8. No new mechanism, no gate, no
reading re-scored or withdrawn: **counts unchanged**. Tool and reader
`research/lib/bisvintage.py`, tests `tests/test_bisvintage.py`, comparison
`research/results/bis-vintage-1.md`.

## 1. Result in short

- **The first open BIS vintage exists**: `<cache root>/bis-vintage/2026-12-09/`, six bulk files
  (7.45 MB) plus robots.txt and the two terms pages (0.48 MB), sha256 manifest, `complete.json`,
  verified. Ten requests, 4 s apart per host. Nothing raw committed.
- **An as-of reader**: `bisvintage.snapshot_for(as_of)` / `file_for(as_of, flow)` give the newest
  complete snapshot dated on or before the as-of date. No snapshot, an incomplete newest folder,
  a missing file or a hash mismatch raises; it never falls back silently to an older folder.
- **No differences** against the earlier copies: total credit, debt service and credit gaps
  (data-wide-3, 2026-12-08) and property prices (p8-resource-2, 2026-12-09) are byte-identical
  (0 differing values of 189,532 / 7,248 / 24,752 / 35,892 observations). The policy-rate file
  also equals policy-rate-xc-1's copy of the same day.
- **What it fixes, and when**: W53-W55 stay reproduction-only; nothing can recreate past BIS
  vintages. From now on a gate whose decision dates fall after a snapshot can read open,
  dated values for these series. The vintage calendar is as fine as the snapshot habit
  (section 6).

## 2. Source: robots.txt and terms (re-read 2026-12-09 17:54 UTC, before the first data request)

Generic User-Agent `grimstrade-research/0.1`, no contact address. The copies read are saved in
the snapshot's `meta/` folder (sha256 in its manifest); the tool re-reads both every run.

- **robots.txt, data.bis.org**: `User-agent: *`, `Allow: /`; Disallow only for query views
  (`/*filter=`, `/*sort=`, `/*q=`, `/*rows=`, `/*cols=`, `/*page_size=`, ...). No AI agent named,
  no crawl delay. `/static/bulk/` and `/help/legal` allowed. Robots tier: none (open paths).
- **robots.txt, www.bis.org**: `User-agent: *`; Disallow for admin, search, user and
  `/sites/default/files/` style paths; `/about/terms-conditions` allowed. No AI agent named, no
  crawl delay.
- **Terms of use of BIS statistics** (https://data.bis.org/help/legal, read 2026-12-09): "The
  use of the statistics is unrestricted, provided that: if the statistics are reproduced, the
  BIS must be cited in your publication or product as the source of the statistics; ... your
  use of the statistics must not be potentially misleading, for example by implying
  endorsement or affiliation with the BIS ... No other use is permissible." The page's API
  section (we use the bulk files, not the API) adds that the BIS "reserves the right to limit or
  suspend any user's IP address access to the APIs". No clause against automated access found.
- **BIS website terms** (https://www.bis.org/about/terms-conditions, read 2026-12-09): "Users
  may download, display, print out, photocopy or redistribute any BIS Material for
  non-commercial purposes."
- **Ruling**: open, cite the BIS (as p8-resource-1, data-wide-3, p8-resource-2 and
  policy-rate-xc-1). Our use (local, non-commercial research; statistics only in public; raw
  files never committed) fits.

**Citation**: Bank for International Settlements, BIS Data Portal bulk downloads: total credit
statistics, selected residential property prices, long series on consumer prices,
central-bank policy rates, debt service ratios and credit-to-GDP gaps (snapshot of
2026-12-09). No endorsement by or affiliation with the BIS implied.

## 3. The tool (`research/lib/bisvintage.py`)

- **File list** (`FLOWS`; the files the house reads: p8-resource-2, data-wide-3, long-macro,
  policy-rate-xc-1): `WS_TC`, `WS_SPP`, `WS_LONG_CPI`, `WS_CBPOL`, `WS_DSR`, `WS_CREDIT_GAP`, each
  `https://data.bis.org/static/bulk/<flow>_csv_flat.zip`. data-wide-3's global-liquidity file
  `WS_GLI` is not in the brief's list and is left out (add it to `FLOWS` if a gate needs it).
- **Folder**: `<cache root>/bis-vintage/<UTC date>/`, `manifest.jsonl` (file, url, bytes, sha256,
  UTC), `meta/` (robots and terms copies), `complete.json` written last.
- **Each run, before any data request**: robots.txt of both hosts (must be a real plain-text
  file, not a block page); a Disallow for our agent or for a named Claude/Anthropic agent stops
  the run; every Disallow in a group for `*`, our agent or a Claude/Anthropic agent is also
  checked conservatively, wildcards included (the standard-library parser stops at the first
  match, so data.bis.org's leading `Allow: /` would hide any later Disallow; review fix
  2026-12-09); a crawl delay is honoured, minimum 4 s between requests to one host. The two
  terms pages must still carry the quoted sentences, else the run stops for a fresh reading by
  hand.
- **Idempotent**: a complete folder makes no request and is only re-verified; a partial one is
  filled (files already listed are hash-checked, not fetched again); a non-200 or non-zip answer
  leaves the folder incomplete; a file failing its hash stops the run. Nothing is overwritten or
  deleted (a download lands as `.part-<time>` and is renamed).
- **Commands** (run under the open audit): `uv run python -I research/lib/p8audit.py
  research/lib/bisvintage.py snapshot` (today's vintage), `... meta` (robots and terms only),
  `... verify` (re-hash every snapshot), `... compare [as-of]` (section 5's table).
- **As-of semantics**: a snapshot's date is the UTC day we fetched it, not the BIS release
  date. A value published between two snapshots is first seen at the later one, so the
  reader can be stale (up to the snapshot gap) but never early, provided as-of is a UTC date
  and the day before the decision. A rule deciding at moment T asks for as-of (UTC date of T)
  - 1: a fetch at 23:59 UTC on D is dated D, so it is after any open on D, and after a far-east
  open whose local date is D + 1 (00:00 UTC on D + 1 is 09:00 in Tokyo); as-of = T's UTC date
  minus one excludes both, as-of = T's own or local date does not. A run that crossed midnight
  would put next-day fetches in folder D, so the CLI starts no run after 23:45 UTC.
- **Tests** (15, offline, fake web and clock): request order (robots, terms, data), counts,
  the delay, re-run makes no request, partial day filled without re-fetching, corrupted file
  stops run and reader, named-AI-agent Disallow, block page, wildcard rules (ours and another
  agent's), crawl delay, changed terms, meta-only, the reader's newest-on-or-before choice,
  no snapshot before the date, no fall-back past an incomplete folder, a flow missing from the
  snapshot, and the comparison counts.

## 4. The first vintage (2026-12-09)

| File | bytes | sha256 | fetched (UTC) |
|---|---:|---|---|
| `WS_TC_csv_flat.zip` | 1,823,953 | b63b150d...26713 | 17:55:46 |
| `WS_SPP_csv_flat.zip` | 306,089 | 625ddca4...bc0f2 | 17:55:50 |
| `WS_LONG_CPI_csv_flat.zip` | 874,118 | 45fb4770...15426 | 17:55:54 |
| `WS_CBPOL_csv_flat.zip` | 4,151,763 | 780aa015...9a6fc | 17:55:59 |
| `WS_DSR_csv_flat.zip` | 40,238 | 617300c0...c0e2a | 17:56:03 |
| `WS_CREDIT_GAP_csv_flat.zip` | 255,277 | 3c46cd65...415b7 | 17:56:07 |

Plus `meta/`: the two robots.txt copies (496 and 2,486 bytes) and the two terms pages (348,250
and 127,728 bytes). A second run the same day made 0 requests and re-verified all ten hashes.

## 5. Comparison with the earlier copies (statistics only; `research/results/bis-vintage-1.md`)

| BIS file | earlier copy | observations in both | only old / only new | values differing | series changed |
|---|---|---:|---|---:|---:|
| total credit | data-wide-3, 2026-12-08 | 189,532 | 0 / 0 | 0 | 0 of 2,266 |
| debt service ratios | data-wide-3, 2026-12-08 | 7,248 | 0 / 0 | 0 | 0 of 66 |
| credit-to-GDP gaps | data-wide-3, 2026-12-08 | 24,752 | 0 / 0 | 0 | 0 of 132 |
| property prices | p8-resource-2, 2026-12-09 | 35,892 | 0 / 0 | 0 | 0 of 244 |

All four are byte-identical (same sha256), so no country-level detail exists to report. The
BIS did not republish these files between the copies (up to 41 hours apart).

## 6. Proposal: a monthly snapshot (not implemented; question in the hand-back)

Why monthly: the credit, debt-service, credit-gap and property-price files change at the BIS
quarterly releases (roughly early March, June, September and December), CPI and policy rates
monthly or more often. A monthly snapshot puts every quarterly revision into a vintage at most
about a month after it appears, which is finer than the gates' quarterly decision calendar. A
missed month makes the as-known values staler, never early (section 3), so a gap is harmless
for honesty.

Options:

1. **Scheduled GitHub workflow: not recommended.** The snapshot must persist, and owner data
   rule 2 (CoS 2026-12-08 05:55) forbids persisting downloaded data on GitHub in any form
   (artifacts, caches, releases). A workflow could only fetch and throw away; the store has to
   live under the desktop's cache root.
2. **Desktop timer (recommended)**: a user-level scheduled job on the desktop, once a month (say
   the 12th, 06:00 UTC), running `uv run python -I research/lib/p8audit.py
   research/lib/bisvintage.py snapshot` then `... verify` in the main clone, log to the cache
   root. Machine setup, so the CoS's (or the owner's) call. The tool's robots and terms checks
   stop it cleanly if the BIS changes its rules.
3. **Manual habit**: the CoS (or a monthly lane) runs the same two commands in the first half
   of each month and notes the folder in `next-steps.md`. No setup; relies on memory.

Either way, a `next-steps.md` follow-up checks each new folder with `compare` against the
previous one and records the revision counts, which give the first measure of how much the BIS
revises these series between releases.

## 7. Requests and downloads

data.bis.org: robots.txt 2 (meta run, snapshot run), `/help/legal` 2, bulk files 6.
www.bis.org: robots.txt 2, terms page 2. Total 14 requests, 4 s apart per host; 7.93 MB on
disk under `<cache root>/bis-vintage/2026-12-09/`. No P8 host, no Yahoo host, no other host.
All runs under `research/lib/p8audit.py` (exit 0, nothing refused).

## 8. Follow-ups

- Scheduling choice (section 6): CoS.
- Each new snapshot: `compare` against the previous one; note the revision counts.
- WIDER: add `WS_GLI` (global liquidity) and the exchange-rate file `WS_XRU` (data-wide-4
  and reversal-3rd-1 read it) to `FLOWS` if a gate needs them; one line each.
- A gate built on these series after a few snapshots: read with
  `bisvintage.file_for(decision_date - 1 day, flow)` and state the vintage calendar on its card.

## 9. Notes

- **2026-12-09 (custody-notes-1, CoS ruling 19:30 UTC): cadence until the owner decides.** No
  desktop timer is set up until the owner says yes (his yes/no on timers is pending). Until then
  a lane takes the dated snapshot whenever a lead runs near the 12th of the month, with the
  commands of section 3 (`snapshot`, then `verify` and `compare`), so snapshot dates are
  irregular. A late or missed month only makes the as-known values staler, never early
  (section 3); a gate reading these files states the actual snapshot dates on its card.
- **2026-12-09 19:25 UTC (custody-notes-1): today's dated snapshot.** Run under the open audit
  (`p8audit.py`, exit 0, nothing refused). Today's folder `<cache root>/bis-vintage/2026-12-09/`
  already existed, complete, from this lane's first run (17:55 UTC), so the tool made **0
  requests** (no robots, terms or data request) and re-verified it: all ten hashes as in
  section 4, `verify` "2026-12-09 ok". `compare` gives the same counts as section 5 (0 values
  differing in all four files). Snapshots on disk: one (2026-12-09). The next new folder is the
  first run on a later UTC date, near 2027-01-12.
- **2026-12-09 (review-nits-1): six then, seven now.** Section 1's "six bulk files" is right for
  the 2026-12-09 snapshot, which holds six. Since cycle-fx-modern-1 added `WS_XRU` (US-dollar
  exchange rates) to `FLOWS` the tool fetches seven, so the next new folder holds seven (about
  10 MB more); the 2026-12-09 folder stays as it is and has no `WS_XRU` (`file_for(..., "WS_XRU")`
  on it raises). Section 8's WIDER item for `WS_XRU` is done; `WS_GLI` is still open. The
  docstring of `research/lib/bisvintage.py` now says so. Re-checked under `p8audit.py` (exit 0):
  `verify` "2026-12-09 ok" and `compare 2026-12-09` gives section 5's counts unchanged.
