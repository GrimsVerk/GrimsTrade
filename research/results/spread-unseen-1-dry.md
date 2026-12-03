# spread-unseen-1 dry run (W79 `term-spread-unseen`)

Clean shifts (k = 25 .. 103, 40): True.

## US

- Rows 457, 1952-01 .. 1990-01; dose from 1946-12.
- S: mean 0.595 pp, SD 0.937; y: mean 0.554%, SD 11.719.
- acf1 of S on the gate rows 0.917: IAAFT gating; IAAFT rounds used 49.
- Shifted fits keep 0.908 .. 1.000 of the gate rows.
- W79 US regime check: n/a (457 rows before 2009-01-01, 0 from it; needs 24 a side).

## JP

- Rows 458, 1986-07 .. 2024-08; dose from 1986-07.
- S: mean 0.957 pp, SD 0.737; y: mean 2.925%, SD 6.106.
- acf1 of S on the gate rows 0.976: IAAFT gating; IAAFT rounds used 97.
- Shifted fits keep 0.775 .. 0.945 of the gate rows.
- W79 JP regime check: dose post-2008 shift -1.02 SD, outcome -0.45 SD, r_break +0.110; favours b > 0, predicted b > 0: FLAG (easy side).
