# bond-resource-1: an open copy of the bond-family inputs (publisher A's monthly rates)

Design note (data compliance and reproduction; follows p8-exit-1, p8-resource-1, p8-resource-2
(PR #541) and the CoS ruling of 2026-12-09 08:55 on P8-origin data). No new mechanism, no gate,
no re-score of any reading: **counts unchanged**.

## Why

The bond family W63, W66, W70, W74, W76, W78 and R76 reads its bond inputs through
`inflmemxc1.load()`, which takes publisher A's monthly ten-year yields (`IRLTLT01<cc>M156N`) and
the local short rates (publisher A's three-month interbank and call-money rates, publisher B's
bill and discount rates) from P8's 2025-11-10 vintage via `long_x_build.p8v`. Under the 08:55
ruling those copies may be read only to re-run a gate and check its recorded number. Publisher
A (P12) is open with attribution, but its own downloads are by hand only (CoS 2026-12-08 11:42:
"direct OECD Data Explorer downloads by hand only (no agent)").

## Plan (fixed before any comparison number)

1. Re-read publisher A's robots.txt (each host, one request, checked to be the real file) and
   its terms today. If the terms page refuses scripts, or the ruling says hand download only,
   no data request is scripted: a CoS hand-download item (exact dataset, series, countries,
   format, target folder `~/data/grimstrade/manual-<date>/`) goes into the private repo.
2. Map, per gate, which P8-origin inputs sit on the path to its gate t (code reading, no
   number).
3. A loader for the hand-downloaded file through a new `snaps` pin, keyed by the old P8 ids, and
   a check script, ready before the file exists:
   - per series: months in both, only in P8, only in the open file, months differing by more
     than 1e-9, largest absolute gap (statistics only, no raw row printed);
   - per gate: the gate t and row count computed with the gate's own code from the P8 copy
     (reproduction, `GRIMSTRADE_P8_REPRODUCE=<gate>`) and again with the open series swapped
     in. Pass when |t_open - t_P8| < 1e-10 and the row counts agree; otherwise both numbers,
     both row counts and the cause (vintage difference) are recorded, as p8-resource-2 did.
   The P8-side reproduction runs now (it needs no new file); the open side runs when the file
   lands.
4. Only ids whose gates reproduce exactly are switched to the open copy (behind the pin); the
   P8 path stays only behind the reproduction flag. With no file on disk, nothing is switched.

Outputs: `research/bond-resource-1.md`, a DECISIONS entry, offline tests, one `note` row in
`tries.md`. No data file committed.
