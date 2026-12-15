# names-pass-p8codes-1: P8's own series codes out of the current tree (first pass)

Lane names-pass-p8codes-1, 2026-12-15 (lead 4; follows labels-3, `research/labels-3.md`).
Mechanical relabel of the current tree only, under the CoS rulings of 2026-12-08 11:38 UTC (a
private source's own series codes, file ids and product names count as names) and 2026-12-15
(confirmed for codes of open publishers' series in P8's form; where the publisher has its own
code, the label cites it). History untouched; append-only logs (`research/tries.md`, the
register, paper-trail) not edited; no number changed, no try, no gate. **Counts unchanged.**

## 1. What changed

- **Records, cards, gate-null, next-steps, ideas** (121 code occurrences in 42 Markdown files, plus a
  few wildcard forms in `p8-exit-1.md` and `wide-32.md`): P8-form ids of
  BIS household and corporate credit and residential property prices (W53, W54, W55, W56's
  family, irish-dose-1, jst-credit-smooth-1, panel-episodes-1), publisher A unemployment rates
  (W73), Ireland's GDP, publisher A ten-year yields, interbank, call-money and Treasury-bill
  rates, share prices, CPI and current account, publisher B bill, discount and commodity
  prices, and P8-only ids of Board (H.4.1, H.8, H.10, G.17, Z.1), BEA and Census series named in
  wide-lane cards are replaced by plain-words labels with the publisher's own code where it has
  one (BIS `Q.<cc>.H.A.M.770.A`, `Q.<cc>.N.A.M.770.A`, `Q.<cc>.R.628`; publisher A MEI subjects
  such as `IRLTLT01`, `LRHUTTTT`; publisher B PCPS codes; Eurostat `namq_10_gdp` keys; labels-3
  forms such as `Z.1 FL104140006.Q`, `G.17 CAPUTL.G3311A2.S`), and "(P8 copy)" where the text is
  about P8's copy. The private publisher G's inflation-expectation series is labelled with its
  P-id (P18); a P15 series in data-long-1 likewise.
- **Code** (30 occurrences in 9 modules and 3 tests): the per-country P8 copies of W53, W54, W55 and W73 and irish-dose-1's GDP are keyed
  by public labels (`snaps.BIS_HH_CREDIT`, `BIS_CORP_CREDIT`, `BIS_REAL_PROPERTY`,
  `UNEMP_HARMONISED`, `UNEMP_REGISTERED`, `IE_GDP`); the new `snaps.p8_series(key, c)` returns
  P8's own id from the private registry's `[P8.series]` templates, cached (no registry, or a registry
  without the key: a clear error naming what is missing, so a reproduction never globs the
  wrong files). Readers: `hhcredit1`, `corpcredit1`, `houseprice1`, `wide45`, `irishdose1`,
  `gatenull5`, `w54lomo1`, `panelepisodes1`, `jstcreditsmooth1`. Tests no longer spell P8's ids
  (`test_hhcredit1` fixture headers neutral; the id tests check which key `sid` asks for;
  `test_snaps` covers `p8_series`). `results/irish-dose-1.md`'s two section headings now name
  the BIS key; `irishdose1` writes the same.
- Checked with the private registry plus the proposed lines (a temporary copy outside the repo):
  every `sid` / `hur_id` / `reg_id` / GDP id equals P8's old id, so behaviour is unchanged; the
  guard test passes on this branch and flags 110 lines on main.

## 2. Not done here (follow-up lane)

- The long-run macro builders and their generated results still key publisher A and B series by
  P8's ids: `long_x_build`, `long_x_fetch`, `long_macro_build`, `long_macro_fetch`, `bondres1`,
  `bondres1_check`, `r99`, `r99_fetch`, `smoothscreen1_run`, `inflmemxc1`, `xs_century_run`,
  `tests/test_bondres1.py`, `tests/test_p8sub.py`, `tests/test_p8exit.py`, and
  `results/data-long-3.{md,json}`, `results/data-long-4.{md,json}`,
  `results/bond-resource-1.md`, `results/smooth-screen-1.json` (about 250 places). They need a
  key map like labels-3's (the open replacement `bondres1` maps publisher A's dataflow to these
  ids), and re-runs that reproduce the committed result files byte for byte after relabelling.
- Append-only rows that carry codes of this pass (seven `tries.md` rows, stamps in the lead's
  list): for the CoS's combined documented redaction, not this PR.
- Registry: the guard words for the cleaned families and the `[P8.series]` table are proposed to
  the lead (private); the lead adds them in the step this PR lands.
