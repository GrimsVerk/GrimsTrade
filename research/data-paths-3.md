# data-paths-3: the last research/data reader, old docstrings, a stricter guard test

Lane data-paths-3, 2026-12-09. Engineering, not a test: no statistic, no card, no gate; one
`note` row in `tries.md`; `gate-null.md` and the counts are unchanged. The three follow-ups of
data-paths-2 (`research/data-paths-2.md`). `src/grimstrade` is not touched.

## Verdict

- **`gatenull2_rescore_a` reads through the harness loaders by default**: the bars from the
  held copy (`[p0] held_dir`, `harness.bar_dirs`), NY Fed operations and stablecoin supply
  through `harness.held_data` (`[research_data] held_dir`). `GATENULL2_DATA` is now optional
  (audit of a lane's own old copy, as before). Its nine outputs (W20-W28) are **byte-identical**
  to `main`'s committed files, offline, in both modes.
- **Old docstrings reworded** in 17 readers that said `research/data` for data they now read
  through the harness. Docstrings only: the AST of the code is unchanged in all 17 files.
- **Guard test** (`tests/test_no_research_data_reads.py`) now also catches aliases and a few
  other spellings. Re-counted on every scanned file: 42 files, 86 hits, the same as before, so no
  read was hiding behind an alias.

## 1. `gatenull2_rescore_a`

Before: `use_data()` required `GATENULL2_DATA` (a lane's gitignored `research/data/`) and set
`harness.DATA` to it. Now:

- Without `GATENULL2_DATA`: `harness.DATA` is left alone; `harness.bar_dirs()` is called once up
  front, so a clone without `[p0] held_dir` fails at once with the P0 message. The gate modules
  read their older downloads through `harness.held_data` (since data-paths-2).
- W25 and W26 call `load_history(..., adjusted=False)`. They ran on wide-13's folder, which held
  `bars/` only (no `adj/`), so they used raw closes there; the held copy has `adj/` for the ETFs,
  and adjusted closes would change their t (gatenull6_rows already notes W25 -1.04 and W26 -0.52
  with adjusted TLT and XLF). On wide-13's folder `adjusted=False` reads the same files as before.
- The output's `data_dir_lane` label defaults to the lane each gate originally read (`LANE`
  table); `GATENULL2_LANE` still overrides it.

Check (offline, `unshare -rn`, `python -I`, BLAS threads 2):

| Run | Code | Data | Result |
|---|---|---|---|
| before | `main` e6af11a3 | each gate's original lane folder (`GATENULL2_DATA`, `GATENULL2_LANE` set), local config without `[p0]` or `[research_data]` | all nine JSON files byte-identical to the committed ones |
| after | this branch | held copy (`[p0] held_dir` = version A, 2026-11-18, 2026-11-24 folders) and `research-data-held/2026-12-09`; no `research/data/`, no env vars | all nine byte-identical to the committed ones; stdout identical to before (except the venv path in numpy warnings) |
| audit mode | this branch | `GATENULL2_DATA` = wide-10, wide-13 folders (W20, W25, W26), no `[p0]` | byte-identical |

sha256 (first 16 hex) of the outputs, unchanged: W20 `07c8df24971dfcc5`, W21 `588046170f64a53a`,
W22 `5035af7a8c9afeae`, W23 `995e1c494d903cc2`, W24 `49688579a2ad2b22`, W25 `e2c97870ee55a26f`,
W26 `bd8b25d3c0ce7f47`, W27 `7b46695864ba2edd`, W28 `7e0c447541b77b95`. Every gate reports
`reproduced: true`. Each gate takes a few seconds.

## 2. Docstrings

Reworded (readers now through `bar_path` / `load_history` / `bill_rates` / `held_data`):
`banat1`, `e4anatomy`, `gatenull6_rows`, `gatepower_run`, `lstrend2_run`, `ownvolanatomy`,
`pooled1`, `pooled2`, `reconcile_reentry`, `rulecspeed2`, `trenddgp1`, `wide10_fedflow`,
`wide10_mint`, `wide8_catclaims`, `wide8_geomag`, `wide9_enso`, `wide8_turn` (its forward
scoring needed `fetch.py` to refresh the bars; that rebuild is barred, so the docstring now says
it needs bars from another source first).

Left as they are, on purpose: docstrings of writers and own outputs (`runs/`, `rl/`, `fm/`,
the builders, the barred `fetch.py`), which still write there; `harness` (describes the
fallback); `replicateold1` (links a lane's old copy on purpose). Code strings were not changed
either, because some reach committed results: the error texts in `gatenull6_rows` (they appear in
`results/gate-null-6-flags.md`), the assert texts in `coindrift1`/`coindrift2`, and the source
line `wide8_turn` writes into its forward entry.

## 3. Guard test

New forms caught (each with a detector case; look-alikes added that must not count):

- a module that owns `DATA` imported under another name: `import harness as h` then `h.DATA`
  (also `fetch`, `eu1_data` under any alias);
- `from harness import DATA as D` then `D`;
- a name bound to the research folder: `R = harness.RESEARCH`, `R = h.RESEARCH`,
  `base = ROOT / "research"` (annotated too), then `R / "data"`, `R.joinpath("data")`,
  `os.path.join(R, "data")`, `f"{R}/data/"`;
- `h.RESEARCH` in `join(...)` and `data.load(...)` (any module prefix);
- `Path(ROOT, "research", "data")`, `os.path.join(ROOT, "research", "data")`;
- f-strings `f"{ROOT}/research/data/..."`, `f"{RESEARCH}/data/..."`;
- `getattr(harness, "DATA")`.

Still a text check: a path computed from pieces (`"da" + "ta"`, a variable holding `"data"`, a
name passed through a function) passes it; review stays the backstop.

Tests: `tests/test_no_research_data_reads.py`, `tests/test_p0held.py`,
`tests/test_no_downloaded_data.py` pass (22); ruff, ruff format and mypy clean.

## Follow-ups

- None needed for this lane. Optional: the error texts in `gatenull6_rows` and the asserts in
  `coindrift1`/`coindrift2` still name `research/data/`; changing them changes a committed
  result file (`gate-null-6-flags.md`) on the next run, so do it only with a re-run.
