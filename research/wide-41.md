# Wide 41: W68 `credit-boom-breadth` (share of countries in a credit boom as a world crash dose)

Research run wide-41, 2026-12-02 (WIDER lane, from about 22:00 UTC). Branch `wide-41` (from
`main` a8bbfcc), PR #295 into `main`. Research only: fake money, cached keyless data (JST R6, new
downloads 0 bytes), no change to the gym, the daily runner or the live strategies.

Card [`cards/wide-41.md`](cards/wide-41.md) pushed before any value of the dose or the outcome
(e887c1f); code `research/lib/wide41.py` and seven offline tests `tests/test_wide41.py` pushed
before the first run (5e7429a; the first dry-run attempt was stopped for speed, and the
HP trend switched to a banded solve, same trend to 1e-12, c86d150, before any output).

## Step 1. The F1 dispute, settled for this card

(Full text on the card.) survey-8 marked `credit-boom-leverage` F1 **contested**: low returns
after credit booms are either a premium that is low when risk appetite is high (Davis-Taylor:
F1 (b) passes) or neglected crash risk in a published statistic (Baron-Xiong: a forecast from
public data, fails F1 as wide-21 S11 ruled). The card does not pick a side. It (1) gates only the
sign both readings share (b < 0) in a kill-only gate, so a fail closes the idea under both; (2)
puts the gate on 1889-1938, when neither the dose (no official GDP for most countries, no
cross-country credit series, no credit-gap concept) nor its meaning was public, so F1's worry (the
market prices a published dose) could not operate; (3) leaves the dividend yield out of the gate
(it would absorb the premium reading) and shows it as the cell that separates the readings; (4)
says a pass would not lift F1 for a strategy today. If a reviewer rejects (2), the number is
descriptive and the card is a written F1 negative.

## Step 2. Dry run (2026-12-02 22:12 UTC; counts, screen, acf, regime lines; no b or t)

- 37 gate rows: dose years 1889-1909 and 1919-1934 (outcome windows inside 1891-1913 and
  1921-1938). 8-12 countries with a flag per gate year. Bridged years used: 0; country-years lost
  to restarts after a missing year (1880-2017): AUS 9, DEU 18, JPN 9, NOR 9.
- B on 1889-1934: mean 0.481, SD 0.221, **lag-1 acf 0.69 (< 0.8): by the acf rule the
  outcome-forward shifted calendars gate alone; IAAFT is shown.** |end - start| / SD 0.56.
  Shifted placebos keep 26-35 rows (the true fit 37).
- Smoothing screen (unbridged): `smoothed` before 1950 in AUS (1871-1913, 1914-1949), CHE, DEU,
  USA (1914-1949), DNK, SWE (1871-1913); mostly flag 1c only, acf1 +0.26 to +0.57. Shown cell 9
  drops these six. Table in [`results/credit-boom-breadth.md`](results/credit-boom-breadth.md).
- Regime line (`gatenull6.dry_run_line`, cut 2009): **n/a** (no gate row after 1938).
- **Warning (descriptive, cut 1914, 12 rows a side): FLAG (easy side).** B is 1.22 SD higher
  after 1914 and the outcome 0.38 SD lower, so the pre-war / interwar level shift alone favours
  the predicted sign b < 0. Written down before the real run: a negative gate t must be read
  against shown cells 7a and 7b (each era alone).
