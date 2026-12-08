# fred-resource-1: re-source the public-domain US series that came via FRED

Design note (data compliance, follows fred-exit-1, PR #406). No new mechanism, no gate, no try
row, no re-score: counts unchanged. (Wording revised 2026-12-08 ~05:45 UTC for the owner data
rules: data is never deleted, the FRED copies are kept, not used; non-free data is not named.
The plan's steps are unchanged.)

## Why

fred-exit-1 retired FRED/ALFRED (their terms forbid caching) and found about 1,000 cached
FRED-origin files feeding about forty records and shared code (`macro.py`, the `long_x` /
`long_macro` panels, `pooled2`, gate-null tools). For the shared code to stop reading FRED
copies, its public-domain inputs must come from their publishers.

## Plan (fixed before any comparison number)

1. Inventory per FRED id (from `research/fred-exit-1.md` section 2): publisher, primary URL,
   licence/terms clause, status. Third-party series (non-US-government publishers) are NOT
   re-sourced here: terms status only, no downloads.
2. Primary sources, robots.txt and terms read before the first request to each new host:
   Federal Reserve Board release/DDP files (H.15 via `fedh15.py`, H.4.1, H.8, H.10, Z.1, G.17,
   G.19, H.6), BLS flat files (project contact from `<private_dir>/contact.toml`, read only in
   fetch code, never printed), DOL, Census, BEA, EIA, Treasury, where time allows; shared
   loaders first.
3. One loader module keyed by the old FRED id (`research/lib/fredsub.py`), offline tests with
   fixtures.
4. Reproduction check per series against the quarantined FRED copy, statistics only (no raw
   rows printed): days in both, days on one side only, max absolute difference; differences are
   explained (units, revisions after the FRED vintage, re-dating), not hidden.
5. Switch the shared loaders (`long_x_build.alfred`, the data-long-4 US CPI, `macro.py` market
   series) to the new sources, behaviour-preserving: show for three old gates that their inputs
   are identical, or explain each difference. No gate is re-run or re-scored.
6. ALFRED vintages: primary vintage archives (private dataset P6, release
   archives) where they exist; otherwise the as-known cells are marked "not reproducible:
   vintages retired" in an appended note.
7. Output `research/fred-resource-1.md` (table: FRED id, publisher, primary URL, terms, status,
   records affected) and the list of cache folders whose public-domain series are re-sourced.
   No cache file is touched by this lane (kept, not used).

Downloads capped well under 2 GB; sizes noted in the record.
