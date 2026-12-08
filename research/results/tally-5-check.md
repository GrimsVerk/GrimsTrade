# tally-5: B checks before any power number

| Gate | rows (record) | DK lags | controls | record t | gate's own fit t | adapter t | abs diff to own fit | shifted calendars: max abs diff (rows equal) | dose acf1 | reproduces |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---|
| R53 | 415 (415) | 2 | 2 | +0.73 | +0.726442 | +0.726442 | 2.2e-16 | none in the gate run | +0.81 | **yes** |
| W64 | 1,056 (1,056) | 2 | 73 | -0.54 | -0.535964 | -0.535964 | 1.1e-15 | none in the gate run | +nan | **yes** |
| R64 | 175 (175) | 2 | 21 | -0.96 | -0.958681 | -0.958681 | 8.9e-16 | none in the gate run | +0.46 | **yes** |
| W74 | 1,636 (1,636) | 18 | 0 | +0.54 | +0.543913 | +0.543913 | 1.1e-16 | 3.1e-15 (yes; 40 shifts) | +nan | **yes** |

Check B1 fails: W66's dose has no US (demeaned across its gate panel).

Entering: R53, W64, R64, W74; dropped: none.
