# Card: held-rows-p8look-1 (diagnosis of the held rows W97 and W102; no gate statistic)

Lane `held-rows-p8look-1`, lead 4, 2026-12-15 (UTC). Written and pushed before any value of a P8
copy is read. Brief: held-rows-rebuild-3's WIDER item ("flagged P8 look"), put first by
bea-histdatacore-1 (#592, sections 5-6).

## Question

Why does held-rows-rebuild-3's open run of W97 `shelter-share` and W102 `public-capital` on BEA's
current-vintage tables (bea-fetch-1's cache) miss the recorded t (gaps 4.3e-4 and 0.013, dose
different on every row)? Three explanations were listed there: (1) the P8 copy rounded the values
differently, (2) the P8 copy is another aggregation or scale of the series (another line, an
average of a higher frequency, other units), (3) the P8 copy is stale (an older BEA release than
its fetch date).

## What is read, and under which flag

- W97 (wide-59): its two P8 copies, PCE housing annual and PCE total annual, read with the gate's
  own reader (`p8sub.read_copy`, `wide58.parse_p8_csv`) under `GRIMSTRADE_P8_REPRODUCE=W97` only.
- W102 (wide-61): its two P8 copies, government gross investment quarterly and the government net
  capital stock annual, read with the gate's own path (`p8_guard(reader="wide61")`) under
  `GRIMSTRADE_P8_REPRODUCE=W102` only.
- BEA side: bea-fetch-1's cached tables through `beafetch1` / `heldrebuild3.bea_series` (the same
  lines held-rows-rebuild-3 used: 2.4.5 annual lines 50 and 1; 3.9.5 quarterly line 3 and Fixed
  Assets 7.1 line 1, the stock x 1,000 to the copy's millions). For the aggregation check also
  2.4.5 quarterly lines 50 and 1 (1959 on) and the other lines of the same tables.
- Everything runs under `research/lib/p8audit.py`. One gate per run, the flag naming that gate.

## Sample

The periods that feed the gate's dose on its 944 (W97) and 832 (W102) rows, found with the
gate's own dose rules (W97: the year Y of each row; W102: the quarter q* of each row and the stock
year year(q*) - 1). Statistics are also given over the whole overlap, marked as such.

## Statistics kept (no raw value leaves the script)

Per input series: points compared; points equal (|diff| <= 1e-9); points differing; largest
absolute difference (series units) and largest relative difference; first and last differing
period; the decimal places the copy and BEA carry (rounding unit); the share of differing points
within half a rounding unit of the coarser side; the ratio copy / BEA (median, min, max); the
differing count by decade. Aggregation checks: copy annual against the mean of BEA's quarterly
(SAAR) values; copy against the other lines of the same BEA table (the line that matches best,
by count of equal points). Never a row, never a return, never a t.

## Decision rule (fixed here)

Per series, in this order:
- **Identical**: every sampled point equal (|diff| <= 1e-9).
- **Rounding**: not identical, every differing point within half a unit of the coarser side's
  last decimal (+1e-9), and no constant ratio away from 1. The rounding unit is stated.
- **Aggregation or scale**: a constant ratio away from 1 (scale), or the copy matching (by the
  rounding rule) an average of a higher frequency or another line of BEA's tables rather than the
  line used.
- **Stale (older vintage)**: none of the above, the differences beyond rounding sit in a block of
  periods that a BEA release revises (the latest years for an annual update; the whole span for a
  comprehensive revision) while the rest is equal up to rounding. Candidate releases are then
  named from bea-histdatacore-1's deferred list (at most 11 files), in its order.
- **Unexplained**: none of these fits; stated plainly with the statistics.

A gate's diagnosis is the diagnosis of the series that carries its dose gap (both, if both do).

## Out of scope

No gate statistic is computed or re-computed (no t, no rank, no fit); nothing is cured; no
download; no change to any gate's code, the runner, the aggregates, SUMMARY or BAR. The cure bar
(t gap < 1e-10) is unchanged; W48 stays not cured by the lead's ruling and is not looked at.
