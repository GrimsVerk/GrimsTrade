# bis-vintage-1: first BIS snapshot against the earlier copies, run 2026-12-09 17:57 UTC

Statistics only (no raw row). Command:
`uv run python -I research/lib/p8audit.py research/lib/bisvintage.py compare 2026-12-09`
(as-of reader: newest complete snapshot on or before 2026-12-09 = `bis-vintage/2026-12-09`).
Observation = (series key, period); differ = absolute gap > 1e-9, or present in one copy and
missing (empty, NaN) in the other.

| BIS file | earlier copy | series (old / new) | obs in both | only old | only new | values differing | series with any change | sha256 equal |
|---|---|---:|---:|---:|---:|---:|---:|---|
| total credit `WS_TC` | data-wide-3, 2026-12-08 00:36 UTC | 2266 / 2266 | 189532 | 0 | 0 | 0 | 0 | yes |
| debt service ratios `WS_DSR` | data-wide-3, 2026-12-08 00:36 UTC | 66 / 66 | 7248 | 0 | 0 | 0 | 0 | yes |
| credit-to-GDP gaps `WS_CREDIT_GAP` | data-wide-3, 2026-12-08 00:36 UTC | 132 / 132 | 24752 | 0 | 0 | 0 | 0 | yes |
| property prices `WS_SPP` | p8-resource-2, 2026-12-09 08:58 UTC | 244 / 244 | 35892 | 0 | 0 | 0 | 0 | yes |

Not in the brief's comparison, checked by hash only: today's central-bank policy rates
`WS_CBPOL` equals policy-rate-xc-1's copy of 2026-12-09 byte for byte; long consumer prices
`WS_LONG_CPI` has no earlier bulk copy in the cache (long-macro read it through the query
API, a different format).

Reading: the four files did not change between 2026-12-08 00:36 and 2026-12-09 17:56 UTC.
The snapshot is the same data the house already held, now under a dated, verified vintage
folder; the first revision will show at the next BIS release.
